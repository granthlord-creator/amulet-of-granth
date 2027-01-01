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

from aog.systems.faith.relic_guard import RelicGuard
from aog.systems.faith.relic_blows import RelicBlows
from aog.content.content_registry import ContentRegistry
from aog.content.monster_template import MonsterTemplate
from aog.core.base_event import BaseEvent
from aog.ecs.base_system import BaseSystem
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from aog.events.element_proc_triggered_event import ElementProcTriggeredEvent
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.afflictions.poison_rules import PoisonRules
from aog.systems.champions.champion_hits import ChampionHits
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.champions.hit_guard import HitGuard
from aog.systems.constants import (
    BLEED_MAX_STACKS,
    BLEED_TURNS,
    MONSTER_BUFFS,
    MONSTER_CRIT,
    POISON_TURNS,
    STORM_CHANCE,
    STORM_DAMAGE,
    VENOM_POISON,
    VENOM_TURNS,
)
from aog.systems.crafts.blade_venom import BladeVenom
from aog.systems.crafts.constants import DISARM_BLOW_PCT, DISARMED
from aog.systems.crafts.crane_style import CraneStyle
from aog.systems.crafts.curse_rules import CurseRules
from aog.systems.crafts.flowing_water import FlowingWater
from aog.systems.crafts.foe_strength import FoeStrength
from aog.systems.crafts.mutagen_rules import MutagenRules
from aog.systems.crafts.rampage import RampageRules
from aog.systems.crafts.shared_wounds import SharedWounds
from aog.systems.crafts.shrug_off import ShrugOff
from aog.systems.crafts.tiger_style import TigerStyle
from aog.systems.crafts.zwerchhau import Zwerchhau
from aog.systems.death_system import DeathSystem
from aog.systems.defense_rules import DefenseRules
from aog.systems.derived_stats import DerivedStats
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.gear_traits.armour_traits import ArmourTraits
from aog.systems.gear_traits.blow_traits import BlowTraits
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.gear_traits.shield_traits import ShieldTraits
from aog.systems.habits.guard_habits import GuardHabits
from aog.systems.noise_system import NoiseSystem
from aog.systems.retaliation import Retaliation
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.guard_rules import GuardRules
from aog.systems.traits.incoming_hit_rules import IncomingHitRules
from aog.systems.traits.modifiers import Modifiers
from aog.systems.traits.outgoing_damage_rules import OutgoingDamageRules
from aog.systems.trinkets.attack_traits import AttackTraits
from aog.systems.trinkets.guard_traits import GuardTraits
from aog.systems.wound_rules import WoundRules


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
        self._retaliation = Retaliation(death)
        self.curses = CurseRules(death)
        self._wounds = SharedWounds(death)
        self.flow = FlowingWater(stats, death)
        self.shield = ShieldTraits(self, stats)
        self._counter = Zwerchhau(stats, self.player_attack)

    def traits(self, player: Entity) -> Modifiers:
        """What the hero's race, class and perks add, for rules outside of a blow."""
        return self._stats.modifiers.of(player)

    def player_attack(
        self,
        world: World,
        player: Entity,
        target: Entity,
        events: list[BaseEvent],
        multiplier: float = 1.0,
        pierce: bool = False,
        plain: bool = False,
        keen: int = 0,
        glancing: bool = False,
    ) -> int:
        """A melee hit, which Flurrying gloves sometimes land twice; returns the damage.

        A plain one is only a fist, and a glancing one uses nothing up that waits for a real hit.
        """
        dealt = self._strike(
            world, player, target, events, multiplier, pierce, plain, keen, glancing
        )
        if plain or glancing:
            return dealt
        if BlowTraits.flurries(player, target, self._stats.derive(player)):
            world.log("Your hands are faster than the eye!")
            dealt += self._strike(world, player, target, events, multiplier, pierce)
        return dealt

    def _strike(
        self,
        world: World,
        player: Entity,
        target: Entity,
        events: list[BaseEvent],
        multiplier: float,
        pierce: bool,
        plain: bool = False,
        keen: int = 0,
        glancing: bool = False,
    ) -> int:
        rng, stats = world.rng, self._stats.derive(player)
        boost = self.outgoing.boost(world, player, target, stats, weapon=True)
        multiplier *= MutagenRules.factor(player, stats)
        crit = OutgoingDamageRules.is_crit(rng, player, stats, target, keen)
        raw = (stats.phys_min + rng.randint(0, 2)) * multiplier * boost.factor
        phys = DefenseRules.hit(int(raw), 0 if pierce else self._stats.defense(target))
        elemental, procs = (0, ()) if plain else (stats.elemental, stats.procs)
        if glancing:
            elemental = int(elemental * multiplier)
        if crit:
            mult = boost.crit_mult(stats.crit_mult)
            phys, elemental = phys * mult // 100, elemental * mult // 100
        phys = max(1, round(phys * SetupTraits.show(stats.mods, crit)))
        if "storm" in procs and rng.random() * 100 < STORM_CHANCE:
            elemental += STORM_DAMAGE
            events.append(ElementProcTriggeredEvent(target.eid, "storm"))
        total = EchoRules.dealt(player, phys + elemental)
        total = self.guard.soften(world, player, target, total, events)
        elemental = min(total, EchoRules.dealt(player, elemental))
        if not glancing:
            OutgoingDamageRules.spend(player, target)
            SetupTraits.landed(player, stats.mods)
        TigerStyle.count(world, player, target, stats.mods)
        unseen = not target.awareness.aware
        RelicBlows.spot(player, target)
        target.health.hp -= total
        target.awareness.notice(player.position.point)
        events.append(
            AttackHitEvent(player.eid, target.eid, total, crit, elemental, boost.backstab)
        )
        extra = f" (+{elemental} elemental)" if elemental else ""
        notes = "".join(f" {note}" for note in boost.notes)
        blow = f"{EchoRules.subject(player)} the {target.name} for {total}{extra}"
        world.log(f"{blow}{' CRIT!' if crit else ''}{notes}.", heard=True)
        if boost.backstab:
            target.awareness.wary = True
        else:
            NoiseSystem.ring(world, target.position.point, events)
        self.leech(player, stats, total, events)
        self.thirst(player, stats, crit, events)
        self.curses.share(world, target, total, events)
        if target.health.hp > 0:
            BladeVenom.coat(player, target, stats, events)
            self._apply_procs(target, procs, events)
        BlowTraits.crush(self._stats, target, stats, crit, events)
        BlowTraits.vanish(player, target, stats, unseen)
        RelicBlows.landed(player, target, stats.mods, unseen, events)
        self._finish(world, player, target, events, silent=boost.backstab)
        return total

    def raw_hit(
        self, world: World, player: Entity, target: Entity, amount: int, events: list[BaseEvent]
    ) -> int:
        """Pass on a share of damage that was already dealt, so Defense doesn't count again."""
        total = self.guard.soften(world, player, target, max(1, amount), events)
        target.health.hp -= total
        target.awareness.notice(player.position.point)
        events.append(AttackHitEvent(player.eid, target.eid, total, False, 0))
        self._finish(world, player, target, events)
        return total

    def spell_hit(
        self,
        world: World,
        player: Entity,
        target: Entity,
        amount: int,
        events: list[BaseEvent],
        loud: bool = True,
        shared: bool = True,
    ) -> int:
        """Deal ability damage that ignores armour but still gets trait boosts; returns it."""
        stats = self._stats.derive(player)
        boost = self.outgoing.boost(world, player, target, stats, weapon=False)
        total = EchoRules.dealt(player, max(1, int(amount * boost.factor)))
        total = self.guard.soften(world, player, target, total, events, magic=True)
        player.status.buffs.pop("hidden", None)
        RelicBlows.spot(player, target)
        target.health.hp -= total
        target.awareness.notice(player.position.point)
        events.append(AttackHitEvent(player.eid, target.eid, total, False, total))
        if shared:
            self.curses.share(world, target, total, events)
        if loud:
            NoiseSystem.ring(world, target.position.point, events)
        self._finish(world, player, target, events)
        return total

    def _finish(
        self,
        world: World,
        player: Entity,
        target: Entity,
        events: list[BaseEvent],
        silent: bool = False,
    ) -> None:
        if target.health.hp > 0:
            return
        self._death.kill(world, target, events, silent)
        if not target.alive:
            self.feed_rampage(player)

    def feed_rampage(self, player: Entity) -> None:
        RampageRules.feed(player, self.traits(player))

    def heal(self, player: Entity, amount: int, events: list[BaseEvent]) -> int:
        heal = max(0, min(amount, self._stats.max_hp(player) - player.health.hp))
        if heal:
            player.health.hp += heal
            events.append(EntityHealedEvent(player.eid, heal))
        return heal

    def monster_attack(
        self,
        world: World,
        monster: Entity,
        player: Entity,
        events: list[BaseEvent],
        strength: int = 100,
    ) -> None:
        assert monster.monster is not None
        if not monster.combat.base_attack:
            return  # A Mourner never lifts a hand.
        rng, stats = world.rng, self._stats.derive(player)
        if self.flow.turn_blow(world, monster, player, events):
            return
        self.champion_hits.on_swing(world, monster, player, events)
        missed = RelicGuard.spoils(player, monster, stats.mods)
        missed = missed or self._incoming.avoid(rng, monster, player, stats)
        blocked = missed is None and self._incoming.blocks(rng, stats)
        if blocked:
            missed = f"You block the {monster.name} with your shield."
            self.shield.block_blow(monster, player, stats, events)
        if missed is not None:
            GuardHabits.avoided(world, player, stats.mods, blocked)
            if not blocked:
                CraneStyle.dodged(world, player, stats.mods)
            events.append(AttackMissedEvent(monster.eid, player.eid))
            world.log(missed)
            if player.is_echo:
                world.log(f"The {monster.name} misses your Echo.", heard=True)
            if blocked:
                self._counter.answer(world, monster, player, events)
            return
        template = self._content.monsters[monster.monster.kind]
        crit = rng.random() * 100 < MONSTER_CRIT
        damage = (monster.combat.base_attack + rng.randint(0, 2)) * (2 if crit else 1)
        if DISARMED in monster.status.buffs:
            strength = strength * DISARM_BLOW_PCT // 100
        damage = FoeStrength.soften(monster, max(1, damage * strength // 100))
        damage = self._incoming.blow(damage, template.element, stats)
        damage = ArmourTraits.wary(world, player, monster, damage, stats.mods)
        damage = SetupTraits.soften(monster, damage, stats.mods)
        damage = RelicGuard.spotlight(player, monster, damage, stats.mods)
        damage = GuardTraits.soften(world, player, damage, stats, melee=True)
        damage, passed = SharedWounds.split(world, player, monster, damage)
        damage = GuardRules.soften(world, player, damage)
        player.health.hp -= damage
        WoundRules.note(world, player, damage, monster, kind=template.element, crit=crit)
        events.append(AttackHitEvent(monster.eid, player.eid, damage, crit, 0))
        NoiseSystem.ring(world, player.position.point, events)
        if damage:
            blow = f"The {monster.name} hits {EchoRules.victim(player)} for {damage}"
            world.log(f"{blow}{' (CRIT!)' if crit else ''}.", heard=True)
            self._afflict_player(world, player, stats, template, monster, events)
        self.champion_hits.on_hurt(world, monster, player, damage, events)
        countered = self._counter.answer(world, monster, player, events)
        self._retaliation.answer(world, monster, player, stats, events, headbutt=not countered)
        if player.health.hp <= 0:
            self._death.kill(world, player, events)
        self._wounds.settle(world, passed, events)

    def _afflict_player(
        self,
        world: World,
        player: Entity,
        stats: DerivedStats,
        template: MonsterTemplate,
        monster: Entity,
        events: list[BaseEvent],
    ) -> None:
        status = player.status
        poison = self._incoming.poison_stacks(template.poison, player, stats)
        bleed = self._incoming.bleed_stacks(template.bleed, stats)
        if poison and not ShrugOff.ignores(player, "poison"):
            status.poison = PoisonRules.stack(status.poison, poison)
            status.poison_turns = POISON_TURNS
            WoundRules.infect(world, player, "poison", monster)
            events.append(StatusAppliedEvent(player.eid, "poison", status.poison))
            world.log(f"You are poisoned! ({status.poison} per turn)")
        if bleed:
            status.bleed = min(BLEED_MAX_STACKS, status.bleed + bleed)
            status.bleed_turns = BLEED_TURNS
            WoundRules.infect(world, player, "bleed", monster)
            events.append(StatusAppliedEvent(player.eid, "bleed", status.bleed))
            world.log(f"You are bleeding! ({self._stats.bleed_damage(player)} per turn)")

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

    def thirst(
        self, player: Entity, stats: DerivedStats, crit: bool, events: list[BaseEvent]
    ) -> None:
        """A Thirsty amulet drinks from every crit."""
        if crit:
            self.heal(player, AttackTraits.drink(stats), events)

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
