"""
Classes or Structs:
    WeaponSets: The second pair of hands that only a Warrior carries.

Purpose:
    This module holds the rules of the Warrior's two weapon sets.
    Only the set in the hands counts, and the other one waits on the back.
    Everybody else still has to change weapons one by one.

Description:
    WeaponSets swaps the hand slots of the EquipmentComponent with its spare slots.
    Storing a weapon reuses EquipmentSystem, so two-handed weapons push a shield out there too.
    A running Brace changes its kind when a shield comes or goes.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity
from aog.systems.equipment_system import EquipmentSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.equipment_rules import EquipmentRules
from aog.systems.traits.gear_profile import GearProfile

HANDS: tuple[str, ...] = ("hand1", "hand2")


class WeaponSets:
    def __init__(
        self,
        content: ContentRegistry,
        stats: StatsSystem,
        equipment: EquipmentSystem,
        rules: EquipmentRules,
    ) -> None:
        self._content = content
        self._stats = stats
        self._equipment = equipment
        self._rules = rules

    def allowed(self, player: Entity) -> bool:
        return self._stats.modifiers.of(player).has(mk.WEAPON_SETS)

    def names(self, player: Entity) -> str:
        """The stored set in words, for the button's explanation."""
        assert player.equipment is not None
        spare = player.equipment.spare
        return " and ".join(self._content.item(spare[h]).name for h in HANDS if h in spare)

    def spare_weapon(self, player: Entity) -> bool:
        """Whether the stored set has something to fight with, and not just a shield."""
        assert player.equipment is not None
        spare = player.equipment.spare
        return any(self._content.item(spare[h]).kind == "weapon" for h in HANDS if h in spare)

    def swap(self, player: Entity) -> None:
        assert player.equipment is not None
        worn, spare = player.equipment.slots, player.equipment.spare
        for hand in HANDS:
            mine, theirs = worn.pop(hand, None), spare.pop(hand, None)
            if theirs is not None:
                worn[hand] = theirs
            if mine is not None:
                spare[hand] = mine
        self._change_guard(player)
        self._stats.clamp_hp(player)

    def _change_guard(self, player: Entity) -> None:
        buffs = player.status.buffs
        shield = GearProfile.of(player, self._content).shield
        old, fresh = ("brace_firm", "brace") if shield else ("brace", "brace_firm")
        if old in buffs:
            buffs[fresh] = buffs.pop(old)

    def store(self, player: Entity, bag_index: int, hand: str) -> bool:
        """Put a bag item into the spare set; False when it doesn't belong there."""
        assert player.inventory is not None and player.equipment is not None
        if not self.allowed(player) or not player.inventory.is_valid(bag_index):
            return False
        key = player.inventory.cells[bag_index]
        if key is None or hand not in HANDS or hand not in self._content.item(key).slots:
            return False
        if self._rules.forbidden(player, key) is not None:
            return False
        return self._equipment.equip(player, bag_index, hand, player.equipment.spare)

    def take_back(self, player: Entity, hand: str) -> str | None:
        """Move a spare item into the bag and return it, or None when that can't be done."""
        assert player.inventory is not None and player.equipment is not None
        index = player.inventory.first_free()
        if index < 0 or hand not in player.equipment.spare:
            return None
        key = player.equipment.spare.pop(hand)
        player.inventory.cells[index] = key
        return key
