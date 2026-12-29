"""
Classes or Structs:
    ObedientPlayer: Test helper that plays the practice floor by doing what the bubbles say.

Purpose:
    This module proves that the bubbles alone are enough to finish the practice.
    The helper knows nothing about the floor, just like a new player.
    It uses real key and mouse events, so the whole screen is tested with it.

Description:
    ObedientPlayer reads the cues of a PracticePlayingState and turns them into input.
    A cue with a key is answered with that key, and a cue without one with a click on the map.
    It keeps every text it has seen, so tests can check that no lesson was missed.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.rendering.constants import TILE
from aog.states.practice.lessons.loot_lesson import WEAR
from aog.states.practice.practice_playing_state import PracticePlayingState
from aog.ui.cue import Cue

FRAME = 1 / 30
HOLD_FRAMES = 40
IDLE_CUES = ("1 Time Sand", "Your Echo", "It can't")


class ObedientPlayer:
    def __init__(
        self,
        state: PracticePlayingState,
        screen: pygame.Surface,
        on_text: Callable[[str], None] = lambda text: None,
    ) -> None:
        self.state = state
        self.seen: list[str] = []
        self._screen = screen
        self._on_text = on_text

    def frame(self, count: int = 1) -> None:
        for _ in range(count):
            self.state.update(FRAME)
        self.state.draw(self._screen)

    def play(self, tries: int) -> bool:
        """Follow the bubbles; True once the practice is finished."""
        for _ in range(tries):
            self.frame(6)
            if self.state.guide.finished:
                return True
            cues = self.state.cues()
            for cue in cues:
                if cue.text not in self.seen:
                    self.seen.append(cue.text)
                    self._on_text(cue.text)
            todo = [cue for cue in cues if not cue.text.startswith(IDLE_CUES)]
            if todo:
                self._obey(todo[-1])
            elif not cues:
                # A finished room has no bubble, so walk on like anybody would.
                self.press(self._key("explore"))
        return False

    def _obey(self, cue: Cue) -> None:
        if cue.text == WEAR:
            assert cue.rect is not None
            self.click(cue.rect.center)
            self.click(cue.rect.center)
        elif cue.text == "Move":
            self.press(self._key("move_right"))
        elif cue.text == "Step off the red!":
            self._step_aside()
        elif cue.text.startswith("Hold"):
            self.press(self._key(cue.keys[0]), frames=HOLD_FRAMES)
        elif cue.keys:
            self.press(self._key(cue.keys[0]))
        else:
            assert cue.tile is not None
            self.click(self.on_screen(cue.tile))

    def _key(self, name: str) -> int:
        if name == "Esc":
            return pygame.K_ESCAPE
        key = self.state._services.settings.settings.keys.main(name)
        assert key is not None
        return key

    def _step_aside(self) -> None:
        """Try the four directions, and stop as soon as one of them was free."""
        turn = self.state.session.world.turn
        for name in ("move_down", "move_up", "move_right", "move_left"):
            self.press(self._key(name))
            if self.state.session.world.turn != turn:
                return

    def on_screen(self, tile: tuple[int, int]) -> tuple[int, int]:
        left, top = self.state.session.camera.offset()
        return tile[0] * TILE + left + TILE // 2, tile[1] * TILE + top + TILE // 2

    def press(self, key: int, frames: int = 1) -> None:
        letter = chr(key) if 31 < key < 127 else ""
        for kind in (pygame.KEYDOWN, pygame.KEYUP):
            self.state.handle_event(pygame.event.Event(kind, key=key, mod=0, unicode=letter))
            self.frame(frames)

    def click(self, pos: tuple[int, int]) -> None:
        for kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            self.state.handle_event(pygame.event.Event(kind, pos=pos, button=1))
