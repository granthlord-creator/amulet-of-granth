"""
Classes or Structs:
    FallenRenderer: Draws slain monsters as they crumble.

Purpose:
    A monster that dies should not simply blink out.
    This renderer keeps its picture until the blow lands and then lets it fall to dust.
    The dust pattern follows the fat pixels of the art.

Description:
    FallenRenderer reads the fallen figures of the EffectStage.
    A figure loses its pixels in a fixed scattered order while its progress grows.
    Finished pictures are cached for each monster kind and each step.
"""

from __future__ import annotations

from collections import OrderedDict
from typing import TYPE_CHECKING

import pygame

from aog.effects.vfx.constants import ART_SCALE
from aog.rendering.constants import TILE
from aog.rendering.puppets import SpriteLook
from aog.rendering.sprites.sprite_atlas import SpriteAtlas

if TYPE_CHECKING:
    from aog.effects.vfx.effect_stage import EffectStage

STEPS, MAX_PIECES = 6, 240


class FallenRenderer:
    def __init__(self, atlas: SpriteAtlas) -> None:
        self._atlas = atlas
        self._cache: OrderedDict[tuple[pygame.Surface, int], pygame.Surface] = (
            OrderedDict()
        )

    def draw(
        self, screen: pygame.Surface, stage: EffectStage, offset: tuple[int, int]
    ) -> None:
        for figure in stage.fallen:
            step = int(figure.progress * STEPS)
            if figure.act is None:
                look = SpriteLook.still(self._atlas.monster(figure.kind))
            else:
                look = self._atlas.moving_monster(figure.kind, figure.act, 0.0)
            image = self._crumbled(look.image, min(step, STEPS - 1))
            px, py = figure.spot
            x = px - TILE // 2 + look.left + offset[0]
            screen.blit(image, (x, py - TILE // 2 + look.top + offset[1]))

    def _crumbled(self, whole: pygame.Surface, step: int) -> pygame.Surface:
        key = (whole, step)
        if key not in self._cache:
            image = whole.copy()
            for x in range(0, image.get_width(), ART_SCALE):
                for y in range(0, image.get_height(), ART_SCALE):
                    if (x * 7 + y * 13 + x * y) // ART_SCALE % STEPS < step:
                        image.fill((0, 0, 0, 0), (x, y, ART_SCALE, ART_SCALE))
            self._cache[key] = image
            if len(self._cache) > MAX_PIECES:
                self._cache.popitem(last=False)
        return self._cache[key]
