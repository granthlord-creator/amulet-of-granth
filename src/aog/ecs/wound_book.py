"""
Classes or Structs:
    WoundBook: The hero's latest wounds, and who caused what still lingers.

Purpose:
    This module remembers why the hero is losing health.
    Without it, a death would only leave the last line of the message log.
    Poison and fire also keep the name of whoever caused them, turns after the blow.

Description:
    WoundBook is part of the world, so a rewind takes wounds back and a save keeps them.
    It holds only the latest wounds, because the death screen shows no more than a few.
    Systems write into it through WoundRules, and DeathReport reads it.
"""

from __future__ import annotations

from dataclasses import replace

from aog.ecs.wound import Wound

MAX_WOUNDS = 24


class WoundBook:
    def __init__(self) -> None:
        self.wounds: list[Wound] = []
        self.carriers: dict[str, tuple[str, str]] = {}

    def add(self, wound: Wound) -> None:
        self.wounds.append(wound)
        del self.wounds[:-MAX_WOUNDS]

    def survive(self, health: int) -> None:
        """The last blow should have killed, but something kept the hero on their feet."""
        if self.wounds and not self.wounds[-1].left:
            last = self.wounds[-1]
            self.wounds[-1] = replace(last, amount=max(0, last.before - health))

    @property
    def fatal(self) -> int | None:
        """The index of the wound that ended the hero; later ones hit somebody already dead."""
        index = len(self.wounds)
        while index and not self.wounds[index - 1].left:
            index -= 1
        return index if index < len(self.wounds) else None

    def recent(self, count: int) -> list[Wound]:
        """The latest wounds up to the fatal one, newest first, with equal ticks added up."""
        fatal = self.fatal
        rows: list[Wound] = []
        for wound in self.wounds[: None if fatal is None else fatal + 1]:
            last = rows[-1] if rows else None
            if last is not None and self._continues(last, wound):
                rows[-1] = replace(
                    last,
                    turn=wound.turn,
                    amount=last.amount + wound.amount,
                    count=last.count + 1,
                )
            else:
                rows.append(wound)
        return rows[::-1][:count]

    @staticmethod
    def _continues(last: Wound, wound: Wound) -> bool:
        same = (last.source, last.cause, last.kind) == (wound.source, wound.cause, wound.kind)
        return last.tick and wound.tick and same and last.left == wound.before
