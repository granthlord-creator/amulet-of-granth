"""
Classes or Structs:
    None

Purpose:
    This module lists the few keys that never change.
    Menus and cards must work even when the player has moved every other key.
    Hold timings for rewinding are tuned here too.

Description:
    CONFIRM_KEYS and MENU_CONFIRM_KEYS accept a choice, and PERK_KEYS picks a card by number.
    ARROW_STEPS moves through windows where letters have another use.
    REWIND_HOLD_DELAY and REWIND_REPEAT set how fast holding R keeps rewinding.
"""

from __future__ import annotations

import pygame

CONFIRM_KEYS = frozenset({pygame.K_RETURN, pygame.K_KP_ENTER})
MENU_CONFIRM_KEYS = frozenset({pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER})
PERK_KEYS = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3, pygame.K_5: 4}
ARROW_STEPS = {
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_KP8: (0, -1),
    pygame.K_KP2: (0, 1),
    pygame.K_KP4: (-1, 0),
    pygame.K_KP6: (1, 0),
}
REWIND_HOLD_DELAY = 0.35
REWIND_REPEAT = 0.09
