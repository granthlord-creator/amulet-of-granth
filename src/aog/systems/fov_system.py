"""
Classes or Structs:
    FovSystem: Computes which tiles the player can currently see.

Purpose:
    This module decides what is visible on the current floor.
    You see a limited distance, and never through walls, pillars or magical fog.
    Monsters notice you and the interface draws fog of war from the result.

Description:
    FovSystem calls tcod's symmetric shadowcasting with SIGHT_RADIUS.
    Fogged tiles are made opaque on a copy of the map's transparency mask.
    The result is stored in the world's visible array, indexed by x then y.
"""

from __future__ import annotations

import numpy as np
import tcod

from aog.content import modifier_keys as mk
from aog.ecs.world import World
from aog.systems.constants import SIGHT_RADIUS
from aog.systems.faith.constants import DARK_SIGHT, DAWN, DIMMED, DIMMED_SIGHT, LEAST_SIGHT
from aog.systems.traits.modifier_system import ModifierSystem
from aog.world.game_map import GameMap


class FovSystem:
    def __init__(self, modifiers: ModifierSystem) -> None:
        self._modifiers = modifiers

    def update(self, world: World) -> None:
        if world.in_temple:
            # The whole hall is bathed in light, and nobody hides in it.
            world.visible = self._hall(world.game_map)
            return
        transparent = world.game_map.ground.transparent
        if world.fog:
            transparent = transparent.copy()
            for point in world.fog:
                transparent[point] = False
        position = world.player.position
        world.visible = tcod.map.compute_fov(
            transparent,
            (position.x, position.y),
            radius=self._radius(world),
            light_walls=True,
            algorithm=tcod.constants.FOV_SYMMETRIC_SHADOWCAST,
        )

    @staticmethod
    def _hall(game_map: GameMap) -> np.ndarray:
        """Every open tile, the walls around it and the statues that rise above them."""
        seen = game_map.transparent.copy()
        for axis in (0, 1):
            seen |= np.roll(seen, 1, axis) | np.roll(seen, -1, axis)
        return seen | np.roll(seen, -1, 1) | np.roll(seen, -2, 1)

    def _radius(self, world: World) -> int:
        """How far the hero sees, which an angry god can make a lot less."""
        player, faith = world.player, world.hero.faith
        radius = SIGHT_RADIUS + self._modifiers.of(player).get(mk.EAGLE_EYE)
        if DIMMED in player.status.buffs:
            radius -= DIMMED_SIGHT
        if faith is not None and faith.dark_floor == world.floor:
            radius = min(radius, DARK_SIGHT)
        if DAWN in player.status.buffs:
            return 0  # As far as the walls allow.
        return max(LEAST_SIGHT, radius)
