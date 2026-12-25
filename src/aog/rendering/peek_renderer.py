"""
Classes or Structs:
    PeekRenderer: Draws ghostly future positions of visible monsters.

Purpose:
    This module shows what the peek-the-future power reveals.
    Each visible monster gets a cyan trail of ghost copies, one per future turn.
    Numbers on the ghosts tell how many turns ahead each one is.

Description:
    PeekRenderer reads a FuturePreview computed in the background by the PeekService.
    Ghosts are tinted copies of the monster's white flash sprite.
    It runs on the main thread and never waits for the preview to finish.
"""

from __future__ import annotations

import pygame

from aog.ecs.world import World
from aog.rendering.constants import CYAN, TILE
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.rendering.text_renderer import TextRenderer
from aog.rendering.visual_tracker import VisualTracker
from aog.timeline.future_preview import FuturePreview

GHOST_TINT = (120, 200, 255, 0)


class PeekRenderer:
    def __init__(self, atlas: SpriteAtlas, text: TextRenderer) -> None:
        self._atlas = atlas
        self._text = text

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        visuals: VisualTracker,
        preview: FuturePreview,
        offset: tuple[int, int],
    ) -> None:
        ox, oy = offset
        half = TILE // 2
        for eid in visuals.visuals:
            entity = world.entity(eid)
            if entity.is_player or not world.visible[entity.position.x, entity.position.y]:
                continue
            previous = (entity.position.x * TILE + ox + half, entity.position.y * TILE + oy + half)
            for i, frame in enumerate(preview.frames):
                position = frame.position_of(eid)
                if position is None:
                    break
                current = (position[0] * TILE + ox + half, position[1] * TILE + oy + half)
                if current != previous:
                    pygame.draw.line(screen, CYAN, previous, current, 2)
                    ghost = self._atlas.monster(entity.monster.kind)[1].copy()
                    ghost.fill(GHOST_TINT, special_flags=pygame.BLEND_RGBA_MIN)
                    ghost.set_alpha(150 - i * 40)
                    corner = (current[0] - ghost.get_width() // 2, current[1] + half)
                    screen.blit(ghost, (corner[0], corner[1] - ghost.get_height()))
                    self._text.draw(
                        screen, f"+{i + 1}", (current[0] + 8, current[1] - 18), CYAN, 18
                    )
                previous = current
