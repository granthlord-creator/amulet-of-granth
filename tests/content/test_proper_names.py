"""
Classes or Structs:
    None: Tests for the names of bosses in the message log.

Purpose:
    These tests keep "the" away from the names of bosses.
    Ordinary monsters must keep their article.
    The filter runs on every line, so it must not touch anything else.

Description:
    The filter is called with plain texts and names.
    Both cases of the article are covered.
    No world is needed.
"""

from __future__ import annotations

from aog.content.proper_names import ProperNames

NAMES = ("Queen Ossaria", "Old Grumhold")


def test_only_bosses_lose_their_article():
    tidy = ProperNames.tidy
    assert tidy("The Queen Ossaria is slain!", NAMES) == "Queen Ossaria is slain!"
    assert tidy("You hit the Old Grumhold for 5.", NAMES) == "You hit Old Grumhold for 5."
    assert tidy("The Goblin is slain!", NAMES) == "The Goblin is slain!"
    assert tidy("The Goblin is slain!", ()) == "The Goblin is slain!"
