"""
Classes or Structs:
    CharacterSummaryPanel: Plate with level, experience and fighting numbers.

Purpose:
    This module shows the numbers that matter during a fight in the top right corner.
    A long column of bare text used to cover the map there.
    Attributes moved to the character sheet, where their sources are explained.

Description:
    The cells method picks an icon, a value and a colour for each number.
    Experience is a thin tube, so the distance to the next level is seen at a glance.
    All numbers come from the DerivedStats of the StatsSystem.
"""

from __future__ import annotations

import pygame

from aog.content.character_choice import CharacterChoice
from aog.core.types import Color
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.ui.constants import SUMMARY_PLATE
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import (
    BODY,
    BRASS_LIGHT,
    GLASS_EDGE,
    MUTED,
    SAND,
    SAND_DEEP,
    TIME,
)

COLUMN_STARTS = (10, 126, 206)


class CharacterSummaryPanel:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    @staticmethod
    def cells(hud: HudState) -> list[tuple[str, str, Color]]:
        player = hud.world.player
        d, shot = hud.rules.stats.derive(player), hud.rules.ranged.damage_text(player)
        extra = f" +{d.elemental}" if d.elemental else ""
        low, high = (SetupTraits.shown(damage, d.mods) for damage in (d.phys_min, d.phys_max))
        return [
            ("bow", shot, BODY) if shot else ("sword", f"{low}-{high}{extra}", BODY),
            ("star", f"{d.crit}%", SAND),
            ("clock", f"{d.attack_time}%", MUTED),
            ("shield", str(d.defense), TIME),
            ("boot", f"{d.dodge}%", BRASS_LIGHT),
            ("bolt", str(d.speed), TIME),
        ]

    @staticmethod
    def experience(hud: HudState) -> tuple[float, str]:
        """How full the experience tube is, and its label."""
        progress, rules = hud.world.player.progression, hud.rules.content.progression
        if progress.level >= rules.max_level:
            return 1.0, "Max level"
        start, goal = rules.xp_table[progress.level], rules.xp_table[progress.level + 1]
        return (progress.xp - start) / (goal - start), f"{progress.xp - start}/{goal - start} XP"

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        plate, text = SUMMARY_PLATE, self._theme.text
        progress = hud.world.player.progression
        self._theme.frames.plate(screen, plate)
        choice = CharacterChoice(progress.class_key, progress.race_key)
        title = hud.hero_name or choice.title(hud.rules.content)
        text.draw(screen, title, (plate.x + 14, plate.y + 12), BRASS_LIGHT)
        level = f"Level {progress.level}"
        text.draw(screen, level, (plate.right - 14, plate.y + 12), BODY, right=True)
        fraction, _ = self.experience(hud)
        tube = pygame.Rect(plate.x + 16, plate.y + 36, plate.w - 32, 6)
        self._theme.frames.bar(screen, tube, fraction, SAND, SAND_DEEP)
        screen.fill(GLASS_EDGE, (plate.x + 12, plate.y + 50, plate.w - 24, 2))
        for i, (icon, value, color) in enumerate(self.cells(hud)):
            x = plate.x + 10 + COLUMN_STARTS[i % len(COLUMN_STARTS)]
            y = plate.y + 56 + i // len(COLUMN_STARTS) * 24
            width = self._theme.icons.draw(screen, icon, color, (x, y))
            text.draw(screen, value, (x + width + 6, y + 4), BODY)
