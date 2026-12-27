"""
Classes or Structs:
    HonedText: Says what enchanting changes about a weapon's habit, and nothing else.

Purpose:
    This module keeps the promise of a better weapon to a few words.
    A habit and its improved form often share a sentence or differ in one number.
    Repeating the shared part would bury the news.

Description:
    HonedText compares the two texts word by word.
    When only numbers differ it returns the new numbers beside the old ones.
    Otherwise it leaves out the sentences that both texts share.
"""

from __future__ import annotations

import re

NUMBER = re.compile(r"\d+%?")


class HonedText:
    @staticmethod
    def of(habit: str, honed: str) -> str:
        if NUMBER.sub("#", habit) == NUMBER.sub("#", honed):
            pairs = zip(NUMBER.findall(habit), NUMBER.findall(honed))
            return ", ".join(f"{new} instead of {old}" for old, new in pairs if new != old)
        known = habit.split(". ")
        news = [sentence for sentence in honed.split(". ") if sentence not in known]
        return ". ".join(news)
