"""
Classes or Structs:
    HoodIconPainter: Paints the item pictures of hoods and cowls.

Purpose:
    This module makes a hood in the bag look like the hood on the hero's head.
    The old picture looked like a little house and matched neither kind of hood.
    Cloth cowls and leather hoods also have to be told apart at a glance.

Description:
    HoodIconPainter keeps both pictures as rows of letters, one letter for each art pixel.
    The shapes are larger copies of the worn layers on the gear sheet.
    It uses the same muted material_ramp as HeroPainter, so the colours are the same too.
"""

from __future__ import annotations

import pygame

from aog.content.item_template import ItemTemplate
from aog.rendering.constants import OUTLINE
from aog.rendering.sprites.color_mood import (
    DARK_GREY,
    LIGHT_GREY,
    MIDDLE_GREY,
    material_ramp,
    muted,
)

COWL = (
    "................",
    ".......mm.......",
    "......mmmm......",
    "....mmmllmmm....",
    "...mmmmllmmmm...",
    "...mmmmmmmmmm...",
    "..mmmddddddmmm..",
    "..mmdoooooodmm..",
    "..mmdoooooodmm..",
    "..mmdoooooodmm..",
    "..mmmoooooommm..",
    "..mmmmddddmmmm..",
    ".dmmmmmmmmmmmmd.",
    ".ddmmmmmmmmmmdd.",
    "...dddddddddd...",
    "................",
)
HOOD = (
    "................",
    "................",
    "....mmmmmmmm....",
    "...mmmmmmmmmm...",
    "..mmlllmmlllmm..",
    "..mmlllmmlllmm..",
    "..mmmmmmmmmmmm..",
    "..mddddddddddm..",
    "..mdoooooooodm..",
    "..mmoooooooomm..",
    "..mmoooooooomm..",
    "..mmdoooooodmm..",
    "...mmddddddmm...",
    "....ddmmmmdd....",
    "................",
    "................",
)
LETTERS = {"m": MIDDLE_GREY, "l": LIGHT_GREY, "d": DARK_GREY}
CLOTH = "cloth"


class HoodIconPainter:
    @staticmethod
    def paint(s: pygame.Surface, item: ItemTemplate) -> None:
        ramp = material_ramp(muted(item.color))
        colors = {letter: ramp[grey] for letter, grey in LETTERS.items()} | {"o": OUTLINE}
        for y, row in enumerate(COWL if item.family == CLOTH else HOOD):
            for x, letter in enumerate(row):
                if letter in colors:
                    s.set_at((x, y), colors[letter])
