"""
Classes or Structs:
    ReadyHero: Frozen description of a hero who is already dressed and levelled.

Purpose:
    This module lets a test visit start deep in the game with a believable hero.
    Nobody has to play fifteen floors just to look at a new place.
    The heroes themselves are data, so changing their gear needs no code.

Description:
    ReadyHero is a frozen slotted dataclass filled from crypt_heroes.json by ReadyHeroLoader.
    CryptVisitFactory turns it into a living player.
    It is immutable, so worker threads may share it.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.content.character_choice import CharacterChoice


@dataclass(frozen=True, slots=True)
class ReadyHero:
    key: str
    title: str
    quality: str
    desc: str
    class_key: str
    race_key: str
    level_ups: dict[str, int]
    gear: dict[str, str]
    spare: dict[str, str] = field(default_factory=dict)
    spells: tuple[str, ...] = ()
    bag: tuple[str, ...] = ()

    @property
    def choice(self) -> CharacterChoice:
        return CharacterChoice(self.class_key, self.race_key)
