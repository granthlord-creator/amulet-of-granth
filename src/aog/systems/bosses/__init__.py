"""
Classes or Structs:
    None

Purpose:
    This package holds the rules that only apply to boss fights.
    Bosses switch off rewinding and peeking and never lose interest in the hero.
    Their halls also hold things ordinary floors do not have, such as braziers.

Description:
    BossRules answers whether a fight is under way and resets a fight the hero walked out of.
    BrazierSystem spills or puts out braziers, and the zone effects resolve coals and the slam.
    Nothing is exported here, because the traits package needs BossRules on its own.
"""

from __future__ import annotations
