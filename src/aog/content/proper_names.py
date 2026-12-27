"""
Classes or Structs:
    ProperNames: Drops the article in front of the names of bosses.

Purpose:
    This module keeps the message log readable when a boss is mentioned.
    Most lines are written as "the monster", which sounds wrong with a real name.
    Fixing it in one place saves every line from asking who it talks about.

Description:
    ProperNames is a small stateless text filter used by the World's log.
    It only touches names that belong to a boss in the loaded content.
    The pattern for a set of names is built once and then remembered.
"""

from __future__ import annotations

import re
from functools import cache


class ProperNames:
    @classmethod
    def tidy(cls, text: str, names: tuple[str, ...]) -> str:
        """The text without "the" before any of the names."""
        return cls._pattern(names).sub(r"\1", text) if names else text

    @staticmethod
    @cache
    def _pattern(names: tuple[str, ...]) -> re.Pattern[str]:
        return re.compile(rf"\b[Tt]he ({'|'.join(map(re.escape, names))})")
