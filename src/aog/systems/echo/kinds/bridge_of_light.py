"""
Classes or Structs:
    BridgeOfLight: The Paladin's Echo, which is tied to the Paladin by a beam of Holy Ground.

Purpose:
    This module turns two copies of a Paladin into one weapon.
    Enemies between the two burn at double strength, and the beam moves when either of them does.
    Where the Paladin stands therefore matters as much as what the Echo repeats.

Description:
    BridgeOfLight is a class Echo Strategy that lays one GroundZone owned by the hero.
    The follow hook stretches it again in every slice of time through LightBridge.
    Pillar keeps the Echo standing for some turns after it has repeated everything.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.echo_state import EchoState
from aog.ecs.world import World
from aog.events.echo_deed_event import EchoDeedEvent
from aog.systems.crafts.constants import HOLY_BURN_PCT, HOLY_COLOR
from aog.systems.crafts.light_bridge import TOLL, WIDE, LightBridge
from aog.systems.echo.constants import BRIDGE_STRENGTH, LIGHT_BRIDGE, STAND_TURNS
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho


class BridgeOfLight(BaseClassEcho):
    key = "paladin"

    def release(self, world: World, echo: EchoState) -> None:
        if self.mods(world).has(mk.PILLAR):
            echo.left = STAND_TURNS

    def begin(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        hero, mods = world.hero, self.mods(world)
        LightBridge.banish(world)
        burn = max(1, self.kit.stats.max_hp(hero) * HOLY_BURN_PCT // 100)
        data: dict[str, int | str] = {
            WIDE: int(mods.has(mk.WIDE_BRIDGE)),
            TOLL: int(mods.has(mk.TOLL)),
        }
        self.kit.zones.create(
            world,
            hero,
            LIGHT_BRIDGE,
            (hero.position.point,),
            2,
            events,
            power=burn * BRIDGE_STRENGTH,
            color=HOLY_COLOR,
            data=data,
        )
        for end in (hero, echo.body):
            events.append(EchoDeedEvent(self.key, end.position.point))
        world.log("A beam of light joins you and your Echo.")

    def turn(self, world: World, echo: EchoState, events: list[BaseEvent]) -> int:
        return self.stand(echo) if echo.replayed else self.relive(world, echo, events)

    def follow(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        zone = LightBridge.of(world)
        if zone is not None:
            ends = world.hero.position.point, echo.body.position.point
            LightBridge.stretch(world, zone, *ends)

    def dismiss(self, world: World, echo: EchoState) -> None:
        LightBridge.banish(world)
