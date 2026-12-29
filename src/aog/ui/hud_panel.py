"""
Classes or Structs:
    HudPanel: Vitals plate with health, mana and both kinds of Sands in the bottom left corner.

Purpose:
    This module shows what keeps the player alive: health, mana and Sands.
    They sit together because losing one is often answered by spending another.
    The bar pulses when health is low, so danger is noticed in time.

Description:
    HudPanel draws a brass plate, glass tubes for health and mana and a SandGauge for each kind of Sand.
    A pale section of the tube shows the health that a peek says you are about to lose.
    Status effects are drawn above it by StatusChips.
"""

from __future__ import annotations

import math

import pygame

from aog.content import modifier_keys as mk
from aog.ui.constants import VITALS_PLATE
from aog.ui.hud_state import HudState
from aog.ui.sand_gauge import SandGauge
from aog.ui.status_chips import StatusChips
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import (
    BLOOD,
    BLOOD_DARK,
    BODY,
    DREAM,
    LOSS,
    MANA,
    MANA_DARK,
    MANA_TEXT,
    MUTED,
    SAND,
    TIME,
)

LOW_HEALTH = 0.3
PULSE_SPEED = 7.0
FORESEEN_LOSS = (150, 120, 160)
BLOOD_OWED = (128, 34, 52)
TIME_ROOM, DREAM_ROOM = 112, 56
DREAM_LEFT = 190


class HudPanel:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self._sand = SandGauge(theme, SAND, TIME_ROOM)
        self._dreams = SandGauge(theme, DREAM, DREAM_ROOM)
        self.chips = StatusChips(theme)

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        self._theme.frames.plate(screen, VITALS_PLATE)
        self._draw_health(screen, hud)
        self._draw_mana(screen, hud)
        x, y = VITALS_PLATE.x + 14, VITALS_PLATE.y + 72
        label = self._theme.text.draw(screen, "Time", (x, y + 8), TIME if hud.sand else MUTED)
        self._sand.draw(screen, (x + label + 8, y), hud.sand, hud.max_sand, hud.clock)
        x += DREAM_LEFT
        label = self._theme.text.draw(screen, "Dream", (x, y + 8), DREAM if hud.dreams else MUTED)
        self._dreams.draw(screen, (x + label + 8, y), hud.dreams, hud.max_dreams, hud.clock)
        self.chips.draw(screen, hud)

    def _draw_debt(self, screen: pygame.Surface, hud: HudState) -> None:
        """Blood magic has no mana, so its line tells what the hero owes instead."""
        craft = hud.world.player.craft
        owed = craft.debt if craft is not None else 0
        place = (VITALS_PLATE.x + 10, VITALS_PLATE.y + 42)
        self._theme.icons.draw(screen, "drop", LOSS if owed else MUTED, place)
        label = f"Blood owed: {owed} HP, {craft.debt_turns} turns" if owed else "No blood owed"
        spot = (VITALS_PLATE.x + 42, VITALS_PLATE.y + 46)
        self._theme.text.draw(screen, label, spot, BODY if owed else MUTED)

    def _draw_mana(self, screen: pygame.Surface, hud: HudState) -> None:
        if hud.rules.modifiers.of(hud.world.player).has(mk.BLOOD_MAGIC):
            self._draw_debt(screen, hud)
            return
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
        craft = hud.world.player.craft
        if craft is not None and craft.debt:
            left = tube.x + int(tube.w * health / most) // 2 * 2
            right = tube.x + int(tube.w * min(most, health + craft.debt) / most) // 2 * 2
            screen.fill(BLOOD_OWED, (left, tube.y, right - left, tube.h))
        if hud.preview is not None and hud.preview.frames:
            later = max(0, hud.preview.frames[-1].player_hp)
            if later < health:
                left = tube.x + int(tube.w * later / most) // 2 * 2
                right = tube.x + int(tube.w * health / most) // 2 * 2
                screen.fill(FORESEEN_LOSS, (left, tube.y, right - left, tube.h))
        self._theme.text.draw(
            screen, f"{health}/{most}", (tube.centerx, tube.y + 3), BODY, center=True
        )
