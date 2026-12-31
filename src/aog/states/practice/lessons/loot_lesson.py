"""
Classes or Structs:
    LootLesson: Teaches picking up an item and wearing it.

Purpose:
    This module teaches the way of an item from the floor onto the hero.
    Each step gets its own bubble: walk there, pick it up, open the bag, wear it.
    The new gear shows on the hero, so the player sees at once what changed.

Description:
    LootLesson looks where the item is and points at the next step from there.
    It is done when the item is worn and the bag is closed, or when the item is gone.
    It is a concrete Strategy that only reads the LessonScene.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.states.practice.lesson_scene import LessonScene
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.ui.cue import Cue
from aog.ui.inventory.constants import PANEL
from aog.ui.theme.close_button import CloseButton

BAG_SLOT = "bag"
WEAR = "Wear (or double-click)"


class LootLesson(BaseLesson):
    @staticmethod
    def _on_floor(scene: LessonScene) -> Point | None:
        wanted = set(scene.plan.items.values())
        return next((p for p, key in scene.world.floor_items.items() if key in wanted), None)

    @staticmethod
    def _in_bag(scene: LessonScene) -> int | None:
        inventory = scene.world.hero.inventory
        assert inventory is not None
        wanted = set(scene.plan.items.values())
        return next((i for i, key in enumerate(inventory.cells) if key in wanted), None)

    def cues(self, scene: LessonScene) -> tuple[Cue, ...]:
        spot, index = self._on_floor(scene), self._in_bag(scene)
        is_open = scene.controller.inventory_open
        if spot is not None:
            if spot == scene.here:
                return (Cue("Pick up", ("pick_up",), tile=spot),)
            return (Cue("Walk here", tile=spot),)
        if index is None:
            window = CloseButton.rect(PANEL)
            return (Cue("Close", ("Esc",), rect=window, in_bag=True),) if is_open else ()
        if is_open:
            return self._wear(scene, index)
        button = next(slot.rect for slot in scene.hotbar.slots if slot.slot_id == BAG_SLOT)
        return (Cue("Open your bag", ("bag",), rect=button),)

    @staticmethod
    def _wear(scene: LessonScene, index: int) -> tuple[Cue, ...]:
        keyboard = scene.inventory.keyboard
        if keyboard.menu is not None:
            return ()  # The menu of the item already names its own keys.
        letter = keyboard.letters.label(index).upper()
        cell = scene.inventory.layout.bag_rect(index)
        return (Cue(WEAR, (letter,), rect=cell, in_bag=True),)

    def done(self, scene: LessonScene) -> bool:
        waiting = self._on_floor(scene) is not None or self._in_bag(scene) is not None
        return not waiting and not scene.controller.inventory_open
