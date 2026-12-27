"""
Classes or Structs:
    HabitStrike: One normal melee attack with everything the weapon in hand adds to it.

Purpose:
    This module makes every melee weapon feel different.
    Axes swing wide, spears reach through, maces break armour and warhammers push.
    Abilities strike through CombatSystem instead, so they keep their own rules.

Description:
    HabitStrike is a Facade over CombatSystem and the small habit rules, used by MoveCommand.
    It looks for everybody in reach first, strikes the target and then lets the habits follow.
    Every extra hit is a real attack or a share of the damage that was really dealt.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.combat_system import CombatSystem
from aog.systems.constants import BLEED_MAX_STACKS
from aog.systems.derived_stats import DerivedStats
from aog.systems.habits.blow_habits import BlowHabits
from aog.systems.habits.constants import SPEAR_REACH, TWIST_BLEED, TWIST_TURNS, VAULTING
from aog.systems.habits.fist_habits import FistHabits
from aog.systems.habits.mace_habit import MaceHabit
from aog.systems.habits.shove_habit import ShoveHabit
from aog.systems.stats_system import StatsSystem


class HabitStrike:
    def __init__(self, combat: CombatSystem, stats: StatsSystem) -> None:
        self._combat = combat
        self._stats = stats
        self._shoves = ShoveHabit(combat, stats)

    def in_reach(self, world: World, player: Entity, step: Point) -> Entity | None:
        """The enemy a spear strikes in this direction although it stands a tile away."""
        if not self._combat.traits(player).has(mk.LONG_THRUST):
            return None
        (x, y), (dx, dy) = player.position.point, step
        near, far = (x + dx, y + dy), (x + 2 * dx, y + 2 * dy)
        game_map = world.game_map
        if not game_map.in_bounds(*far) or not game_map.walkable[near]:
            return None
        foe = world.blocker_at(*far)
        return foe if foe is not None and foe.monster is not None and world.spotted(foe) else None

    def strike(
        self,
        world: World,
        player: Entity,
        target: Entity,
        events: list[BaseEvent],
        power: float = 1.0,
        riposte: bool = False,
    ) -> None:
        stats, here = self._stats.derive(player), player.position.point
        mods, spot, before = stats.mods, target.position.point, target.health.hp
        far = target.position.distance_to(player.position) >= SPEAR_REACH
        unseen = not target.awareness.aware
        beside = [] if far else self._beside(world, player, target, mods.get(mk.WIDE_SWING))
        behind = None if far else self._behind(world, player, target, mods.get(mk.LONG_THRUST))
        blow = power * BlowHabits.factor(player, target, stats, riposte)
        keen = mods.get(mk.RIPOSTE_CRIT) if riposte else 0
        dealt = self._combat.player_attack(
            world, player, target, events, multiplier=blow, keen=keen
        )
        self._follow(world, player, target, stats, dealt, unseen, events)
        FistHabits.count(player, target, stats)
        if far and mods.has(mk.VAULTING):
            player.status.buffs[VAULTING] = 1
        for foe, share in (*((m, mods.get(mk.WIDE_SWING)) for m in beside), behind or (None, 0)):
            if foe is not None and foe.alive:
                self._combat.player_attack(
                    world, player, foe, events, multiplier=power * share / 100
                )
        left = dealt - before if not target.alive else 0
        self._spill(world, player, spot, left * (100 + mods.get(mk.REAPING)) // 100, stats, events)
        assert player.position.point == here

    def _follow(
        self,
        world: World,
        player: Entity,
        target: Entity,
        stats: DerivedStats,
        dealt: int,
        unseen: bool,
        events: list[BaseEvent],
    ) -> None:
        """What the weapon does to an enemy that is still standing."""
        mods = stats.mods
        if not target.alive:
            return
        if unseen and mods.has(mk.TWISTING):
            status = target.status
            status.bleed = min(BLEED_MAX_STACKS, max(status.bleed, TWIST_BLEED))
            status.bleed_turns = max(status.bleed_turns, TWIST_TURNS)
            events.append(StatusAppliedEvent(target.eid, "bleed", status.bleed))
        MaceHabit.batter(self._stats, world, player, target, mods, events)
        origin = player.position.point
        if self._shoves.push(world, player, target, origin, mods.get(mk.SHOVE), events):
            harm = max(1, round(dealt * mods.get(mk.SHOVE_HARM) / 100))
            other = self._shoves.crash(world, player, target, origin, harm, events)
            if other is not None and mods.has(mk.TOPPLING):
                self._shoves.daze(target, events)
                self._shoves.daze(other, events)

    @staticmethod
    def _beside(world: World, player: Entity, target: Entity, share: int) -> list[Entity]:
        """Whoever stands next to both the hero and the target of a wide swing."""
        if not share:
            return []
        near = [
            m
            for m in world.monsters()
            if m is not target
            and m.position.distance_to(player.position) <= 1
            and m.position.distance_to(target.position) <= 1
        ]
        return sorted(near, key=lambda m: m.eid)

    @staticmethod
    def _behind(
        world: World, player: Entity, target: Entity, share: int
    ) -> tuple[Entity, int] | None:
        if not share:
            return None
        foe = world.blocker_at(*ShoveHabit.ahead(target, player.position.point))
        return (foe, share) if foe is not None and foe.monster is not None else None

    def _spill(
        self,
        world: World,
        player: Entity,
        spot: Point,
        left: int,
        stats: DerivedStats,
        events: list[BaseEvent],
    ) -> None:
        """Let the damage left over from a kill carry on to other enemies in reach."""
        for _ in range(stats.mods.get(mk.SPILL)):
            near = [m for m in world.monsters() if m.position.distance_to(player.position) <= 1]
            if left <= 0 or not near:
                return
            x, y = spot
            foe = min(
                near,
                key=lambda m: (max(abs(m.position.x - x), abs(m.position.y - y)), m.eid),
            )
            had = foe.health.hp
            world.log(f"The swing carries on into the {foe.name} for {left}!")
            self._combat.raw_hit(world, player, foe, left, events)
            if foe.alive:
                return
            left, spot = left - had, foe.position.point
