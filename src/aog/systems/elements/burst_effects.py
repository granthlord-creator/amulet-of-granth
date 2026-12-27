"""
Classes or Structs:
    BurstEffects: What each element does to the enemies that Elemental Burst hits.

Purpose:
    This module gives the burst five faces.
    Fire burns, frost slows, lightning costs half a turn, earth roots and wind pushes away.
    Each of them gives a frail caster some room to breathe.

Description:
    BurstEffects runs after the damage, so dead enemies are left alone.
    Roots go through ElementControl and share its rest time and its rule for bosses.
    Heavy enemies can't be pushed, as with every other push in the game.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.elements.constants import (
    BURN_POWER,
    BURN_TURNS,
    CHILL_TURNS,
    EARTH,
    FIRE,
    FROST,
    LIGHTNING,
    PUSH_TILES,
    ROOT_TURNS,
    SHOCKED,
)
from aog.systems.elements.element_control import ElementControl
from aog.systems.stats_system import StatsSystem


class BurstEffects:
    def __init__(
        self, stats: StatsSystem, afflictions: AfflictionSystem, control: ElementControl
    ) -> None:
        self._stats = stats
        self._afflictions = afflictions
        self._control = control

    def apply(
        self,
        world: World,
        hero: Entity,
        target: Entity,
        element: str,
        center: Point,
        events: list[BaseEvent],
    ) -> None:
        if not target.alive:
            return
        if element == FIRE:
            burn = EchoRules.dealt(hero, self._stats.ability_damage(hero, BURN_POWER))
            self._afflictions.apply_dot(target, "burn", burn, BURN_TURNS, events)
        elif element == FROST:
            self._control.slow(target, CHILL_TURNS, events)
        elif element == LIGHTNING:
            lost = self._stats.move_time(target) // 2
            target.energy.energy -= ChampionRules.control(target, lost)
            events.append(StatusAppliedEvent(target.eid, SHOCKED, 1))
        elif element == EARTH:
            self._control.stop(target, "rooted", ROOT_TURNS, events)
        else:
            self._push(world, target, center, events)

    @staticmethod
    def _push(world: World, target: Entity, center: Point, events: list[BaseEvent]) -> None:
        if AbilityTargeting.is_heavy(world, target):
            return
        x, y = start = target.position.point
        dx, dy = (x > center[0]) - (x < center[0]), (y > center[1]) - (y < center[1])
        for step in range(1, PUSH_TILES + 1):
            spot = (x + dx * step, y + dy * step)
            if not AbilityTargeting.is_free(world, spot):
                break
            target.position.move_to(*spot)
        if target.position.point != start:
            events.append(EntityMovedEvent(target.eid, *start))
