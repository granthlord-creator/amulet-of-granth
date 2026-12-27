"""
Classes or Structs:
    EchoSystem: Runs the life of the Echo, from its first replayed turn until it fades.

Purpose:
    This module turns the turns a player rewound into a ghost that fights beside them.
    The Echo lasts as many turns as were rewound and fades early if its health runs out.
    It replays at the original pace, so slow weapons stay slow for the Echo too.

Description:
    TimeSystem calls act before each slice of time and spend after it.
    Every replayed turn starts from the recorded place and gear, and only the Echo's health carries on.
    Recorded cooldowns stand in for the real ones during a turn, so the player's are never touched.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.echo_scope import EchoScope
from aog.ecs.echo_state import ECHO_EID, EchoState
from aog.ecs.echo_turn import EchoTurn
from aog.ecs.entity import Entity
from aog.ecs.state_copier import StateCopier
from aog.ecs.world import World
from aog.events.echo_appeared_event import EchoAppearedEvent
from aog.events.echo_faded_event import EchoFadedEvent
from aog.systems.echo.echo_performer import EchoPerformer
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem

ECHO_NAME = "Echo"


class EchoSystem:
    def __init__(self, stats: StatsSystem, fov: FovSystem, performer: EchoPerformer) -> None:
        self._stats = stats
        self._fov = fov
        self._performer = performer

    def summon(self, world: World, turns: tuple[EchoTurn, ...]) -> None:
        """Put a fresh Echo into the world, replacing any older one."""
        body = self._body(turns[0])
        body.health.hp = self._stats.max_hp(body)
        world.echo = EchoState(body, turns, world.visible)

    def act(self, world: World, events: list[BaseEvent]) -> None:
        """Replay every recorded turn that is due by now."""
        echo = world.echo
        while (
            echo is not None
            and echo.active
            and echo.wait <= 0
            and echo.next_turn < len(echo.turns)
        ):
            turn = echo.turns[echo.next_turn]
            if echo.next_turn == 0:
                self._announce(world, echo, events)
            echo.next_turn += 1
            echo.wait += turn.cost
            self._replay(world, echo, turn, events)

    @staticmethod
    def spend(world: World, time_units: int, events: list[BaseEvent]) -> None:
        """Let time pass for the Echo, which fades once its last turn is over."""
        echo = world.echo
        if echo is None or not echo.active:
            return
        echo.wait -= time_units
        if echo.finished:
            echo.body.alive = False
            events.append(EchoFadedEvent(echo.body.eid))
            world.log("Your Echo fades.")

    @staticmethod
    def _announce(world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        count = len(echo.turns)
        events.append(EchoAppearedEvent(echo.body.eid, count))
        world.log(f"Your Echo relives {count} turn{'s' * (count > 1)}.")

    def _replay(
        self, world: World, echo: EchoState, turn: EchoTurn, events: list[BaseEvent]
    ) -> None:
        body = self._body(turn)
        body.health.hp = min(echo.body.health.hp, self._stats.max_hp(body))
        echo.body = body
        real = world.cooldowns, world.floor_counters
        world.cooldowns, world.floor_counters = dict(turn.cooldowns), dict(turn.counters)
        try:
            with EchoScope(world, echo):
                self._fov.update(world)
                self._performer.perform(world, turn, events)
                self._fov.update(world)
        finally:
            world.cooldowns, world.floor_counters = real

    @staticmethod
    def _body(turn: EchoTurn) -> Entity:
        """The player as recorded, made into a separate creature free of lingering harm."""
        body: Entity = StateCopier.copy(turn.actor)
        body.eid, body.name, body.is_echo, body.alive = ECHO_EID, ECHO_NAME, True, True
        body.status.clear_poison()
        body.status.clear_bleed()
        body.status.dots.clear()
        return body
