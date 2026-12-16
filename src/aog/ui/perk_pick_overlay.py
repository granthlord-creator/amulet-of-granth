"""
Classes or Structs:
    PerkPickOverlay: Draws the perk cards offered after a level-up and finds the clicked one.

Purpose:
    This module shows the player their perk choices in the middle of the screen.
    Each card names the perk, describes it and marks race, class and combo perks.
    Combo perks get a gold border so discovering a pairing feels like finding treasure.

Description:
    PerkPickOverlay lays out one card per offered perk and remembers their rectangles.
    The card_at method maps a mouse position to a card index for the PerkPickMode.
    It only reads the World and ContentRegistry, so drawing never changes game state.
"""

from __future__ import annotations

import pygame

from aog.content.perk_template import PerkTemplate
from aog.ecs.world import World
from aog.rendering.constants import CYAN, GOLD, GREY, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE
from aog.rendering.text_renderer import TextRenderer
from aog.systems.game_rules import GameRules

CARD_W, CARD_H, CARD_GAP = 260, 200, 20
CARD_TOP = SCREEN_HEIGHT // 2 - CARD_H // 2
WRAP_CHARS = 26


class PerkPickOverlay:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text
        self.cards: list[pygame.Rect] = []
        self.selected = 0

    def card_at(self, pos: tuple[int, int]) -> int | None:
        for i, rect in enumerate(self.cards):
            if rect.collidepoint(pos):
                return i
        return None

    def draw(self, screen: pygame.Surface, world: World, rules: GameRules) -> None:
        if not world.perk_offers:
            return
        offer = world.perk_offers[0]
        shade = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 190))
        screen.blit(shade, (0, 0))
        self._text.draw(screen, "Choose a perk", (SCREEN_WIDTH // 2, CARD_TOP - 90), GOLD, 48, True)
        hint = "Click a card, or press its number (arrows and Enter also work)"
        self._text.draw(screen, hint, (SCREEN_WIDTH // 2, CARD_TOP - 34), GREY, 22, True)
        total = len(offer) * CARD_W + (len(offer) - 1) * CARD_GAP
        x0 = SCREEN_WIDTH // 2 - total // 2
        self.cards = []
        for i, key in enumerate(offer):
            rect = pygame.Rect(x0 + i * (CARD_W + CARD_GAP), CARD_TOP, CARD_W, CARD_H)
            self.cards.append(rect)
            self._card(screen, rect, i, rules.content.perks[key], rules)

    def _card(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        index: int,
        perk: PerkTemplate,
        rules: GameRules,
    ) -> None:
        chosen = index == self.selected
        pygame.draw.rect(screen, (0, 0, 0), rect.inflate(6, 6))
        pygame.draw.rect(screen, (48, 38, 58) if chosen else (30, 24, 36), rect)
        border = GOLD if perk.is_combo else (CYAN if chosen else (100, 88, 110))
        pygame.draw.rect(screen, border, rect, 4 if perk.is_combo or chosen else 2)
        self._text.draw(screen, str(index + 1), (rect.x + 10, rect.y + 6), GOLD, 22)
        self._text.draw(screen, perk.name, (rect.centerx, rect.y + 34), WHITE, 26, True)
        self._text.draw(screen, self._tag(perk, rules), (rect.centerx, rect.y + 66), GREY, 18, True)
        for j, line in enumerate(self._wrap(perk.desc)):
            self._text.draw(screen, line, (rect.centerx, rect.y + 100 + j * 24), WHITE, 22, True)

    @staticmethod
    def _tag(perk: PerkTemplate, rules: GameRules) -> str:
        content = rules.content
        if perk.is_combo:
            return "COMBO PERK"
        names: list[str] = []
        for tag in perk.tags:
            if tag in content.races:
                names.append(content.races[tag].name)
            elif tag in content.classes:
                names.append(content.classes[tag].name)
        return " / ".join(names) + " perk" if names else "General perk"

    @staticmethod
    def _wrap(text: str) -> list[str]:
        lines, line = [], ""
        for word in text.split():
            if line and len(line) + 1 + len(word) > WRAP_CHARS:
                lines.append(line)
                line = word
            else:
                line = f"{line} {word}".strip()
        return lines + ([line] if line else [])
