"""
Classes or Structs:
    Notice: Frozen dataclass for one line of news with its icon and key.
    NoticeStack: Column of notices at the top centre of the screen.

Purpose:
    This module shows short news such as peek results, new floors and active modes.
    Each kind used to have its own fixed spot, and some of them covered each other.
    A single stack gives every notice its own row.

Description:
    The notices method collects what is active from the HudState, most urgent first.
    The draw method places one plate per notice from the top downwards.
    Peek wording comes from PeekBanner, so it can be tested without drawing.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.core.types import Color
from aog.rendering.constants import SCREEN_WIDTH
from aog.systems.bosses.boss_rules import BossRules
from aog.ui.constants import NOTICE_TOP
from aog.ui.hud_state import HudState
from aog.ui.peek_banner import PeekBanner
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import SAND, TIME
from aog.ui.theme.icon_painter import ICON_PIXELS

ROW_HEIGHT = 34
ROW_GAP = 4
CAP_GAP = 8
BOSS_BAR_DROP = 58


@dataclass(frozen=True, slots=True)
class Notice:
    icon: str
    text: str
    color: Color
    key: str = ""


BLINK_HINT = "Blink: click a spot, or move there and press Enter (Esc cancels)"


class NoticeStack:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    @staticmethod
    def notices(hud: HudState) -> list[Notice]:
        rows: list[Notice] = []
        if hud.grains:
            left = f"{hud.grains} more turn{'s' * (hud.grains > 1)} in this Time Sand"
            rows.append(Notice("rewind", f"Time runs backwards: {left}", SAND))
        elif hud.rewinding:
            rows.append(Notice("rewind", "Time runs backwards", TIME))
        elif hud.nudge_rewind:
            rows.append(Notice("rewind", "Take that hit back", TIME, key="rewind"))
        if hud.peek_active and hud.preview is not None:
            rows.append(Notice("eye", *PeekBanner.message(hud.world, hud.preview)))
        if hud.blinking:
            rows.append(Notice("spark", BLINK_HINT, TIME))
        if hud.aiming_label:
            hint = hud.aiming_hint or "click or move to a target, Space for nearest"
            leave = "" if "Esc" in hint else " (Esc cancels)"
            sentence = f"{hud.aiming_label}: {hint}{leave}"
            rows.append(Notice("star", sentence, TIME))
        if hud.looking:
            rows.append(Notice("eye", "Look: Tab jumps, Enter walks there (Esc closes)", TIME))
        if hud.exploring:
            rows.append(Notice("boot", "Exploring... any key stops", SAND))
        if hud.banner_visible and not hud.blinking:
            rows.append(Notice("sand", hud.banner_text, SAND))
        return rows

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        text, keys = self._theme.text, self._theme.keys
        y = NOTICE_TOP + (BOSS_BAR_DROP if BossRules.fighting(hud.world) else 0)
        for notice in self.notices(hud):
            cap = keys.width(notice.key) + CAP_GAP if notice.key else 0
            width = (text.fonts.width(notice.text, 22) + ICON_PIXELS + cap + 36) // 2 * 2
            plate = pygame.Rect(SCREEN_WIDTH // 2 - width // 2, y, width, ROW_HEIGHT)
            self._theme.frames.plate(screen, plate)
            self._theme.icons.draw(screen, notice.icon, notice.color, (plate.x + 10, y + 6))
            left = plate.x + ICON_PIXELS + 18
            if notice.key:
                keys.draw(screen, notice.key, (left, y + 5))
            text.draw(screen, notice.text, (left + cap, y + 10), notice.color)
            y += ROW_HEIGHT + ROW_GAP
