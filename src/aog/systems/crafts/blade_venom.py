"""
Classes or Structs:
    BladeVenom: Puts the poison of Poisoned Blade on enemies and settles what it does later.

Purpose:
    This module holds everything the Rogue's own poison can do besides hurting each turn.
    Some talents let it bite through resistance, ready the blade again or jump to a new enemy.
    A poison that has jumped once is spent: it never jumps again and never readies the blade.

Description:
    BladeVenom is stateless and keeps its marks in the StatusComponent of the victim.
    Melee hits and Kunai both call the coat method after they have landed.
    DeathSystem calls the reap method for every enemy that dies.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.crafts.constants import (
    BLADE_POISON,
    BLADE_POISON_SHARE,
    BLADE_POISON_TURNS,
    POISONED_BLADE,
    VENOM_JUMP,
)
from aog.systems.damage_scaling import DamageScaling
from aog.systems.derived_stats import DerivedStats
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.traits.modifiers import Modifiers
from aog.world.line_of_fire import LineOfFire


class BladeVenom:
    @staticmethod
    def power(stats: DerivedStats) -> int:
        """What the poison does each turn, before the resistance of its victim."""
        return DamageScaling.technique(stats.weapon, stats.dexterity, BLADE_POISON_SHARE)

    @staticmethod
    def coat(
        player: Entity, target: Entity, stats: DerivedStats, events: list[BaseEvent]
    ) -> None:
        """A coated blade leaves a poison that hurts more the further its victim walks."""
        if player.status.buffs.pop(POISONED_BLADE, None) is None:
            return
        status = target.status
        power = EchoRules.dealt(player, BladeVenom.power(stats))
        status.dots[BLADE_POISON] = [power, BLADE_POISON_TURNS]
        status.poison_trail, status.spiked = target.position.point, 0
        status.keen_venom = stats.mods.has(mk.COATED_KUNAI) or stats.mods.has(mk.CRUEL_VENOM)
        status.jumped_venom = False
        events.append(StatusAppliedEvent(target.eid, BLADE_POISON, BLADE_POISON_TURNS))

    @classmethod
    def reap(cls, world: World, victim: Entity, mods: Modifiers, events: list[BaseEvent]) -> None:
        """What happens to the hero's poison when its victim dies."""
        poison = victim.status.dots.get(BLADE_POISON)
        if poison is None or victim.status.jumped_venom:
            return
        if mods.has(mk.CRUEL_VENOM) and world.cooldowns.get(POISONED_BLADE, 0):
            world.cooldowns[POISONED_BLADE] = 0
            world.log("Your poison has done its work. Poisoned Blade is ready again!")
        power, turns = poison
        heir = cls._heir(world, victim) if mods.has(mk.SPREADING_VENOM) and turns > 0 else None
        if heir is None:
            return
        status = heir.status
        status.dots[BLADE_POISON] = [power, turns]
        status.poison_trail, status.spiked = heir.position.point, 0
        status.keen_venom, status.jumped_venom = victim.status.keen_venom, True
        events.append(StatusAppliedEvent(heir.eid, BLADE_POISON, turns))
        world.log(f"The poison jumps to the {heir.name}!")

    @staticmethod
    def _heir(world: World, victim: Entity) -> Entity | None:
        """The nearest enemy in the open that the poison isn't already in."""
        start = victim.position.point
        near = [
            m
            for m in world.monsters()
            if m is not victim
            and BLADE_POISON not in m.status.dots
            and LineOfFire.clear_shot(world.game_map, start, m.position.point, VENOM_JUMP)
        ]
        near.sort(key=lambda m: (m.position.distance_to(victim.position), m.eid))
        return near[0] if near else None
