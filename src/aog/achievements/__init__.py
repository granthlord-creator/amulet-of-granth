"""
Classes or Structs:
    None

Purpose:
    This package decides when achievements are earned and tells a service to unlock them.
    Game code talks to the service interface and never to a store's own SDK.
    For now the only service prints to the terminal, and each store can get its own later.

Description:
    AchievementTracker is an Observer of the EventBus that applies the rules from the catalog.
    ConsoleAchievementService implements AchievementProtocol and is injected through AppServices.
    Everything runs on the main thread.
"""

from __future__ import annotations

from aog.achievements.achievement_catalog import AchievementCatalog
from aog.achievements.achievement_protocol import AchievementProtocol
from aog.achievements.achievement_template import AchievementTemplate, AchievementTiming
from aog.achievements.achievement_tracker import AchievementTracker
from aog.achievements.console_achievement_service import ConsoleAchievementService

__all__ = [
    "AchievementCatalog",
    "AchievementProtocol",
    "AchievementTemplate",
    "AchievementTiming",
    "AchievementTracker",
    "ConsoleAchievementService",
]
