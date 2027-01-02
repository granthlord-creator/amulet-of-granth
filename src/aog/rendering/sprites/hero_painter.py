"""
Classes or Structs:
    HeroPainter: Paints the player character with every worn item layered on.

Purpose:
    This module builds the hero from a body and one drawing per worn item.
    Each drawing is recoloured with the item's material, so every tier looks different.
    The same picture serves the map, the inventory and the character screen.

Description:
    HeroPainter reads layers from the gear ArtSheet and items from the ContentRegistry.
    Weapons are left out while the hero casts or throws, because the hands are busy.
    A second weapon is the mirrored drawing in the other hand.
"""

from __future__ import annotations

import pygame

from aog.content.content_registry import ContentRegistry
from aog.core.types import Color
from aog.rendering.constants import SKIN
from aog.rendering.hero_pose import HeroPose
from aog.rendering.sprites.art_sheet import ArtSheet
from aog.rendering.sprites.color_mood import material_ramp, muted, repaint
from aog.rendering.sprites.gear_layers import gear_layer
from aog.rendering.sprites.hero_arms import HeroArms
from aog.rendering.sprites.hero_layers import HeroLayers
from aog.rendering.sprites.pixel_canvas import canvas, finish, shade

WORN = ("armor", "boots", "belt", "gloves", "amulet", "helmet")
HELD = ("hand2", "hand1")
# Colours of the plain body on the gear sheet.
BODY_SKIN, BODY_SKIN_DARK = (238, 186, 140), (207, 142, 106)
BODY_TUNIC, BODY_TUNIC_DARK = (192, 200, 214), (150, 160, 180)
HAIR = {(150, 86, 52): (104, 64, 46), (186, 112, 66): (134, 84, 56)}
SLEEVED = "armor"


class HeroPainter:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content
        self._sheet = ArtSheet("gear")

    def canvas(
        self,
        equipment: dict[str, str],
        tunic: Color,
        skin: Color = SKIN,
        pose: HeroPose = HeroPose.STAND,
    ) -> pygame.Surface:
        """The hero on sixteen art pixels, outlined but not yet enlarged."""
        s = canvas()
        self._wear(s, equipment, "cape")
        s.blit(self._body(tunic, skin), (0, 0))
        for slot in WORN:
            self._wear(s, equipment, slot)
        if pose is HeroPose.STAND:
            for slot in HELD:
                self._wear(s, equipment, slot)
            return finish(s, 1)
        cover = equipment.get(SLEEVED)
        sleeve = muted(self._content.item(cover).color if cover is not None else tunic)
        return HeroArms.lift(finish(s, 1), pose, muted(skin), sleeve)

    def layers(
        self, equipment: dict[str, str], tunic: Color, skin: Color = SKIN
    ) -> HeroLayers:
        """The same hero in pieces, for a figure that moves."""
        figure = canvas()
        figure.blit(self._body(tunic, skin), (0, 0))
        for slot in WORN:
            self._wear(figure, equipment, slot)
        loose = {slot: canvas() for slot in ("cape", *HELD)}
        for slot, picture in loose.items():
            self._wear(picture, equipment, slot)
        return HeroLayers(figure, loose["cape"], loose["hand1"], loose["hand2"])

    def sprite(
        self,
        equipment: dict[str, str],
        tunic: Color,
        skin: Color = SKIN,
        pose: HeroPose = HeroPose.STAND,
    ) -> pygame.Surface:
        return pygame.transform.scale_by(self.canvas(equipment, tunic, skin, pose), 2)

    def figure(
        self, equipment: dict[str, str], tunic: Color, size: int, skin: Color = SKIN
    ) -> pygame.Surface:
        return pygame.transform.scale(self.canvas(equipment, tunic, skin), (size, size))

    def _body(self, tunic: Color, skin: Color) -> pygame.Surface:
        swaps = {
            BODY_SKIN: muted(skin),
            BODY_SKIN_DARK: muted(shade(skin, 0.8)),
            BODY_TUNIC: muted(tunic),
            BODY_TUNIC_DARK: muted(shade(tunic, 0.76)),
        }
        return repaint(self._sheet.cell("body"), swaps | HAIR)

    def _wear(self, s: pygame.Surface, equipment: dict[str, str], slot: str) -> None:
        if slot not in equipment:
            return
        item = self._content.item(equipment[slot])
        layer = gear_layer(item)
        if not layer:
            return
        painted = repaint(self._sheet.cell(layer), material_ramp(muted(item.color)))
        if slot == "hand2" and item.kind == "weapon":
            painted = pygame.transform.flip(painted, True, False)
        s.blit(painted, (0, 0))
