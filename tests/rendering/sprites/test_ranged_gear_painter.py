"""
Classes or Structs:
    None

Purpose:
    This module checks that every ranged item can be painted.
    Bows, crossbows and ammunition need icons in the bag and on the floor.
    Holding a launcher must change the character sprite.

Description:
    Tests paint icons through GearIconPainter for every launcher and ammunition template.
    The held drawing is cut from the gear ArtSheet and checked for pixels.
    Pygame runs with the dummy video driver set by the shared conftest.
"""

from __future__ import annotations

import pygame

from aog.rendering.sprites.art_sheet import ArtSheet
from aog.rendering.sprites.gear_icon_painter import GearIconPainter


def painted(surface: pygame.Surface) -> int:
    return pygame.mask.from_surface(surface).count()


def test_every_ranged_item_has_an_icon(kit):
    painter = GearIconPainter(kit.content)
    for key, item in kit.content.items.items():
        if item.is_launcher or item.is_ammo:
            assert painted(painter.paint(key)) > 10, key


def test_held_launchers_are_drawn():
    for style in ("bow", "longbow", "crossbow", "arbalest"):
        assert painted(ArtSheet("gear").cell(style)) > 5, style
