"""
Classes or Structs:
    ScriptStep: Frozen scripted input for automated smoke tests.
    LaunchOptions: Frozen command line options for one launch.

Purpose:
    This module describes how the game was started.
    A seed, race or class can be fixed, and a smoke test can run a script and save a screenshot.
    Keeping it frozen means no screen can change the launch options by accident.

Description:
    LaunchOptions is a frozen slotted dataclass built by main.py from the command line.
    A run is a smoke test when max_frames is set, which skips menus and saving.
    ScriptStep pairs a step kind such as action or peek with its value.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from aog.content.character_choice import CharacterChoice


@dataclass(frozen=True, slots=True)
class ScriptStep:
    kind: str
    value: Any = None


@dataclass(frozen=True, slots=True)
class LaunchOptions:
    seed: int | None = None
    class_key: str | None = None
    race_key: str | None = None
    max_frames: int | None = None
    screenshot: str | None = None
    script: tuple[ScriptStep, ...] = ()

    @property
    def choice(self) -> CharacterChoice:
        default = CharacterChoice()
        return CharacterChoice(
            self.class_key or default.class_key, self.race_key or default.race_key
        )

    @property
    def testing(self) -> bool:
        return self.max_frames is not None
