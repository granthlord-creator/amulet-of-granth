"""
Classes or Structs:
    AutoPickup: Picks up chosen kinds of items when the player walks onto them.

Purpose:
    This module saves a key press for every potion and arrow on the way.
    Picking up still costs its normal turn, so it never happens while an enemy or shot is near.
    Things the player dropped on purpose stay where they are.

Description:
    AutoPickup is called by the GameSession after every step onto a new tile.
    It issues an ordinary PickUpCommand, so rewind and saved runs stay exact.
    LootInterest tells it which items were dropped on purpose or are known to be harmful.
"""

from __future__ import annotations

from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.commands.pick_up_command import PickUpCommand
from aog.settings.game_settings import GameSettings
from aog.settings.pickup_group import PickupGroup
from aog.states.playing.game_session import GameSession
from aog.systems.projectiles.threat_forecast import ThreatForecast


class AutoPickup:
    def __init__(self, session: GameSession, settings: GameSettings) -> None:
        self._session = session
        self._settings = settings

    def on_arrival(self) -> None:
        if self._wanted():
            self._session.act(PickUpCommand())

    def _wanted(self) -> bool:
        world = self._session.world
        here = world.player.position.point
        key = world.floor_items.get(here)
        if key is None or here in self._session.rules.interest.unwanted(world):
            return False
        kind = self._session.rules.content.item(key).kind
        if PickupGroup.of(kind) not in self._settings.pickup:
            return False
        return not AutoExploreStrategy.visible_monsters(world) and not ThreatForecast.hostile(
            world
        )
