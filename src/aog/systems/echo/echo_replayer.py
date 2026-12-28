"""
Classes or Structs:
    EchoReplayer: Puts the Echo back into a recorded turn and lets it act that turn out.

Purpose:
    This module is the part of every Echo that repeats what the player did.
    Most class Echoes use it for their ordinary turns and add their own trick on top.
    Keeping it apart from EchoSystem lets those classes call it whenever they like.

Description:
    Every replayed turn starts from the recorded place and gear, and only the Echo's health stays.
    Recorded cooldowns stand in for the real ones during a turn, so the player's are never touched.
    The recorded actor is copied first, because world snapshots share the recording.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.echo_scope import EchoScope
from aog.ecs.echo_state import ECHO_EID, EchoState
from aog.ecs.echo_turn import EchoTurn
from aog.ecs.entity import Entity
from aog.ecs.state_copier import StateCopier
from aog.ecs.world import World
from aog.systems.echo.echo_performer import EchoPerformer
from aog.systems.echo.echo_rules import ECHO_POWER_PCT
from aog.systems.fov_system import FovSystem
from aog.systems.stats_system import StatsSystem

ECHO_NAME = "Echo"


class EchoReplayer:
    def __init__(self, stats: StatsSystem, fov: FovSystem, performer: EchoPerformer) -> None:
        self._stats = stats
        self._fov = fov
        self._performer = performer

    @staticmethod
    def body(turn: EchoTurn, power: int = ECHO_POWER_PCT) -> Entity:
        """The player as recorded, made into a separate creature free of lingering harm."""
        body: Entity = StateCopier.copy(turn.actor)
        body.eid, body.name, body.is_echo, body.alive = ECHO_EID, ECHO_NAME, True, True
        body.echo_pct = power
        body.status.clear_poison()
        body.status.clear_bleed()
        body.status.dots.clear()
        return body

    def replay(
        self,
        world: World,
        echo: EchoState,
        turn: EchoTurn,
        events: list[BaseEvent],
        buffs: dict[str, int] | None = None,
    ) -> None:
        body = self.body(turn, echo.body.echo_pct)
        body.status.buffs.update(buffs or {})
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
