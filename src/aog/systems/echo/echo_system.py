"""
Classes or Structs:
    EchoSystem: Runs the life of the Echo, from its release until its end.

Purpose:
    This module turns the turns a player rewound into a ghost that fights beside them.
    What the ghost does depends on the class, so this module only decides when it acts.
    It also makes sure that every Echo ends exactly once, whether it fades or falls.

Description:
    TimeSystem calls act before each slice of time, and settle and spend after it.
    The rules of the class are Strategies from ClassEchoRegistry, called at fixed moments.
    Everything is remembered in EchoState, so rewind, peek and saves handle it for free.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.faith.constants import SHAWL_PCT
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.echo_state import ECHO_EID, EchoState
from aog.ecs.echo_turn import EchoTurn
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.echo_appeared_event import EchoAppearedEvent
from aog.events.echo_faded_event import EchoFadedEvent
from aog.systems.echo.echo_replayer import EchoReplayer
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho
from aog.systems.echo.kinds.class_echo_registry import ClassEchoRegistry
from aog.systems.echo.kinds.echo_toolkit import EchoToolkit
from aog.systems.targeting.target_preview import TargetPreview


class EchoSystem:
    def __init__(self, kit: EchoToolkit) -> None:
        self._stats = kit.stats
        self._kinds = ClassEchoRegistry(kit)

    def kind_of(self, world: World) -> BaseClassEcho:
        """The Echo rules of the hero's class."""
        progression = world.hero.progression
        return self._kinds.of(progression.class_key if progression is not None else "")

    def preview(self, world: World, player: object, key: str, tile: Point) -> TargetPreview:
        """TargetingProviderProtocol: what sending the waiting Echo to this tile would mean."""
        return self.kind_of(world).look(world, tile)

    def summon(self, world: World, turns: tuple[EchoTurn, ...]) -> None:
        """Put a fresh Echo into the world, replacing any older one."""
        old, kind = world.echo, self.kind_of(world)
        if old is not None:
            self._kinds.of(old.kind).dismiss(world, old)
        body = EchoReplayer.body(turns[0])
        body.health.hp = self._stats.max_hp(body)
        world.echo = EchoState(body, turns, world.visible, kind=kind.key, aim=world.echo_aim)
        world.echo_aim = None
        kind.release(world, world.echo)

    def act(self, world: World, events: list[BaseEvent]) -> None:
        """Let the Echo do everything that is due by now."""
        self.settle(world, events)
        echo = world.echo
        if echo is None or not echo.active:
            return
        kind = self._kinds.of(echo.kind)
        while echo.active and echo.wait <= 0 and not kind.finished(echo):
            if not echo.started:
                self._announce(world, echo, kind, events)
            echo.wait += kind.turn(world, echo, events)
        self.follow(world, events)

    @staticmethod
    def _announce(
        world: World, echo: EchoState, kind: BaseClassEcho, events: list[BaseEvent]
    ) -> None:
        echo.started = True
        events.append(EchoAppearedEvent(echo.body.eid, len(echo.turns)))
        world.log(kind.greeting(world, echo))
        kind.begin(world, echo, events)

    def follow(self, world: World, events: list[BaseEvent]) -> None:
        """Keep up what depends on where everybody stands, and end an Echo that was broken."""
        echo = world.echo
        if echo is None or not echo.started or echo.over:
            return
        self._remember(world, echo, events)
        if echo.active:
            self._kinds.of(echo.kind).follow(world, echo, events)

    @staticmethod
    def _remember(world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        """Note every enemy that has hit the Echo."""
        for event in events:
            struck = isinstance(event, AttackHitEvent) and event.defender == ECHO_EID
            if struck and event.attacker not in echo.hitters:
                echo.hitters.append(event.attacker)

    def settle(self, world: World, events: list[BaseEvent]) -> None:
        """Give an Echo that was cut down its last moment."""
        echo = world.echo
        if echo is None or echo.active or echo.over or not world.hero.alive:
            return
        self._remember(world, echo, events)
        self._finish(world, echo, events, fell=True)

    def spend(self, world: World, time_units: int, events: list[BaseEvent]) -> None:
        """Let time pass for the Echo, which fades once its last turn is over."""
        echo = world.echo
        if echo is None or not world.hero.alive:
            return
        kind = self._kinds.of(echo.kind)
        if echo.encore > 0:
            echo.encore -= time_units
            if echo.encore <= 0:
                kind.encore(world, echo, events)
        self.settle(world, events)
        if not echo.active:
            return
        echo.wait -= time_units
        if echo.wait <= 0 and echo.started and kind.finished(echo):
            echo.body.alive = False
            events.append(EchoFadedEvent(echo.body.eid))
            world.log(kind.farewell)
            self._finish(world, echo, events, fell=False)

    def _finish(
        self, world: World, echo: EchoState, events: list[BaseEvent], fell: bool
    ) -> None:
        kind = self._kinds.of(echo.kind)
        echo.over = True
        kind.end(world, echo, events, fell)
        kind.dismiss(world, echo)
        if not fell:
            self._mend(world, echo.body.health.hp, events)

    def _mend(self, world: World, left: int, events: list[BaseEvent]) -> None:
        """A Mended Shawl gives the hero what is left of the Echo's health."""
        hero = world.hero
        if not self._stats.modifiers.of(hero).has(mk.MENDED_SHAWL):
            return
        most = self._stats.max_hp(hero)
        healed = min(left, most * SHAWL_PCT // 100, most - hero.health.hp)
        if healed > 0:
            hero.health.hp += healed
            events.append(EntityHealedEvent(hero.eid, healed))
            world.log(f"Your shawl keeps {healed} health of your Echo.")
