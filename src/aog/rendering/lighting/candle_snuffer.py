"""
Classes or Structs:
    CandleSnuffer: Lets the candles go out one by one when the run is won.

Purpose:
    This module ends the funeral after the Queen has fallen.
    The hall gets darker candle by candle, without a word.
    The rules know nothing about it, because only the light changes.

Description:
    CandleSnuffer remembers the moment at which the run was won, in seconds of the render clock.
    The candles nearest to the start of the list go out first, one per step.
    Every other light in the hall keeps burning.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import TILE
from aog.rendering.lighting.light_fixture import FixtureKind, LightFixture
from aog.rendering.sprites.crypt_decor_painter import FLAME, FLAME_RIM

FIRST_AFTER = 1.2
EVERY = 0.35
FLAMES = ((255, 226, 140), (255, 160, 60), FLAME, FLAME_RIM)
WICK = (38, 32, 44)


class CandleSnuffer:
    def __init__(self) -> None:
        self._since: float | None = None
        self._painted: set[LightFixture] = set()

    def burning(
        self, fixtures: tuple[LightFixture, ...], over: bool, clock: float
    ) -> tuple[LightFixture, ...]:
        """The lights that still burn at this moment."""
        if not over:
            self._since = None
            self._painted.clear()
            return fixtures
        if self._since is None:
            self._since = clock
        out = max(0, int((clock - self._since - FIRST_AFTER) / EVERY) + 1)
        candles = [f for f in fixtures if f.kind is FixtureKind.CANDLES]
        dark = set(candles[:out]) if clock - self._since >= FIRST_AFTER else set()
        return tuple(f for f in fixtures if f not in dark)

    def darken(
        self,
        picture: pygame.Surface,
        fixtures: tuple[LightFixture, ...],
        burning: tuple[LightFixture, ...],
    ) -> None:
        """Paint a dark wick over every flame that went out on the picture of the floor."""
        for fixture in set(fixtures) - set(burning) - self._painted:
            self._painted.add(fixture)
            left, top = fixture.x * TILE - TILE // 2, (fixture.y - 1) * TILE
            tall = pygame.Rect(left, top, TILE * 2, TILE * 2)
            part = picture.subsurface(tall.clip(picture.get_rect()))
            with pygame.PixelArray(part) as pixels:
                for flame in FLAMES:
                    pixels.replace(flame, WICK)
