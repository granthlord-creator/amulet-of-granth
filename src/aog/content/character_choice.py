"""
Classes or Structs:
    CharacterChoice: Frozen race, class and name picked for a new run.

Purpose:
    This module keeps everything chosen for a hero together as it travels through the game.
    The character screen, loading, saving and replay all pass the same small value.
    Bundling them stops the two keys from being mixed up or passed in the wrong order.

Description:
    CharacterChoice is a frozen slotted dataclass, safe to hand to a worker thread.
    The race defaults to human so older code paths and tests keep working.
    The title method gives a text such as "Orc Berserker", and introduce puts the name before it.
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
    name: str = ""

    def title(self, content: ContentRegistry) -> str:
        return f"{content.races[self.race_key].name} {content.classes[self.class_key].name}"

    def introduce(self, content: ContentRegistry) -> str:
        """The name with race and class, or only those for a hero without a name."""
        return ", ".join(part for part in (self.name, self.title(content)) if part)
