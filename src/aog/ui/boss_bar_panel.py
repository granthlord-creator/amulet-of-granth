"""
Classes or Structs:
    BossBarPanel: Draws the boss's name and health at the top of the screen.

Purpose:
    This module shows how a boss fight is going.
    The bar appears when the boss notices the hero and leaves when it dies.
    It replaces the small bar over the boss, which is hard to read in a long fight.

Description:
    BossBarPanel is a view that asks BossRules for the current opponent.
    The bar turns brighter once the boss is enraged.
    It uses the same plates and bars as the rest of the interface.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import SCREEN_WIDTH
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.court.constants import BARRIER_BLUE, MARKS
from aog.systems.court.court_rules import CourtRules
from aog.ui.constants import NOTICE_TOP
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BLOOD, BLOOD_DARK, BODY, BRASS_LIGHT, LOSS

PLATE = pygame.Rect(SCREEN_WIDTH // 2 - 230, NOTICE_TOP - 4, 460, 58)


class BossBarPanel:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        boss = BossRules.opponent(hud.world)
        if boss is None or not hud.world.player.alive:
            return
        assert boss.monster is not None
        text = self._theme.text
        self._theme.frames.plate(screen, PLATE)
        text.draw(screen, boss.name, (PLATE.centerx, PLATE.y + 9), BRASS_LIGHT, center=True)
        tube = pygame.Rect(PLATE.x + 14, PLATE.y + 30, PLATE.w - 28, 18)
        health, most = boss.health.hp, boss.health.base_max_hp
        shielded = CourtRules.shielded(boss)
        color = BARRIER_BLUE if shielded else LOSS if boss.monster.brain.enraged else BLOOD
        self._theme.frames.bar(screen, tube, health / most, color, BLOOD_DARK)
        if boss.monster.court is not None:
            for mark in MARKS:
                x = tube.x + tube.w * mark // 100
                pygame.draw.line(screen, BRASS_LIGHT, (x, tube.y + 2), (x, tube.bottom - 3), 2)
        text.draw(screen, f"{health}/{most}", (tube.centerx, tube.y + 2), BODY, center=True)
