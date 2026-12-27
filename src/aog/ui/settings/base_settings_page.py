"""
Classes or Structs:
    PageAction: What the settings screen should do after an event.
    BaseSettingsPage: Common shape of the pages of the settings screen.

Purpose:
    This module lets the settings screen treat all of its pages alike.
    A page reports what the player wants instead of switching screens itself.
    New pages can be added without changing the menus that open the screen.

Description:
    BaseSettingsPage is the abstract State of the settings screen.
    Its handle_event method returns a PageAction for every pygame event.
    Pages run on the main thread, like all drawing and input.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from enum import Enum, auto

import pygame


class PageAction(Enum):
    STAY = auto()
    BACK = auto()
    OPEN_KEYS = auto()


class BaseSettingsPage(ABC):
    window: pygame.Rect

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> PageAction:
        """React to one event and say where to go next."""

    @abstractmethod
    def draw(self, screen: pygame.Surface) -> None:
        """Draw the whole page."""
