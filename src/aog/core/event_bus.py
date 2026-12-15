"""
Classes or Structs:
    Subscription: Handle returned by subscribe that can cancel the subscription.
    EventBus: Observer hub that routes published events to their subscribers.

Purpose:
    This module decouples the systems that cause things from the ones that react to them.
    Combat code can report a hit without knowing about particles, banners or sound.
    It also gives worker threads a safe way to hand events to the main thread.

Description:
    EventBus implements the Observer pattern with handler lists keyed by event class.
    The publish method runs handlers at once on the main thread, while publish_threadsafe queues the
    event.
    The main loop calls drain_pending once per frame to deliver queued events in order.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import TypeVar

from aog.concurrency.result_queue import ResultQueue
from aog.core.base_event import BaseEvent

logger = logging.getLogger(__name__)

E = TypeVar("E", bound=BaseEvent)
Handler = Callable[[BaseEvent], None]


class Subscription:
    """Cancels one handler registration when closed."""

    def __init__(self, bus: EventBus, event_type: type[BaseEvent], handler: Handler) -> None:
        self._bus = bus
        self._event_type = event_type
        self._handler = handler

    def close(self) -> None:
        self._bus.unsubscribe(self._event_type, self._handler)


class EventBus:
    """Routes events to handlers registered for their exact class."""

    def __init__(self) -> None:
        self._handlers: dict[type[BaseEvent], list[Handler]] = {}
        self._pending: ResultQueue[BaseEvent] = ResultQueue()

    def subscribe(self, event_type: type[E], handler: Callable[[E], None]) -> Subscription:
        self._handlers.setdefault(event_type, []).append(handler)  # type: ignore[arg-type]
        return Subscription(self, event_type, handler)  # type: ignore[arg-type]

    def unsubscribe(self, event_type: type[BaseEvent], handler: Handler) -> None:
        handlers = self._handlers.get(event_type, [])
        if handler in handlers:
            handlers.remove(handler)

    def publish(self, event: BaseEvent) -> None:
        for handler in list(self._handlers.get(type(event), ())):
            handler(event)

    def publish_all(self, events: list[BaseEvent]) -> None:
        for event in events:
            self.publish(event)

    def publish_threadsafe(self, event: BaseEvent) -> None:
        self._pending.put(event)

    def drain_pending(self, max_items: int = 64) -> int:
        events = self._pending.drain(max_items)
        for event in events:
            self.publish(event)
        return len(events)
