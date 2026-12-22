"""
Classes or Structs:
    PerkPickOverlay: Row of perk cards shown while the player has a perk to choose.

Purpose:
    This module presents a perk offer as a clear, unhurried choice.
    Each card says what the perk does and whether the race, the class or anyone unlocks it.
    Secret combo perks shine in brass so they feel special.

Description:
    PerkPickOverlay draws one window per offered perk and remembers their rectangles.
    PerkPickMode asks card_at which card was clicked and moves the selected index.
    Frames, icons and key caps come from the injected UiTheme.
"""

from __future__ import annotations

import pygame

from aog.content.perk_template import PerkTemplate
from aog.core.types import Color
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.systems.game_rules import GameRules
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, MUTED, SOURCE_COLORS

CARD_W, CARD_H, CARD_GAP = 270, 220, 20
CARD_TOP = SCREEN_HEIGHT // 2 - CARD_H // 2
PADDING = 20
HINT = "Click a card or press its number. Arrows and Enter work too."


class PerkPickOverlay:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self.cards: list[pygame.Rect] = []
        self.selected = 0

    def card_at(self, pos: tuple[int, int]) -> int | None:
        return next((i for i, rect in enumerate(self.cards) if rect.collidepoint(pos)), None)

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        self.cards = []
        if not hud.world.perk_offers:
            return
        offer, middle = hud.world.perk_offers[0], SCREEN_WIDTH // 2
        self._theme.frames.dim(screen, (6, 5, 12, 190))
        self._theme.headings.draw(screen, "Choose a perk", middle, CARD_TOP - 96, 48)
        self._theme.text.draw(screen, HINT, (middle, CARD_TOP - 38), MUTED, center=True)
        total = len(offer) * CARD_W + (len(offer) - 1) * CARD_GAP
        left = middle - total // 2
        for i, key in enumerate(offer):
            rect = pygame.Rect(left + i * (CARD_W + CARD_GAP), CARD_TOP, CARD_W, CARD_H)
            self.cards.append(rect)
            self._card(screen, rect, i, hud.rules.content.perks[key], hud.rules)

    def _card(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        index: int,
        perk: PerkTemplate,
        rules: GameRules,
    ) -> None:
        text, chosen = self._theme.text, index == self.selected
        frame = self._theme.frames.window if chosen else self._theme.frames.quiet
        frame(screen, rect)
        tag, color = self.tag(perk, rules)
        icon = self._theme.icons.icon("crest" if perk.is_combo else "star", color, 3)
        screen.blit(icon, icon.get_rect(center=(rect.centerx, rect.y + 40)))
        self._theme.keys.draw(screen, str(index + 1), (rect.x + PADDING, rect.y + PADDING))
        name_color = BRASS_LIGHT if chosen or perk.is_combo else BODY
        text.draw(screen, perk.name, (rect.centerx, rect.y + 70), name_color, center=True)
        text.draw(screen, tag, (rect.centerx, rect.y + 94), color, center=True)
        self._theme.frames.divider(screen, rect.x + PADDING, rect.y + 120, rect.w - PADDING * 2)
        for j, line in enumerate(text.wrap(f"{perk.desc}.", rect.w - PADDING * 2)):
            text.draw(screen, line, (rect.centerx, rect.y + 136 + j * 22), BODY, center=True)

    @staticmethod
    def tag(perk: PerkTemplate, rules: GameRules) -> tuple[str, Color]:
        """Who unlocks the perk, in the colour of that source."""
        content = rules.content
        if perk.is_combo:
            return "Secret combo perk", BRASS_LIGHT
        for tag in perk.tags:
            if tag in content.races:
                return f"{content.races[tag].name} (race)", SOURCE_COLORS["race"]
        names = [content.classes[tag].name for tag in perk.tags if tag in content.classes]
        if names:
            return f"{' or '.join(names)} (class)", SOURCE_COLORS["class"]
        return "Open to everyone", SOURCE_COLORS["perk"]
