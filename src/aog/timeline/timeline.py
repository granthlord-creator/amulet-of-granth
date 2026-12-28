"""
Classes or Structs:
    Timeline: The run's command history, Sands of Time and rewind logic.

Purpose:
    This module owns the live world and every command executed on it.
    Rewinding a turn or resting costs a Sand of Time, which is kept outside the world so a rewind
    never refunds itself.
    Sands refill the first time each floor is reached, and race traits can bend these rules.

Description:
    Timeline attaches a WorldMemento to every timed command and keeps only the newest hundred,
    since old snapshots slow a long run down.
    Rewound turns are recorded by EchoRecorder, and the next timed command releases them as an Echo.
    The journal keeps every command and rewind for saving, and a revision counter marks stale views.
"""

from __future__ import annotations

from collections import deque

from aog.commands.base_command import BaseCommand, Record
from aog.content import modifier_keys as mk
from aog.content.character_choice import CharacterChoice
from aog.core.base_event import BaseEvent
from aog.ecs.echo_turn import EchoTurn
from aog.ecs.world import World
from aog.events.floor_changed_event import FloorChangedEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.game_rules import GameRules
from aog.systems.traits.modifiers import Modifiers
from aog.timeline.checkpoint import Checkpoint
from aog.timeline.echo_recorder import EchoRecorder
from aog.timeline.future_preview import FuturePreview
from aog.timeline.future_simulator import FutureSimulator
from aog.timeline.world_memento import WorldMemento

MAX_SNAPSHOTS = 100
REWIND_TAG = "rewind"


