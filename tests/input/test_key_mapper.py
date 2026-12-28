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
from aog.input.key_chord import KeyChord
from aog.input.key_mapper import KeyMapper
from aog.ui.theme.key_labels import KeyLabels


def test_movement_and_modifiers():
    keys = KeyMapper()
    assert keys.map(pygame.K_s, 0, False).direction == (0, 1)
    assert keys.map(pygame.K_s, pygame.KMOD_CTRL, False).action is InputAction.SAVE
    assert keys.map(pygame.K_PERIOD, pygame.KMOD_SHIFT, False).action is InputAction.STAIRS
    assert keys.map(pygame.K_PERIOD, 0, False).action is InputAction.WAIT
    assert keys.map(pygame.K_i, 0, False).action is InputAction.OPEN_BAG
    assert keys.map(pygame.K_v, 0, False).action is InputAction.OPEN_MAP
    assert keys.map(pygame.K_c, 0, False).direction == (1, 1)


def test_enter_depends_on_the_run_being_over():
    keys = KeyMapper()
    assert keys.map(pygame.K_RETURN, 0, False).action is InputAction.STAIRS
    assert keys.map(pygame.K_RETURN, 0, True).action is InputAction.CONFIRM
    assert keys.map(pygame.K_1, 0, False).slot == 0
    assert keys.map(pygame.K_3, 0, False).slot == 2


def test_shift_reaches_the_second_row_of_the_hotbar():
    keys = KeyMapper()
    plain, shifted = keys.map(pygame.K_2, 0, False), keys.map(pygame.K_2, pygame.KMOD_LSHIFT, False)
    assert (plain.slot, plain.shifted) == (1, False)
    assert (shifted.action, shifted.slot, shifted.shifted) == (InputAction.ABILITY, 1, True)
    assert keys.map(pygame.K_2, pygame.KMOD_NUM | pygame.KMOD_CAPS, False).shifted is False
    keys.bindings.rebind("slot_2", pygame.K_x)
    assert keys.map(pygame.K_x, pygame.KMOD_RSHIFT, False).shifted


def test_moved_keys_change_their_meaning_but_fixed_keys_stay():
    keys = KeyMapper()
    keys.bindings.rebind("bag", pygame.K_p)
    assert keys.map(pygame.K_p, 0, False).action is InputAction.OPEN_BAG
    assert keys.map(pygame.K_i, 0, False).action is InputAction.NONE
    keys.bindings.rebind("explore", pygame.K_RETURN)
    assert keys.map(pygame.K_RETURN, 0, True).action is InputAction.CONFIRM
    assert keys.map(pygame.K_ESCAPE, 0, False).action is InputAction.QUIT


def test_shift_with_a_letter_is_a_key_of_its_own():
    keys = KeyMapper()
    assert keys.map(pygame.K_q, pygame.KMOD_LSHIFT, False).action is InputAction.DRINK
    assert keys.map(pygame.K_q, 0, False).direction == (-1, -1)
    assert keys.map(pygame.K_a, pygame.KMOD_LSHIFT, False).direction == (-1, 0)
    chord = KeyChord.shift(pygame.K_o)
    assert keys.bindings.free_for("drop", chord)
    keys.bindings.rebind("drop", chord)
    assert keys.map(pygame.K_o, pygame.KMOD_RSHIFT, False).action is InputAction.DROP
    assert keys.map(pygame.K_o, 0, False).action is InputAction.EXPLORE
    assert KeyLabels.of(chord) == "\u21e7O"


def test_shift_keys_never_break_the_hotbar_or_the_stairs():
    bindings = KeyMapper().bindings
    for name, key in (("drop", pygame.K_1), ("drop", pygame.K_PERIOD), ("slot_1", pygame.K_p)):
        assert not bindings.free_for(name, KeyChord.shift(key))
    assert not bindings.free_for("drop", KeyChord.shift(pygame.K_ESCAPE))


def test_new_actions_get_a_key_with_an_older_settings_file():
    bindings = KeyMapper().bindings
    old = bindings.to_record()
    del old["weapon"], old["look"]
    old["peek"] = [pygame.K_TAB, pygame.K_f]
    bindings.load(old)
    assert bindings.main("weapon") == pygame.K_f and bindings.main("look") == pygame.K_x
    assert bindings.of("peek") == (pygame.K_TAB,)


def test_shift_with_enter_restarts_only_when_the_run_is_over():
    keys, shift = KeyMapper(), pygame.KMOD_LSHIFT
    assert keys.map(pygame.K_RETURN, shift, True).action is InputAction.RESTART
    assert keys.map(pygame.K_RETURN, shift, False).action is not InputAction.RESTART
