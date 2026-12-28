"""
Classes or Structs:
    AfterimageRenderer: Draws the fading copies of a Monk's Echo.

Purpose:
    This module shows that many copies strike at the same moment.
    Without it the player would only see one ghost jumping about.
    The copies fade quickly, so they never hide who really stands there.

Description:
    AfterimageRenderer borrows the ghostly picture of the Echo from EntityRenderer.
    Each copy leans a little towards the enemy it strikes.
    It draws nothing at all once the Echo has left the world.
"""

from __future__ import annotations

from collections.abc import Sequence

import pygame

from aog.ecs.world import World
from aog.effects.vfx.afterimage import Afterimage
from aog.rendering.constants import TILE
from aog.rendering.entity_renderer import EntityRenderer
from aog.rendering.hero_pose import HeroPose

LEAN = 0.3


class AfterimageRenderer:
    def __init__(self, entities: EntityRenderer) -> None:
        self._entities = entities

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        copies: Sequence[Afterimage],
        offset: tuple[int, int],
    ) -> None:
        if not copies or world.echo is None:
            return
        image = self._entities.sprites_for(world, world.echo.body, HeroPose.STAND)[0].copy()
        for copy in copies:
            if not copy.strength or not world.is_visible(*copy.tile):
                continue
            goal = world.entity(copy.target).position
            x = copy.tile[0] + (goal.x - copy.tile[0]) * LEAN * copy.strength
            y = copy.tile[1] + (goal.y - copy.tile[1]) * LEAN * copy.strength
            image.set_alpha(round(255 * copy.strength))
            left = x * TILE + offset[0] - (image.get_width() - TILE) // 2
            top = y * TILE + offset[1] - (image.get_height() - TILE)
            screen.blit(image, (left, top))
