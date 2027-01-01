"""
Classes or Structs:
    Timeline: The run's command history, Time Sands, Dream Sands and rewind logic.

Purpose:
    This module owns the live world and every command executed on it.
    A Time Sand buys a few turns of rewinding and a Dream Sand buys one rest, and both are kept
    outside the world so a rewind never refunds itself.
    Each floor gives new Sands only once, and a boss fight allows a single Time Sand.

Description:
    Timeline attaches a WorldMemento to every timed command and keeps only the newest hundred,
    since old snapshots slow a long run down.
    Rewound turns are recorded by EchoRecorder, and the next timed command releases them as an Echo.
    The journal keeps every command and rewind for saving, and a revision counter marks stale views.
"""

from __future__ import annotations

from collections import deque

from aog.commands.base_command import BaseCommand, Record
from aog.commands.buy_command import BuyCommand
from aog.commands.take_stairs_command import TakeStairsCommand
from aog.content import modifier_keys as mk
from aog.content.character_choice import CharacterChoice
from aog.core.base_event import BaseEvent
from aog.ecs.echo_turn import EchoTurn
from aog.ecs.world import World
from aog.events.floor_changed_event import FloorChangedEvent
from aog.events.time_sand_bought_event import TimeSandBoughtEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.faith.constants import TAMSIN
from aog.systems.game_rules import GameRules
from aog.systems.traits.modifiers import Modifiers
from aog.timeline.checkpoint import Checkpoint
from aog.timeline.echo_recorder import EchoRecorder
from aog.timeline.future_preview import FuturePreview
from aog.timeline.future_simulator import FutureSimulator
from aog.timeline.world_memento import WorldMemento

