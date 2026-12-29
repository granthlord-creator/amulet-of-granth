"""
Classes or Structs:
    None

Purpose:
    This package holds the rules for gods and their followers.
    It decides which deeds please a god, and what Favour gives in return.
    Class and race rules know nothing about it.

Description:
    The FaithSystem is the entry point that commands and other systems talk to.
    The FavourLedger does the counting, and the FoeWatch says who is fighting the hero.
    DuelRules and SilenceRules are stateless helpers behind the first two god abilities.
"""

from __future__ import annotations

__all__: list[str] = []
