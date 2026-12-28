"""
Classes or Structs:
    InventoryView: Draws the character sheet, the bag and the tooltip under the mouse.

Purpose:
    This module puts the three columns of the inventory screen together.
    Gear stands on the left, numbers with their sources in the middle and the bag on the right.
    The item or number under the mouse gets a tooltip that explains it.

Description:
    InventoryView composes the gear, stats and bag panels inside one brass window (Composite).
    It reads the InventoryController's drag and pick state but never changes it.
    Tooltips open beside the column under the mouse, so they never cover what is being compared.
"""

from __future__ import annotations

import pygame

from aog.rendering.item_icon_resolver import ItemIconResolver
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.ui.facts.tome_lines import TomeLines
from aog.ui.hud_state import HudState
from aog.ui.inventory.constants import CELL, DIVIDERS_X, ICON_SIZE, PANEL
from aog.ui.inventory.gear_comparison import GearComparison
from aog.ui.inventory.inventory_bag_panel import InventoryBagPanel
from aog.ui.inventory.inventory_cell_painter import InventoryCellPainter
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.inventory_gear_panel import PORTRAIT, InventoryGearPanel
from aog.ui.inventory.inventory_stats_panel import InventoryStatsPanel
from aog.ui.inventory.jealousy_lines import JealousyLines
from aog.ui.inventory.pour_hint import PourHint
from aog.ui.inventory.pour_menu import PourMenu
from aog.ui.item_describer import ItemDescriber
from aog.ui.theme import UiTheme
from aog.ui.theme.close_button import CloseButton
from aog.ui.theme.constants import BRASS_DARK, BRASS_LIGHT, OUTLINE, UNIT
from aog.ui.tooltip import Tooltip
from aog.ui.trait_lines import TraitLines

STATS_TITLE_X = 634
TOOLTIP_GAP = 8
TOOLTIP_RISE = 24


class InventoryView:
    def __init__(
        self,
        theme: UiTheme,
        atlas: SpriteAtlas,
        icons: ItemIconResolver,
        tooltip: Tooltip,
        describer: ItemDescriber,
    ) -> None:
        self._theme = theme
        self._icons = icons
        self._tooltip = tooltip
        self._describer = describer
        cells = InventoryCellPainter(theme, icons)
        self._gear = InventoryGearPanel(theme, atlas, cells)
        self._stats = InventoryStatsPanel(theme)
        self._bag = InventoryBagPanel(theme, cells)

    def draw(
        self,
        screen: pygame.Surface,
        hud: HudState,
        controller: InventoryController,
        mouse: tuple[int, int],
    ) -> None:
        pointer = controller.keyboard.pointer
        mouse = pointer.at(mouse)
        self._theme.frames.dim(screen, (6, 5, 12, 170))
        self._theme.frames.window(screen, PANEL)
        CloseButton.draw(screen, PANEL)
        for x in DIVIDERS_X:
            screen.fill(OUTLINE, (x, PANEL.y + 24, UNIT, PANEL.h - 48))
            screen.fill(BRASS_DARK, (x + UNIT, PANEL.y + 24, UNIT, PANEL.h - 48))
        self._theme.headings.draw(screen, "Where your power comes from", STATS_TITLE_X, 32, 26)
        self._gear.draw(screen, hud, controller, mouse)
        self._stats.draw(screen, hud, mouse)
        self._bag.draw(screen, hud, controller, mouse)
        if pointer.pos is not None and controller.layout.hit(pointer.pos) is not None:
            cursor = pygame.Rect(0, 0, CELL + 4, CELL + 4)
            cursor.center = pointer.pos
            pygame.draw.rect(screen, BRASS_LIGHT, cursor, UNIT)
        self._draw_pointer(screen, hud, controller, mouse)
        if controller.keyboard.menu is not None:
            controller.keyboard.menu.draw(screen, self._theme)

    def _draw_pointer(
        self,
        screen: pygame.Surface,
        hud: HudState,
        controller: InventoryController,
        mouse: tuple[int, int],
    ) -> None:
        world = hud.world
        if controller.dragging:
            key = controller.item_at(controller.press)
            if key:
                icon = self._icons.icon(world, key, ICON_SIZE)
                screen.blit(icon, icon.get_rect(center=mouse))
            return
        if controller.keyboard.menu is not None:
            return
        if controller.menu_for is not None:
            PourMenu.draw(screen, self._theme, controller.menu_for, mouse)
            return
        perk = self._bag.perks.perk_at(mouse)
        if perk is not None:
            lines = self._bag.perks.hint(hud, perk)
            left = DIVIDERS_X[1] - TOOLTIP_GAP - self._tooltip.size(lines)[0]
            self._tooltip.draw(screen, lines, (left, mouse[1] - TOOLTIP_RISE))
            return
        if PORTRAIT.collidepoint(mouse):
            anchor = (DIVIDERS_X[0] + TOOLTIP_GAP, PORTRAIT.y)
            self._tooltip.draw(screen, TraitLines.sheet(hud), anchor)
            return
        row = self._stats.row_at(mouse)
        if row is not None:
            anchor = (DIVIDERS_X[1] + TOOLTIP_GAP, mouse[1] - TOOLTIP_RISE)
            self._tooltip.draw(screen, self._stats.hint(hud, row), anchor)
            return
        hovered = controller.layout.hit(mouse)
        key = controller.item_at(hovered)
        if hovered is None or not key:
            return
        lines = TomeLines.add(world, hud.rules, key, self._describer.lines(world, key))
        lines += JealousyLines.of(world, hud.rules, key, worn=not hovered.is_bag)
        left = DIVIDERS_X[0] + TOOLTIP_GAP
        if hovered.is_bag:
            lines = PourHint.add(hud.rules, world.player, key, lines)
            lines += GearComparison.lines(world, hud.rules, hovered.bag_index)
            left = DIVIDERS_X[1] - TOOLTIP_GAP - self._tooltip.size(lines)[0]
        self._tooltip.draw(screen, lines, (left, mouse[1] - TOOLTIP_RISE))
