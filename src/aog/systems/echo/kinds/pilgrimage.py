"""
Classes or Structs:
    Pilgrimage: The Paladin's Echo, which carries Holy Ground back to where the rewind began.

Purpose:
    This module gives a rewinding Paladin a second Holy Ground that walks into the fight.
    Nothing can hurt the Echo, and enemies ignore it, so it always arrives.
    Every talent for Holy Ground works on it, which makes the class's best ability better.

Description:
    Pilgrimage is a class Echo Strategy that takes one step each turn and then kneels.
    The goal is the last recorded place of the hero, and spent remembers the arrival.
    PilgrimGround moves the zone, and WayMaker clears the path for those who learned it.
"""

from __future__ import annotations

from dataclasses import replace

from aog.ai.path_finder import PathFinder
from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.core.types import Point
from aog.ecs.echo_scope import EchoScope
from aog.ecs.echo_state import EchoState
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.echo_burst_event import EchoBurstEvent
from aog.events.echo_deed_event import EchoDeedEvent
from aog.systems.crafts.constants import HOLY_COLOR
from aog.systems.crafts.holy_ground_rules import REACH
from aog.systems.crafts.pilgrim_ground import FADING, PilgrimGround
from aog.systems.echo.constants import ALMS_PCT, END_BURNS, LONG_ROAD_TURNS, ROAD_TURNS
from aog.systems.echo.kinds.base_class_echo import BaseClassEcho
from aog.systems.echo.kinds.way_maker import WayMaker


class Pilgrimage(BaseClassEcho):
    key = "paladin"
    farewell = "Your Echo rises and fades."

    def promise(self, world: World, turns: int) -> str:
        if self.kit.oath.is_broken(world, world.hero):
            return "Your oath is broken, so your Echo brings no light"
        return "Your Echo will carry Holy Ground to where you were"

    def greeting(self, world: World, echo: EchoState) -> str:
        if self.kit.oath.is_broken(world, world.hero):
            return "Your oath is broken. Your Echo walks without light."
        return "Your Echo sets out, and Holy Ground walks with it."

    def release(self, world: World, echo: EchoState) -> None:
        """Aim for the place where the rewind began; a long way always leaves time to arrive."""
        echo.untouchable, echo.aim = True, echo.turns[-1].end
        echo.span = LONG_ROAD_TURNS if self.mods(world).has(mk.LONG_ROAD) else ROAD_TURNS
        echo.left = max(echo.span, len(self._way(world, echo, echo.aim)) + 1)

    def finished(self, echo: EchoState) -> bool:
        return echo.left <= 0

    def begin(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        PilgrimGround.banish(world)
        if not self.kit.oath.is_broken(world, world.hero):
            here = echo.body.position.point
            kit = self.kit
            PilgrimGround.lay(world, kit.stats, kit.zones, here, echo.left + 1, events)

    def turn(self, world: World, echo: EchoState, events: list[BaseEvent]) -> int:
        step = self._step(world, echo)
        if step is not None:
            self._walk(world, echo, step, events)
        if not echo.spent and not self._way(world, echo, echo.aim):
            echo.spent = True
            self._arrive(world, echo, events)
        zone = PilgrimGround.of(world)
        if zone is not None:
            self._give_alms(world, zone, events)
        self.stand(echo)
        if zone is not None:
            self._age(world, echo, zone)
        return TICK

    @staticmethod
    def _way(world: World, echo: EchoState, goal: Point | None) -> list[Point]:
        """The steps that are left; the Echo walks through everyone in its path."""
        here = echo.body.position.point
        if goal is None or goal == here:
            return []
        return PathFinder.path(world.game_map.walkable, here, goal)

    def _step(self, world: World, echo: EchoState) -> Point | None:
        if not echo.spent:
            return next(iter(self._way(world, echo, echo.aim)), None)
        hero = world.hero.position
        if not self.mods(world).has(mk.CRUSADE) or hero.distance_to(echo.body.position) <= 1:
            return None
        return next(iter(self._way(world, echo, hero.point)), None)

    def _walk(
        self, world: World, echo: EchoState, step: Point, events: list[BaseEvent]
    ) -> None:
        zone, here = PilgrimGround.of(world), echo.body.position.point
        if zone is not None:
            PilgrimGround.carry(world, zone, step, events)
        if self.mods(world).has(mk.MAKE_WAY):
            WayMaker.clear(world, self.kit.stats, here, step, events)
        with EchoScope(world, echo):
            self.kit.steps.move(world, step, events)

    def _arrive(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        here, zone = echo.body.position.point, PilgrimGround.of(world)
        if zone is None:
            return
        world.log("Your Echo kneels.")
        events.append(EchoDeedEvent(self.key, here))
        if not self.mods(world).has(mk.JOURNEYS_END):
            return
        world.log("Light bursts from the ground!")
        events.append(EchoBurstEvent(*here, int(zone.data[REACH]), HOLY_COLOR, self.key))
        effect = self.kit.zones.effects.get(zone.effect_key)
        blaze = replace(zone, power=zone.power * END_BURNS)
        for victim in self.kit.zones.victims(world, zone):
            if effect is not None and victim.alive:
                effect.on_tick(world, blaze, victim, events)

    def _give_alms(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        hero, mods = world.hero, self.mods(world)
        if not mods.has(mk.ALMS) or not zone.covers(hero.position.point):
            return
        power = max(0, 100 + mods.get(mk.HEALING_PCT))
        amount = self.kit.stats.max_hp(hero) * ALMS_PCT * power // 10000
        self.kit.combat.heal(hero, max(1, amount), events)

    @staticmethod
    def _age(world: World, echo: EchoState, zone: GroundZone) -> None:
        """A Sanctuary only stops burning once its time is over, as long as the hero stays."""
        if echo.left <= 0 and echo.spent and PilgrimGround.lasts(zone):
            if PilgrimGround.under(world, world.hero):
                echo.left = 1
                zone.power = 0 if zone.data.get(FADING) else zone.power
                zone.data[FADING] = 1
        # The end of the turn still takes one away, after the ground has burned.
        zone.turns_left = echo.left + 1

    def follow(self, world: World, echo: EchoState, events: list[BaseEvent]) -> None:
        zone = PilgrimGround.of(world)
        if zone is None or zone.power > 0 or PilgrimGround.under(world, world.hero):
            return
        echo.left = 0
        PilgrimGround.banish(world)
        world.log("You leave the blessed ground, and its light goes out.")

    def dismiss(self, world: World, echo: EchoState) -> None:
        """An Echo that faded leaves its ground to burn once more at the end of this turn."""
        if not echo.over:
            PilgrimGround.banish(world)
