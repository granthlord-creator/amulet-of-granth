"""
Classes or Structs:
    InventoryView: Draws the character figure, gear slots, bag, stats, perks and tooltips.

Purpose:
    This module draws the inventory screen over the dimmed game.
    The character figure in the middle wears exactly the gear in the slots around it.
    Valid slots glow while dragging, and the item under the mouse gets a tooltip.

Description:
    InventoryView reads the InventoryController's drag and pick state but never changes it.
    Cells are drawn by InventoryCellPainter and the large figure comes from the SpriteAtlas.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.content.character_choice import CharacterChoice
from aog.content.constants import SLOT_NAMES, SLOTS
from aog.ecs.world import World
from aog.rendering.constants import CYAN, GOLD, GREY
from aog.rendering.item_icon_resolver import ItemIconResolver
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.rendering.text_renderer import TextRenderer
from aog.systems.game_rules import GameRules
from aog.ui.constants import PANEL_BORDER
from aog.ui.inventory.cell_ref import CellRef
from aog.ui.inventory.constants import (
    BAG_COLS,
    BAG_ORIGIN,
    BAG_ROWS,
    CELL,
    CELL_GAP,
    DIVIDER_X,
    FIG_CENTER,
    FIG_SIZE,
    HELP_LINES,
    ICON_SIZE,
    PANEL,
)
from aog.ui.inventory.inventory_cell_painter import InventoryCellPainter
from aog.ui.inventory.inventory_controller import InventoryController
from aog.ui.inventory.inventory_stats_panel import InventoryStatsPanel
from aog.ui.inventory.perk_list_panel import PerkListPanel
from aog.ui.item_describer import ItemDescriber
from aog.ui.tooltip import Tooltip

VALID_BORDER = (110, 220, 120)
EMPTY_LABEL = (95, 85, 105)


class InventoryView:
    def __init__(
        self,
        text: TextRenderer,
        atlas: SpriteAtlas,
        icons: ItemIconResolver,
        tooltip: Tooltip,
        describer: ItemDescriber,
    ) -> None:
        self._text = text
        self._atlas = atlas
        self._icons = icons
        self._tooltip = tooltip
        self._describer = describer
        self._stats = InventoryStatsPanel(text)
        self._perks = PerkListPanel(text)
        self._cells = InventoryCellPainter(icons, text)

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        rules: GameRules,
        sand: int,
        controller: InventoryController,
        mouse: tuple[int, int],
    ) -> None:
        player, t, layout = world.player, self._text, controller.layout
        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 150))
        screen.blit(shade, (0, 0))
        pygame.draw.rect(screen, (0, 0, 0), PANEL.inflate(6, 6))
        pygame.draw.rect(screen, (24, 19, 30), PANEL)
        pygame.draw.rect(screen, PANEL_BORDER, PANEL, 2)
        pygame.draw.line(
            screen, (60, 50, 70), (DIVIDER_X, PANEL.y + 20), (DIVIDER_X, PANEL.bottom - 20), 2
        )
        progression = player.progression
        title = CharacterChoice(progression.class_key, progression.race_key).title(rules.content)
        t.draw(
            screen,
            f"Level {progression.level} {title}",
            (FIG_CENTER[0], PANEL.y + 8),
            GOLD,
            26,
            center=True,
        )
        t.draw(screen, "Bag", (BAG_ORIGIN[0], PANEL.y + 50), GOLD, 26)
        t.draw(
            screen,
            f"{player.inventory.count()}/{layout.bag_size}",
            (BAG_ORIGIN[0] + BAG_COLS * (CELL + CELL_GAP) - 50, PANEL.y + 54),
            GREY,
            22,
        )
        pygame.draw.ellipse(screen, (12, 10, 16), (FIG_CENTER[0] - 70, FIG_CENTER[1] + 60, 140, 26))
        tunic = rules.content.classes[progression.class_key].tunic
        skin = rules.content.races[progression.race_key].skin
        figure = self._atlas.figure(dict(player.equipment.slots), tunic, FIG_SIZE, skin)
        screen.blit(figure, (FIG_CENTER[0] - FIG_SIZE // 2, FIG_CENTER[1] - FIG_SIZE // 2))
        drag_key = controller.item_at(controller.press) if controller.dragging else None
        for slot in SLOTS:
            rect = layout.slot_rect(slot)
            key = player.equipment.get(slot)
            valid = drag_key is not None and slot in rules.content.item(drag_key).slots
            hidden = controller.dragging and controller.press == CellRef.worn(slot)
            self._cells.paint(
                screen,
                world,
                rules,
                rect,
                key,
                hidden,
                VALID_BORDER if valid else None,
                rect.collidepoint(mouse),
            )
            if not key:
                label = t.fonts.get(18).render(SLOT_NAMES[slot], True, EMPTY_LABEL)
                screen.blit(label, (rect.centerx - label.get_width() // 2, rect.centery - 7))
        for index in range(layout.bag_size):
            rect = layout.bag_rect(index)
            hidden = controller.dragging and controller.press == CellRef.bag(index)
            self._cells.paint(
                screen,
                world,
                rules,
                rect,
                player.inventory.cells[index],
                hidden,
                None,
                rect.collidepoint(mouse),
            )
        self._stats.draw(screen, world, rules, sand)
        self._draw_pick_mode(screen, world, rules, controller)
        help_y = BAG_ORIGIN[1] + BAG_ROWS * (CELL + CELL_GAP) + 14
        for i, line in enumerate(HELP_LINES):
            t.draw(screen, line, (BAG_ORIGIN[0], help_y + i * 22), GREY, 22, shadow=False)
        self._perks.draw(screen, world, rules, help_y + len(HELP_LINES) * 22 + 12)
        self._draw_pointer(screen, world, rules, controller, drag_key, mouse)

    def _draw_pick_mode(
        self,
        screen: pygame.Surface,
        world: World,
        rules: GameRules,
        controller: InventoryController,
    ) -> None:
        if controller.pick_for is None:
            return
        for index, key in enumerate(world.player.inventory.cells):
            if key and index != controller.pick_for and not rules.naming.is_known(world, key):
                pygame.draw.rect(screen, CYAN, controller.layout.bag_rect(index).inflate(4, 4), 3)
        self._text.draw(
            screen,
            "Scroll of Identify: click an unknown item (Esc to cancel)",
            (BAG_ORIGIN[0], PANEL.y + 14),
            CYAN,
            22,
        )

    def _draw_pointer(
        self,
        screen: pygame.Surface,
        world: World,
        rules: GameRules,
        controller: InventoryController,
        drag_key: str | None,
        mouse: tuple[int, int],
    ) -> None:
        if controller.dragging and drag_key:
            screen.blit(
                self._icons.icon(world, drag_key, ICON_SIZE), (mouse[0] - 24, mouse[1] - 24)
            )
            return
        hovered = controller.layout.hit(mouse)
        key = controller.item_at(hovered)
        if not key:
            return
        lines = self._describer.lines(world, key)
        item = rules.content.item(key)
        if hovered.is_bag and not item.consumable:
            worn = [
                world.player.equipment.slots[s] for s in item.slots if s in world.player.equipment
            ]
            if worn:
                lines.append(
                    ("Wearing: " + ", ".join(rules.naming.name(world, w) for w in worn), GREY)
                )
        self._tooltip.draw(screen, lines, (mouse[0] + 18, mouse[1] + 18))
