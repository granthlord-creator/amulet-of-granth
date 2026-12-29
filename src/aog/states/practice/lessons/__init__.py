"""
Classes or Structs:
    None

Purpose:
    This package holds everything the practice floor can teach.
    Practice.json names the lessons of each room by the keys of the LESSONS table.
    A new lesson needs one small file and one line here.

Description:
    LESSONS maps each key to a class derived from BaseLesson.
    The guide makes a new lesson from it whenever a room begins.
    The classes hold no shared state.
"""

from __future__ import annotations

from aog.states.practice.lessons.ability_lesson import AbilityLesson
from aog.states.practice.lessons.attack_lesson import AttackLesson
from aog.states.practice.lessons.base_lesson import BaseLesson
from aog.states.practice.lessons.dodge_lesson import DodgeLesson
from aog.states.practice.lessons.explore_lesson import ExploreLesson
from aog.states.practice.lessons.foresee_lesson import ForeseeLesson
from aog.states.practice.lessons.loot_lesson import LootLesson
from aog.states.practice.lessons.move_lesson import MoveLesson
from aog.states.practice.lessons.rest_lesson import RestLesson
from aog.states.practice.lessons.rewind_lesson import RewindLesson
from aog.states.practice.lessons.sands_lesson import SandsLesson
from aog.states.practice.lessons.sneak_lesson import SneakLesson
from aog.states.practice.lessons.stairs_lesson import StairsLesson

LESSONS: dict[str, type[BaseLesson]] = {
    "ability": AbilityLesson,
    "attack": AttackLesson,
    "dodge": DodgeLesson,
    "explore": ExploreLesson,
    "foresee": ForeseeLesson,
    "loot": LootLesson,
    "move": MoveLesson,
    "rest": RestLesson,
    "rewind": RewindLesson,
    "sands": SandsLesson,
    "sneak": SneakLesson,
    "stairs": StairsLesson,
}

__all__ = ["LESSONS", "BaseLesson"]
