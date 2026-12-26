"""
Classes or Structs:
    ConsoleAchievementService: Achievement service that prints every unlock to the terminal.

Purpose:
    This module shows achievements working before any store SDK is connected.
    Start the game from a terminal and each unlock appears there as one line.
    It also serves test runs, which must never reach a real store.

Description:
    ConsoleAchievementService implements AchievementProtocol and looks names up in the catalog.
    Unlocks are remembered only until the game closes, so every launch can test them again.
    The windowed Windows build has no terminal, and there the printed lines go nowhere.
"""

from __future__ import annotations

from aog.achievements.achievement_catalog import AchievementCatalog


class ConsoleAchievementService:
    def __init__(
        self, catalog: AchievementCatalog | None = None, label: str = "Achievement"
    ) -> None:
        self._catalog = catalog or AchievementCatalog.shared()
        self._label = label
        self._unlocked: set[str] = set()

    def unlock(self, key: str) -> None:
        if key in self._unlocked:
            return
        self._unlocked.add(key)
        template = self._catalog[key]
        print(f"[{self._label}] Unlocked: {template.name} - {template.desc} ({key})", flush=True)

    def is_unlocked(self, key: str) -> bool:
        return key in self._unlocked

    def update(self) -> None:
        return None

    def shutdown(self) -> None:
        return None
