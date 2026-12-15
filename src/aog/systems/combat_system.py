"""
Classes or Structs:
    CombatSystem: Resolves player attacks and monster attacks.

Purpose:
    This module holds the rules for a single blow in either direction.
    Player hits mix physical damage, elemental damage, crits, lifesteal and weapon element procs.
    Monster hits can be dodged and may poison, cause bleeding or trigger thorns.

Description:
    CombatSystem reads DerivedStats from the injected StatsSystem and rolls with the world's random
    stream.
    Each resolved blow appends events such as AttackHitEvent and writes a line to the message log.
    Lethal damage is handed to the DeathSystem so every kind of death is handled the same way.
"""

from __future__ import annotations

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
from aog.systems.constants import (
    BLEED_MAX_STACKS,
    BLEED_TURNS,
    MONSTER_CRIT,
    POISON_TURNS,
    STORM_CHANCE,
    STORM_DAMAGE,
    VENOM_POISON,
    VENOM_TURNS,
)
from aog.systems.death_system import DeathSystem
from aog.systems.stats_system import StatsSystem


class CombatSystem(BaseSystem):
    def __init__(self, content: ContentRegistry, stats: StatsSystem, death: DeathSystem) -> None:
        super().__init__(content)
        self._stats = stats
        self._death = death

    def player_attack(
        self,
        world: World,
        player: Entity,
        target: Entity,
        events: list[BaseEvent],
        multiplier: float = 1.0,
    ) -> None:
        rng, stats = world.rng, self._stats.derive(player)
        crit = rng.random() * 100 < stats.crit
        phys = max(
            1, int((stats.phys_min + rng.randint(0, 2)) * multiplier) - self._stats.defense(target)
        )
        elemental = stats.elemental
        if crit:
            phys, elemental = phys * 2, elemental * 2
        if "storm" in stats.procs and rng.random() * 100 < STORM_CHANCE:
            elemental += STORM_DAMAGE
            events.append(ElementProcTriggeredEvent(target.eid, "storm"))
        total = phys + elemental
        target.health.hp -= total
        target.awareness.notice(player.position.point)
        events.append(AttackHitEvent(player.eid, target.eid, total, crit, elemental))
        extra = f" (+{elemental} elemental)" if elemental else ""
        world.log(f"You hit the {target.name} for {total}{extra}{' CRIT!' if crit else ''}.")
        self._lifesteal(player, stats.lifesteal, stats.max_hp, total, events)
        if target.health.hp > 0:
            self._apply_procs(target, stats.procs, events)
        if target.health.hp <= 0:
            self._death.kill(world, target, events)

    def monster_attack(
        self, world: World, monster: Entity, player: Entity, events: list[BaseEvent]
    ) -> None:
        assert monster.monster is not None
        rng, stats = world.rng, self._stats.derive(player)
        if rng.random() * 100 < stats.dodge:
            events.append(AttackMissedEvent(monster.eid, player.eid))
            world.log(f"You dodge the {monster.name}.")
            return
        template = self._content.monsters[monster.monster.kind]
        crit = rng.random() * 100 < MONSTER_CRIT
        damage = max(1, monster.combat.base_attack + rng.randint(0, 2) - stats.defense)
        if crit:
            damage *= 2
        player.health.hp -= damage
        events.append(AttackHitEvent(monster.eid, player.eid, damage, crit, 0))
        world.log(f"The {monster.name} hits you for {damage}{' (CRIT!)' if crit else ''}.")
        status = player.status
        if template.poison:
            status.poison += template.poison
            status.poison_turns = POISON_TURNS
            events.append(StatusAppliedEvent(player.eid, "poison", status.poison))
            world.log(f"You are poisoned! ({status.poison} per turn)")
        if template.bleed:
            status.bleed = min(BLEED_MAX_STACKS, status.bleed + template.bleed)
            status.bleed_turns = BLEED_TURNS
            events.append(StatusAppliedEvent(player.eid, "bleed", status.bleed))
            world.log(f"You are bleeding! ({self._stats.bleed_damage(player)} per turn)")
        if stats.thorns and monster.alive:
            monster.health.hp -= stats.thorns
            events.append(DamageTickedEvent(monster.eid, stats.thorns, "thorns"))
            if monster.health.hp <= 0:
                world.log(f"The {monster.name} is torn apart by your thorns.")
                self._death.kill(world, monster, events)
        if player.health.hp <= 0:
            self._death.kill(world, player, events)

    @staticmethod
    def _lifesteal(
        player: Entity, lifesteal: int, max_hp: int, dealt: int, events: list[BaseEvent]
    ) -> None:
        if not lifesteal or player.health.hp >= max_hp:
            return
        heal = min(max_hp - player.health.hp, max(1, dealt * lifesteal // 100))
        player.health.hp += heal
        events.append(EntityHealedEvent(player.eid, heal))

    def _apply_procs(self, target: Entity, procs: tuple[str, ...], events: list[BaseEvent]) -> None:
        if "frost" in procs:
            target.energy.energy -= self._stats.move_time(target) // 2
            events.append(ElementProcTriggeredEvent(target.eid, "frost"))
        if "venom" in procs:
            target.status.poison += VENOM_POISON
            target.status.poison_turns = VENOM_TURNS
            events.append(ElementProcTriggeredEvent(target.eid, "venom"))
