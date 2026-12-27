"""
Classes or Structs:
    DebugCharacterSelectState: Race and class picker that starts the debug arena.

Purpose:
    This module lets the tester choose any race and class before entering the arena.
    It reuses the normal hero screen so the arena character matches a real one.
    Beginning leads to the arena loading screen instead of a new dungeon.

Description:
    DebugCharacterSelectState subclasses CharacterSelectState and changes only begin and the title.
    The StateFactoryProtocol supplies the debug loading screen, so no screen imports another.
    The changed title makes clear that this run is a debug session.
"""

from __future__ import annotations

from aog.states.character_select_state import CharacterSelectState


class DebugCharacterSelectState(CharacterSelectState):
    title = "Debug arena: never saved"

    def begin(self) -> None:
        self._machine.change(self._states.debug_loading(self.choice))
