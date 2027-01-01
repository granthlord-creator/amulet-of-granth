"""
Classes or Structs:
    Deed: Frozen dataclass for one thing a god has an opinion about.
    LastGift: What the Chosen of a god get at the end, if it works by itself.
    GodPower: Frozen dataclass that names an ability and the Favour it needs.
    GodTemplate: Frozen dataclass with everything that makes up a god.

Purpose:
    This module describes the gods a hero can follow.
    Their tastes, words and gifts are data, so a new god needs little new code.
    The altar, the rules and the character sheet all read the same descriptions.

Description:
    GodTemplate is a Prototype built once from gods json by the GodContentLoader.
    Every god has two likes, one love, one dislike and one hate, each named by a deed key.
    All types are frozen, so they can be shared between snapshots and threads.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class Deed:
    deed: str
    text: str
    line: str


@dataclass(frozen=True, slots=True)
class GodPower:
    ability: str
    favour: int


@dataclass(frozen=True, slots=True)
class LastGift:
    """A gift for the Chosen that works by itself."""

    name: str
    text: str
    mods: dict[str, int]


@dataclass(frozen=True, slots=True)
class GodTemplate:
    key: str
    name: str
    title: str
    about: str
    greeting: str
    color: Color
    likes: tuple[Deed, ...]
    love: Deed
    dislike: Deed
    hate: Deed
    passive_name: str
    passive_text: str
    mods: dict[str, int]
    powers: tuple[GodPower, ...]
    wrath_line: str = ""
    relic_line: str = ""
    relics: tuple[str, ...] = ()
    last: LastGift | None = None
    hall: tuple[str, str, str] = ("", "", "")
    silent: bool = False

    def says(self, line: str) -> str:
        """A line for the log; a god who never speaks is only described."""
        return line if self.silent else f'{self.name}: "{line}"'
