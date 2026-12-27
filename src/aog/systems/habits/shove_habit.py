"""
Classes or Structs:
    ShoveHabit: Pushes an enemy away and hurts whatever it crashes into.

Purpose:
    This module gives warhammers and light crossbows their push.
    An enemy that hits a wall is hurt again, and so is the friend it is thrown against.
    Trolls, Ogres and bosses are too heavy to move and only get slower.

Description:
    ShoveHabit is used by HabitStrike for blows and by the ranged hit resolver for bolts.
    The pushed enemy flies straight away from the given origin, one tile at a time.
    Crash damage is a share of the blow, so it ignores Defense and goes through CombatSystem.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.light_chains import LightChains
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.habits.constants import HEAVY_SLOW_TURNS
from aog.systems.stats_system import StatsSystem

DAZED = "dazed"


class ShoveHabit:
    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats

    def push(
        self,
        world: World,
        player: Entity,
        target: Entity,
        origin: Point,
        tiles: int,
        events: list[BaseEvent],
    ) -> bool:
        """Push the target away from the origin; True when something stopped it."""
        if not target.alive or tiles <= 0:
            return False
        if AbilityTargeting.is_heavy(world, target):
            buffs = target.status.buffs
            buffs["slowed"] = max(buffs.get("slowed", 0), HEAVY_SLOW_TURNS)
            events.append(StatusAppliedEvent(target.eid, "slowed", HEAVY_SLOW_TURNS))
            return False
        start, crashed = target.position.point, False
        for _ in range(tiles):
            ahead = self.ahead(target, origin)
            if LightChains.holds(world, target, ahead):
                break
            if not AbilityTargeting.is_free(world, ahead):
                crashed = True
                break
            target.position.move_to(*ahead)
        if target.position.point != start:
            events.append(EntityMovedEvent(target.eid, *start))
        return crashed

    @staticmethod
    def ahead(target: Entity, origin: Point) -> Point:
        """The next tile straight away from the origin."""
        (x, y), (ox, oy) = target.position.point, origin
        return x + (x > ox) - (x < ox), y + (y > oy) - (y < oy)

    def crash(
        self,
        world: World,
        player: Entity,
        target: Entity,
        origin: Point,
        harm: int,
        events: list[BaseEvent],
    ) -> Entity | None:
        """Hurt a pushed enemy and the one it was pushed into, which is returned."""
        other = self._other(world, target, origin)
        into = f"the {other.name}" if other is not None else "a wall"
        world.log(f"The {target.name} crashes into {into} for {harm}!")
        for victim in (target, other):
            if victim is not None and victim.alive:
                self._combat.raw_hit(world, player, victim, harm, events)
        return other

    def daze(self, target: Entity, events: list[BaseEvent]) -> None:
        """Take a turn from an enemy, but never twice in a row."""
        if not target.alive:
            return
        if DAZED in target.status.spent:
            target.status.spent.discard(DAZED)
            return
        target.status.spent.add(DAZED)
        StunRules.stun(self._stats, target, 1, events)

    def _other(self, world: World, target: Entity, origin: Point) -> Entity | None:
        found = world.blocker_at(*self.ahead(target, origin))
        return found if found is not None and found.monster is not None else None
