"""
Classes or Structs:
    TalentTemplate: Frozen description of one thing a hero can learn on the way up.

Purpose:
    This module describes one card of a class path, such as Lunge or Rhythm.
    A talent is either a new ability or an upgrade of abilities the hero already has.
    The pick window, the hotbar and the rules all read the same template.

Description:
    TalentTemplate is a frozen slotted dataclass loaded from class_paths json.
    A talent with the ability flag has the same key as the ability it teaches.
    Upgrades name the abilities they improve and work through the modifier table.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class TalentTemplate:
    key: str
    name: str
    desc: str
    ability: bool = False
    upgrades: tuple[str, ...] = ()
    mods: dict[str, int] = field(default_factory=dict)
