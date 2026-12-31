"""
Classes or Structs:
    PerkListPanel: Lists the hero's perks and mutations under the bag.

Purpose:
    This module shows which perks were chosen during the run.
    A name alone says little, so pointing at one explains what it does.
    Mutations and secret combo perks have their own colours.

Description:
    PerkListPanel flows the perk names over the width of the bag and remembers their places.
    The perk_at method finds the perk under the mouse, and hint returns its tooltip lines.
    Perk texts come from the content registry, so new perks need no code here.
"""

from __future__ import annotations

import pygame

from aog.content.perk_template import PerkTemplate
from aog.core.types import Color
from aog.systems.constants import LEVEL_UP_PERKS, PERK_EVERY_LEVELS
from aog.ui.faith.faith_lines import FaithLines
from aog.ui.hud_state import HudState
from aog.ui.inventory.constants import BAG_ORIGIN, BAG_WIDTH
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, FAINT, LOSS, MUTED, SOURCE_COLORS
from aog.ui.tooltip import Line

LINE = 22
GAP = 16


class PerkListPanel:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self._rects: list[tuple[pygame.Rect, str]] = []

    @staticmethod
    def color(perk: PerkTemplate) -> Color:
        if perk.mutation:
            return LOSS
        return BRASS_LIGHT if perk.is_combo else SOURCE_COLORS["perk"]

    def perk_at(self, pos: tuple[int, int]) -> str | None:
        return next((key for rect, key in self._rects if rect.collidepoint(pos)), None)

    @classmethod
    def hint(cls, hud: HudState, key: str) -> list[Line]:
        if key in hud.rules.content.gods:
            return FaithLines.sheet(hud, hud.rules.content.gods[key])
        perk = hud.rules.content.perks[key]
        kind = "Mutation" if perk.mutation else "Combo perk" if perk.is_combo else "Perk"
        return [(perk.name, cls.color(perk)), (kind, MUTED), (f"{perk.desc}.", BODY)]

    def draw(self, screen: pygame.Surface, hud: HudState, top: int, bottom: int) -> None:
        text, left = self._theme.text, BAG_ORIGIN[0]
        owned = hud.world.player.progression.perks
        self._theme.frames.divider(screen, left, top, BAG_WIDTH)
        text.draw(screen, "Perks", (left, top + 12), BRASS_LIGHT)
        if not owned:
            note = f"One every {PERK_EVERY_LEVELS} levels" if LEVEL_UP_PERKS else "None yet"
            text.draw(screen, note, (left + BAG_WIDTH, top + 12), FAINT, right=True)
        self._rects = []
        god = hud.rules.faith.ledger.god_of(hud.world.hero.faith)
        if god is not None:
            label = f"{god.name}: {FaithLines.favour(hud, god)} Favour"
            row = pygame.Rect(left, bottom - LINE, BAG_WIDTH, LINE)
            self._rects.append((row, god.key))
            text.draw(screen, label, row.topleft, god.color)
            bottom -= LINE
        x, y = left, top + 12 + LINE
        for key in owned:
            perk = hud.rules.content.perks[key]
            width = text.fonts.width(perk.name, 22)
            if x > left and x + width > left + BAG_WIDTH:
                x, y = left, y + LINE
            if y + LINE > bottom:
                return
            self._rects.append((pygame.Rect(x, y - 2, width, LINE), key))
            text.draw(screen, perk.name, (x, y), self.color(perk))
            x += width + GAP
