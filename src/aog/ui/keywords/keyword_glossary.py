"""
Classes or Structs:
    KeywordGlossary: Finds special words in tooltip lines and explains them.

Purpose:
    This module decides which words of a tooltip deserve an explanation.
    Only a few are offered at once, so help never turns into a wall of text.
    Lines that compare numbers are skipped, because they appear on almost every item.

Description:
    KeywordGlossary compiles the KEYWORDS patterns once and matches whole words in any case.
    Indented lines are comparison rows and are ignored.
    It is pure logic without drawing, so it can be tested without a window.
"""

from __future__ import annotations

import re

from aog.ui.keywords.constants import KEYWORDS, MAX_WORDS
from aog.ui.theme.constants import BODY, BRASS_LIGHT
from aog.ui.tooltip import Line

INDENT = "  "
PATTERNS = {
    word: re.compile(rf"\b(?:{pattern})\b", re.IGNORECASE)
    for word, (pattern, _) in KEYWORDS.items()
}


class KeywordGlossary:
    @staticmethod
    def find(lines: list[Line]) -> tuple[str, ...]:
        """The special words in these lines, in the order they are read."""
        found: dict[str, tuple[int, int]] = {}
        for row, (text, _) in enumerate(lines):
            if text.startswith(INDENT):
                continue
            for word, pattern in PATTERNS.items():
                match = pattern.search(text)
                if match and word not in found:
                    found[word] = (row, match.start())
        return tuple(sorted(found, key=found.__getitem__)[:MAX_WORDS])

    @staticmethod
    def lines(words: tuple[str, ...]) -> list[Line]:
        rows: list[Line] = []
        for word in words:
            rows += [(word, BRASS_LIGHT), (KEYWORDS[word][1], BODY)]
        return rows
