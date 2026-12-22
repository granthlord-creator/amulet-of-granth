"""
Classes or Structs:
    None

Purpose:
    This module tests the key bindings used while playing.
    Modifier combinations such as Ctrl with S must win over plain movement keys.
    Enter must mean stairs while alive and continue on the end screen.

Description:
    Tests call KeyMapper.map with pygame key codes and modifier flags.
    Results are compared by their InputAction and direction.
    No window is needed because only constants from pygame are used.
"""

from __future__ import annotations

import pygame

from aog.input.input_action import InputAction
from aog.input.key_mapper import KeyMapper


def test_movement_and_modifiers():
    keys = KeyMapper()
    assert keys.map(pygame.K_s, 0, False).direction == (0, 1)
    assert keys.map(pygame.K_s, pygame.KMOD_CTRL, False).action is InputAction.SAVE
    assert keys.map(pygame.K_PERIOD, pygame.KMOD_SHIFT, False).action is InputAction.STAIRS
    assert keys.map(pygame.K_PERIOD, 0, False).action is InputAction.WAIT
    assert keys.map(pygame.K_i, 0, False).action is InputAction.OPEN_BAG
    assert keys.map(pygame.K_c, 0, False).direction == (1, 1)


def test_enter_depends_on_the_run_being_over():
    keys = KeyMapper()
    assert keys.map(pygame.K_RETURN, 0, False).action is InputAction.STAIRS
    assert keys.map(pygame.K_RETURN, 0, True).action is InputAction.CONFIRM
    assert keys.map(pygame.K_1, 0, False).slot == 0
    assert keys.map(pygame.K_3, 0, False).slot == 2
