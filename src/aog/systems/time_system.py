"""
Classes or Structs:
    TimeSystem: Advances world time after a player action and lets monsters act.

Purpose:
    This module runs the energy-based turn system that makes speed matter.
    Every action costs time, and monsters bank that time and act whenever they can afford it.
    A fast rogue can step in, stab and step out while a slow Hunter is still winding up.

Description:
    TimeSystem adds the action's cost to world time and runs a StatusSystem tick per hundred units.
    Time is spent in small slices, and each turn's effects tick after monsters used that turn.
    Echoes and patrols move in the same slices, and monsters may go for the Echo instead.
"""

from __future__ import annotations

from aog.ai.base_monster_ai import BaseMonsterAi
from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.ecs.echo_scope import EchoScope
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.game_won_event import GameWonEvent
from aog.systems.constants import PATROL_PACE
from aog.systems.court.court_system import CourtSystem
from aog.systems.crafts.decoy import Decoy
from aog.systems.crafts.floor_traps import FloorTraps
from aog.systems.crafts.fury import FuryRules
from aog.systems.crafts.holy_ground_rules import HolyGroundRules
from aog.systems.crafts.holy_retribution import HolyRetribution
from aog.systems.crafts.pressure_rules import PressureRules
from aog.systems.echo.echo_system import EchoSystem
from aog.systems.echo.foe_picker import FoePicker
from aog.systems.faith.candle_lure import CandleLure
from aog.systems.fov_system import FovSystem
from aog.systems.habits.ward_off import WardOff
from aog.systems.pastime_system import PastimeSystem
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.status_system import StatusSystem
from aog.systems.stealth_system import StealthSystem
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
        stealth: StealthSystem,
        echoes: EchoSystem,
        pastimes: PastimeSystem,
        retribution: HolyRetribution,
        court: CourtSystem,
        traps: FloorTraps,
        ward: WardOff,
    ) -> None:
        self._stats = stats
        self._status = status
        self._ai = ai
        self._fov = fov
        self._projectiles = projectiles
        self._zones = zones
        self._stealth = stealth
        self._echoes = echoes
        self._pastimes = pastimes
        self._retribution = retribution
        self._court = court
        self._traps = traps
        self._ward = ward

    def advance(self, world: World, cost: int, events: list[BaseEvent]) -> None:
        player = world.player
        world.time += cost
        self._fov.update(world)
        self._projectiles.release(world)
        self._court.settle(world, events)
        remaining = cost
        while remaining > 0 and player.alive:
            step = min(TIME_SLICE, remaining)
            remaining -= step
            self._echoes.act(world, events)
            HolyGroundRules.follow(world)
            self._projectiles.advance(world, step, events)
            self._run_monsters(world, step, events)
            self._echoes.follow(world, events)
            self._echoes.spend(world, step, events)
            world.tick_accumulator += step
            if world.tick_accumulator >= TICK and player.alive:
                world.tick_accumulator -= TICK
                self._end_turn(world, events)
            if player.alive:
                self._retribution.release(world, events)
            self._court.settle(world, events)
        FuryRules.suffer(player)
        for body in world.party():
            if body.craft is not None:
                body.craft.stand_in = -1
        self._check_victory(world, events)

    def _end_turn(self, world: World, events: list[BaseEvent]) -> None:
        """Tick timed effects and ground zones, then let unaware monsters look around and talk."""
        self._status.tick(world, events)
        if world.player.alive:
            HolyGroundRules.follow(world)
            self._zones.tick(world, events)
        if world.player.alive:
            self._stealth.watch(world, events)
            self._pastimes.tick(world, events)
            self._court.tick(world, events)

    def _run_monsters(self, world: World, step: int, events: list[BaseEvent]) -> None:
        """Give every monster a slice of time, interleaved with flying projectiles."""
        player = world.player
        if world.debug is not None and world.debug.frozen_ai:
            return
        for monster in world.monsters():
            if not player.alive:
                break
            monster.energy.energy += step
            if not monster.awareness.aware:
                spare = self._stats.move_time(monster)
                monster.energy.energy = min(monster.energy.energy, spare)
                start = monster.position.point
                pace = self._stroll(world, monster, events) if monster.energy.energy >= spare else 0
                if pace:
                    self._traps.crossed(world, monster, start, events)
                    monster.energy.energy -= spare * pace
                continue
            if monster.monster is not None:
                monster.monster.pastime.settle()
            if "frozen" in monster.status.buffs:
                monster.energy.energy = min(monster.energy.energy, 0)
                continue
            self._spend_energy(world, monster, events)

    def _stroll(self, world: World, monster: Entity, events: list[BaseEvent]) -> int:
        """How slowly an enemy walked that isn't hunting; moths hurry, patrols don't."""
        if CandleLure.walk(world, monster, events):
            return 1
        return PATROL_PACE if self._pastimes.walk(world, monster, events) else 0

    def _spend_energy(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        player = world.player
        while player.alive and monster.alive:
            foe = FoePicker.pick(world, monster)
            start = monster.position.point
            ally = PressureRules.ally(world, monster) or foe
            mark = Decoy.lure(world, monster) or ally.position.point
            adjacent = Decoy.beside(start, mark)
            need = self._stats.attack_time(monster) if adjacent else self._stats.move_time(monster)
            if monster.energy.energy < need:
                break
            monster.energy.energy -= need
            if foe.is_echo and world.echo is not None:
                with EchoScope(world, world.echo):
                    self._ai.act(world, monster, events)
            else:
                self._ai.act(world, monster, events)
            self._traps.crossed(world, monster, start, events)
            self._ward.stepped(world, monster, start, events)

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
            floors = world.content.last_floor
            place = world.content.branch_name(world.floor)
            world.log(f"The {place} fall silent. You have conquered all {floors} floors!")
