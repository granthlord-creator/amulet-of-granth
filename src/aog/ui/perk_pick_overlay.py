"""
Classes or Structs:
    PerkPickOverlay: Row of perk cards shown while the player has a perk to choose.

Purpose:
    This module presents a perk offer as a clear, unhurried choice.
    Each card says what the perk does and whether the race, the class or anyone unlocks it.
    Secret combo perks shine in brass so they feel special.

Description:
    PerkPickOverlay fills in the cards of the BaseCardOverlay Template Method.
    The cards show the oldest pending offer in the world.
    Frames, icons and key caps come from the injected UiTheme.
"""

from __future__ import annotations

import pygame

from aog.content.perk_template import PerkTemplate
from aog.core.types import Color
from aog.systems.game_rules import GameRules
from aog.ui.base_card_overlay import PADDING, BaseCardOverlay
from aog.ui.hud_state import HudState
from aog.ui.theme.constants import BODY, BRASS_LIGHT, SOURCE_COLORS


class PerkPickOverlay(BaseCardOverlay):
    def title(self, hud: HudState) -> str:
        return "Choose a perk"

    def count(self, hud: HudState) -> int:
        offers = hud.world.perk_offers
        return len(offers[0]) if offers else 0

    def card(
        self, screen: pygame.Surface, rect: pygame.Rect, hud: HudState, index: int, chosen: bool
    ) -> None:
        text = self._theme.text
        perk = hud.rules.content.perks[hud.world.perk_offers[0][index]]
        tag, color = self.tag(perk, hud.rules)
        icon = self._theme.icons.icon("crest" if perk.is_combo else "star", color, 3)
        screen.blit(icon, icon.get_rect(center=(rect.centerx, rect.y + 40)))
        name_color = BRASS_LIGHT if chosen or perk.is_combo else BODY
        text.draw(screen, perk.name, (rect.centerx, rect.y + 70), name_color, center=True)
        text.draw(screen, tag, (rect.centerx, rect.y + 94), color, center=True)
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
