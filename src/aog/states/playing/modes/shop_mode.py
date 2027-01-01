"""
Classes or Structs:
    ShopMode: Input mode while the window of a merchant is open.

Purpose:
    This module lets the player choose and buy with keys or the mouse.
    A final purchase has to be confirmed once more, so nobody loses a rewind by accident.
    Everything else can be undone, so it needs no question.

Description:
    ShopMode is a concrete State of the playing screen's State pattern.
    It moves the choice of the ShopView and buys through the ShopVisit of the controller.
    It runs on the main thread and draws nothing itself.
"""

from __future__ import annotations

import pygame

from aog.audio.interface_sounds import InterfaceSounds
from aog.ecs.shop import Shop
from aog.input.constants import ARROW_STEPS, MENU_CONFIRM_KEYS
from aog.input.input_action import InputAction
from aog.input.key_bindings import KeyBindings
from aog.states.playing.modes.base_play_mode import BasePlayMode
from aog.states.playing.play_outcome import PlayOutcome
from aog.states.playing.player_controller import PlayerController
from aog.ui.shop.shop_view import WINDOW, ShopView


class ShopMode(BasePlayMode):
    window = WINDOW

    def __init__(
        self,
        controller: PlayerController,
        view: ShopView,
        sounds: InterfaceSounds,
        keys: KeyBindings,
    ) -> None:
        self._controller = controller
        self._visit = controller.shop
        self._view = view
        self._sounds = sounds
        self._keys = keys
        controller.shop.listeners.append(self._opened)

    def _shop(self) -> Shop | None:
        spot = self._visit.spot
        return self._controller.world.shops.get(spot) if spot is not None else None

    def _opened(self) -> None:
        shop = self._shop()
        if shop is not None:
            self._view.open(shop)

    def handle_event(self, event: pygame.event.Event) -> PlayOutcome | None:
        shop = self._shop()
        if shop is None:
            self._visit.close()
        elif event.type == pygame.KEYDOWN:
            self._on_key(event, shop)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            self._visit.close()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            row = self._view.row_at(event.pos, shop)
            if row is not None:
                self._view.choose(row)
                self._sounds.move()
            elif self._view.hits_button(event.pos):
                self._buy()
        return None

    def _on_key(self, event: pygame.event.Event, shop: Shop) -> None:
        binding = self._keys.find(event.key, getattr(event, "mod", 0))
        step = ARROW_STEPS.get(event.key)
        if step is None and binding is not None and binding.action is InputAction.MOVE:
            step = binding.direction
        if event.key == pygame.K_ESCAPE:
            self._visit.close()
        elif event.key in MENU_CONFIRM_KEYS:
            self._buy()
        elif step is not None and step[1]:
            self._view.walk(step[1], shop)
            self._sounds.move()

    def _buy(self) -> None:
        view, index = self._view, self._view.chosen
        if self._visit.refusal(index) is not None:
            self._sounds.deny()
        elif self._visit.is_final(index) and not view.sure:
            view.sure = True
            self._sounds.press()
        elif self._visit.buy(index):
            view.sure = False
