"""
Classes or Structs:
    ArrowsFromTomorrow: The Ranger's Echo, which shoots several enemies at once and fades.

Purpose:
    This module makes a Ranger's rewind useful even when they never fired a shot.
    The Echo sends one homing arrow at each of several enemies, whatever was erased.
    It remembers where enemies were, so its arrows also find those around a corner.

Description:
    ArrowsFromTomorrow is a class Echo Strategy, and left counts its volleys.
    TomorrowTargets chooses the enemies, and RangedSystem looses an arrow at each.
    A buff on the Echo's body tells RangedHitResolver that these arrows never go wide.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.echo_scope import EchoScope
from aog.ecs.echo_state import EchoState
from aog.ecs.world import World
from aog.systems.echo.constants import (
    FULL_POWER,
    FULL_QUIVER,
    ONE_MARK_SHARE,
    QUIVER,
    TOMORROW,
)
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho
from aog.systems.echo.kinds.echo_bow import EchoBow
from aog.systems.echo.kinds.tomorrow_targets import TomorrowTargets


class ArrowsFromTomorrow(BaseClassEcho):
    key = "ranger"

    def _arrows(self, world: World) -> int:
        return FULL_QUIVER if self.mods(world).has(mk.FULL_QUIVER) else QUIVER

    def promise(self, world: World, turns: int) -> str:
        return f"Your Echo will fire {self._arrows(world)} homing arrows"

    def greeting(self, world: World, echo: EchoState) -> str:
        return "Your Echo draws its bow, and the arrows already know their way."

    def release(self, world: World, echo: EchoState) -> None:
        echo.left = 2 if self.mods(world).has(mk.SECOND_VOLLEY) else 1
        echo.body.echo_pct = FULL_POWER
        echo.body.status.buffs[TOMORROW] = 1
        EchoBow.string(echo.body, world.content)

    def finished(self, echo: EchoState) -> bool:
        return echo.left <= 0

    def turn(self, world: World, echo: EchoState, events: list[BaseEvent]) -> int:
        foes = TomorrowTargets.seen(world, echo)
        one_mark = self.mods(world).has(mk.ONE_MARK)
        arrows = self._arrows(world)
        targets = TomorrowTargets.toughest(foes)[:1] * arrows if one_mark else foes[:arrows]
        loosed = 0
        with EchoScope(world, echo) as state:
            for number, foe in enumerate(targets):
                share = ONE_MARK_SHARE if one_mark and number else 100
                loosed += self.kit.ranged.loose(world, state.body, foe, events, share)
        if not loosed:
            world.log("Your Echo finds nobody to shoot.")
        return self.stand(echo)
