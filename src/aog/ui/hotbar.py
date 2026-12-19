"""
Classes or Structs:
    Hotbar: The row of ability and power buttons at the bottom of the screen.

Purpose:
    This module lets the player use abilities, rewind, peek and open the bag with the mouse.
    Buttons show cooldowns, uses per floor, mana and blood costs and whether rewind or peek is on.
    Hovering a button explains what it does.

Description:
    Hotbar rebuilds its centred rectangles whenever the player's ability list changes.
    The slot_at method maps a mouse position to a slot id for the input controller.
    Drawing reads a HudState snapshot with the slot keys, abilities, spells and the fire slot.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import CYAN, GOLD, RED, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE
from aog.rendering.text_renderer import TextRenderer
from aog.systems.ranged.ranged_system import FIRE_SLOT
from aog.ui.constants import (
    CELL_FILL,
    HOTBAR,
    HOTBAR_GAP,
    HOTBAR_HINTS,
    HOTBAR_MARGIN,
    HOTBAR_SIZE,
    SLOT_HOVER,
)
from aog.ui.hotbar_icon_painter import HotbarIconPainter
from aog.ui.hud_state import HudState

IDLE_BORDER = (110, 95, 120)
HUD_CLEAR_X = 308
MANA_TEXT = (110, 160, 255)


class Hotbar:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text
        self._icons = HotbarIconPainter(text)
        self.slots: tuple[tuple[str, str], ...] = ()
        self.rects: list[pygame.Rect] = []
        self.layout(())

    def layout(self, ability_keys: tuple[str, ...]) -> None:
        numbered = enumerate(ability_keys)
        slots = tuple((key, str((i + 1) % 10)) for i, key in numbered) + HOTBAR
        if slots == self.slots:
            return
        self.slots = slots
        total = len(slots) * HOTBAR_SIZE + (len(slots) - 1) * HOTBAR_GAP
        x0 = max(SCREEN_WIDTH // 2 - total // 2, HUD_CLEAR_X)
        x0 = max(HOTBAR_MARGIN, min(x0, SCREEN_WIDTH - HOTBAR_MARGIN - total))
        top = SCREEN_HEIGHT - HOTBAR_SIZE - HOTBAR_MARGIN
        self.rects = [
            pygame.Rect(x0 + i * (HOTBAR_SIZE + HOTBAR_GAP), top, HOTBAR_SIZE, HOTBAR_SIZE)
            for i in range(len(slots))
        ]

    def slot_at(self, pos: tuple[int, int]) -> str | None:
        for rect, (slot_id, _) in zip(self.rects, self.slots):
            if rect.collidepoint(pos):
                return slot_id
        return None

    def draw(self, screen: pygame.Surface, hud: HudState, mouse: tuple[int, int]) -> None:
        abilities, spells = hud.rules.abilities, hud.rules.spells
        self.layout(hud.hotbar_keys)
        for rect, (slot_id, key) in zip(self.rects, self.slots):
            hover = rect.collidepoint(mouse)
            pygame.draw.rect(screen, (0, 0, 0), rect.inflate(4, 4))
            pygame.draw.rect(screen, SLOT_HOVER if hover else CELL_FILL, rect)
            ability = abilities.get(slot_id)
            spell = spells.get(slot_id)
            self._icons.paint(screen, slot_id, rect, hud.sand, ability or spell)
            if ability is not None:
                self._draw_limits(screen, hud, rect, slot_id)
            elif spell is not None:
                self._draw_cooldown(screen, hud, rect, slot_id, spell.cooldown)
                self._draw_spell_cost(screen, hud, rect, slot_id)
            if slot_id == "rewind" and not hud.can_rewind:
                self._shade(screen, rect, rect.h)
            active = (slot_id == "peek" and hud.peek_active) or slot_id == hud.aiming
            pygame.draw.rect(screen, CYAN if active else IDLE_BORDER, rect, 2)
            self._text.draw(screen, key, (rect.x + 4, rect.y + 2), GOLD, 18)
            if hover:
                hint = self._hint(hud, slot_id)
                self._text.draw(screen, hint, (rect.centerx, rect.y - 28), WHITE, 22, center=True)

    @staticmethod
    def _hint(hud: HudState, slot_id: str) -> str:
        spell = hud.rules.spells.get(slot_id)
        if spell is not None:
            cost = hud.rules.spells.cost_label(hud.world.player, slot_id)
            return f"{spell.description} ({cost}, cooldown {spell.cooldown})"
        source = hud.rules.abilities.get(slot_id)
        if source is not None:
            return source.description
        if slot_id == FIRE_SLOT:
            label = hud.rules.ranged.fire_label(hud.world.player) or "Fire"
            return f"{label}: aim with the mouse (Space)"
        return HOTBAR_HINTS.get(slot_id, slot_id)

    def _draw_cooldown(
        self, screen: pygame.Surface, hud: HudState, rect: pygame.Rect, slot_id: str, total: int
    ) -> None:
        cooldown = hud.world.cooldowns.get(slot_id, 0)
        if cooldown > 0 and total > 1:
            self._shade(screen, rect, int(rect.h * min(1.0, cooldown / total)))
            self._text.draw(
                screen, str(cooldown), (rect.centerx, rect.centery - 12), WHITE, 34, center=True
            )

    def _draw_spell_cost(
        self, screen: pygame.Surface, hud: HudState, rect: pygame.Rect, slot_id: str
    ) -> None:
        spells, player = hud.rules.spells, hud.world.player
        template = spells.template(slot_id)
        if template is None:
            return
        if spells.costs.problem(player, template) is not None:
            self._shade(screen, rect, rect.h)
        if template.hp_cost:
            text, color = f"-{spells.costs.blood_cost(player, template)}", RED
        else:
            text, color = str(template.mana), MANA_TEXT
        self._text.draw(screen, text, (rect.right - 24, rect.bottom - 18), color, 18)

    def _draw_limits(
        self, screen: pygame.Surface, hud: HudState, rect: pygame.Rect, slot_id: str
    ) -> None:
        abilities = hud.rules.abilities
        ability = abilities.get(slot_id)
        assert ability is not None
        cooldown = hud.world.cooldowns.get(slot_id, 0)
        if cooldown > 0 and ability.cooldown > 1:
            self._shade(screen, rect, int(rect.h * cooldown / ability.cooldown))
            self._text.draw(
                screen, str(cooldown), (rect.centerx, rect.centery - 12), WHITE, 34, center=True
            )
        if ability.per_floor:
            left = abilities.uses_left(hud.world, ability)
            if left <= 0:
                self._shade(screen, rect, rect.h)
            self._text.draw(screen, f"x{left}", (rect.right - 22, rect.bottom - 18), GOLD, 18)
        if ability.hp_cost_pct:
            cost = abilities.blood_cost(hud.world.player, ability)
            self._text.draw(screen, f"-{cost}", (rect.right - 24, rect.bottom - 18), RED, 18)

    @staticmethod
    def _shade(screen: pygame.Surface, rect: pygame.Rect, height: int) -> None:
        shade = pygame.Surface((rect.w, max(0, height)), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 160))
        screen.blit(shade, (rect.x, rect.bottom - shade.get_height()))
