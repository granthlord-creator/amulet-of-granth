"""
Classes or Structs:
    None

Purpose:
    This package holds the achievement interface of the game.
    Game code talks to this interface and never to a store's own SDK.
    Keeping it apart lets each store get its own implementation later.

Description:
    The module re-exports AchievementProtocol so callers import it from aog.achievements.
    The package contains no implementation yet, so nothing in the game uses it.
    It depends on no other part of the game.
"""

from __future__ import annotations

from aog.achievements.achievement_protocol import AchievementProtocol

__all__ = ["AchievementProtocol"]
