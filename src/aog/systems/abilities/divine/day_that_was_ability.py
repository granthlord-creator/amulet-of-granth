"""
Classes or Structs:
    DayThatWasAbility: Gives the hero the health and the place of ten turns ago.

Purpose:
    This module is the last gift of Tamsin.
    Only the hero goes back, while everybody else stays as they are.
    It never works in boss fights, where it would undo the whole fight.

Description:
    DayThatWasAbility reads the days that GodTurns keeps in the FaithComponent.
    If somebody stands on the old tile, the nearest free one is taken.
    Health only ever goes up, because she wants to help.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.divine.base_last_gift import BaseLastGift
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import HELP, Fact
from aog.systems.faith import constants as c

REACH = 3


class DayThatWasAbility(BaseLastGift):
    key = c.DAY_THAT_WAS
    display_name = "The Day That Was"
    summary = "Your health and place of 10 turns ago."
    description = (
        "You are where you were 10 turns ago, with the health you had there. "
        "Everyone else stays as they are. Not in boss fights."
    )
    glyph = "DW"
    icon_color = (214, 180, 236)

    @staticmethod
    def _day(player: Entity) -> tuple[int, int, int] | None:
        return player.faith.days[0] if player.faith is not None and player.faith.days else None

    def facts(
        self, world: World, player: Entity, forecast: DamageForecast
    ) -> tuple[Fact, ...]:
        day = self._day(player)
        return (Fact("Health", str(max(day[0], player.health.hp)), HELP),) if day else ()

    def unavailable(self, world: World, player: Entity) -> str | None:
        if BossRules.fighting(world):
            return "Not in a boss fight"
        if self._day(player) is None:
            return "Nothing to go back to yet"
        return super().unavailable(world, player)

    @staticmethod
    def _landing(world: World, player: Entity, goal: Point) -> Point:
        """The old tile, or the nearest one that is free."""
        spots = [
            (x, y)
            for x in range(goal[0] - REACH, goal[0] + REACH + 1)
            for y in range(goal[1] - REACH, goal[1] + REACH + 1)
            if world.game_map.in_bounds(x, y)
            and world.game_map.walkable[x, y]
            and world.blocker_at(x, y) in (None, player)
        ]
        far = lambda p: (max(abs(p[0] - goal[0]), abs(p[1] - goal[1])), p)  # noqa: E731
        return min(spots, key=far, default=player.position.point)

    def _give(self, world: World, player: Entity, events: list[BaseEvent]) -> None:
        day, start = self._day(player), player.position.point
        assert day is not None
        player.health.hp = min(self._stats.max_hp(player), max(day[0], player.health.hp))
        events.append(StatusAppliedEvent(player.eid, c.DAY_THAT_WAS, 0))
        player.position.move_to(*self._landing(world, player, day[1:]))
        if player.position.point != start:
            events.append(EntityMovedEvent(player.eid, *start))
        world.log("You are where you were. Nobody else is. Tamsin waves.")
