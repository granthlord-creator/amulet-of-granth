"""
Classes or Structs:
    SpellEffectSpec: Frozen description of one effect step of a spell, read from spells json.

Purpose:
    This module lets spells be described as data instead of one class per spell.
    A spell is a list of small effect steps such as damage, burning, slowing or pushing.
    Each step names its effect type and carries the numbers that type needs.

Description:
    SpellEffectSpec is a frozen slotted dataclass with a type key, numeric and text parameters
    and nested steps.
    Nested steps are used by chains, which repeat them on every jump, and by zones, which repeat
    them every turn.
    The spell effect Strategies in the spells package read these values through small helpers.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class SpellEffectSpec:
    type: str
    params: dict[str, int | str] = field(default_factory=dict)
    effects: tuple[SpellEffectSpec, ...] = ()

    def num(self, name: str, default: int = 0) -> int:
        value = self.params.get(name, default)
        return int(value) if not isinstance(value, str) else default

    def text(self, name: str, default: str = "") -> str:
        value = self.params.get(name, default)
        return value if isinstance(value, str) else default
