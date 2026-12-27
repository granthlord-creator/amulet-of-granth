"""
Classes or Structs:
    InventoryBagPanel: Bag grid with short instructions, the perk list and the drop zone.

Purpose:
    This module shows everything the player carries but does not wear.
    A marked zone for dropping items replaces the hidden rule of dragging them off the window.
    While a scroll waits for a target, the instructions say what to click.

Description:
    InventoryBagPanel draws the cells with the InventoryCellPainter.
    Unknown items are outlined while the controller is picking one to identify.
    The drop zone lights up only during a drag, when it can be used.
"""

from __future__ import annotations

import pygame

from aog.core.item_key import ItemKey
from aog.ui.hud_state import HudState
from aog.ui.inventory.cell_ref import CellRef
from aog.ui.inventory.constants import (
    BAG_ORIGIN,
    BAG_ROWS,
    BAG_WIDTH,
    CELL,
    CELL_GAP,
    DROP_ZONE,
    HELP_LINES,
    SORT_BUTTON,
)
from aog.ui.inventory.inventory_cell_painter import InventoryCellPainter
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.perk_list_panel import PerkListPanel
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BRASS_LIGHT, FAINT, GLASS_EDGE, LOSS, MUTED, TIME

PICK_LINES = {
    "scroll_identify": ("Click the unknown item you want to identify.",),
    "scroll_enchant_weapon": ("Click your weapon or your orb to enchant it.",),
    "scroll_transfer": (
        "Click the Awakened item to destroy.",
        "Click the plain item that takes its trait.",
    ),
}


class InventoryBagPanel:
    def __init__(self, theme: UiTheme, cells: InventoryCellPainter) -> None:
        self._theme = theme
        self._cells = cells
        self.perks = PerkListPanel(theme)

    def draw(
        self,
        screen: pygame.Surface,
        hud: HudState,
        controller: InventoryController,
        mouse: tuple[int, int],
    ) -> None:
        text, layout, world = self._theme.text, controller.layout, hud.world
        self._theme.headings.draw(screen, "Bag", BAG_ORIGIN[0] + BAG_WIDTH // 2, 32, 34)
        count = f"{world.player.inventory.count()}/{layout.bag_size}"
        text.draw(screen, count, (BAG_ORIGIN[0] + BAG_WIDTH, 48), MUTED, right=True)
        picking = controller.pick_for is not None
        self._draw_sort_button(screen, not picking and bool(SORT_BUTTON.collidepoint(mouse)))
        for index in range(layout.bag_size):
            rect, key = layout.bag_rect(index), world.player.inventory.cells[index]
            hidden = controller.dragging and controller.press == CellRef.bag(index)
            choice = controller.is_choice(CellRef.bag(index))
            hover = bool(rect.collidepoint(mouse))
            self._cells.paint(
                screen, world, hud.rules, rect, key, hidden, TIME if choice else None, hover
            )
        y = BAG_ORIGIN[1] + BAG_ROWS * (CELL + CELL_GAP) + 14
        for sentence in self._pick_lines(hud, controller) if picking else HELP_LINES:
            for line in text.wrap(sentence, BAG_WIDTH):
                text.draw(screen, line, (BAG_ORIGIN[0], y), TIME if picking else MUTED)
                y += 22
        self.perks.draw(screen, hud, y + 8, DROP_ZONE.y - 6)
        self._draw_drop_zone(screen, controller, mouse)

    @staticmethod
    def _pick_lines(hud: HudState, controller: InventoryController) -> tuple[str, ...]:
        key = hud.world.player.inventory.cells[controller.pick_for]
        lines = PICK_LINES[ItemKey.base_of(key)]
        return lines[min(len(controller.picked), len(lines) - 1)], "Esc cancels."

    def _draw_sort_button(self, screen: pygame.Surface, hover: bool) -> None:
        self._theme.frames.slot(screen, SORT_BUTTON, BRASS_LIGHT if hover else GLASS_EDGE, hover)
        place = (SORT_BUTTON.centerx, SORT_BUTTON.y + 8)
        self._theme.text.draw(screen, "Sort", place, BRASS_LIGHT if hover else MUTED, center=True)

    def _draw_drop_zone(
        self, screen: pygame.Surface, controller: InventoryController, mouse: tuple[int, int]
    ) -> None:
        over = controller.dragging and DROP_ZONE.collidepoint(mouse)
        border = LOSS if over else BRASS_LIGHT if controller.dragging else GLASS_EDGE
        self._theme.frames.slot(screen, DROP_ZONE, border, bool(over))
        self._theme.text.draw(
            screen,
            "Drag an item here to drop it",
            (DROP_ZONE.centerx, DROP_ZONE.centery - 7),
            BRASS_LIGHT if controller.dragging else FAINT,
            center=True,
        )
