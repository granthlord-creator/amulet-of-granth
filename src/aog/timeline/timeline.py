"""
Classes or Structs:
    Timeline: The run's command history, Sands of Time and rewind logic.

Purpose:
    This module owns the live world and every command executed on it.
    Rewinding a turn costs one Sand of Time, a scarce resource kept outside the world so it never
    refunds itself.
    Sands refill the first time each floor is reached, and race traits can bend these rules.

Description:
    Timeline attaches a WorldMemento to every timed command and keeps only the newest hundred,
    since old snapshots slow a long run down.
    Rewind finds the last timed command, asks it to undo, and drops it with any free commands after
    it.
    A revision counter grows on every change so cached peeks and other views know when they are
    stale.
"""

from __future__ import annotations

from collections import deque

from aog.commands.base_command import BaseCommand
from aog.content import modifier_keys as mk
from aog.content.character_choice import CharacterChoice
from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.floor_changed_event import FloorChangedEvent
from aog.systems.game_rules import GameRules
from aog.systems.traits.modifiers import Modifiers
from aog.timeline.future_preview import FuturePreview
from aog.timeline.future_simulator import FutureSimulator
from aog.timeline.world_memento import WorldMemento

MAX_SNAPSHOTS = 100


class Timeline:
    def __init__(self, rules: GameRules, world: World, choice: CharacterChoice) -> None:
        self._rules = rules
        self.world = world
        self.seed = world.seed
        self.choice = choice
        self.history: list[BaseCommand] = []
        self._undoable: deque[BaseCommand] = deque()
        self.revision = 0
        self.rewinds = 0
        self.sand = self.refill_sand

    @property
    def class_key(self) -> str:
        return self.choice.class_key

    @property
    def rules(self) -> GameRules:
        return self._rules

    @property
    def max_sand(self) -> int:
        return self._rules.stats.derive(self.world.player).max_sand

    @property
    def refill_sand(self) -> int:
        penalty = self._mods().get(mk.SAND_REFILL_PENALTY)
        return max(0, self.max_sand - penalty)

    @property
    def peek_turns(self) -> int:
        return self.sand + self._mods().get(mk.PEEK_BONUS)

    def _mods(self) -> Modifiers:
        return self._rules.modifiers.of(self.world.player)

    def _is_free_rewind(self, number: int) -> bool:
        every = self._mods().get(mk.FREE_REWIND_EVERY)
        return every > 0 and number % every == 0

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
        self._undoable.append(command)
        if len(self._undoable) > MAX_SNAPSHOTS:
            self._undoable.popleft().forget()
        if any(isinstance(e, FloorChangedEvent) and e.first_visit for e in events):
            self.sand = self.refill_sand
        self.sand = min(self.sand, self.max_sand)
        self.revision += 1
        return events

    def undoable_turns(self) -> int:
        """How many past turns still have a snapshot to return to."""
        return len(self._undoable)

    def can_rewind(self) -> bool:
        if not self._undoable:
            return False
        return self.sand > 0 or self._is_free_rewind(self.rewinds + 1)

    def rewind(self, turns: int = 1) -> bool:
        if not self.can_rewind():
            return False
        cost = 0
        count = 0
        while count < min(turns, self.undoable_turns()):
            free = self._is_free_rewind(self.rewinds + count + 1)
            if not free and cost >= self.sand:
                break
            cost += 0 if free else 1
            count += 1
        for _ in range(count):
            oldest = self._undoable.pop()
        self.world = oldest.undo()
        while self.history.pop() is not oldest:
            pass
        self.sand -= cost
        self.rewinds += count
        self.revision += 1
        return True

    def peek(self, turns: int | None = None) -> FuturePreview:
        """Synchronous future simulation; the interface uses PeekService instead."""
        count = self.sand if turns is None else turns
        return FutureSimulator(self._rules).simulate(self.world.clone(), count, self.revision)
