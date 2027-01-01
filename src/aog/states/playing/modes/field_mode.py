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
    It returns a PlayOutcome only when the death or victory screen is confirmed.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.commands.move_command import MoveCommand
from aog.commands.wait_command import WaitCommand
from aog.input.input_action import InputAction
from aog.input.key_mapper import KeyMapper, MappedKey
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.inventory.bag_prompt import BagPrompt

SAVED_BANNER_TIME = 1.2
PROMPTS = {
    InputAction.DRINK: BagPrompt.DRINK,
    InputAction.READ: BagPrompt.READ,
    InputAction.WEAR: BagPrompt.WEAR,
    InputAction.DROP: BagPrompt.DROP,
}


class FieldMode(BasePlayMode):
    def __init__(
        self,
        controller: PlayerController,
        keys: KeyMapper,
        click: Callable[[tuple[int, int]], None],
        save: Callable[[], object],
        ask: Callable[[BagPrompt, int], None] = lambda prompt, key: None,
    ) -> None:
        self._ask = ask
        self._c = controller
        self._keys = keys
        self._click = click
        self._save = save

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        c = self._c
        is_key = event.type in (pygame.KEYDOWN, pygame.KEYUP)
        held = self._keys.action(event.key) if is_key else InputAction.NONE
        if held is InputAction.LABELS:
            # Looking at the loot never interrupts a walk.
            c.labels_held = event.type == pygame.KEYDOWN
            return None
        if event.type == pygame.KEYDOWN:
            c.voyage.cancel()
            c.autopilot.path.clear()
            if c.autopilot.exploring:
                c.autopilot.exploring = False
                if held is InputAction.EXPLORE:
                    return None
            world = c.world
            run_over = not world.player.alive or world.won
            return self._on_key(self._keys.map(event.key, event.mod, run_over))
        if event.type == pygame.KEYUP:
            if held is InputAction.REWIND:
                c.hold_rewind(False)
            elif held is InputAction.PEEK:
                c.peek_held = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            c.voyage.cancel()
            c.autopilot.exploring = False
            self._click(event.pos)
        return None

    def _on_key(self, key: MappedKey) -> PlayOutcome | None:
        c, action = self._c, key.action
        if action is InputAction.QUIT:
            c.release_keys()
            c.paused = True
        elif action is InputAction.HELP:
            c.release_keys()
            c.show_help = True
        elif action is InputAction.SAVE:
            self._save()
            c.session.banner.show("Game saved", SAVED_BANNER_TIME)
        elif action is InputAction.CONFIRM:
            return PlayOutcome.FINISHED
        elif action is InputAction.RESTART:
            return PlayOutcome.RESTART
        elif action is InputAction.OPEN_BAG:
            c.release_keys()
            c.inventory_open = True
        elif action is InputAction.OPEN_SPELLBOOK:
            c.release_keys()
            c.spellbook_open = True
        elif action is InputAction.OPEN_MAP:
            c.open_map()
        elif action is InputAction.OPEN_TRAVEL:
            c.open_travel()
        elif action is InputAction.STAIRS:
            c.use_stairs()
        elif action is InputAction.REWIND:
            c.hold_rewind(True)
        elif action is InputAction.PEEK:
            c.peek_held = True
        else:
            self._on_play_key(key)
        return None

    def _on_play_key(self, key: MappedKey) -> None:
        c, action = self._c, key.action
        if action is InputAction.ABILITY:
            c.use_number(key.slot, key.shifted)
        elif action is InputAction.PICK_UP:
            c.pick_up()
        elif action is InputAction.EXPLORE:
            c.autopilot.toggle_explore()
        elif action is InputAction.AUTO_ATTACK:
            c.auto_attack()
        elif action is InputAction.WAIT:
            c.act(WaitCommand())
        elif action is InputAction.REST:
            c.rest()
        elif action is InputAction.WEAPON:
            c.use_weapon()
        elif action is InputAction.LOOK:
            c.look()
        elif action in PROMPTS:
            self._ask(PROMPTS[action], key.key)
        elif action is InputAction.MOVE:
            c.act(MoveCommand(*key.direction))
