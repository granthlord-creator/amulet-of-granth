"""
Classes or Structs:
    NewItemMarks: Remembers which items in the bag the player has not looked at yet.

Purpose:
    This module helps the player find what was just picked up.
    A mark goes away once the player points at the item or closes the bag.
    Ammunition that joins an older stack is not news and gets no mark.

Description:
    NewItemMarks is an Observer of ItemPickedUpEvent on the event bus.
    It reads the current bag through a function, because rewinding replaces the world.
    It belongs to the screen only, so it is never saved and never changes a turn.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

from aog.core.event_bus import EventBus
from aog.events.item_picked_up_event import ItemPickedUpEvent


class NewItemMarks:
    def __init__(self, bus: EventBus, cells: Callable[[], Sequence[str | None]]) -> None:
        self._cells = cells
        self._keys: set[str] = set()
        self.subscriptions = [bus.subscribe(ItemPickedUpEvent, self.on_pickup)]

    def on_pickup(self, event: ItemPickedUpEvent) -> None:
        if event.item_key in self._cells():
            self._keys.add(event.item_key)

    def is_new(self, key: str | None) -> bool:
        return key in self._keys

    @property
    def waiting(self) -> bool:
        """True while the bag holds something the player has not looked at."""
        return any(self.is_new(key) for key in self._cells())

    def see(self, key: str | None) -> None:
        if key is not None:
            self._keys.discard(key)

    def clear(self) -> None:
        self._keys.clear()
