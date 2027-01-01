"""
Classes or Structs:
    FaithComponent: The god a hero follows, its opinion of them and everything it remembers.

Purpose:
    This module holds all state that the gods need.
    It lives on the hero, so rewinding a deed also takes back what the god thought of it.
    Gifts, punishments and the memory of a fight are kept together so that they end together.

Description:
    FaithComponent is a pure data component that the systems in aog.systems.faith change.
    The tally counts deeds for each floor and tier, which is what limits Favour.
    Only plain values, lists, sets and dictionaries are used, so snapshots copy it cheaply.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.core.types import Point

NOBODY = -1


@dataclass(slots=True)
class FaithComponent:
    god: str = ""
    favour: int = 0
    tally: dict[str, int] = field(default_factory=dict)
    # The fight that is going on.
    foes: set[int] = field(default_factory=set)
    foe_turn: int = 0
    duel: int = NOBODY
    uses: dict[str, int] = field(default_factory=dict)
    low: bool = False
    scars: int = 0
    candles: int = 0
    encore_paid: bool = False
    # What happened in the run so far.
    tried: set[str] = field(default_factory=set)
    best: dict[str, int] = field(default_factory=dict)
    worn: set[str] = field(default_factory=set)
    fresh: dict[str, int] = field(default_factory=dict)
    kills: int = 0
    deeds: list[str] = field(default_factory=list)
    redcaps: set[tuple[int, int, int]] = field(default_factory=set)
    fallen: list[tuple[int, int]] = field(default_factory=list)
    encore: int = NOBODY
    last_blow: int = 0
    tempered: int = 0
    last_power: tuple[str, str, Point | None, Point | None] | None = None
    toughest: tuple[int, str] = (0, "")
    # The relic and what it remembers.
    relic_offered: bool = False
    bookmark: tuple[int, str] = (0, "")
    apron: int = 0
    pricks: int = 0
    trophies: int = 0
    last_hit: int = NOBODY
    greeted: set[int] = field(default_factory=set)
    # The last gift of Gorrum is given once in a run; Tamsin's looks back through these days.
    finished: bool = False
    days: list[tuple[int, int, int]] = field(default_factory=list)
    # Tamsin keeps these through a rewind.
    kept: int = 0
    second_thought: bool = False
    vow: tuple[int, int] | None = None
    owes_turn: bool = False
    stuck_floor: int = 0
    # What an angry god has done; it outlives the faith itself.
    dark_floor: int = 0
    owed: list[str] = field(default_factory=list)
    taken: tuple[str, int] = ("", 0)
    forgotten: str = ""
    swapped: tuple[str, str] = ("", "")

    def tell(self, deed: str) -> None:
        """Let the god hear of a deed once the action is over."""
        self.deeds.append(deed)

    def end_fight(self) -> None:
        """Forget everything that only matters within one fight."""
        self.foes.clear()
        self.uses.clear()
        self.low = self.encore_paid = False
        self.scars = self.candles = 0

    def follow(self, god: str, favour: int) -> FaithComponent:
        """A new faith that starts from nothing, except for what an angry god has done."""
        return FaithComponent(
            god,
            favour,
            stuck_floor=self.stuck_floor,
            dark_floor=self.dark_floor,
            owed=self.owed,
            taken=self.taken,
            forgotten=self.forgotten,
            swapped=self.swapped,
            toughest=self.toughest,
            finished=self.finished,
        )
