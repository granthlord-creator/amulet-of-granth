"""
Classes or Structs:
    BasePlayMode: Abstract input mode of the playing screen.

Purpose:
    This module defines how an input mode receives events.
    Every mode reads one pygame event and may ask the screen to end.
    A shared base lets the playing state swap modes freely.

Description:
    BasePlayMode is the abstract State of the State pattern used inside the playing screen.
    Concrete modes receive the PlayerController and helpers through their constructors.
    All modes run on the main thread with the rest of the input handling.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

import pygame

from aog.states.playing.play_outcome import PlayOutcome


class BasePlayMode(ABC):
    window: ClassVar[pygame.Rect | None] = None

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        """React to one event, returning an outcome when the screen should end."""
