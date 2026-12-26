"""
Classes or Structs:
    AchievementTiming: Whether an unlock waits until its turn can no longer be rewound.
    AchievementTemplate: Frozen description of one achievement.

Purpose:
    This module describes an achievement as plain data.
    Names, texts and rules live in achievements json and never in code.
    The timing says what a rewind does to an achievement that was just earned.

Description:
    AchievementTemplate is a frozen slotted dataclass filled by AchievementCatalog.
    INSTANT unlocks at once and stays, while SETTLED waits and is lost if its turn is rewound.
    The rule is a BaseAchievementRule Strategy that decides when the achievement is earned.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from aog.achievements.rules import BaseAchievementRule


class AchievementTiming(Enum):
    INSTANT = "instant"
    SETTLED = "settled"


@dataclass(frozen=True, slots=True)
class AchievementTemplate:
    key: str
    name: str
    desc: str
    timing: AchievementTiming
    rule: BaseAchievementRule
