"""
Classes or Structs:
    HotbarSlotPainter: Draws one hotbar button with its icon, price and cooldown.

Purpose:
    This module shows at a glance whether a power can be used right now.
    Powers that are too expensive or used up turn grey, and cooldowns count down.
    The price of a spell stands under its icon in the colour of what it takes.

Description:
    HotbarSlotPainter reads costs from the rules and draws with the injected UiTheme.
    A cooldown covers the button like a clock face and clears clockwise as turns pass.
    Icons come from PowerLooks, so the spellbook shows the same pictures.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.ui.hotbar_layout import HotbarSlot
from aog.ui.hud_state import HudState
from aog.ui.power_looks import PowerLooks
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import (
    BODY,
    BRASS,
    BRASS_LIGHT,
    GLASS_EDGE,
    LOSS,
    MANA_TEXT,
    SAND,
    TIME,
)

BIG, SMALL = 4, 3
PAIR = 2
Footer = tuple[str, Color]


class HotbarSlotPainter:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def draw(self, screen: pygame.Surface, hud: HudState, slot: HotbarSlot, hover: bool) -> None:
        rect, slot_id = slot.rect, slot.slot_id
        cooldown = hud.world.cooldowns.get(slot_id, 0)
        footer, usable = self._footer(hud, slot_id)
        usable = usable and not cooldown and self._tool_ready(hud, slot_id)
        active = (slot_id == "peek" and hud.peek_active) or slot_id == hud.aiming
        border = TIME if active else BRASS_LIGHT if hover else BRASS if usable else GLASS_EDGE
        self._theme.frames.slot(screen, rect, border, hover)
        self._draw_icon(screen, hud, slot, usable, footer is not None)
        if footer is not None:
            text, color = footer
            place = (rect.right - 5, rect.bottom - 18)
            self._theme.text.draw(screen, text, place, color, right=True)
        total = self._total_cooldown(hud, slot_id)
        if cooldown > 0 and total > 0:
            wipe = self._theme.clock.wipe(rect.w // 2 - 2, cooldown / total)
            screen.blit(wipe, (rect.x + 2, rect.y + 2))
            self._theme.text.draw(
                screen, str(cooldown), (rect.centerx, rect.centery - 10), BODY, 34, center=True
            )
        if slot.key:
            self._theme.keys.draw(screen, slot.key, (rect.x - 4, rect.y - 8))

    @staticmethod
    def _tool_ready(hud: HudState, slot_id: str) -> bool:
        if slot_id == "rest":
            return hud.rules.rests.refusal(hud.world, hud.sand) is None
        return slot_id != "rewind" or hud.can_rewind

    def _draw_icon(
        self, screen: pygame.Surface, hud: HudState, slot: HotbarSlot, usable: bool, low: bool
    ) -> None:
        look, rect = PowerLooks.of(hud.rules, slot.slot_id), slot.rect
        color = look.color if usable else GLASS_EDGE
        if len(look.icons) == 1:
            image = self._theme.icons.icon(look.icons[0], color, SMALL if low else BIG)
            middle = (rect.centerx, rect.centery - 2 if low else rect.centery)
            screen.blit(image, image.get_rect(center=middle))
            return
        for i, name in enumerate(look.icons[:PAIR]):
            shift = (i * 2 - 1) * 11
            image = self._theme.icons.icon(name, color)
            screen.blit(image, image.get_rect(center=(rect.centerx + shift, rect.centery - 1)))

    @staticmethod
    def _total_cooldown(hud: HudState, slot_id: str) -> int:
        power = hud.rules.content.spells.get(slot_id) or hud.rules.abilities.get(slot_id)
        return power.cooldown if power is not None else 0

    @staticmethod
    def _footer(hud: HudState, slot_id: str) -> tuple[Footer | None, bool]:
        """The small price or count under the icon, and whether the player can pay it."""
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
        if ability is not None and ability.hp_cost_pct:
            cost = rules.abilities.blood_cost(player, ability)
            return (f"-{cost}", LOSS), player.health.hp > cost
        return None, True
