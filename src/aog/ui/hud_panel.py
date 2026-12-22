"""
Classes or Structs:
    HudPanel: Vitals plate with health, mana and Sands of Time in the bottom left corner.

Purpose:
    This module shows what keeps the player alive: health, mana and Sands.
    They sit together because losing one is often answered by spending another.
    The bar pulses when health is low, so danger is noticed in time.

Description:
    HudPanel draws a brass plate, glass tubes for health and mana and the SandGauge below.
    A pale section of the tube shows the health that a peek says you are about to lose.
    Status effects are drawn above it by StatusChips.
"""

from __future__ import annotations

import math

import pygame

from aog.ui.constants import VITALS_PLATE
from aog.ui.hud_state import HudState
from aog.ui.sand_gauge import SandGauge
from aog.ui.status_chips import StatusChips
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import (
    BLOOD,
    BLOOD_DARK,
    BODY,
    LOSS,
    MANA,
    MANA_DARK,
    MANA_TEXT,
    MUTED,
    TIME,
)

LOW_HEALTH = 0.3
PULSE_SPEED = 7.0
FORESEEN_LOSS = (150, 120, 160)


class HudPanel:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self._sand = SandGauge(theme)
        self._chips = StatusChips(theme)

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        self._theme.frames.plate(screen, VITALS_PLATE)
        self._draw_health(screen, hud)
        self._draw_mana(screen, hud)
        x, y = VITALS_PLATE.x + 14, VITALS_PLATE.y + 72
        label = self._theme.text.draw(screen, "Sands", (x, y + 8), TIME if hud.sand else MUTED)
        self._sand.draw(screen, (x + label + 12, y), hud.sand, hud.max_sand, hud.clock)
        self._chips.draw(screen, hud)

    def _draw_mana(self, screen: pygame.Surface, hud: HudState) -> None:
        now = hud.rules.mana.current(hud.world.player)
        most = hud.rules.mana.max_mana(hud.world.player)
        color = MANA_TEXT if now else MUTED
        self._theme.icons.draw(
            screen, "gem", color, (VITALS_PLATE.x + 10, VITALS_PLATE.y + 42)
        )
        tube = pygame.Rect(VITALS_PLATE.x + 42, VITALS_PLATE.y + 46, 280, 14)
        self._theme.frames.bar(screen, tube, now / most if most else 0, MANA, MANA_DARK)
        self._theme.text.draw(screen, f"{now}/{most}", (tube.centerx, tube.y), BODY, center=True)

    def _draw_health(self, screen: pygame.Surface, hud: HudState) -> None:
        health = hud.world.player.health.hp
        most = hud.rules.stats.max_hp(hud.world.player)
        low = health <= most * LOW_HEALTH
        beat = low and math.sin(hud.clock * PULSE_SPEED) > 0
        self._theme.icons.draw(
            screen, "heart", LOSS if beat else BLOOD, (VITALS_PLATE.x + 10, VITALS_PLATE.y + 13)
        )
        tube = pygame.Rect(VITALS_PLATE.x + 42, VITALS_PLATE.y + 14, 280, 20)
        self._theme.frames.bar(screen, tube, health / most, LOSS if beat else BLOOD, BLOOD_DARK)
        if hud.preview is not None and hud.preview.frames:
            later = max(0, hud.preview.frames[-1].player_hp)
            if later < health:
                left = tube.x + int(tube.w * later / most) // 2 * 2
                right = tube.x + int(tube.w * health / most) // 2 * 2
                screen.fill(FORESEEN_LOSS, (left, tube.y, right - left, tube.h))
        self._theme.text.draw(
            screen, f"{health}/{most}", (tube.centerx, tube.y + 3), BODY, center=True
        )
