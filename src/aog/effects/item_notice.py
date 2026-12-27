"""
Classes or Structs:
    ItemNotice: The name of the item used last, with the time it stays on screen.

Purpose:
    This module remembers which potion, scroll or tome was just used.
    The player learns what an unknown item was without opening the message log.
    The name fades by itself, so it never has to be closed.

Description:
    ItemNotice is a small timer like Banner, and ItemFeedback starts it from an ItemUsedEvent.
    A newer item replaces the older one, so names never pile up.
    ItemNoticePanel draws it on top of every other panel, even the open bag.
"""

from __future__ import annotations

NOTICE_LIFE = 2.4
FADE_TIME = 0.7


class ItemNotice:
    def __init__(self) -> None:
        self.item_key = ""
        self.name = ""
        self.time = 0.0

    @property
    def visible(self) -> bool:
        return self.time > 0

    @property
    def opacity(self) -> float:
        return min(1.0, self.time / FADE_TIME)

    @property
    def age(self) -> float:
        return NOTICE_LIFE - self.time

    def show(self, item_key: str, name: str) -> None:
        self.item_key, self.name, self.time = item_key, name, NOTICE_LIFE

    def hide(self) -> None:
        self.time = 0.0

    def update(self, dt: float) -> None:
        self.time = max(0.0, self.time - dt)
