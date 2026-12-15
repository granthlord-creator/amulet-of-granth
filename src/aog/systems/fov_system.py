"""
Classes or Structs:
    FovSystem: Computes which tiles the player can currently see.

Purpose:
    This module decides what is visible on the current floor.
    You see everything that is not hidden behind walls, pillars or magical fog.
    Monsters notice you and the interface draws fog of war from the result.

Description:
    FovSystem calls tcod's symmetric shadowcasting with unlimited radius.
    Fogged tiles are made opaque on a copy of the map's transparency mask.
    The result is stored in the world's visible array, indexed by x then y.
"""

from __future__ import annotations

import tcod

from aog.ecs.world import World


class FovSystem:
    def update(self, world: World) -> None:
        transparent = world.game_map.transparent
        if world.fog:
            transparent = transparent.copy()
            for point in world.fog:
                transparent[point] = False
        position = world.player.position
        world.visible = tcod.map.compute_fov(
            transparent,
            (position.x, position.y),
            radius=0,
            light_walls=True,
            algorithm=tcod.constants.FOV_SYMMETRIC_SHADOWCAST,
        )
