"""
Classes or Structs:
    SceneRole: Frozen part that one kind of monster plays in a scene.
    SceneTemplate: Frozen hand-made room with its own monsters, loot and story.

Purpose:
    This module describes the rooms that tell a small story, such as a goblin funeral.
    Their monsters are placed by hand, so everyone stands where the story needs them.
    Keeping them as text rows makes them easy to draw and edit by hand.

Description:
    SceneTemplate is a frozen slotted dataclass loaded from scenes json.
    Digits in the rows name a role, a plus is the only door, and the rest is the shared legend.
    Floors are counted within the branch, and script points at the spoken lines of the scene.
"""

from __future__ import annotations

from dataclasses import dataclass, field

DOOR = "+"
GEAR, RANKED, CONSUMABLE, LAIR = "$", "*", "!", "G"
CENTRE = "centre"


@dataclass(frozen=True, slots=True)
class SceneRole:
    kind: str
    pastime: str
    look: str = ""
    ground: str = "."
    leader: bool = False


@dataclass(frozen=True, slots=True)
class SceneTemplate:
    key: str
    branch: str
    floors: tuple[int, int]
    rows: tuple[str, ...]
    cast: dict[str, SceneRole] = field(default_factory=dict)
    script: int = -1
    coffin_items: int = 0
    weight: float = 1.0

    @property
    def width(self) -> int:
        return len(self.rows[0])

    @property
    def height(self) -> int:
        return len(self.rows)

    @property
    def crowd(self) -> int:
        """How many monsters wait inside, with those in coffins."""
        return sum(cell in self.cast or cell == LAIR for row in self.rows for cell in row)

    def fits(self, branch: str, number: int) -> bool:
        """Whether the scene may appear on this floor of a branch, counted from one."""
        return branch == self.branch and self.floors[0] <= number <= self.floors[1]
