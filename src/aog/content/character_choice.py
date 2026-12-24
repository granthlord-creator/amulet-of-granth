"""
Classes or Structs:
    CharacterChoice: Frozen pair of the race and class picked for a new run.

Purpose:
    This module gives the chosen race and class one name as they travel through the game.
    The character screen, loading, saving and replay all pass the same small value.
    Bundling them stops the two keys from being mixed up or passed in the wrong order.

Description:
    CharacterChoice is a frozen slotted dataclass, safe to hand to a worker thread.
    The race defaults to human so older code paths and tests keep working.
    The title property gives the display name such as "Orc Berserker".
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.content_registry import ContentRegistry

DEFAULT_CLASS = "warrior"
DEFAULT_RACE = "human"


@dataclass(frozen=True, slots=True)
class CharacterChoice:
    class_key: str = DEFAULT_CLASS
    race_key: str = DEFAULT_RACE
    sands_revive: bool = False

    def title(self, content: ContentRegistry) -> str:
        return f"{content.races[self.race_key].name} {content.classes[self.class_key].name}"