class Timeline:
    def __init__(self, rules: GameRules, world: World, choice: CharacterChoice) -> None:
        self._rules = rules
        self.world = world
        self.seed = world.seed
        self.choice = choice
        self.history: list[BaseCommand] = []
        self.journal: list[Record] = []
        self._undoable: deque[BaseCommand] = deque()
        self._mementos: deque[WorldMemento] = deque()
        self._recording: tuple[EchoTurn, ...] = ()
        self.revision = 0
        self.rewinds = 0
        self.owned_sand = self.refill_sand

    @classmethod
    def resume(
        cls,
        rules: GameRules,
        choice: CharacterChoice,
        start: Checkpoint,
        history: list[BaseCommand],
        journal: list[Record],
    ) -> Timeline:
        """A run that goes on from a checkpoint, with everything before it already told."""
        timeline = cls(rules, start.world, choice)
        timeline.history, timeline.journal = history, journal
        timeline._recording = start.recording
        return timeline

    def checkpoint(self) -> Checkpoint:
        """The oldest moment that can still be rewound to, as a copy that nothing changes."""
        if self._mementos:
            oldest = self._mementos[0]
            return Checkpoint(oldest.position, oldest.snapshot.clone(), oldest.recording)
        return Checkpoint(len(self.journal), self.world.clone(), self._recording)

    @property
    def sand(self) -> int:
        """Sands left to spend; those held by a living Sandthief on this floor are out of reach."""
        return max(0, self.owned_sand - self._held_sand())

    @sand.setter
    def sand(self, value: int) -> None:
        self.owned_sand = value + self._held_sand()

    def _held_sand(self) -> int:
        champions = (m.monster.champion for m in self.world.monsters() if m.monster is not None)
        return sum(champion.sand for champion in champions if champion is not None)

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
        if BossRules.fighting(self.world):
            return 0
        return self.sand + self._mods().get(mk.PEEK_BONUS)

    def _mods(self) -> Modifiers:
        return self._rules.modifiers.of(self.world.player)

    def _is_free_rewind(self, number: int) -> bool:
        every = self._mods().get(mk.FREE_REWIND_EVERY)
        return every > 0 and number % every == 0

    @property
    def records(self) -> list[list[str | int]]:
        """The commands that led to the present, without anything that was rewound."""
        return [command.to_record() for command in self.history]

    @property
    def echo_turns(self) -> int:
        """How many turns the Echo waiting for the player's next action would replay."""
        return len(EchoRecorder.playable(self._recording))

    def _release_echo(self, world: World) -> None:
        turns = EchoRecorder.playable(self._recording)
        if turns:
            self._rules.echoes.summon(world, turns)

    def step(self, command: BaseCommand, replaying: bool = False) -> list[BaseEvent] | None:
        """Run a command; a replayed save skips the price, because it stores the Sands itself."""
        if not replaying and command.sand_cost > self.sand:
            return None
        if not command.takes_time:
            events = command.execute(self.world, self._rules)
            if events is not None:
                self.history.append(command)
                self.journal.append(command.to_record())
                self.revision += 1
            return events
        in_fight = BossRules.fighting(self.world)
        old_echo = self.world.echo
        memento = WorldMemento.capture(self.world, len(self.journal), self._recording)
        self._release_echo(self.world)
        events = command.execute(self.world, self._rules)
        if events is None:
            self.world.echo = old_echo
            return None
        self._recording = ()
        command.remember(memento)
        self.history.append(command)
        self.journal.append(command.to_record())
        self._undoable.append(command)
        self._mementos.append(memento)
        if len(self._undoable) > MAX_SNAPSHOTS:
            self._undoable.popleft().forget()
            self._mementos.popleft()
        if in_fight or BossRules.fighting(self.world):
            self._seal()
        if any(isinstance(e, FloorChangedEvent) and e.first_visit for e in events):
            self.owned_sand = self.refill_sand
        self.owned_sand = min(self.owned_sand - command.sand_cost, self.max_sand)
        self.revision += 1
        return events

    def _seal(self) -> None:
        """A boss fight can't be taken back, and neither can anything before it."""
        while self._undoable:
            self._undoable.pop().forget()
        self._mementos.clear()

    def undoable_turns(self) -> int:
        """How many past turns still have a snapshot to return to."""
        return len(self._undoable)

    def can_rewind(self) -> bool:
        if not self._undoable:
            return False
        if not self.world.player.alive:
            return self.choice.sands_revive and self.sand > 0
        return self.sand > 0 or self._is_free_rewind(self.rewinds + 1)

    def rewind(self, turns: int = 1) -> bool:
        if not self.can_rewind():
            return False
        if not self.world.player.alive:
            self._revive()
            return True
        cost = 0
        count = 0
        while count < min(turns, self.undoable_turns()):
            free = self._is_free_rewind(self.rewinds + count + 1)
            if not free and cost >= self.sand:
                break
            cost += 0 if free else 1
            count += 1
        undone = list(self._undoable)[len(self._undoable) - count :]
        refund = sum(command.sand_cost for command in undone)
        self.undo_turns(count)
        self.owned_sand = min(self.max_sand, self.owned_sand - cost + refund)
        self.rewinds += count
        return True

    def _revive(self) -> None:
        """Undo a death: one turn back per Sand, and every Sand is spent."""
        turns = min(self.sand, self.undoable_turns())
        self.undo_turns(turns)
        self.sand = 0
        self.rewinds += turns

    def undo_turns(self, count: int) -> None:
        """Take back turns for free and record them for the Echo; loading a save uses this too."""
        for _ in range(min(count, self.undoable_turns())):
            command = self._undoable.pop()
            self._mementos.pop()
            before = command.undo()
            turn = EchoRecorder.record(command, before, self.world.time)
            self._recording = (turn, *self._recording)
            self.world = before
            self._quicken(before)
            while self.history.pop() is not command:
                pass
            self.journal.append([REWIND_TAG])
        self.revision += 1

    def _quicken(self, world: World) -> None:
        """A Chronari steps out of a rewind faster than the enemies do."""
        turns, buffs = self._mods().get(mk.REWIND_HASTE), world.player.status.buffs
        if turns:
            buffs["haste"] = max(turns, buffs.get("haste", 0))

    def future_world(self) -> World:
        """A copy of the world to look ahead in, with the waiting Echo already released."""
        world = self.world.clone()
        self._release_echo(world)
        return world

    def peek(self, turns: int | None = None) -> FuturePreview:
        """Synchronous future simulation; the interface uses PeekService instead."""
        count = self.sand if turns is None else turns
        return FutureSimulator(self._rules).simulate(self.future_world(), count, self.revision)
