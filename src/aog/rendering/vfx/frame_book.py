"""
Classes or Structs:
    FrameBook: Loads effect sheets and hands out finished frames.

Purpose:
    Every running effect needs its current frame, often the same one for many creatures.
    This Flyweight loads a sheet when it is first needed and remembers the frames it has cut.
    The oldest frames are forgotten, so the memory stays small.

Description:
    FrameBook keeps the raw sheets and a least recently used cache of finished frames.
    A frame comes with the offset of its corner from the anchor, in screen pixels.
    Turning keeps the anchor in the middle, and tinting maps grey blood to the victim's colour.
"""

from __future__ import annotations

from collections import OrderedDict

import pygame

from aog.core.types import Color
from aog.effects.vfx.constants import ART_SCALE
from aog.effects.vfx.effect_book import EFFECTS_DIR
from aog.effects.vfx.effect_track import EffectTrack
from aog.rendering.vfx.frame_look import FrameLook

Frame = tuple[pygame.Surface, tuple[int, int]]
CacheKey = tuple[str, str, int, FrameLook]
CACHE_SIZE = 900
PLAIN = FrameLook()
# How bright the four greys of neutral blood are: shine, body, shade and rim.
GREY_BODY = 160
SHINE = (255, 250, 240)
# The four reds that wounds are painted with in the sheets of arrows and chains.
PAINTED_BLOOD = ((76, 8, 30), (136, 16, 40), (206, 34, 48), (255, 148, 132))


class FrameBook:
    def __init__(self) -> None:
        self._sheets: dict[tuple[str, str], pygame.Surface] = {}
        self._frames: OrderedDict[CacheKey, Frame] = OrderedDict()

    def frame(self, track: EffectTrack, index: int, look: FrameLook = PLAIN) -> Frame:
        key = (track.key, track.name, index, look)
        found = self._frames.get(key)
        if found is None:
            found = self._frames[key] = self._finish(track, index, look)
            if len(self._frames) > CACHE_SIZE:
                self._frames.popitem(last=False)
        else:
            self._frames.move_to_end(key)
        return found

    def _finish(self, track: EffectTrack, index: int, look: FrameLook) -> Frame:
        image, (ox, oy) = self._cut(track, index), track.offset
        if look.reach:
            width, height = image.get_size()
            image = image.subsurface((0, 0, max(1, min(width, look.reach - ox)), height))
        if look.bloodless:
            image = self._cleaned(image)
        if look.tint is not None:
            image = self._tinted(image, look.tint)
        if look.mirrored:
            image = pygame.transform.flip(image, True, False)
            ox = -ox - image.get_width() + 1
        if look.turn:
            image, ox, oy = self._turned(image, ox, oy, look.degrees)
        size = (image.get_width() * ART_SCALE, image.get_height() * ART_SCALE)
        return pygame.transform.scale(image, size), (ox * ART_SCALE, oy * ART_SCALE)

    def _cut(self, track: EffectTrack, index: int) -> pygame.Surface:
        where = (track.key, track.name)
        if where not in self._sheets:
            path = EFFECTS_DIR / track.key / f"{track.name}.png"
            self._sheets[where] = pygame.image.load(path).convert_alpha()
        sheet, (width, height) = self._sheets[where], track.size
        columns = sheet.get_width() // width
        corner = (index % columns * width, index // columns * height)
        return sheet.subsurface((*corner, width, height))

    @staticmethod
    def _turned(
        image: pygame.Surface, ox: int, oy: int, degrees: float
    ) -> tuple[pygame.Surface, int, int]:
        """Turn around the anchor by first making it the middle of a square."""
        width, height = image.get_size()
        half = max(-ox, ox + width, -oy, oy + height)
        square = pygame.Surface((half * 2, half * 2), pygame.SRCALPHA)
        square.blit(image, (half + ox, half + oy))
        turned = pygame.transform.rotate(square, degrees)
        return turned, -turned.get_width() // 2, -turned.get_height() // 2

    @staticmethod
    def _cleaned(image: pygame.Surface) -> pygame.Surface:
        """A missile that wounds nobody lands without the blood in its picture."""
        out = image.copy()
        for x in range(out.get_width()):
            for y in range(out.get_height()):
                if tuple(out.get_at((x, y)))[:3] in PAINTED_BLOOD:
                    out.set_at((x, y), (0, 0, 0, 0))
        return out

    @staticmethod
    def _tinted(image: pygame.Surface, tint: Color) -> pygame.Surface:
        """Greys below the body colour darken the tint, and lighter ones shine wetly."""
        out = image.copy()
        for x in range(out.get_width()):
            for y in range(out.get_height()):
                grey, _, _, alpha = out.get_at((x, y))
                if not alpha:
                    continue
                if grey > GREY_BODY:
                    color = tuple((c + s) // 2 for c, s in zip(tint, SHINE))
                else:
                    color = tuple(c * grey // GREY_BODY for c in tint)
                out.set_at((x, y), (*color, alpha))
        return out
