"""
Classes or Structs:
    ResistanceSources: Lists where each elemental resistance comes from.

Purpose:
    This module explains the resistances on the character sheet.
    Races, classes, perks and worn items each show their own share.
    Players can see which piece to swap before entering a dangerous branch.

Description:
    ResistanceSources is a Strategy used by StatBreakdownSystem next to CombatStatSources.
    It reads traits and gear through the shared TraitSources helper.
    The breakdown adds a limit row when the sum passes the maximum.
"""

from __future__ import annotations

from aog.content.modifier_keys import RESIST_BY_ELEMENT
from aog.ecs.world import World
from aog.systems.stat_source import StatSource
from aog.systems.trait_sources import TraitSources


class ResistanceSources:
    def __init__(self, traits: TraitSources) -> None:
        self._traits = traits

    def of(self, world: World, element: str) -> list[StatSource]:
        player = world.player
        return [
            *self._traits.mods(player, RESIST_BY_ELEMENT[element]),
            *self._traits.gear(world, player, lambda item, _: item.resists.get(element, 0)),
        ]
