"""
Classes or Structs:
    None

Purpose:
    This module lists every key binding of the game.
    Movement works with arrows, WASD with diagonals, the numpad and vi keys.
    Hold timings for rewinding are tuned here too.

Description:
    MOVE_KEYS maps pygame key codes to direction tuples.
    The other tables map key codes to InputAction names used by KeyMapper.
    REWIND_HOLD_DELAY and REWIND_REPEAT set how fast holding R keeps rewinding.
"""

from __future__ import annotations

import pygame

MOVE_KEYS: dict[int, tuple[int, int]] = {
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
    pygame.K_w: (0, -1),
    pygame.K_s: (0, 1),
    pygame.K_a: (-1, 0),
    pygame.K_d: (1, 0),
    pygame.K_q: (-1, -1),
    pygame.K_e: (1, -1),
    pygame.K_z: (-1, 1),
    pygame.K_c: (1, 1),
    pygame.K_KP8: (0, -1),
    pygame.K_KP2: (0, 1),
    pygame.K_KP4: (-1, 0),
    pygame.K_KP6: (1, 0),
    pygame.K_KP7: (-1, -1),
    pygame.K_KP9: (1, -1),
    pygame.K_KP1: (-1, 1),
    pygame.K_KP3: (1, 1),
    pygame.K_k: (0, -1),
    pygame.K_j: (0, 1),
    pygame.K_h: (-1, 0),
    pygame.K_l: (1, 0),
    pygame.K_y: (-1, -1),
    pygame.K_u: (1, -1),
    pygame.K_b: (-1, 1),
    pygame.K_n: (1, 1),
}
WAIT_KEYS = frozenset({pygame.K_PERIOD, pygame.K_KP5})
CONFIRM_KEYS = frozenset({pygame.K_RETURN, pygame.K_KP_ENTER})
MENU_CONFIRM_KEYS = frozenset({pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER})
HELP_KEYS = frozenset({pygame.K_F1, pygame.K_SLASH})
BAG_KEYS = frozenset({pygame.K_i, pygame.K_c})
SPELLBOOK_KEYS = frozenset({pygame.K_m})
PEEK_KEYS = frozenset({pygame.K_TAB, pygame.K_f})
REWIND_KEY = pygame.K_r
ABILITY_KEYS = {
    key: index
    for index, key in enumerate(
        (
            pygame.K_1,
            pygame.K_2,
            pygame.K_3,
            pygame.K_4,
            pygame.K_5,
            pygame.K_6,
            pygame.K_7,
            pygame.K_8,
            pygame.K_9,
            pygame.K_0,
        )
    )
}
PERK_KEYS = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2, pygame.K_4: 3}
REWIND_HOLD_DELAY = 0.35
REWIND_REPEAT = 0.09
