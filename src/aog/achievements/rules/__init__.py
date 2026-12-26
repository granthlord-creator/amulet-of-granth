"""
Classes or Structs:
    None

Purpose:
    This package holds the conditions that earn achievements.
    Each kind of condition is one small class that data can refer to.
    New kinds are added here without touching the tracker or the services.

Description:
    Every rule is a Strategy built on BaseAchievementRule.
    AchievementRuleFactory builds them from the records in achievements json.
    Rules only read the run and never change it.
"""

from __future__ import annotations

from aog.achievements.rules.achievement_rule_factory import AchievementRuleFactory
from aog.achievements.rules.base_achievement_rule import BaseAchievementRule
from aog.achievements.rules.kill_rule import KillRule
from aog.achievements.rules.sandless_win_rule import SandlessWinRule

__all__ = ["AchievementRuleFactory", "BaseAchievementRule", "KillRule", "SandlessWinRule"]
