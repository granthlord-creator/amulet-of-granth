"""
Classes or Structs:
    Voyage: A trip to a place on any known floor, walked faster than the eye can follow.

Purpose:
    This module brings the hero to another floor with one click.
    It really walks the way, so the trip costs time and every danger on it is real.
    The moment a new enemy comes into view it stops there and says so.

Description:
    Voyage plans one floor at a time with the TravelPlanner and walks it with the AutoPilot.
    Every step and staircase is an ordinary command, so a trip can be rewound and saved.
    It spends at most BUDGET seconds of a frame, so even the longest trip never freezes the game.
"""

from __future__ import annotations

from collections.abc import Callable
from time import perf_counter

from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.commands.base_command import BaseCommand
from aog.commands.take_stairs_command import TakeStairsCommand
from aog.commands.use_portal_command import UsePortalCommand
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.states.playing.auto_pilot import AutoPilot
from aog.states.playing.game_session import GameSession
from aog.states.playing.travel_planner import TravelPlanner
from aog.systems.travel_rules import TravelRules
from aog.ui.travel.known_floor import KnownPlace

BUDGET = 0.1
HALT_TIME = 3.0


class Voyage:
    def __init__(
        self, session: GameSession, autopilot: AutoPilot, planner: TravelPlanner
    ) -> None:
        self._session = session
        self._autopilot = autopilot
        self._planner = planner
        self._goal: KnownPlace | None = None
        self._leg: Point | None = None
        self._in_view: set[int] = set()
        self.origin: tuple[int, Point] | None = None
        self.halt_listeners: list[Callable[[], None]] = []

    @property
    def passing(self) -> bool:
        """Whether the hero is only passing through the current floor."""
        return self._goal is not None and self._goal.floor != self._session.world.floor

    def begin(self, goal: KnownPlace) -> None:
        world = self._session.world
        if goal.floor != world.floor:
            self.origin = world.floor, world.player.position.point
        self._autopilot.reset()
        self._goal, self._leg = goal, None
        self._in_view = self._eids(self._visible())

    def cancel(self) -> None:
        """The player does something else."""
        if self._goal is not None:
            stranded = self.passing
            self._goal = self._leg = None
            self._autopilot.path.clear()
            if stranded:
                self._tell_halted()

    def update(self) -> None:
        end = perf_counter() + BUDGET
        while self._goal is not None and perf_counter() < end:
            self._advance(self._goal)

    def _advance(self, goal: KnownPlace) -> None:
        world = self._session.world
        if world.choice_waiting or not world.player.alive:
            self.cancel()
        elif self._autopilot.path:
            self._autopilot.stride()
            self._watch()
        elif self._leg is not None and world.player.position.point != self._leg:
            self._halt()
        elif world.floor == goal.floor:
            self._finish(goal)
        else:
            self._change_floor(goal)

    def _finish(self, goal: KnownPlace) -> None:
        """Walk from the stairs to the place itself, if there is one."""
        if goal.spot is None or goal.spot == self._session.world.player.position.point:
            self._goal = self._leg = None
        else:
            self._walk(goal.spot)

    def _change_floor(self, goal: KnownPlace) -> None:
        world = self._session.world
        game_map = world.game_map
        if world.in_temple:
            self._leave(next(iter(world.portals)), UsePortalCommand())
            return
        stairs = game_map.stairs_down if goal.floor > world.floor else game_map.stairs_up
        self._leave(stairs, TakeStairsCommand())

    def _leave(self, exit_spot: Point | None, command: BaseCommand) -> None:
        """Walk to the way out, and take it once the hero stands on it."""
        world = self._session.world
        if exit_spot is None or world.player.position.point != exit_spot:
            self._walk(exit_spot)
            return
        refused = TravelRules.refusal(world) is not None
        if refused or not self._session.act(command):
            self._halt()
            return
        self._leg, self._in_view = None, set()
        self._watch()

    def _walk(self, spot: Point | None) -> None:
        path = self._planner.path_to(spot) if spot is not None else []
        if path:
            self._leg = spot
            self._autopilot.walk(path)
        else:
            self._halt()

    def _watch(self) -> None:
        """Stop for everybody who was not in view a step ago."""
        visible = self._visible()
        new = [monster for monster in visible if monster.eid not in self._in_view]
        self._in_view = self._eids(visible)
        if new:
            self._halt(new[0].name)

    def _halt(self, name: str = "") -> None:
        content, floor = self._session.world.content, self._session.world.floor
        place = content.place_name(floor)
        text = f"{name} spotted on {place}!" if name else f"Your trip ends on {place}"
        self._session.banner.show(text, HALT_TIME)
        self.cancel()

    def _tell_halted(self) -> None:
        for listener in self.halt_listeners:
            listener()

    def _visible(self) -> list[Entity]:
        return AutoExploreStrategy.visible_monsters(self._session.world)

    @staticmethod
    def _eids(monsters: list[Entity]) -> set[int]:
        return {monster.eid for monster in monsters}
