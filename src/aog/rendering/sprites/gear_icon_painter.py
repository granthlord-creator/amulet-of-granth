"""
Classes or Structs:
    GearIconPainter: Paints the inventory and floor icon of a piece of gear.

Purpose:
    This module draws the icons shown in the bag, in slots and on the floor.
    Each kind of gear has a recognisable shape, coloured by its template.
    Two-handed weapons get bigger, diagonal icons, and bows, crossbows and ammo get their own.

Description:
    GearIconPainter reads the ItemTemplate from the injected ContentRegistry.
    It dispatches on kind and style to drawing routines, handing ranged gear to RangedGearPainter.
    The SpriteAtlas outlines, scales and caches the result.
"""

from __future__ import annotations

import pygame

from aog.content.content_registry import ContentRegistry
from aog.content.item_template import ItemTemplate
from aog.rendering.constants import OUTLINE
from aog.rendering.sprites.hood_icon_painter import HoodIconPainter
from aog.rendering.sprites.pixel_canvas import canvas, shade
from aog.rendering.sprites.ranged_gear_painter import RangedGearPainter

HANDLE = (120, 85, 50)
GUARD = (110, 80, 50)
GOLD_TRIM = (220, 190, 80)
GLASS, GLASS_SHINE = (92, 158, 224), (214, 240, 255)
METAL = "metal"


