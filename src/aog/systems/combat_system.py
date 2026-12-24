"""
Classes or Structs:
    CombatSystem: Resolves player attacks, player spells and monster attacks.

Purpose:
    This module holds the rules for a single blow in either direction.
    Player hits mix physical damage, elemental damage, crits, lifesteal, procs and trait boosts.
    Monster hits can be avoided, resisted, may poison or cause bleeding, and can be answered.

Description:
    CombatSystem reads DerivedStats from StatsSystem and asks the trait rule Strategies for boosts.
    Each resolved blow appends events such as AttackHitEvent and writes a line to the message log.
    Lethal damage is handed to the DeathSystem so every kind of death is handled the same way.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.element_proc_triggered_event import ElementProcTriggeredEvent
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.champions.champion_hits import ChampionHits
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.champions.hit_guard import HitGuard
from aog.systems.constants import (
    BLEED_MAX_STACKS,
    BLEED_TURNS,
    BLOODLUST_KILL_TURNS,
    HEADBUTT_BASE,
    MONSTER_BUFFS,
    MONSTER_CRIT,
    POISON_TURNS,
    STORM_CHANCE,
    STORM_DAMAGE,
    VENOM_POISON,
    VENOM_TURNS,
)
from aog.systems.damage_scaling import DamageScaling
from aog.systems.death_system import DeathSystem
from aog.systems.defense_rules import DefenseRules
from aog.systems.derived_stats import DerivedStats
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.noise_system import NoiseSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.guard_rules import GuardRules
from aog.systems.traits.incoming_hit_rules import IncomingHitRules
from aog.systems.traits.outgoing_damage_rules import OutgoingDamageRules


class CombatSystem(BaseSystem):
    def __init__(
        self, content: ContentRegistry, stats: StatsSystem, death: DeathSystem, hits: ChampionHits
    ) -> None:
        super().__init__(content)
        self._stats = stats
        self._death = death
        self.guard = HitGuard(death)
        self.champion_hits = hits
        self.outgoing = OutgoingDamageRules(content)
        self._incoming = IncomingHitRules()

    def player_attack(
        self,
        world: World,
        player: Entity,
        target: Entity,
        events: list[BaseEvent],
        multiplier: float = 1.0,
    ) -> None:
        rng, stats = world.rng, self._stats.derive(player)
        boost = self.outgoing.boost(player, target, stats, stats.max_hp, weapon=True)
        crit = rng.random() * 100 < stats.crit
        raw = (stats.phys_min + rng.randint(0, 2)) * multiplier * boost.factor
        phys = DefenseRules.hit(int(raw), self._stats.defense(target))
        elemental = stats.elemental
        if crit:
            mult = boost.crit_mult(stats.crit_mult)
            phys, elemental = phys * mult // 100, elemental * mult // 100
        if "storm" in stats.procs and rng.random() * 100 < STORM_CHANCE:
            elemental += STORM_DAMAGE
            events.append(ElementProcTriggeredEvent(target.eid, "storm"))
        total = EchoRules.dealt(player, phys + elemental)
        total = self.guard.soften(world, player, target, total, events)
        elemental = min(total, EchoRules.dealt(player, elemental))
        player.status.buffs.pop("ambush", None)
        player.status.buffs.pop("hidden", None)
        target.health.hp -= total
        target.awareness.notice(player.position.point)
        events.append(AttackHitEvent(player.eid, target.eid, total, crit, elemental))
        extra = f" (+{elemental} elemental)" if elemental else ""
        notes = "".join(f" {note}" for note in boost.notes)
        blow = f"{EchoRules.subject(player)} the {target.name} for {total}{extra}"
        world.log(f"{blow}{' CRIT!' if crit else ''}{notes}.", heard=True)
        if not boost.backstab:
            NoiseSystem.ring(world, target.position.point, events)
        self.leech(player, stats, total, events)
        if target.health.hp > 0:
            self._apply_procs(target, stats.procs, events)
        self._finish(world, player, target, events)

    def spell_hit(
        self,
        world: World,
        player: Entity,
        target: Entity,
        amount: int,
        events: list[BaseEvent],
        loud: bool = True,
    ) -> int:
        """Deal ability damage that ignores armour but still gets trait boosts; returns it."""
        stats = self._stats.derive(player)
        boost = self.outgoing.boost(player, target, stats, stats.max_hp, weapon=False)
        total = EchoRules.dealt(player, max(1, int(amount * boost.factor)))
        total = self.guard.soften(world, player, target, total, events, magic=True)
        player.status.buffs.pop("hidden", None)
        target.health.hp -= total
        target.awareness.notice(player.position.point)
        events.append(AttackHitEvent(player.eid, target.eid, total, False, total))
        if loud:
            NoiseSystem.ring(world, target.position.point, events)
        self._finish(world, player, target, events)
        return total

    def _finish(
        self, world: World, player: Entity, target: Entity, events: list[BaseEvent]
    ) -> None:
        if target.health.hp > 0:
            return
        self._death.kill(world, target, events)
        if not target.alive:
            self.feed_bloodlust(player)

    @staticmethod
    def feed_bloodlust(player: Entity) -> None:
        """Every kill keeps an orc's bloodlust burning longer."""
        if "bloodlust" in player.status.buffs:
            player.status.buffs["bloodlust"] += BLOODLUST_KILL_TURNS

    def heal(self, player: Entity, amount: int, events: list[BaseEvent]) -> int:
        heal = max(0, min(amount, self._stats.max_hp(player) - player.health.hp))
        if heal:
            player.health.hp += heal
            events.append(EntityHealedEvent(player.eid, heal))
        return heal

    def monster_attack(
        self, world: World, monster: Entity, player: Entity, events: list[BaseEvent]
    ) -> None:
        assert monster.monster is not None
        rng, stats = world.rng, self._stats.derive(player)
        self.champion_hits.on_swing(world, monster, player, events)
        missed = self._incoming.avoid(rng, monster, player, stats)
        if missed is not None:
            events.append(AttackMissedEvent(monster.eid, player.eid))
            world.log(missed)
            if player.is_echo:
                world.log(f"The {monster.name} misses your Echo.", heard=True)
            return
        template = self._content.monsters[monster.monster.kind]
        crit = rng.random() * 100 < MONSTER_CRIT
        damage = (monster.combat.base_attack + rng.randint(0, 2)) * (2 if crit else 1)
        damage = self._incoming.blow(damage, template.element, stats)
        damage = GuardRules.soften(world, player, damage)
        player.health.hp -= damage
        events.append(AttackHitEvent(monster.eid, player.eid, damage, crit, 0))
        NoiseSystem.ring(world, player.position.point, events)
        if damage:
            blow = f"The {monster.name} hits {EchoRules.victim(player)} for {damage}"
            world.log(f"{blow}{' (CRIT!)' if crit else ''}.", heard=True)
            self._afflict_player(world, player, stats, template.poison, template.bleed, events)
        self.champion_hits.on_hurt(world, monster, player, damage, events)
        self._retaliate(world, monster, player, stats, events)
        if player.health.hp <= 0:
            self._death.kill(world, player, events)

    def _afflict_player(
        self,
        world: World,
        player: Entity,
        stats: DerivedStats,
        poison: int,
        bleed: int,
        events: list[BaseEvent],
    ) -> None:
        status = player.status
        poison = self._incoming.poison_stacks(poison, player, stats)
        bleed = self._incoming.bleed_stacks(bleed, stats)
        if poison:
            status.poison += poison
            status.poison_turns = POISON_TURNS
            events.append(StatusAppliedEvent(player.eid, "poison", status.poison))
            world.log(f"You are poisoned! ({status.poison} per turn)")
        if bleed:
            status.bleed = min(BLEED_MAX_STACKS, status.bleed + bleed)
            status.bleed_turns = BLEED_TURNS
            events.append(StatusAppliedEvent(player.eid, "bleed", status.bleed))
            world.log(f"You are bleeding! ({self._stats.bleed_damage(player)} per turn)")

    def _retaliate(
        self,
        world: World,
        monster: Entity,
        player: Entity,
        stats: DerivedStats,
        events: list[BaseEvent],
    ) -> None:
        if not monster.alive:
            return
        damage = stats.thorns
        if stats.mods.has(mk.HEADBUTT) and world.rng.random() * 100 < stats.mods.get(mk.HEADBUTT):
            damage += DamageScaling.melee(HEADBUTT_BASE, stats.strength)
            world.log(f"You headbutt the {monster.name}!")
        if not damage:
            return
        damage = EchoRules.dealt(player, damage)
        monster.health.hp -= damage
        events.append(DamageTickedEvent(monster.eid, damage, "thorns"))
        if monster.health.hp <= 0:
            world.log(f"The {monster.name} is torn apart.")
            self._death.kill(world, monster, events)

    def leech(
        self, player: Entity, stats: DerivedStats, dealt: int, events: list[BaseEvent]
    ) -> None:
        """Bank hundredths of a health point per hit, so small lifesteal stays small."""
        health = player.health
        if stats.lifesteal <= 0 or health.hp >= stats.max_hp:
            health.leech = 0
            return
        whole, health.leech = divmod(health.leech + dealt * stats.lifesteal, 100)
        self.heal(player, whole, events)

    def _apply_procs(self, target: Entity, procs: tuple[str, ...], events: list[BaseEvent]) -> None:
        if "frost" in procs:
            target.energy.energy -= ChampionRules.control(
                target, self._stats.move_time(target) // 2
            )
            events.append(ElementProcTriggeredEvent(target.eid, "frost"))
        if "fire" in procs:
            target.status.buffs["scorched"] = MONSTER_BUFFS["scorched"].turns
        if "venom" in procs:
            target.status.poison += VENOM_POISON
            target.status.poison_turns = VENOM_TURNS
            events.append(ElementProcTriggeredEvent(target.eid, "venom"))
