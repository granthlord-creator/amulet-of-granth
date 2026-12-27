"""
Classes or Structs:
    GearDefense: Works out how much Defense one worn item really gives.

Purpose:
    This module keeps armour and shields the only real source of Defense from gear.
    Belts and capes may only add a little, and rings and amulets add none at all.
    The stats, the character sheet and the item texts must never disagree about it.

Description:
    GearDefense is a stateless rule helper shared by StatsSystem, the stat sources and the UI.
    Armour and shields gain ENCHANT_DEFENSE for each enchantment, belts and capes gain one.
    LIGHT_DEFENSE_MAX is the most that a single belt or cape can ever give.
"""

from __future__ import annotations

from aog.content.gear_rank_catalog import GearRankCatalog
from aog.content.item_template import ItemTemplate
from aog.systems.constants import ENCHANT_DEFENSE, LIGHT_DEFENSE_MAX

JEWELRY = frozenset({"ring", "amulet"})
LIGHT = frozenset({"belt", "cape"})


class GearDefense:
    @staticmethod
    def of(item: ItemTemplate, plus: int) -> int:
        if item.kind in JEWELRY or GearRankCatalog.is_magic(item):
            return 0
        if item.kind in LIGHT:
            return min(LIGHT_DEFENSE_MAX, item.defense + plus)
        return item.defense + (0 if item.kind == "weapon" else ENCHANT_DEFENSE * plus)
