"""
Classes or Structs:
    AchievementProtocol: The interface game code uses to unlock achievements.

Purpose:
    This module lets the game unlock achievements without knowing which store it runs on.
    Achievements are named by the game's own keys, so store ids stay out of the rules.
    Every platform service has to offer these same few methods.

Description:
    AchievementProtocol is a typing Protocol, like AudioProtocol, meant for Dependency Injection.
    An unlock is permanent because stores cannot take one back, so callers decide when a turn counts.
    All methods are called on the main thread and must return without waiting for the network.
"""

from __future__ import annotations

from typing import Protocol


class AchievementProtocol(Protocol):
    def unlock(self, key: str) -> None:
        """Unlock for good; unlocking the same key again does nothing."""
        ...

    def is_unlocked(self, key: str) -> bool:
        """True when the key is known to be unlocked, including in earlier runs."""
        ...

    def update(self) -> None:
        """Called once per frame so the service can handle its SDK's callbacks."""
        ...

    def shutdown(self) -> None:
        """Release the service when the game closes."""
        ...
