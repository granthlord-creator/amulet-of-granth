"""
Classes or Structs:
    HotbarSlotPainter: Draws one hotbar button with its picture, price and cooldown.

Purpose:
    This module shows at a glance whether a power can be used right now.
    Unusable powers turn grey, cooldowns count down, and Rewind pulses after a heavy hit.
    The price of a spell stands in the corner in the colour of what it takes.

Description:
    HotbarSlotPainter reads costs from the rules and draws with the injected UiTheme.
    A cooldown covers the button like a clock face and clears clockwise as turns pass.
    Powers stand on the colours of PowerLooks, and tools are smaller and need none.
"""

from __future__ import annotations

import math

import pygame

from aog.core.types import Color
from aog.rendering.element_glyphs import ElementGlyphs
from aog.ui.closed_place import ClosedPlace
from aog.ui.constants import TOOL_LOOKS
from aog.ui.hotbar_layout import HotbarSlot
from aog.ui.hud_state import HudState
from aog.ui.new_item_sign import NewItemSign
from aog.ui.power_looks import PowerLooks
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import (
    BODY,
    BRASS,
    BRASS_LIGHT,
    GLASS,
    GLASS_EDGE,
    GLASS_LIFT,
    LOSS,
    MANA_TEXT,
    MUTED,
    OUTLINE,
    SAND,
    TIME,
    UNIT,
)

POWER_SCALE, TOOL_SCALE = 4, 3
TINT_SHARE = 0.24
MARK_STEPS = 5
LOCK, LOCK_SCALE = "lock", 3
NUDGE_SPEED = 7.0
Footer = tuple[str, Color]


