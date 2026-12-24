"""
Classes or Structs:
    HumanoidPainter: Paints the player character with every worn item layered on.

Purpose:
    This module makes equipment changes visible on the character.
    The same painter makes the map sprite, the class select figures and the inventory figure.
    Layer order makes helmets cover hair and weapons sit in front of armour.

Description:
    HumanoidPainter reads item templates from the injected ContentRegistry.
    It paints the cape, then the body, then each slot in a fixed order using the gear painters.
    The finished canvas is outlined and scaled to the requested size.
"""

from __future__ import annotations

import pygame

from aog.content.content_registry import ContentRegistry
from aog.core.types import Color
from aog.rendering.constants import SKIN
from aog.rendering.sprites.armor_painter import ArmorPainter
from aog.rendering.sprites.body_painter import BodyPainter
from aog.rendering.sprites.pixel_canvas import canvas, finish
from aog.rendering.sprites.weapon_painter import WeaponPainter

LAYER_ORDER = ("armor", "boots", "belt", "gloves", "amulet", "helmet", "hand2", "hand1")


class HumanoidPainter:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def canvas(self, equipment: dict[str, str], tunic: Color, skin: Color = SKIN) -> pygame.Surface:
        s = canvas()
        if "cape" in equipment:
            BodyPainter.cape(s, self._content.item(equipment["cape"]).color)
        BodyPainter.body(s, skin=skin, tunic=tunic)
        for slot in LAYER_ORDER:
            if slot in equipment:
                self._wear(s, equipment[slot], slot)
        return s

    def sprite(self, equipment: dict[str, str], tunic: Color, skin: Color = SKIN) -> pygame.Surface:
        return finish(self.canvas(equipment, tunic, skin))

    def figure(
        self, equipment: dict[str, str], tunic: Color, size: int, skin: Color = SKIN
    ) -> pygame.Surface:
        painted = finish(self.canvas(equipment, tunic, skin), 1)
        return pygame.transform.scale(painted, (size, size))

    def _wear(self, s: pygame.Surface, key: str, slot: str) -> None:
        item = self._content.item(key)
        if slot == "armor":
            ArmorPainter.armor(s, item.style, item.color)
        elif slot == "helmet":
            ArmorPainter.helmet(s, item.style, item.color)
        elif slot == "boots":
            ArmorPainter.boots(s, item.color)
        elif slot == "gloves":
            ArmorPainter.gloves(s, item.color)
        elif slot == "belt":
            ArmorPainter.belt(s, item.color)
        elif slot == "amulet":
            ArmorPainter.amulet(s, item.color)
        elif item.kind == "weapon":
            WeaponPainter.weapon(s, item.style, item.color, off_hand=(slot == "hand2"))
        else:
            WeaponPainter.off_hand(s, item.style, item.color)
