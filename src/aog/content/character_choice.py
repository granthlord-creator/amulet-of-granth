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
    The kind, title and full_name methods give its texts, with titles read from titles.json.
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

    def kind(self, content: ContentRegistry) -> str:
        """Race and class, such as Orc Warrior."""
        return f"{content.races[self.race_key].name} {content.classes[self.class_key].name}"

    def title(self, content: ContentRegistry) -> str:
        """What the world calls this race and class, such as Warchief."""
        return content.titles[self.race_key][self.class_key]

    def full_name(self, content: ContentRegistry) -> str:
        """Grumbold the Warchief, or The Warchief for a hero without a name."""
        title = self.title(content)
        return f"{self.name} the {title}" if self.name else f"The {title}"
