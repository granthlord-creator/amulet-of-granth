"""
Classes or Structs:
    BaseCommand: Abstract reversible player action that can be saved and replayed.

Purpose:
    This module defines the only way the player can change the world.
    Because every change is a command, a run is just a seed plus a list of commands.
    That makes saving, replaying, rewinding and peeking into the future possible.

Description:
    BaseCommand implements the Command pattern with execute, undo and to_record.
    Execute is a Template Method that refuses actions after death or victory, applies the command
    and advances time.
    Undo restores the snapshot the timeline attached before execution, and free commands need none.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

from aog.core.base_event import BaseEvent
from aog.commands.undo_snapshot_protocol import UndoSnapshotProtocol
from aog.ecs.world import World
from aog.systems.faith.borrowed_time import BorrowedTime
from aog.systems.game_rules import GameRules
from aog.systems.gear_traits.pace_traits import PaceTraits
from aog.systems.habits.focus_habit import FocusHabit
from aog.systems.habits.ward_off import WardOff
from aog.systems.ranged.skirmish_rules import SkirmishRules

Record = list[str | int]


class BaseCommand(ABC):
    takes_time: ClassVar[bool] = True
    advances_world: ClassVar[bool] = True
    dream_cost: ClassVar[int] = 0
    keeps_still: ClassVar[bool] = False
    keeps_running: ClassVar[bool] = False

    def __init__(self) -> None:
        self._memento: UndoSnapshotProtocol | None = None

    def execute(self, world: World, rules: GameRules) -> list[BaseEvent] | None:
        """Apply the command; None if invalid, in which case the world is untouched."""
        if not world.player.alive or world.won:
            return None
        events: list[BaseEvent] = []
        floor, start = world.floor, world.player.position.point
        deed = self.deed(world, rules)
        cost = self._apply(world, rules, events)
        if cost is None:
            return None
        if deed:
            rules.faith.ledger.judge(world, deed, floor, events)
        rules.thrown.settle(world, events)
        rules.gold.collect(world, events)
        if world.floor == floor and world.player.position.point != start:
            WardOff.hero_moved(world, start)
            rules.thicket.crossed(world, world.hero, start, events)
        rules.faith.redcaps.eat(world, events)
        cost = BorrowedTime.cost(world, cost)
        if self.takes_time:
            self._change_pace(world)
            moved = world.player.position.point != start
            mods = rules.modifiers.of(world.player)
            PaceTraits.settle(world.player, mods, moved)
            SkirmishRules.settle(world.player, mods, moved)
            FocusHabit.settle(world.player, mods, moved, self._is_magic(rules))
        if self.takes_time and self.advances_world:
            rules.time.advance(world, cost, events)
            FocusHabit.fade(world.player)
            self._finish(world, rules)
        if self.takes_time:
            rules.faith.settle(world, events)
        return events

    def deed(self, world: World, rules: GameRules) -> str:
        """What a god would call this command, known before it happens; empty for most."""
        return ""

    def warning(self, world: World, rules: GameRules) -> str:
        """The deed that the game should ask about before it happens."""
        return self.deed(world, rules)

    def _is_magic(self, rules: GameRules) -> bool:
        """Whether the command used magic, which spends the Focus of a staff."""
        return False

    def _change_pace(self, world: World) -> None:
        """Acting ends a Gargoyle's stillness, and anything but walking a Minotaur's run."""
        player = world.player
        if not self.keeps_still:
            player.status.buffs.pop("stone_stance", None)
        if not self.keeps_running and player.craft is not None:
            player.craft.stop_running()

    def _finish(self, world: World, rules: GameRules) -> None:
        """Hook that runs after the command's time has passed."""

    def remember(self, memento: UndoSnapshotProtocol) -> None:
        self._memento = memento

    def forget(self) -> None:
        """Drop the snapshot of a turn that is too old to rewind."""
        self._memento = None

    def undo(self) -> World:
        if self._memento is None:
            raise RuntimeError(f"{type(self).__name__} has no snapshot to undo to")
        return self._memento.restore()

    @abstractmethod
    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        """Change the world and return the time cost, or None if the command is invalid."""

    @abstractmethod
    def to_record(self) -> Record:
        """A JSON-friendly list that CommandFactory can turn back into this command."""
