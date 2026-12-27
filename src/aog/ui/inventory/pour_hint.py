"""
Classes or Structs:
    PourHint: Tells an Alchemist what a potion in the bag does inside a bomb.

Purpose:
    This module makes the Alchemist's best trick easy to find.
    The tooltip used to speak only of drinking, so nobody knew that potions can be poured.
    Showing the effect first also saves the player from wasting a potion.

Description:
    PourHint is a stateless helper that InventoryView calls for potions in the bag.
    It replaces the usual line about drinking with the bomb effect and the way to choose.
    BrewRules decides which potions can be poured, so other classes keep the plain tooltip.
"""

from __future__ import annotations

from aog.core.item_key import ItemKey
from aog.ecs.entity import Entity
from aog.systems.game_rules import GameRules
from aog.ui.theme.constants import SAND, TIME
from aog.ui.tooltip import Line


class PourHint:
    @staticmethod
    def add(rules: GameRules, player: Entity, key: str, lines: list[Line]) -> list[Line]:
        brews = rules.brews
        if not brews.can_pour(player, key):
            return lines
        does = brews.describe(player, ItemKey.base_of(key))
        return [
            *lines[:-1],
            (f"In your next {brews.bombs(player)} bombs: {does}.", SAND),
            ("Click to drink it or pour it into bombs.", TIME),
        ]
