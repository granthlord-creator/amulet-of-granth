"""
Classes or Structs:
    FieldMode: Default input mode for walking, fighting and using powers on the map.

Purpose:
    This module handles every key and click while the player is out on the map.
    Any key stops auto-explore and any key or click cancels a clicked path.
    Holding R keeps rewinding and holding Tab keeps peeking.

Description:
    FieldMode is a concrete State that asks KeyMapper what a key means.
    It calls the PlayerController for actions and the injected save callback for Ctrl with S.
    It returns PlayOutcome values for quitting and for leaving the death or victory screen.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.commands.move_command import MoveCommand
from aog.commands.wait_command import WaitCommand
from aog.input.constants import PEEK_KEYS, REWIND_HOLD_DELAY, REWIND_KEY
from aog.input.input_action import InputAction
from aog.input.key_mapper import KeyMapper, MappedKey
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController

SAVED_BANNER_TIME = 1.2


class FieldMode(BasePlayMode):
    def __init__(
        self,
        controller: PlayerController,
        keys: KeyMapper,
        click: Callable[[tuple[int, int]], None],
        save: Callable[[], None],
    ) -> None:
        self._c = controller
        self._keys = keys
        self._click = click
        self._save = save

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        c = self._c
        if event.type == pygame.KEYDOWN:
            c.autopilot.path.clear()
            if c.autopilot.exploring:
                c.autopilot.exploring = False
                if event.key == pygame.K_o:
                    return None
            world = c.world
            run_over = not world.player.alive or world.won
            return self._on_key(self._keys.map(event.key, event.mod, run_over))
        if event.type == pygame.KEYUP:
            if event.key == REWIND_KEY:
                c.rewind_held = False
            elif event.key in PEEK_KEYS:
                c.peek_held = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            c.autopilot.exploring = False
            self._click(event.pos)
        return None

    def _on_key(self, key: MappedKey) -> PlayOutcome | None:
        c, action = self._c, key.action
        if action is InputAction.QUIT:
            if c.show_help:
                c.show_help = False
                return None
            return PlayOutcome.QUIT
        if action is InputAction.HELP:
            c.show_help = not c.show_help
        elif action is InputAction.SAVE:
            self._save()
            c.session.banner.show("Game saved", SAVED_BANNER_TIME)
        elif action is InputAction.CONFIRM:
            return PlayOutcome.FINISHED
        elif action is InputAction.OPEN_BAG:
            c.inventory_open = True
        elif action is InputAction.OPEN_SPELLBOOK:
            c.spellbook_open = True
        elif action is InputAction.STAIRS:
            c.take_stairs()
        elif action is InputAction.REWIND:
            c.rewind()
            c.rewind_held, c.rewind_timer = True, REWIND_HOLD_DELAY
        elif action is InputAction.PEEK:
            c.peek_held = True
        else:
            self._on_play_key(key)
        return None

    def _on_play_key(self, key: MappedKey) -> None:
        c, action = self._c, key.action
        if action is InputAction.ABILITY:
            c.use_ability_slot(key.slot)
        elif action is InputAction.PICK_UP:
            c.pick_up()
        elif action is InputAction.EXPLORE:
            c.autopilot.toggle_explore()
        elif action is InputAction.AUTO_ATTACK:
            c.auto_attack()
        elif action is InputAction.WAIT:
            c.act(WaitCommand())
        elif action is InputAction.MOVE:
            c.act(MoveCommand(*key.direction))
