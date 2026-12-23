"""
Classes or Structs:
    None

Purpose:
    This package explains the game's special words, such as Bleed or Backstab.
    New players meet these words in items and spells before anyone tells them the meaning.
    Every tooltip can offer the same short explanation.

Description:
    KeywordGlossary finds known words in a text and BuffText describes active effects.
    ExplainedTooltip is a Tooltip that adds a second box after the mouse rests for a moment.
    Everything here only reads values and draws on the main thread.
"""

from __future__ import annotations

from aog.ui.keywords.buff_text import BuffText
from aog.ui.keywords.explained_tooltip import ExplainedTooltip
from aog.ui.keywords.keyword_glossary import KeywordGlossary

__all__ = ["BuffText", "ExplainedTooltip", "KeywordGlossary"]
