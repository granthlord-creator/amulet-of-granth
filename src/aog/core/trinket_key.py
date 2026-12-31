"""
Classes or Structs:
    TrinketKey: Frozen dataclass that turns a rolled ring, amulet, cape or belt into a short text.

Purpose:
    This module lets every rolled item live in the same plain strings as all other items.
    The text holds the whole roll, so saves, bags, drops and rewinds need nothing extra.
    Two items with the same roll are therefore simply equal.

Description:
    A key reads kind, such as ruby_ring, an at sign, rank and tier, then parts joined by dots.
    A part with a colon is a number such as str:2, and the only other part is a trait or a name.
    The text never contains the plus, tilde or star that ItemKey uses for its own suffixes.
"""

from __future__ import annotations

from dataclasses import dataclass

MARK = "@"
PLAIN, MAGIC, AWAKENED, LEGENDARY = "plain", "magic", "awakened", "legendary"


@dataclass(frozen=True, slots=True)
class TrinketKey:
    kind: str
    rank: str
    tier: int
    rolls: tuple[tuple[str, int], ...] = ()
    word: str = ""

    @classmethod
    def parse(cls, text: str) -> TrinketKey:
        kind, mark, rest = text.partition(MARK)
        head, *parts = rest.split(".")
        if not mark or not head[-1:].isdigit():
            raise KeyError(text)
        numbers = (part.partition(":") for part in parts if ":" in part)
        rolls = tuple((name, int(value)) for name, _, value in numbers)
        word = next((part for part in parts if ":" not in part), "")
        return cls(kind, head[:-1], int(head[-1]), rolls, word)

    @property
    def text(self) -> str:
        parts = [f"{self.rank}{self.tier}", *([self.word] if self.word else [])]
        parts += [f"{name}:{value}" for name, value in self.rolls]
        return f"{self.kind}{MARK}{'.'.join(parts)}"