class HotbarSlotPainter:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def draw(self, screen: pygame.Surface, hud: HudState, slot: HotbarSlot, hover: bool) -> None:
        rect, slot_id = slot.rect, slot.slot_id
        level = ClosedPlace.level(slot_id)
        if level is not None:
            self._draw_closed(screen, slot, level, hover)
            return
        cooldown = hud.world.cooldowns.get(slot_id, 0)
        footer, usable = self._footer(hud, slot_id)
        usable = usable and not cooldown and self._tool_ready(hud, slot_id)
        beat = hud.nudge_rewind and math.sin(hud.clock * NUDGE_SPEED) > 0
        active = (slot_id == "peek" and hud.peek_active) or slot_id == hud.aiming
        active = active or (slot_id == "rewind" and beat)
        border = TIME if active else BRASS_LIGHT if hover else BRASS if usable else GLASS_EDGE
        self._theme.frames.slot(screen, rect, border, hover)
        if slot.tool:
            self._draw_tool(screen, slot, usable)
            if slot_id == "bag" and hud.new_items:
                NewItemSign.draw(screen, rect)
        else:
            self._draw_power(screen, hud, slot, usable, hover)
        if footer is not None:
            self._draw_footer(screen, rect, *footer)
        total = self._total_cooldown(hud, slot_id)
        if cooldown > 0 and total > 0:
            wipe = self._theme.clock.wipe(rect.w // 2 - 2, cooldown / total)
            screen.blit(wipe, (rect.x + 2, rect.y + 2))
            self._theme.text.draw(
                screen, str(cooldown), (rect.centerx, rect.centery - 10), BODY, 34, center=True
            )
        if slot.key:
            self._theme.keys.draw(screen, slot.key, (rect.x - 4, rect.y - 10), slot.shifted)

    @staticmethod
    def _tool_ready(hud: HudState, slot_id: str) -> bool:
        if slot_id == "rest":
            return hud.rules.rests.refusal(hud.world, hud.dreams) is None
        return slot_id != "rewind" or hud.can_rewind

    def _draw_tool(self, screen: pygame.Surface, slot: HotbarSlot, usable: bool) -> None:
        name, color = TOOL_LOOKS[slot.slot_id]
        image = self._theme.icons.icon(name, color if usable else GLASS_EDGE, TOOL_SCALE)
        screen.blit(image, image.get_rect(center=slot.rect.center))

    def _draw_power(
        self, screen: pygame.Surface, hud: HudState, slot: HotbarSlot, usable: bool, hover: bool
    ) -> None:
        inner, back = slot.rect.inflate(-UNIT * 2, -UNIT * 2), GLASS_LIFT if hover else GLASS
        progress = hud.world.player.progression
        ability = hud.rules.abilities.get(slot.slot_id)
        element = ability.element(hud.world.player) if ability is not None else ""
        class_key = progress.class_key if progress else ""
        tints = PowerLooks.tints(hud.rules, slot.slot_id, class_key, element)
        first, last = (self._mix(tint, back) if usable else back for tint in (tints[0], tints[-1]))
        screen.fill(first, inner)
        if first != last:
            right, low = inner.right - 1, inner.bottom - 1
            corners = ((right, inner.y), (right, low), (inner.x, low))
            pygame.draw.polygon(screen, last, corners)
        image = self._theme.powers.icon(slot.slot_id, POWER_SCALE, usable)
        screen.blit(image, image.get_rect(center=slot.rect.center))
        player = hud.world.player
        if element:
            sign = ElementGlyphs.of(element)
            low = slot.rect.bottom - sign.get_height() - UNIT
            screen.blit(sign, (slot.rect.right - sign.get_width() - UNIT, low))
        if hud.rules.talents.upgrades_of(player, slot.slot_id):
            self._draw_mark(screen, slot.rect)

    @staticmethod
    def _draw_mark(screen: pygame.Surface, rect: pygame.Rect) -> None:
        """A small gold corner on an ability that a talent has improved."""
        right, top = rect.right - UNIT * 2, rect.y + UNIT * 2
        for step in range(MARK_STEPS):
            width = (MARK_STEPS - step) * UNIT
            screen.fill(BRASS_LIGHT, (right - width, top + step * UNIT, width, UNIT))

    def _draw_closed(
        self, screen: pygame.Surface, slot: HotbarSlot, level: int, hover: bool
    ) -> None:
        """An empty place with the level that opens it."""
        rect = slot.rect
        self._theme.frames.slot(screen, rect, BRASS if hover else GLASS_EDGE, hover)
        image = self._theme.powers.icon(LOCK, LOCK_SCALE, usable=False)
        screen.blit(image, image.get_rect(center=(rect.centerx, rect.centery - 8)))
        place = (rect.centerx, rect.bottom - 20)
        self._theme.text.draw(screen, f"Lv {level}", place, MUTED, center=True)
        if slot.key:
            self._theme.keys.draw(screen, slot.key, (rect.x - 4, rect.y - 10), slot.shifted)

    @staticmethod
    def _mix(tint: Color, back: Color) -> Color:
        return tuple(round(b + (t - b) * TINT_SHARE) for t, b in zip(tint, back))

    def _draw_footer(
        self, screen: pygame.Surface, rect: pygame.Rect, text: str, color: Color
    ) -> None:
        """The price, outlined so that it stays readable on top of a bright picture."""
        x, y = rect.right - 5, rect.bottom - 19
        for dx, dy in ((-UNIT, 0), (UNIT, 0), (0, -UNIT), (0, UNIT)):
            place = (x + dx, y + dy)
            self._theme.text.draw(screen, text, place, OUTLINE, right=True, shadow=False)
        self._theme.text.draw(screen, text, (x, y), color, right=True, shadow=False)

    @staticmethod
    def _total_cooldown(hud: HudState, slot_id: str) -> int:
        power = hud.rules.content.spells.get(slot_id) or hud.rules.abilities.get(slot_id)
        return power.cooldown if power is not None else 0

    @staticmethod
    def _footer(hud: HudState, slot_id: str) -> tuple[Footer | None, bool]:
        """The small price or count on the icon, and whether the player can pay it."""
        rules, player = hud.rules, hud.world.player
        spell = rules.content.spells.get(slot_id)
        if spell is not None:
            can_pay = rules.spells.costs.problem(player, spell) is None
            blood = rules.spells.costs.blood_cost(player, spell)
            if blood:
                return (f"-{blood}", LOSS), can_pay
            mana = rules.spells.costs.mana_cost(player, spell)
            return ((str(mana), MANA_TEXT) if mana else None), can_pay
        ability = rules.abilities.get(slot_id)
        charges = ability.charges(player) if ability is not None else None
        if charges is not None:
            return (f"x{charges}", SAND), charges > 0
        if ability is not None and ability.once_per_floor:
            left = 0 if hud.world.floor_counters.get(slot_id) else 1
            return (f"x{left}", SAND), left > 0
        if ability is not None and ability.hp_cost_pct:
            cost = rules.abilities.blood_cost(player, ability)
            return (f"-{cost}", LOSS), player.health.hp > cost
        return None, True
