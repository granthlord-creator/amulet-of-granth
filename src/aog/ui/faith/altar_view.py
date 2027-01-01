"""
Classes or Structs:
    AltarView: The window that opens when the hero prays at an altar.

Purpose:
    This module shows everything about a god before the hero joins.
    Nobody should have to follow a god to find out what it hates.
    It also warns that joining means leaving another god.

Description:
    AltarView draws the lines of FaithLines in two columns and remembers its button.
    AltarMode asks it whether a click hit that button.
    It runs on the main thread and never changes the world.
"""

from __future__ import annotations

import pygame

from aog.content.god_template import GodTemplate
from aog.rendering.altar_renderer import SIGN_PREFIX
from aog.ui.faith.faith_lines import FaithLines
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import BODY, BRASS_LIGHT, LOSS, MUTED
from aog.ui.tooltip import Line

WINDOW = pygame.Rect(40, 16, 1200, 688)
BUTTON = pygame.Rect(0, 0, 320, 44)
BUTTON.midbottom = (WINDOW.centerx, WINDOW.bottom - 20)
MARGIN, LINE, SPACE = 40, 22, 4
GAP = 32
COLUMN_W = (WINDOW.w - MARGIN * 2 - GAP * 2) // 3
TOP = WINDOW.y + 146


class AltarView:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    @staticmethod
    def hits_button(pos: tuple[int, int]) -> bool:
        return BUTTON.collidepoint(pos)

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        god = hud.rules.faith.altar_here(hud.world)
        if god is None:
            return
        theme, text = self._theme, self._theme.text
        theme.frames.dim(screen, (6, 5, 12, 190))
        theme.frames.window(screen, WINDOW)
        CloseButton.draw(screen, WINDOW)
        sign = theme.powers.icon(f"{SIGN_PREFIX}{god.key}", 5)
        screen.blit(sign, sign.get_rect(center=(WINDOW.x + 74, WINDOW.y + 74)))
        theme.headings.draw(screen, f"{god.name}, {god.title}", WINDOW.centerx, WINDOW.y + 28, 38)
        text.draw(screen, god.about, (WINDOW.centerx, WINDOW.y + 92), MUTED, center=True)
        theme.frames.divider(screen, WINDOW.x + MARGIN, WINDOW.y + 132, WINDOW.w - MARGIN * 2)
        columns = [WINDOW.x + MARGIN + i * (COLUMN_W + GAP) for i in range(3)]
        heading = ("Likes and dislikes", BRASS_LIGHT)
        tastes = [heading, *FaithLines.tastes(god), (FaithLines.limits(), MUTED)]
        self._column(screen, tastes, columns[0])
        gifts: list[Line] = [("Gifts", BRASS_LIGHT)]
        for name, about in FaithLines.gifts(hud, god):
            gifts += [name, about]
        self._column(screen, gifts, columns[1])
        relics: list[Line] = [("Relics", BRASS_LIGHT)]
        for name, about in FaithLines.relics(hud, god):
            relics += [name, about]
        self._column(screen, [*relics, (FaithLines.relic_note(), BODY)], columns[2])
        self._footer(screen, hud, god)

    def _column(self, screen: pygame.Surface, lines: list[Line], x: int) -> None:
        y = TOP
        for sentence, color in lines:
            for row in self._theme.text.wrap(sentence, COLUMN_W):
                self._theme.text.draw(screen, row, (x, y), color)
                y += LINE
            y += SPACE

    def _footer(self, screen: pygame.Surface, hud: HudState, god: GodTemplate) -> None:
        text, faith = self._theme.text, hud.world.hero.faith
        note = (WINDOW.centerx, BUTTON.y - 26)
        if faith is not None and faith.god == god.key:
            text.draw(screen, f"You follow {god.name}.", BUTTON.center, BODY, center=True)
            return
        old = hud.rules.faith.ledger.god_of(faith)
        if old is not None:
            warning = f"You will leave {old.name} and lose all your Favour there."
            text.draw(screen, warning, note, LOSS, center=True)
        self._theme.frames.plate(screen, BUTTON)
        label = f"Follow {god.name}"
        text.draw(screen, label, (BUTTON.centerx, BUTTON.centery - 6), BRASS_LIGHT, center=True)
