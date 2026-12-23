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
    An Observer on ItemDroppedEvent remembers the places where the player left something.
"""

from __future__ import annotations

from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.commands.pick_up_command import PickUpCommand
from aog.core.event_bus import EventBus
from aog.core.types import Point
from aog.events.item_dropped_event import ItemDroppedEvent
from aog.events.item_picked_up_event import ItemPickedUpEvent
from aog.settings.game_settings import GameSettings
from aog.settings.pickup_group import PickupGroup
from aog.states.playing.game_session import GameSession
from aog.systems.projectiles.threat_forecast import ThreatForecast


class AutoPickup:
    def __init__(self, session: GameSession, bus: EventBus, settings: GameSettings) -> None:
        self._session = session
        self._settings = settings
        self._left_behind: set[tuple[int, Point]] = set()
        self.subscriptions = [
            bus.subscribe(ItemDroppedEvent, self.on_dropped),
            bus.subscribe(ItemPickedUpEvent, self.on_picked_up),
        ]

    def on_dropped(self, event: ItemDroppedEvent) -> None:
        world = self._session.world
        self._left_behind.add((world.floor, world.player.position.point))

    def on_picked_up(self, event: ItemPickedUpEvent) -> None:
        world = self._session.world
        self._left_behind.discard((world.floor, world.player.position.point))

    def on_arrival(self) -> None:
        if self._wanted():
            self._session.act(PickUpCommand())

    def _wanted(self) -> bool:
        world = self._session.world
        here = world.player.position.point
        key = world.floor_items.get(here)
        if key is None or (world.floor, here) in self._left_behind:
            return False
        kind = self._session.rules.content.item(key).kind
        if PickupGroup.of(kind) not in self._settings.pickup:
            return False
        return not AutoExploreStrategy.visible_monsters(world) and not ThreatForecast.hostile(
            world
        )
