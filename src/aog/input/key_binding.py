"""
Classes or Structs:
    KeyBinding: One game action the player can put on a key, with its default keys.

Purpose:
    This module lists everything in the game that a key can do.
    The settings screen, the help window and the key mapper all read the same list.
    A new action added here appears in all of them at once.

Description:
    BINDINGS holds one frozen KeyBinding per action, in the order the settings show them.
    The first default key is the main one, and the others are extras such as the numpad.
    RESERVED_KEYS keep their meaning, and KeyChord adds Shift to a key.
"""

from __future__ import annotations

from dataclasses import dataclass

import pygame

from aog.input.input_action import InputAction
from aog.input.key_chord import KeyChord

HOTBAR_KEYS = 8


@dataclass(frozen=True, slots=True)
class KeyBinding:
    name: str
    label: str
    action: InputAction
    keys: tuple[int, ...]
    direction: tuple[int, int] = (0, 0)
    slot: int = -1


def _move(name: str, label: str, x: int, y: int, *keys: int) -> KeyBinding:
    return KeyBinding(f"move_{name}", f"Move {label}", InputAction.MOVE, keys, (x, y))


BINDINGS: tuple[KeyBinding, ...] = (
    _move("up", "up", 0, -1, pygame.K_w, pygame.K_UP, pygame.K_KP8, pygame.K_k),
    _move("left", "left", -1, 0, pygame.K_a, pygame.K_LEFT, pygame.K_KP4, pygame.K_h),
    _move("down", "down", 0, 1, pygame.K_s, pygame.K_DOWN, pygame.K_KP2, pygame.K_j),
    _move("right", "right", 1, 0, pygame.K_d, pygame.K_RIGHT, pygame.K_KP6, pygame.K_l),
    _move("up_left", "up-left", -1, -1, pygame.K_q, pygame.K_KP7, pygame.K_y),
    _move("up_right", "up-right", 1, -1, pygame.K_e, pygame.K_KP9, pygame.K_u),
    _move("down_left", "down-left", -1, 1, pygame.K_z, pygame.K_KP1, pygame.K_b),
    _move("down_right", "down-right", 1, 1, pygame.K_c, pygame.K_KP3, pygame.K_n),
    KeyBinding("attack", "Attack nearest", InputAction.AUTO_ATTACK, (pygame.K_SPACE,)),
    KeyBinding("weapon", "Use weapon", InputAction.WEAPON, (pygame.K_f,)),
    KeyBinding("wait", "Wait one turn", InputAction.WAIT, (pygame.K_PERIOD, pygame.K_KP5)),
    KeyBinding("rest", "Rest", InputAction.REST, (pygame.K_t,)),
    KeyBinding("explore", "Explore", InputAction.EXPLORE, (pygame.K_o,)),
    KeyBinding("pick_up", "Pick up", InputAction.PICK_UP, (pygame.K_g, pygame.K_COMMA)),
    KeyBinding(
        "stairs", "Stairs", InputAction.STAIRS, (pygame.K_RETURN, pygame.K_KP_ENTER)
    ),
    KeyBinding("labels", "Name items", InputAction.LABELS, (pygame.K_LALT, pygame.K_RALT)),
    KeyBinding("look", "Look around", InputAction.LOOK, (pygame.K_x,)),
    KeyBinding("rewind", "Rewind", InputAction.REWIND, (pygame.K_r,)),
    KeyBinding("peek", "Foresee", InputAction.PEEK, (pygame.K_TAB,)),
    KeyBinding("bag", "Character and bag", InputAction.OPEN_BAG, (pygame.K_i,)),
    KeyBinding("drink", "Drink", InputAction.DRINK, (KeyChord.shift(pygame.K_q),)),
    KeyBinding("read", "Read", InputAction.READ, (KeyChord.shift(pygame.K_r),)),
    KeyBinding("wear", "Wear or wield", InputAction.WEAR, (KeyChord.shift(pygame.K_w),)),
    KeyBinding("drop", "Drop", InputAction.DROP, (KeyChord.shift(pygame.K_d),)),
    KeyBinding("spellbook", "Spellbook", InputAction.OPEN_SPELLBOOK, (pygame.K_m,)),
    KeyBinding("map", "Large map", InputAction.OPEN_MAP, (pygame.K_v,)),
    KeyBinding(
        "travel", "Travel", InputAction.OPEN_TRAVEL, (KeyChord.shift(pygame.K_v),)
    ),
    KeyBinding("help", "Help", InputAction.HELP, (pygame.K_F1, pygame.K_SLASH)),
    *(
        KeyBinding(
            f"slot_{number}",
            f"Hotbar {number}",
            InputAction.ABILITY,
            (pygame.K_0 + number,),
            slot=number - 1,
        )
        for number in range(1, HOTBAR_KEYS + 1)
    ),
)
RESERVED_KEYS = frozenset(
    {
        pygame.K_ESCAPE,
        pygame.K_F12,
        pygame.K_LCTRL,
        pygame.K_RCTRL,
        pygame.K_LSHIFT,
        pygame.K_RSHIFT,
        pygame.K_LGUI,
        pygame.K_RGUI,
        pygame.K_CAPSLOCK,
        pygame.K_NUMLOCKCLEAR,
    }
)
