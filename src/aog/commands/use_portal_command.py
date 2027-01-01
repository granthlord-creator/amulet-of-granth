"""
Classes or Structs:
    UsePortalCommand: Steps through the portal underfoot.

Purpose:
    This module lets the hero visit a place outside the order of the floors and come back.
    It costs as much time as the stairs, and nobody follows.
    The same command works on both sides of a portal.

Description:
    UsePortalCommand is a Command that swaps the floor and puts the hero on the portal's other
    end.
    Gods don't judge the floor, because the hero hasn't finished with it, but running away still
    counts.
    The FloorChangedEvent never calls it a first visit, so a portal gives no Sands.
"""

from __future__ import annotations

from aog.commands.base_command import BaseCommand, Record
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.world import World
from aog.events.floor_changed_event import FloorChangedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.faith.constants import FLEE, PORTAL
from aog.systems.faith.foe_watch import FoeWatch
from aog.systems.game_rules import GameRules


class UsePortalCommand(BaseCommand):
    advances_world = False

    def to_record(self) -> Record:
        return ["portal"]

    def deed(self, world: World, rules: GameRules) -> str:
        return FLEE if FoeWatch.after(world) else ""

    def _apply(self, world: World, rules: GameRules, events: list[BaseEvent]) -> int | None:
        here, origin = world.player.position.point, world.floor
        target = world.portals.get(here)
        if target is None or BossRules.fighting(world):
            return None
        cost = rules.stats.move_time(world.player)
        world.time += cost
        rules.faith.step_out(world, events)
        rules.floors.enter(world, target, arrival=self._other_end(world, target, origin))
        rules.faith.hall.enter(world, events)
        events.append(FloorChangedEvent(world.floor, False))
        events.append(StatusAppliedEvent(world.hero.eid, PORTAL, 0))
        return cost

    @staticmethod
    def _other_end(world: World, target: int, origin: int) -> Point | None:
        """The portal on the other side that leads back here, if that side exists already."""
        state = world.floors.get(target)
        ends = state.portals.items() if state is not None else ()
        return next((spot for spot, leads in ends if leads == origin), None)
