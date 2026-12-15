"""
Classes or Structs:
    ProgressionRules: Frozen numbers for levels, experience, bag size and enchanting.

Purpose:
    This module holds the progression numbers that are tuned rather than coded.
    The experience curve grows steadily and then explodes after level twenty-two.
    Level cap, health per level and the bag size are also kept here.

Description:
    ProgressionRules is a frozen slotted dataclass loaded from progression json.
    The xp_table property is built once and gives the total experience needed for each level.
    The xp_to_next method applies the base, exponent and steep factor from the data.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class ProgressionRules:
    max_level: int
    hp_per_level: int
    normal_speed: int
    inventory_size: int
    max_enchant: int
    xp_base: float
    xp_exponent: float
    xp_steep_from_level: int
    xp_steep_factor: float
    xp_table: tuple[int, ...] = field(default=())

    def xp_to_next(self, level: int) -> int:
        need = round(self.xp_base * level**self.xp_exponent)
        if level >= self.xp_steep_from_level:
            need = round(need * self.xp_steep_factor ** (level - self.xp_steep_from_level + 1))
        return need

    def with_xp_table(self) -> ProgressionRules:
        """A copy with xp_table filled: xp_table[level] is the total needed to reach it."""
        table = [0, 0]
        for level in range(1, self.max_level):
            table.append(table[-1] + self.xp_to_next(level))
        return ProgressionRules(
            self.max_level,
            self.hp_per_level,
            self.normal_speed,
            self.inventory_size,
            self.max_enchant,
            self.xp_base,
            self.xp_exponent,
            self.xp_steep_from_level,
            self.xp_steep_factor,
            tuple(table),
        )
