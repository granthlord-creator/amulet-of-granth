"""
Classes or Structs:
    TimeSystem: Advances world time after a player action and lets monsters act.

Purpose:
    This module runs the energy-based turn system that makes speed matter.
    Every action costs time, and monsters bank that time and act whenever they can afford it.
    A fast rogue can step in, stab and step out while a slow Hunter is still winding up.

Description:
    TimeSystem adds the action's cost to world time and runs a StatusSystem tick per hundred units.
    Unaware monsters wake when they see the player within the race-adjusted notice range.
    Time is spent in small slices so monsters and projectiles take turns, unless debug AI is frozen.
"""

from __future__ import annotations

from aog.ai.base_monster_ai import BaseMonsterAi
from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.game_won_event import GameWonEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.systems.constants import AWARE_RANGE, MIN_NOTICE_RANGE
from aog.systems.fov_system import FovSystem
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.status_system import StatusSystem
from aog.systems.zones.zone_system import ZoneSystem

TIME_SLICE = TICK // 4


class TimeSystem:
    def __init__(
        self,
        stats: StatsSystem,
        status: StatusSystem,
        ai: BaseMonsterAi,
        fov: FovSystem,
        projectiles: ProjectileSystem,
        zones: ZoneSystem,
    ) -> None:
        self._stats = stats
        self._status = status
        self._ai = ai
        self._fov = fov
        self._projectiles = projectiles
        self._zones = zones

    def advance(self, world: World, cost: int, events: list[BaseEvent]) -> None:
        player = world.player
        world.time += cost
        self._fov.update(world)
        world.tick_accumulator += cost
        while world.tick_accumulator >= TICK and player.alive:
            world.tick_accumulator -= TICK
            self._status.tick(world, events)
            if player.alive:
                self._zones.tick(world, events)
        remaining = cost
        while remaining > 0 and player.alive:
            step = min(TIME_SLICE, remaining)
            remaining -= step
            self._projectiles.advance(world, step, events)
            self._run_monsters(world, step, events)
        self._check_victory(world, events)

    def _run_monsters(self, world: World, step: int, events: list[BaseEvent]) -> None:
        """Give every monster a slice of time, interleaved with flying projectiles."""
        player = world.player
        if world.debug is not None and world.debug.frozen_ai:
            return
        for monster in world.monsters():
            if not player.alive:
                break
            monster.energy.energy += step
            if not monster.awareness.aware and not self._try_notice(world, monster, events):
                continue
            if "frozen" in monster.status.buffs:
                monster.energy.energy = min(monster.energy.energy, 0)
                continue
            self._spend_energy(world, monster, events)

    def _try_notice(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        player = world.player
        position = monster.position
        if world.is_visible(position.x, position.y) and position.distance_to(
            player.position
        ) <= self._notice_range(player):
            monster.awareness.notice(player.position.point)
            events.append(MonsterNoticedEvent(monster.eid))
            return True
        monster.energy.energy = min(monster.energy.energy, self._stats.move_time(monster))
        return False

    def _notice_range(self, player: Entity) -> int:
        if "hidden" in player.status.buffs:
            return 1
        bonus = self._stats.modifiers.of(player).get(mk.NOTICE_RANGE)
        return max(MIN_NOTICE_RANGE, AWARE_RANGE + bonus)

    def _spend_energy(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        player = world.player
        while player.alive and monster.alive:
            adjacent = monster.position.distance_to(player.position) <= 1
            need = self._stats.attack_time(monster) if adjacent else self._stats.move_time(monster)
            if monster.energy.energy < need:
                break
            monster.energy.energy -= need
            self._ai.act(world, monster, events)

    @staticmethod
    def _check_victory(world: World, events: list[BaseEvent]) -> None:
        if (
            world.player.alive
            and world.floor == world.content.last_floor
            and not world.monsters()
            and not world.won
        ):
            world.won = True
            events.append(GameWonEvent())
            world.log("The Ashen Halls fall silent. You have conquered all 10 floors!")