class GearIconPainter:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def paint(self, base_key: str) -> pygame.Surface:
        item = self._content.item(base_key)
        s = canvas()
        painter = getattr(self, f"_{item.kind}", None)
        if item.is_launcher:
            RangedGearPainter.launcher_icon(s, item)
        elif item.is_ammo:
            RangedGearPainter.ammo_icon(s, item)
        elif item.kind == "weapon":
            (self._two_hander if item.two_handed else self._one_hander)(s, item)
        elif painter is not None:
            painter(s, item)
        return s

    @staticmethod
    def _two_hander(s: pygame.Surface, it: ItemTemplate) -> None:
        c = it.color
        if it.style == "staff":
            pygame.draw.line(s, c, (2, 14), (10, 6), 2)
            pygame.draw.line(s, shade(c, 0.7), (4, 13), (10, 7))
            pygame.draw.circle(s, shade(c, 0.8), (12, 4), 4, 1)
            GearIconPainter._glass(s, (12, 4), 2)
            return
        pygame.draw.line(s, HANDLE, (1, 15), (8, 8), 2)
        if it.style == "greatsword":
            pygame.draw.line(s, c, (5, 10), (15, 0), 3)
            pygame.draw.line(s, GUARD, (2, 7), (8, 13), 2)
        elif it.style == "warhammer":
            pygame.draw.line(s, HANDLE, (8, 8), (12, 4), 2)
            pygame.draw.polygon(s, c, [(9, 1), (15, 7), (12, 10), (6, 4)])
        else:
            pygame.draw.line(s, HANDLE, (8, 8), (13, 3), 2)
            pygame.draw.polygon(s, c, [(9, 0), (15, 0), (15, 9), (11, 5)])

    @staticmethod
    def _glass(s: pygame.Surface, middle: tuple[int, int], radius: int) -> None:
        """The shining glass that every tool of a caster carries."""
        pygame.draw.circle(s, GLASS, middle, radius)
        s.set_at((middle[0] - 1, middle[1] - 1), GLASS_SHINE)

    @staticmethod
    def _one_hander(s: pygame.Surface, it: ItemTemplate) -> None:
        c = it.color
        if it.style == "dagger":
            pygame.draw.line(s, c, (5, 10), (11, 4), 2)
            pygame.draw.line(s, GUARD, (3, 9), (6, 12), 2)
            pygame.draw.line(s, (90, 60, 40), (4, 11), (2, 13), 2)
        elif it.style == "axe":
            pygame.draw.line(s, HANDLE, (3, 13), (11, 5), 2)
            pygame.draw.polygon(s, c, [(9, 3), (14, 2), (13, 8), (11, 6)])
        elif it.style == "spear":
            pygame.draw.line(s, HANDLE, (1, 14), (10, 5), 2)
            pygame.draw.polygon(s, c, [(9, 4), (15, 0), (11, 6)])
            pygame.draw.line(s, GUARD, (8, 5), (10, 7))
        elif it.style == "wand":
            pygame.draw.line(s, c, (3, 12), (10, 5), 2)
            pygame.draw.line(s, GOLD_TRIM, (4, 10), (6, 12))
            GearIconPainter._glass(s, (11, 4), 2)
        elif it.style == "mace":
            pygame.draw.line(s, HANDLE, (3, 13), (10, 6), 2)
            pygame.draw.circle(s, c, (11, 5), 3)
        else:
            pygame.draw.line(s, c, (4, 11), (13, 2), 2)
            pygame.draw.line(s, GUARD, (2, 9), (6, 13), 2)
            pygame.draw.line(s, (90, 60, 40), (3, 12), (1, 14), 2)

    @staticmethod
    def _offhand(s: pygame.Surface, it: ItemTemplate) -> None:
        c = it.color
        if it.style == "tome":
            pygame.draw.rect(s, c, (3, 2, 10, 12))
            pygame.draw.rect(s, (230, 220, 190), (4, 3, 1, 10))
            pygame.draw.rect(s, (240, 200, 90), (7, 6, 4, 3))
        elif it.style == "orb":
            pygame.draw.rect(s, c, (4, 11, 8, 3))
            pygame.draw.line(s, shade(c, 0.7), (3, 14), (12, 14))
            GearIconPainter._glass(s, (8, 7), 5)
            pygame.draw.circle(s, GLASS_SHINE, (6, 5), 1)
        elif it.style == "buckler":
            pygame.draw.circle(s, c, (8, 8), 6)
            pygame.draw.circle(s, (200, 200, 210), (8, 8), 2)
        elif it.style == "tower":
            pygame.draw.rect(s, c, (3, 1, 10, 14))
            pygame.draw.rect(s, shade(c, 1.3), (4, 2, 8, 2))
        else:
            pygame.draw.polygon(s, c, [(3, 2), (13, 2), (13, 8), (8, 14), (3, 8)])
            pygame.draw.line(s, (220, 190, 60), (8, 3), (8, 12))

    @staticmethod
    def _tome(s: pygame.Surface, it: ItemTemplate) -> None:
        c = it.color
        pygame.draw.rect(s, shade(c, 0.6), (2, 2, 12, 13))
        pygame.draw.rect(s, c, (3, 2, 11, 12))
        pygame.draw.rect(s, (235, 225, 195), (3, 13, 11, 2))
        pygame.draw.circle(s, (240, 210, 110), (9, 7), 2)

    @staticmethod
    def _armor(s: pygame.Surface, it: ItemTemplate) -> None:
        c = it.color
        if it.style == "robe":
            cut = [(5, 1), (11, 1), (14, 6), (12, 8), (14, 15), (2, 15), (4, 8), (2, 6)]
            pygame.draw.polygon(s, c, cut)
            pygame.draw.line(s, shade(c, 0.7), (8, 2), (8, 14))
            pygame.draw.line(s, GOLD_TRIM, (5, 8), (11, 8))
            return
        pygame.draw.polygon(
            s,
            c,
            [(2, 3), (6, 2), (10, 2), (14, 3), (14, 7), (12, 7), (12, 14), (4, 14), (4, 7), (2, 7)],
        )
        pygame.draw.line(s, shade(c, 0.7), (8, 3), (8, 13))
        if it.style == "plate":
            pygame.draw.rect(s, shade(c, 1.2), (5, 4, 2, 6))
            pygame.draw.line(s, shade(c, 0.6), (4, 11), (12, 11))
        elif it.style == "chain":
            for x, y in ((x, y) for y in range(4, 14, 2) for x in range(5 + y // 2 % 2, 12, 2)):
                s.set_at((x, y), shade(c, 0.6))

    @staticmethod
    def _helmet(s: pygame.Surface, it: ItemTemplate) -> None:
        c = it.color
        if it.style == "hood":
            HoodIconPainter.paint(s, it)
            return
        pygame.draw.ellipse(s, c, (3, 3, 10, 10))
        pygame.draw.rect(s, c, (3, 8, 10, 5))
        pygame.draw.line(s, shade(c, 1.3), (5, 4), (10, 4))
        if it.style == "greathelm":
            pygame.draw.line(s, OUTLINE, (5, 9), (10, 9))
        if it.style == "horned":
            pygame.draw.lines(s, (240, 230, 200), False, [(3, 7), (1, 4), (1, 1)], 2)
            pygame.draw.lines(s, (240, 230, 200), False, [(12, 7), (14, 4), (14, 1)], 2)

    @staticmethod
    def _boots(s: pygame.Surface, it: ItemTemplate) -> None:
        c = it.color
        pygame.draw.polygon(s, c, [(2, 4), (6, 4), (6, 11), (9, 12), (9, 14), (2, 14)])
        pygame.draw.polygon(
            s, shade(c, 0.8), [(8, 2), (12, 2), (12, 9), (15, 10), (15, 12), (8, 12)]
        )
        if it.family == METAL:
            pygame.draw.line(s, shade(c, 1.3), (2, 7), (6, 7))
            pygame.draw.line(s, shade(c, 1.3), (8, 5), (12, 5))

    @staticmethod
    def _gloves(s: pygame.Surface, it: ItemTemplate) -> None:
        c = it.color
        pygame.draw.rect(s, c, (4, 6, 8, 8))
        for x in (4, 6, 8, 10):
            pygame.draw.rect(s, c, (x, 2, 2, 5))
        pygame.draw.rect(s, c, (12, 7, 2, 4))
        pygame.draw.line(s, shade(c, 0.7), (4, 12), (11, 12))
        if it.family == METAL:
            pygame.draw.rect(s, shade(c, 1.3), (3, 13, 10, 2))

    @staticmethod
    def _ring(s: pygame.Surface, it: ItemTemplate) -> None:
        pygame.draw.circle(s, (220, 190, 90), (8, 10), 4, 2)
        pygame.draw.circle(s, it.color, (8, 5), 3)
        s.set_at((7, 4), (255, 255, 255))

    @staticmethod
    def _amulet(s: pygame.Surface, it: ItemTemplate) -> None:
        c = it.color
        pygame.draw.arc(s, (200, 180, 120), (2, 0, 12, 10), 3.4, 6.0, 1)
        if it.style == "hourglass":
            pygame.draw.polygon(s, c, [(5, 7), (11, 7), (8, 11)])
            pygame.draw.polygon(s, c, [(5, 15), (11, 15), (8, 11)])
            pygame.draw.line(s, (120, 90, 40), (4, 7), (12, 7))
            pygame.draw.line(s, (120, 90, 40), (4, 15), (12, 15))
        else:
            pygame.draw.circle(s, c, (8, 10), 3)

    @staticmethod
    def _cape(s: pygame.Surface, it: ItemTemplate) -> None:
        pygame.draw.polygon(s, it.color, [(5, 2), (11, 2), (14, 14), (2, 14)])
        pygame.draw.line(s, shade(it.color, 0.75), (8, 3), (8, 13))
        pygame.draw.rect(s, GOLD_TRIM, (7, 2, 2, 2))

    @staticmethod
    def _belt(s: pygame.Surface, it: ItemTemplate) -> None:
        pygame.draw.rect(s, it.color, (1, 6, 14, 4))
        pygame.draw.rect(s, GOLD_TRIM, (6, 5, 4, 6), 1)
