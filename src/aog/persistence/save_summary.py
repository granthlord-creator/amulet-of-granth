"""
Classes or Structs:
    SaveSummary: Frozen short description of the hero in a save file.

Purpose:
    This module tells the title screen whose run is waiting.
    The player should see what is at stake before a new game replaces it.
    Reading a few numbers is enough, so the run itself stays unopened.

Description:
    SaveSummary is a frozen dataclass filled by the SaveRepository.
    It holds content keys and numbers, and the screen looks up the names.
    A CheckSaveJob carries it from the worker thread to the title screen.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.character_choice import CharacterChoice


@dataclass(frozen=True, slots=True)
class SaveSummary:
    choice: CharacterChoice
    level: int
    floor: int
