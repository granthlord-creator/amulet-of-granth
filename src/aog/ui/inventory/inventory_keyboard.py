"""
Classes or Structs:
    InventoryKeyboard: Controls the whole bag screen without the mouse.

Purpose:
    This module lets keyboard players use the bag like in a classic roguelike.
    The arrow keys and Enter are enough for everything, including the Sort button.
    Letters are a shortcut to an item and to what can be done with it.

Description:
    InventoryKeyboard works beside the InventoryController and calls the same methods as the mouse.
    It keeps the PanelPointer, the open ItemMenu and the open BagPrompt.
    A held key is ignored until it is released, so key repeat never picks a verb by accident.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from aog.content.constants import SLOTS
from aog.input.constants import ARROW_STEPS, MENU_CONFIRM_KEYS
from aog.input.key_bindings import KeyBindings
from aog.ui.inventory.bag_prompt import BagPrompt
from aog.ui.inventory.cell_ref import CellRef
from aog.ui.inventory.constants import SORT_BUTTON, SPARE_HANDS
from aog.ui.inventory.inventory_host_protocol import InventoryHostProtocol
from aog.ui.inventory.item_menu import ItemMenu
from aog.ui.inventory.item_verbs import ItemVerb, ItemVerbs
from aog.ui.keyboard import LetterLabels, PanelPointer, RectWalker

if TYPE_CHECKING:
    from aog.ui.inventory.inventory_controller import InventoryController


class InventoryKeyboard:
    def __init__(
        self, bag: InventoryController, host: InventoryHostProtocol, keys: KeyBindings
    ) -> None:
        self._bag = bag
        self._host = host
        self._keys = keys
        self.pointer = PanelPointer()
        self.menu: ItemMenu | None = None
        self.prompt: BagPrompt | None = None
        self._held: int | None = None

    @property
    def letters(self) -> LetterLabels:
        return LetterLabels(self._keys.of("bag"))

    def reset(self) -> None:
        self.menu = self.prompt = self._held = None
        self.pointer.release()

    def ask(self, prompt: BagPrompt, key: int) -> bool:
        """Open with a question; False when nothing in the bag could answer it."""
        self.reset()
        self.prompt, self._held = prompt, key
        cells = range(self._bag.layout.bag_size)
        if any(self.accepts(CellRef.bag(index)) for index in cells):
            return True
        self.reset()
        return False

    def accepts(self, ref: CellRef) -> bool:
        """Whether an item answers the open question; everything does without one."""
        if self.prompt is None:
            return True
        key = self._bag.item_at(ref)
        content = self._host.rules.content
        return key is not None and ref.is_bag and self.prompt.accepts(content.item(key))

    def on_release(self, key: int) -> None:
        if key == self._held:
            self._held = None

    def on_key(self, event: pygame.event.Event) -> bool:
        """Returns False when the screen should close."""
        key = event.key
        if key == self._held:
            return True
        if self.menu is not None:
            self._run(self.menu.on_key(key))
        elif key in ARROW_STEPS:
            self._walk(ARROW_STEPS[key])
        elif key in MENU_CONFIRM_KEYS:
            pos = self.pointer.pos
            if self._may_sort and pos == SORT_BUTTON.center:
                self._held = key
                self._bag.sort()
                return True
            return self._choose_with(key, self._bag.layout.hit(pos) if pos else None)
        else:
            index = self.letters.index(event)
            if index is not None and index < self._bag.layout.bag_size:
                return self._choose_with(key, CellRef.bag(index))
        return True

    def click_menu(self, pos: tuple[int, int]) -> None:
        """A click chooses a verb, and a click anywhere else closes the menu."""
        assert self.menu is not None
        verb = self.menu.hit(pos)
        self.menu = None
        self._run(verb)

    def choose(self, ref: CellRef) -> bool:
        """Answer the open question with this item, or list what can be done with it."""
        bag = self._bag
        if bag.pick_for is not None:
            bag.pick(ref)
            return True
        if self.prompt is None:
            world, rules = self._host.world, self._host.rules
            verbs = ItemVerbs.of(bag, world, rules, ref)
            self.menu = ItemMenu(self._rect(ref), verbs, ref.is_bag) if verbs else None
            return True
        if not self.accepts(ref):
            return True
        prompt, self.prompt = self.prompt, None
        if prompt is BagPrompt.DROP:
            bag.planner.drop(ref, None, True)
        elif prompt is BagPrompt.WEAR:
            bag.planner.wear_or_remove(ref)
        else:
            bag.use(ref.bag_index)
        return bag.pick_for is not None

    def _choose_with(self, key: int, ref: CellRef | None) -> bool:
        if ref is None or self._bag.item_at(ref) is None:
            return True
        self._held = key
        self.pointer.point(self._rect(ref))
        self._bag.look_at(ref)
        return self.choose(ref)

    def _run(self, verb: ItemVerb | None) -> None:
        if verb is not None:
            self.menu = None
            verb.run()

    @property
    def _may_sort(self) -> bool:
        """Items must keep their places while the bag waits for an answer."""
        return self.prompt is None and self._bag.pick_for is None

    def _walk(self, step: tuple[int, int]) -> None:
        layout, player = self._bag.layout, self._host.world.player
        spare = tuple(SPARE_HANDS) if self._host.rules.sets.allowed(player) else ()
        rects = [layout.bag_rect(index) for index in range(layout.bag_size)]
        rects += [layout.slot_rect(slot) for slot in (*SLOTS, *spare)]
        rects += [SORT_BUTTON] if self._may_sort else []
        rect = RectWalker.step(rects, self.pointer.pos, step)
        if rect is not None:
            self.pointer.point(rect)
            self._bag.look_at(layout.hit(rect.center))

    def _rect(self, ref: CellRef) -> pygame.Rect:
        layout = self._bag.layout
        return layout.bag_rect(ref.bag_index) if ref.is_bag else layout.slot_rect(ref.slot)
