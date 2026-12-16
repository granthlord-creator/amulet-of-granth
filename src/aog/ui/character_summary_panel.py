"""
Classes or Structs:
    CharacterSummaryPanel: Short character sheet in the top right corner.

Purpose:
    This module keeps level, experience and key combat numbers visible while playing.
    Players can judge a fight without opening the full character screen.
    It also reminds the player which key opens the full sheet.

Description:
    CharacterSummaryPanel reads derived stats from the StatsSystem and the XP table from content.
    Lines are right aligned against the screen edge.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.content.character_choice import CharacterChoice
from aog.content.constants import STAT_NAMES, STATS
from aog.core.types import Color
from aog.rendering.constants import GOLD, GREY, SCREEN_WIDTH, WHITE
from aog.rendering.text_renderer import TextRenderer
from aog.ui.constants import LINE_HEIGHT
from aog.ui.hud_state import HudState


class CharacterSummaryPanel:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text

    def lines(self, hud: HudState) -> list[tuple[str, Color]]:
        player = hud.world.player
        progress = player.progression
        rules = hud.rules.content.progression
        d = hud.rules.stats.derive(player)
        xp = (
            f"{progress.xp}/{rules.xp_table[progress.level + 1]} XP"
            if progress.level < rules.max_level
            else "MAX"
        )
        damage = f"DMG {d.phys_min}-{d.phys_max}" + (f" +{d.elemental}" if d.elemental else "")
        return (
            [
                (f"Level {progress.level} {self._title(hud)}", GOLD),
                (xp, GREY),
            ]
            + [
                (f"{STAT_NAMES[k][:3].upper()} {d.attribute(k)}", WHITE)
                for k in STATS
                if k != "spd"
            ]
            + [
                (damage, WHITE),
                (f"DEF {d.defense}   CRIT {d.crit}%   DODGE {d.dodge}%", WHITE),
                (f"SPEED {d.speed}   SWING {d.attack_time}%", WHITE),
                ("I: character & bag", GREY),
            ]
        )

    @staticmethod
    def _title(hud: HudState) -> str:
        progress = hud.world.player.progression
        choice = CharacterChoice(progress.class_key, progress.race_key)
        return choice.title(hud.rules.content)

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        y = 14
        for text, color in self.lines(hud):
            width = self._text.fonts.width(text, 22)
            self._text.draw(screen, text, (SCREEN_WIDTH - 16 - width, y), color, 22)
            y += LINE_HEIGHT
