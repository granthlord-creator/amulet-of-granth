"""
Classes or Structs:
    BaseGameState: Abstract base for every screen of the game.

Purpose:
    This module defines what every game screen must do each frame.
    Screens handle input, update their animations and draw themselves.
    Sharing one interface lets the state machine run any screen the same way.

Description:
    BaseGameState is the abstract State in the State pattern.
    The enter and leave hooks run on screen changes, and suspend before the game may vanish.
    All methods run on the main thread, which owns the window and input.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

import pygame


class BaseGameState(ABC):
    def enter(self) -> None:
        """Called once when this state becomes active."""

    def leave(self) -> None:
        """Called once when another state replaces this one."""

    def suspend(self) -> None:
        """Called when the game may vanish without a goodbye, such as a hidden browser tab."""

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        """React to one pygame event."""

    @abstractmethod
    def update(self, dt: float) -> None:
        """Advance animations and timers by dt seconds."""

    @abstractmethod
    def draw(self, screen: pygame.Surface) -> None:
        """Draw the whole frame."""
