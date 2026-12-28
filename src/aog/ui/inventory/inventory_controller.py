"""
Classes or Structs:
    InventoryController: Reads mouse and keyboard input on the inventory screen.

Purpose:
    This module turns clicks, double-clicks, right-clicks and drags into inventory actions.
    Shift-click drops an item, and the Delete key destroys the one under the mouse.
    It tells the playing state when the screen should close.

Description:
    InventoryController is a small State machine over press, drag and pick-target modes.
    Gear moves go to InventoryCommandPlanner, and DestroyGuard asks before good gear is lost.
    Everything runs on the main thread and only sends commands, never changes the world directly.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.commands.pour_potion_command import PourPotionCommand
from aog.commands.use_item_command import UseItemCommand
from aog.core.item_key import ItemKey
from aog.input.key_bindings import KeyBindings
from aog.rendering.constants import GREY
from aog.systems.item_cells import ItemCells
from aog.ui.inventory.cell_ref import CellRef
from aog.ui.inventory.constants import (
    DESTROY_ZONE,
    DOUBLE_CLICK_MS,
    DRAG_THRESHOLD,
    DROP_ZONE,
    PANEL,
    SORT_BUTTON,
    SPARE_HANDS,
)
from aog.ui.inventory.destroy_guard import DestroyGuard
from aog.ui.inventory.inventory_command_planner import InventoryCommandPlanner
from aog.ui.inventory.inventory_host_protocol import InventoryHostProtocol
from aog.ui.inventory.inventory_keyboard import InventoryKeyboard
from aog.ui.inventory.inventory_layout import InventoryLayout
from aog.ui.inventory.new_item_marks import NewItemMarks
from aog.ui.inventory.pour_menu import DRINK, POUR, PourMenu


class InventoryController:
    def __init__(
        self,
        host: InventoryHostProtocol,
        layout: InventoryLayout,
        on_grab: Callable[[str], None] = lambda key: None,
        on_button: Callable[[], None] = lambda: None,
        keys: KeyBindings | None = None,
        marks: NewItemMarks | None = None,
    ) -> None:
        self.marks = marks
        self._keys = keys or KeyBindings()
        self._on_grab = on_grab
        self._on_button = on_button
        self._host = host
        self.layout = layout
        self.planner = InventoryCommandPlanner(host)
        self.guard = DestroyGuard(host, self.planner)
        self.pick_for: int | None = None
        self.picked: tuple[int, ...] = ()
        self.menu_for: int | None = None
        self.press: CellRef | None = None
        self.press_pos = self._pointer = (0, 0)
        self.dragging = False
        self._last_click: tuple[CellRef | None, int] = (None, 0)
        self.keyboard = InventoryKeyboard(self, host, self._keys)

    def item_at(self, ref: CellRef | None) -> str | None:
        return self.layout.item_at(self._host.world.player, ref)

    def is_known(self, key: str) -> bool:
        return self._host.rules.naming.is_known(self._host.world, key)

    def handle_event(self, event: pygame.event.Event, now_ms: int) -> bool:
        """Returns False when the screen should close."""
        if event.type == pygame.MOUSEMOTION:
            self._pointer = event.pos
            self.keyboard.pointer.release()
            self.look_at(self.layout.hit(event.pos))
        elif event.type == pygame.KEYUP:
            self.keyboard.on_release(event.key)
            return True
        if self.pick_for is not None:
            self._handle_pick(event)
            return True
        if self._handle_menu(event) or self.guard.handle(event):
            return True
        if event.type == pygame.KEYDOWN:
            return self._on_key(event)
        if event.type == pygame.MOUSEBUTTONDOWN and self.keyboard.menu is not None:
            self.keyboard.click_menu(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            ref = self.layout.hit(event.pos)
            if ref and self.item_at(ref):
                self.double_click(ref)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not PANEL.collidepoint(event.pos):
                return False
            asked = self.layout.hit(event.pos) if self.keyboard.prompt else None
            if asked is not None:
                return self.keyboard.choose(asked)
            self._press(event.pos, now_ms)
        elif event.type == pygame.MOUSEMOTION and self.press:
            if (
                abs(event.pos[0] - self.press_pos[0]) + abs(event.pos[1] - self.press_pos[1])
                > DRAG_THRESHOLD
            ):
                self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.press:
            source, self.press = self.press, None
            if self.dragging:
                self.dragging = False
                self._last_click = (None, 0)
                if DESTROY_ZONE.collidepoint(event.pos):
                    self.guard.request(source)
                    return True
                thrown = DROP_ZONE.collidepoint(event.pos) or not PANEL.collidepoint(event.pos)
                self.planner.drop(source, self.layout.hit(event.pos), bool(thrown))
            else:
                self._last_click = (source, now_ms)
                self._open_menu(source)
        return True

    def _on_key(self, event: pygame.event.Event) -> bool:
        """Returns False when the screen should close."""
        if event.key == pygame.K_ESCAPE and self.keyboard.menu is not None:
            self.keyboard.menu = None
        elif event.key == pygame.K_ESCAPE or self._keys.triggers("bag", event.key):
            return False
        elif event.key == pygame.K_DELETE:
            self._destroy_pointed()
        else:
            return self.keyboard.on_key(event)
        return True

    def look_at(self, ref: CellRef | None) -> None:
        if self.marks is not None:
            self.marks.see(self.item_at(ref))

    def on_closed(self) -> None:
        """Nothing is new or half chosen the next time the bag opens."""
        self.keyboard.reset()
        if self.marks is not None:
            self.marks.clear()

    def _destroy_pointed(self) -> None:
        ref = self.layout.hit(self.keyboard.pointer.at(self._pointer))
        if ref and self.item_at(ref) and not self.dragging:
            self.guard.request(ref)

    def _open_menu(self, ref: CellRef) -> None:
        """Any click on a potion lets an Alchemist choose between drinking and pouring."""
        if self.pourable(ref):
            self.menu_for = ref.bag_index

    def pourable(self, ref: CellRef) -> bool:
        brews, player = self._host.rules.brews, self._host.world.player
        return ref.is_bag and brews.can_pour(player, self.item_at(ref))

    def _handle_menu(self, event: pygame.event.Event) -> bool:
        """Any click closes the menu; True when it was meant for the menu."""
        index = self.menu_for
        if index is None or event.type not in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
            return False
        self.menu_for = None
        if event.type == pygame.KEYDOWN:
            return event.key == pygame.K_ESCAPE
        choice = PourMenu.hit(index, event.pos)
        if choice == POUR:
            self.planner.act(PourPotionCommand(index))
        elif choice == DRINK:
            self.use(index)
        return choice is not None

    def _press(self, pos: tuple[int, int], now_ms: int) -> None:
        if SORT_BUTTON.collidepoint(pos):
            self._last_click = (None, 0)
            self.sort()
            return
        ref = self.layout.hit(pos)
        key = self.item_at(ref)
        if not ref or not key:
            return
        if pygame.key.get_mods() & pygame.KMOD_SHIFT:
            self._last_click = (None, 0)
            self.planner.drop(ref, None, True)
            return
        last_ref, last_time = self._last_click
        if last_ref == ref and now_ms - last_time < DOUBLE_CLICK_MS:
            self.double_click(ref)
            self._last_click = (None, 0)
            self.press = None
            return
        self.press, self.press_pos, self.dragging = ref, pos, False
        self._on_grab(key)

    def sort(self) -> None:
        self._on_button()
        self.planner.sort()

    def choices(self) -> tuple[int, ...]:
        """What the player can click while a scroll asks for an item."""
        if self.pick_for is None:
            return ()
        world, rules = self._host.world, self._host.rules
        return rules.items.choices(world, world.player, self.pick_for, self.picked)

    def is_choice(self, ref: CellRef) -> bool:
        return self.pick_for is not None and self._code(ref) in self.choices()

    @staticmethod
    def _code(ref: CellRef | None) -> int | None:
        if ref is None or ref.slot in SPARE_HANDS:
            return None
        return ref.bag_index if ref.is_bag else ItemCells.of_slot(ref.slot)

    def _handle_pick(self, event: pygame.event.Event) -> None:
        index = self.pick_for
        cancel = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.pick(self.layout.hit(event.pos)):
                return
            cancel = event.button == 3
        if cancel:
            self.pick_for = None
            if not self.is_known(self._host.world.player.inventory.cells[index]):
                self.planner.act(UseItemCommand(index))
        elif event.type == pygame.KEYDOWN:
            self.keyboard.on_key(event)

    def pick(self, ref: CellRef | None) -> bool:
        """Give the scroll its next target; False when it doesn't work on that item."""
        code = self._code(ref)
        if code is None or code not in self.choices():
            return False
        self.picked += (code,)
        if not self.choices():
            index, self.pick_for = self.pick_for, None
            self.planner.act(UseItemCommand(index, *self.picked))
        return True

    def double_click(self, ref: CellRef) -> None:
        key = self.item_at(ref)
        if self.pourable(ref):
            self._open_menu(ref)
        elif ref.is_bag and self._host.rules.content.item(key).consumable:
            self.use(ref.bag_index)
        else:
            self.planner.wear_or_remove(ref)

    def use(self, index: int) -> None:
        """Read or drink a bag item; some scrolls ask for a target first."""
        world = self._host.world
        key = world.player.inventory.cells[index]
        base = ItemKey.base_of(key)
        if self._host.rules.items.choices(world, world.player, index):
            self.pick_for, self.picked = index, ()
        elif base == "scroll_identify" and self.is_known(key):
            self._host.flash("Nothing to identify", GREY)
        elif base == "scroll_blink":
            self._host.start_blink(index)
        else:
            self.planner.act(UseItemCommand(index))
