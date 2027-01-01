"""
Classes or Structs:
    TurnClock: Pocket watch and floor plate in the top left corner.

Purpose:
    This module shows the turn count as a watch whose hand steps with every turn.
    The hand runs backwards during a rewind, and ghost hands show the turns you peek at.
    The floor name and what to do next stand beside it.

Description:
    TurnClock remembers where its hand points and moves it towards the real turn each frame.
    It only reads the HudState, so the rules know nothing about the animation.
    Large jumps, such as loading a save, move the hand at once.
"""

from __future__ import annotations

import pygame

from aog.ui.constants import CLOCK_PLATE
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BRASS_LIGHT, MUTED, SAND, TIME

WATCH_DOTS = 27
HAND_SPEED = 14.0
JUMP_TURNS = 12
TEMPLE_SHORT = "The Temple"


class TurnClock:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme
        self.hand: float | None = None
        self._last_clock = 0.0

    def advance(self, turn: int, clock: float) -> float:
        """Move the hand towards the current turn and return where it points."""
        dt, self._last_clock = max(0.0, clock - self._last_clock), clock
        if self.hand is None or abs(turn - self.hand) > JUMP_TURNS:
            self.hand = float(turn)
        self.hand += (turn - self.hand) * min(1.0, dt * HAND_SPEED)
        return self.hand

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        world, text, plate = hud.world, self._theme.text, CLOCK_PLATE
        hand = self.advance(world.turn, hud.clock)
        self._theme.frames.plate(screen, plate)
        watch = self._theme.clock.watch(WATCH_DOTS, hand, hud.peek_turns, hud.rewinding)
        screen.blit(watch, (plate.x + 8, plate.y + 6))
        x = plate.x + 74
        content = hud.rules.content
        place = content.place_name(world.floor)
        if world.in_temple:
            place = TEMPLE_SHORT
        else:
            place = f"{place}/{len(content.branch_floors(world.floor))}"
        text.draw(screen, place, (x, plate.y + 12), BRASS_LIGHT)
        text.draw(
            screen,
            f"Turn {world.turn}",
            (plate.right - 14, plate.y + 12),
            TIME if hud.rewinding else MUTED,
            right=True,
        )
        cleared = not world.monsters() and not world.won and world.game_map.stairs_down
        if cleared:
            text.draw(screen, "Cleared! Find the stairs", (x, plate.y + 36), SAND)
        else:
            about = "Nobody fights here" if world.in_temple else world.floor_state.name
            text.draw(screen, about, (x, plate.y + 36), MUTED)
