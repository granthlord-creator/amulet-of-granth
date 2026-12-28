"""
Classes or Structs:
    RemainsRenderer: Draws the bodies that could rise again.

Purpose:
    This module keeps every dangerous body in plain sight.
    A body that can no longer rise is not drawn, so what lies there still counts.
    That lets the player judge a room before a priest rings its bell.

Description:
    RemainsRenderer looks up one picture for each kind of remains on the monster sheet.
    It draws below the living and only on tiles the player sees.
    It keeps no state, so rewinding brings bodies back by itself.
"""

from __future__ import annotations

import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.systems.twins.twin_rules import TwinRules


class RemainsRenderer:
    @staticmethod
    def draw(
        screen: pygame.Surface, world: World, atlas: SpriteAtlas, offset: tuple[int, int]
    ) -> None:
        fallen = [e for e in world.entities[1:] if TwinRules.is_down(e)]
        for body in (*world.remains(), *fallen):
            assert body.monster is not None
            x, y = body.position.point
            if not world.visible[x, y]:
                continue
            art = atlas.monster(f"body_{body.monster.remains or body.monster.kind}")[0]
            left = x * TILE + offset[0] - (art.get_width() - TILE) // 2
            screen.blit(art, (left, y * TILE + offset[1] - (art.get_height() - TILE) - 3))