MAX_SNAPSHOTS = 100
TURNS_PER_SAND = 3
SANDS_PER_FLOOR = 2
FIRST_DREAMS = 1
MAX_DREAMS = 2
DREAMS_PER_FLOOR = 1
PEEK_TURNS = 3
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
        self.grains = 0
        self._in_boss_fight = BossRules.fighting(world)
        self.boss_sand_spent = False
        self.paid_floors = {world.floor}
        self.owned_sand = self.max_sand
        self.dreams = FIRST_DREAMS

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
        """Time Sands left to spend, without those that a Sandthief or an angry god holds."""
        return max(0, self.owned_sand - self._held_sand() - self._stuck_sand())

    @sand.setter
    def sand(self, value: int) -> None:
        self.owned_sand = value + self._held_sand() + self._stuck_sand()

    def _stuck_sand(self) -> int:
        """The Sand that an angry Tamsin keeps shut until the next floor."""
        faith = self.world.hero.faith
        return int(faith is not None and 0 < faith.stuck_floor and self.owned_sand > 0)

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
    def max_dreams(self) -> int:
        return MAX_DREAMS

    def _reach_floor(self) -> None:
        """Give the Sands of a new floor; rewinding the stairs never earns them again."""
        if self.world.floor in self.paid_floors:
            return
        self.paid_floors.add(self.world.floor)
        gain = SANDS_PER_FLOOR - self._mods().get(mk.SAND_REFILL_PENALTY)
        self.owned_sand = min(self.owned_sand + max(0, gain), self.max_sand)
        self._gain_dreams(DREAMS_PER_FLOOR)

    def _gain_dreams(self, count: int) -> None:
        self.dreams = min(self.dreams + count, self.max_dreams)

    @property
    def peek_turns(self) -> int:
        if BossRules.fighting(self.world):
            return 0
        return PEEK_TURNS + self._mods().get(mk.PEEK_BONUS)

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

    def _release_echo(self, world: World) -> bool:
        """Let the waiting Echo loose; False when none is waiting."""
        turns = EchoRecorder.playable(self._recording)
        if turns:
            self._rules.echoes.summon(world, turns)
        return bool(turns)

    def step(self, command: BaseCommand, replaying: bool = False) -> list[BaseEvent] | None:
        """Run a command; a replayed save skips the price, because it stores the Sands itself."""
        if not replaying and command.dream_cost > self.dreams:
            return None
        if not command.takes_time:
            sand = isinstance(command, BuyCommand) and command.wants_sand(self.world)
            if sand and not replaying and self.owned_sand >= self.max_sand:
                return None
            events = command.execute(self.world, self._rules)
            if events is not None:
                if any(isinstance(event, TimeSandBoughtEvent) for event in events):
                    self.owned_sand += 1
                    self._seal()
                self.history.append(command)
                self.journal.append(command.to_record())
                self.revision += 1
            return events
        if isinstance(command, TakeStairsCommand) and not replaying:
            command.sands_full = self._tamsin_counts()
        was_fighting = BossRules.fighting(self.world)
        memento = WorldMemento.capture(self.world, len(self.journal), self._recording)
        released = self._release_echo(self.world)
        events = command.execute(self.world, self._rules)
        if events is None:
            if released:
                self.world = memento.snapshot.clone()
            return None
        self._recording, self.grains = (), 0
        command.remember(memento)
        self.history.append(command)
        self.journal.append(command.to_record())
        self._undoable.append(command)
        self._mementos.append(memento)
        if len(self._undoable) > MAX_SNAPSHOTS:
            self._undoable.popleft().forget()
            self._mementos.popleft()
        fighting = BossRules.fighting(self.world)
        if {was_fighting, fighting} != {self._in_boss_fight}:
            self._seal()
            self._in_boss_fight, self.boss_sand_spent = fighting, False
        if any(isinstance(e, FloorChangedEvent) and e.first_visit for e in events):
            self._reach_floor()
        self.owned_sand = min(self.owned_sand, self.max_sand)
        self.dreams = max(0, self.dreams - command.dream_cost)
        self.revision += 1
        return events

    def _tamsin_counts(self) -> bool:
        """Whether Tamsin would find every Time Sand unused."""
        faith = self.world.hero.faith
        return faith is not None and faith.god == TAMSIN and self.owned_sand >= self.max_sand

    def _seal(self) -> None:
        """Boss fights and bought Sands are final, so no rewind crosses this moment."""
        while self._undoable:
            self._undoable.pop().forget()
        self._mementos.clear()

    def return_to(self, world: World) -> None:
        """Go back to a kept copy of the world with all Sands, as the practice floor does."""
        self._seal()
        self.world, self._recording, self.grains = world.clone(), (), 0
        self.owned_sand, self.dreams = self.max_sand, self.max_dreams
        self.revision += 1

    @property
    def revive_turns(self) -> int:
        """How far back a merciful death would go."""
        return min(self.sand * TURNS_PER_SAND, self.undoable_turns())

    def undoable_turns(self) -> int:
        """How many past turns still have a snapshot to return to."""
        return len(self._undoable)

    def can_rewind(self) -> bool:
        if not self._undoable:
            return False
        if not self.world.player.alive:
            fighting = BossRules.fighting(self.world)
            return self.choice.sands_revive and self.sand > 0 and not fighting
        return self.grains > 0 or self._can_open()

    def _can_open(self) -> bool:
        """Whether another Sand can be broken, once the last one has no turns left."""
        if self.boss_sand_spent:
            return False
        return self.sand > 0 or self._is_free_rewind(self.rewinds + 1)

    def _open(self) -> None:
        """Break a Time Sand, which holds a few turns to take back."""
        self.rewinds += 1
        if not self._is_free_rewind(self.rewinds):
            self.owned_sand -= 1
        self.grains = TURNS_PER_SAND

    def rewind(self, turns: int = 1) -> bool:
        if not self.can_rewind():
            return False
        if not self.world.player.alive:
            self._revive()
            return True
        for _ in range(turns):
            if not self.can_rewind():
                break
            if not self.grains:
                self._open()
            self.undo_turns(1)
            self.grains -= 1
        return True

    def _revive(self) -> None:
        """Undo a death: every Time Sand is spent, and each takes back its full share of turns."""
        sands = self.sand
        self.undo_turns(self.revive_turns)
        self.sand = 0
        self.rewinds += sands

    def undo_turns(self, count: int) -> None:
        """Take back turns for free and record them for the Echo; loading a save uses this too.

        A rest that never happened gives its Dream Sand back.
        """
        for _ in range(min(count, self.undoable_turns())):
            if BossRules.fighting(self.world):
                self.boss_sand_spent = True
            command = self._undoable.pop()
            self._mementos.pop()
            self._gain_dreams(command.dream_cost)
            before = command.undo()
            turn_end, first = self.world, not self._recording
            turn = EchoRecorder.record(command, before, turn_end)
            self._recording = (turn, *self._recording)
            self.world = before
            self._rules.faith.yesterdays.rewound(turn_end, before, first)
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
        count = self.peek_turns if turns is None else turns
        return FutureSimulator(self._rules).simulate(self.future_world(), count, self.revision)
