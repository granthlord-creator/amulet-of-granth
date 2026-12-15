"""
Classes or Structs:
    Timeline: The run's command history, Sands of Time and rewind logic.

Purpose:
    This module owns the live world and every command executed on it.
    Rewinding a turn costs one Sand of Time, a scarce resource kept outside the world so it never
    refunds itself.
    Sands refill to the maximum the first time each floor is reached.

Description:
    Timeline captures a WorldMemento before every timed command and attaches it to the command.
    Rewind finds the last timed command, asks it to undo, and drops it with any free commands after
    it.
    A revision counter grows on every change so cached peeks and other views know when they are
    stale.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.floor_changed_event import FloorChangedEvent
from aog.systems.game_rules import GameRules
from aog.timeline.future_preview import FuturePreview
from aog.timeline.future_simulator import FutureSimulator
from aog.timeline.world_memento import WorldMemento


class Timeline:
    def __init__(self, rules: GameRules, world: World, class_key: str) -> None:
        self._rules = rules
        self.world = world
        self.seed = world.seed
        self.class_key = class_key
        self.history: list[BaseCommand] = []
        self.revision = 0
        self.sand = self.max_sand

    @property
    def rules(self) -> GameRules:
        return self._rules

    @property
    def max_sand(self) -> int:
        return self._rules.stats.derive(self.world.player).max_sand

    @property
    def records(self) -> list[list[str | int]]:
        return [command.to_record() for command in self.history]

    def step(self, command: BaseCommand) -> list[BaseEvent] | None:
        if not command.takes_time:
            events = command.execute(self.world, self._rules)
            if events is not None:
                self.history.append(command)
                self.revision += 1
            return events
        memento = WorldMemento.capture(self.world)
        events = command.execute(self.world, self._rules)
        if events is None:
            return None
        command.remember(memento)
        self.history.append(command)
        if any(isinstance(e, FloorChangedEvent) and e.first_visit for e in events):
            self.sand = self.max_sand
        self.sand = min(self.sand, self.max_sand)
        self.revision += 1
        return events

    def timed_turns(self) -> int:
        return sum(1 for command in self.history if command.takes_time)

    def can_rewind(self) -> bool:
        return self.sand > 0 and self.timed_turns() > 0

    def rewind(self, turns: int = 1) -> bool:
        if not self.can_rewind():
            return False
        turns = min(turns, self.timed_turns(), self.sand)
        timed = [i for i, command in enumerate(self.history) if command.takes_time]
        index = timed[-turns]
        self.world = self.history[index].undo()
        del self.history[index:]
        self.sand -= turns
        self.revision += 1
        return True

    def peek(self, turns: int | None = None) -> FuturePreview:
        """Synchronous future simulation; the interface uses PeekService instead."""
        count = self.sand if turns is None else turns
        return FutureSimulator(self._rules).simulate(self.world.clone(), count, self.revision)
