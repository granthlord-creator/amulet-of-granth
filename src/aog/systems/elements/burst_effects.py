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
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.crafts.push_rules import PushRules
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
            PushRules.away(world, target, center, PUSH_TILES, events)
