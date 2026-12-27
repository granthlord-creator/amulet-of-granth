"""
Classes or Structs:
    ColdWaveCaster: Lets a priest of the dead start its waves of cold.

Purpose:
    This module decides when the cold may start and lays it on the ground.
    The priest needs a clear view and room to breathe, and it has to rest between two casts.
    Keeping this apart leaves the bell behaviour with one simple question.

Description:
    ColdWaveCaster only holds the ZoneSystem that owns every lasting ground effect.
    The rest between casts is a hidden buff on the priest, like the other monster cooldowns.
    Casting takes the priest's whole action.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.cold_wave.constants import (
    COLD_COLOR,
    COLD_ZONE,
    WAVE_CAST_RANGE,
    WAVE_COOLDOWN,
    WAVE_KEY,
    WAVE_TURNS,
)
from aog.systems.cold_wave.spiral_shape import SpiralShape
from aog.systems.noise_system import NoiseSystem
from aog.systems.zones.zone_system import ZoneSystem
from aog.world.line_of_fire import LineOfFire


class ColdWaveCaster:
    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones

    def try_cast(self, world: World, priest: Entity, events: list[BaseEvent]) -> bool:
        here = priest.position.point
        goal = world.player.position.point
        near = priest.position.distance_to(world.player.position) <= 1
        if near or WAVE_KEY in priest.status.buffs or not LineOfFire.clear_shot(
            world.game_map, here, goal, WAVE_CAST_RANGE
        ):
            return False
        self._zones.create(
            world,
            priest,
            COLD_ZONE,
            SpiralShape.tiles(world.game_map, here, 1),
            WAVE_TURNS,
            events,
            color=COLD_COLOR,
            data={"x": here[0], "y": here[1], "step": 0},
        )
        priest.status.buffs[WAVE_KEY] = WAVE_COOLDOWN
        world.log(f"The {priest.name} breathes out the cold of the grave!", heard=True)
        NoiseSystem.ring(world, here, events)
        return True
