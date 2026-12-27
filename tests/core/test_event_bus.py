"""
Classes or Structs:
    None

Purpose:
    This module tests the EventBus that decouples game rules from feedback.
    Handlers must receive only the event types they subscribed to.
    Events posted from worker threads must wait until the main thread drains them.

Description:
    Tests subscribe plain functions and publish real game events.
    Closing a Subscription must stop further deliveries.
    Thread-safe publishing is checked from a real background thread.
"""

from __future__ import annotations

import threading

from aog.core.event_bus import EventBus
from aog.events.entity_died_event import EntityDiedEvent
from aog.events.game_saved_event import GameSavedEvent


def test_handlers_get_only_their_event_type():
    bus, seen = EventBus(), []
    subscription = bus.subscribe(EntityDiedEvent, seen.append)
    bus.publish_all([EntityDiedEvent(3), GameSavedEvent()])
    assert seen == [EntityDiedEvent(3)]
    subscription.close()
    bus.publish(EntityDiedEvent(4))
    assert seen == [EntityDiedEvent(3)]


def test_threadsafe_events_wait_for_the_main_thread():
    bus, seen = EventBus(), []
    bus.subscribe(GameSavedEvent, seen.append)
    worker = threading.Thread(target=bus.publish_threadsafe, args=(GameSavedEvent(),))
    worker.start()
    worker.join()
    assert seen == []
    assert bus.drain_pending() == 1
    assert seen == [GameSavedEvent()]
