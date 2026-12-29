"""
Classes or Structs:
    GearComparison: Wording of how a bag or floor item would change the player's numbers.

Purpose:
    This module answers the question every player asks about a new item.
    Only numbers that would really change are listed, so the answer is short.
    Better and worse are told apart by a sign, and colour repeats it.

Description:
    GearComparison asks EquipPreview for the stats before and after wearing the item.
    MEASURES lists the compared numbers and whether a lower value is the better one.
    It returns tooltip lines and never draws or changes anything.
"""

from __future__ import annotations

from aog.content.constants import RESIST_NAMES
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.game_rules import GameRules
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.ui.theme.constants import GAIN, LOSS, MUTED
from aog.ui.tooltip import Line

MEASURES: tuple[tuple[str, str, str, bool], ...] = (
    ("elemental", "Elemental", "", False),
    ("attack_time", "Swing time", "%", True),
    ("defense", "Defense", "", False),
    ("max_hp", "Health", "", False),
    ("crit", "Crit", "%", False),
    ("dodge", "Dodge", "%", False),
    ("block", "Block", "%", False),
    ("spell_power", "Spell power", "%", False),
    ("mana", "Mana", "", False),
    ("stealth", "Stealth", "", False),
    ("speed", "Speed", "", False),
    ("max_sand", "Time Sands", "", False),
)


class GearComparison:
    @classmethod
    def lines(cls, world: World, rules: GameRules, bag_index: int) -> list[Line]:
        """What changes when an item from the bag is worn."""
        return cls._compare(rules, world.player, bag_index)

    @classmethod
    def floor_lines(cls, world: World, rules: GameRules, key: str) -> list[Line]:
        """What changes when an item on the floor is worn, even with a full bag."""
        return cls._compare(rules, *rules.preview.carrying(world.player, key))

    @classmethod
    def _compare(cls, rules: GameRules, player: Entity, bag_index: int) -> list[Line]:
        key = player.inventory.cells[bag_index]
        compared = rules.preview.compare(player, bag_index)
        if key is None:
            return []
        reason = rules.gear_rules.forbidden(player, key)
        if reason is not None:
            return [(reason, LOSS)]
        if compared is None:
            return []
        now, then = compared
        before, after = (SetupTraits.shown(d.phys_min, d.mods) for d in compared)
        lines = cls._changed("Damage", after - before)
        for field, label, unit, lower_is_better in MEASURES:
            change = getattr(then, field) - getattr(now, field)
            if change:
                better = (change < 0) == lower_is_better
                lines.append((f"{label} {change:+d}{unit}", GAIN if better else LOSS))
        for element, name in RESIST_NAMES.items():
            change = then.resists[element] - now.resists[element]
            lines += cls._changed(f"{name} resistance", change, "%")
        double = rules.preview.wearing(player, bag_index)
        ranged = rules.ranged
        before, after = (
            SetupTraits.shown(ranged.shot_power(who, ranged.loadout(who)), stats.mods)
            for who, stats in ((player, now), (double, then))
        )
        lines += cls._changed("Shot damage", after - before)
        return lines or [("Nothing changes", MUTED)]

    @staticmethod
    def _changed(label: str, change: int, unit: str = "") -> list[Line]:
        """One line for a number where more is better, or none when it stays the same."""
        return [(f"{label} {change:+d}{unit}", GAIN if change > 0 else LOSS)] if change else []
