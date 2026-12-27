"""
Classes or Structs:
    StatPickOverlay: Four attribute cards shown when the player has a level-up point to spend.

Purpose:
    This module lets the player shape their hero on every level.
    Each card shows the exact numbers that would change, so no rules need to be remembered.
    An attribute that changes nothing visible yet says what it does in words.

Description:
    StatPickOverlay fills in the cards of the BaseCardOverlay Template Method.
    The numbers come from LevelUpSystem.preview, which uses the same rules as play.
    They are cached until the next choice, because the screen is redrawn many times a second.
"""

from __future__ import annotations

import pygame

from aog.content.constants import LEVEL_UP_STATS, STAT_NAMES
from aog.systems.level_up_system import Change
from aog.ui.base_card_overlay import PADDING, BaseCardOverlay
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, BRASS_LIGHT, GAIN, LOSS, MANA_TEXT, MUTED, SAND

LOOKS = {
    "str": ("sword", BODY),
    "vit": ("heart", LOSS),
    "dex": ("boot", SAND),
    "int": ("gem", MANA_TEXT),
}
WORDS = {
    "str": "Weapons hit 3% harder. Small weapons need a few points to show it.",
    "vit": "More health.",
    "dex": "More crit, dodge and stealth, and stronger bows.",
    "int": "More mana, stronger spells and fewer failed casts.",
}
LINE = 20


class StatPickOverlay(BaseCardOverlay):
    def __init__(self, theme: UiTheme) -> None:
        super().__init__(theme)
        self._changes: dict[str, list[Change]] = {}

    def new_choice(self) -> None:
        super().new_choice()
        self._changes = {}

    def title(self, hud: HudState) -> str:
        points = hud.world.stat_points
        return "Raise a stat" if points == 1 else f"Raise a stat ({points} points)"

    def count(self, hud: HudState) -> int:
        return len(LEVEL_UP_STATS) if hud.world.stat_points else 0

    def card(
        self, screen: pygame.Surface, rect: pygame.Rect, hud: HudState, index: int, chosen: bool
    ) -> None:
        text, key = self._theme.text, LEVEL_UP_STATS[index]
        player = hud.world.player
        name, color = LOOKS[key]
        icon = self._theme.icons.icon(name, color, 3)
        screen.blit(icon, icon.get_rect(center=(rect.centerx, rect.y + 40)))
        title_color = BRASS_LIGHT if chosen else BODY
        text.draw(screen, STAT_NAMES[key], (rect.centerx, rect.y + 70), title_color, center=True)
        value = hud.rules.stats.derive(player).attribute(key)
        text.draw(
            screen, f"{value} > {value + 1}", (rect.centerx, rect.y + 94), color, center=True
        )
        if key not in self._changes:
            self._changes[key] = hud.rules.level_ups.preview(player, key)
        y = rect.y + 134
        for label, old, new in self._changes[key]:
            text.draw(screen, label, (rect.x + PADDING, y), MUTED)
            text.draw(screen, f"{old} > {new}", (rect.right - PADDING, y), GAIN, right=True)
            y += LINE
        if not self._changes[key]:
            for line in text.wrap(WORDS[key], rect.w - PADDING * 2):
                text.draw(screen, line, (rect.x + PADDING, y), MUTED)
                y += LINE
