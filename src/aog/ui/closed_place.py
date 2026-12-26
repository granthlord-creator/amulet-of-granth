"""
Classes or Structs:
    ClosedPlace: Names the hotbar places that a later level will fill.

Purpose:
    This module gives every closed place on the hotbar its own id.
    The bar can then treat it like any other slot, although nothing can be used there yet.
    New abilities therefore appear in a place the player has already seen.

Description:
    The id is a prefix followed by the level that opens the place.
    The bar method adds the closed places behind the abilities the hero has.
    The level method reads the level back, or returns None for a real power.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.systems.game_rules import GameRules

PREFIX = "closed:"


class ClosedPlace:
    @staticmethod
    def bar(rules: GameRules, player: Entity) -> tuple[str, ...]:
        """The hero's abilities, followed by the places that are still closed."""
        closed = tuple(f"{PREFIX}{s.level}" for s in rules.talents.closed_places(player))
        return rules.abilities.for_player(player) + closed

    @staticmethod
    def level(slot_id: str) -> int | None:
        return int(slot_id.removeprefix(PREFIX)) if slot_id.startswith(PREFIX) else None
