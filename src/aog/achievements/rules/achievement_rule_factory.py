"""
Classes or Structs:
    AchievementRuleFactory: Builds achievement rules from their json records.

Purpose:
    This module turns the rule part of achievements json into objects.
    The type field picks the class and the other fields are its arguments.
    An unknown type fails loudly at start-up instead of never unlocking.

Description:
    AchievementRuleFactory is a Factory around a table of rule classes.
    A new rule type only needs its class and one line in that table.
    It keeps no state and is used once by AchievementCatalog.
"""

from __future__ import annotations

from collections.abc import Mapping

from aog.achievements.rules.base_achievement_rule import BaseAchievementRule
from aog.achievements.rules.kill_rule import KillRule
from aog.achievements.rules.sandless_win_rule import SandlessWinRule

RULE_TYPES: Mapping[str, type[BaseAchievementRule]] = {
    "kill": KillRule,
    "sandless_win": SandlessWinRule,
}


class AchievementRuleFactory:
    @staticmethod
    def create(record: Mapping[str, str]) -> BaseAchievementRule:
        arguments = {name: value for name, value in record.items() if name != "type"}
        return RULE_TYPES[record["type"]](**arguments)
