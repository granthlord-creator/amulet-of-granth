"""
Classes or Structs:
    FloorSystem: Moves the player between persistent floors.

Purpose:
    This module handles leaving one floor and arriving on another.
    The floor you leave is stored exactly as it is, so coming back finds it unchanged.
    The first visit to a biome generates all of its floors at once.

Description:
    FloorSystem stores the floor you leave as a new FloorState and copies the one you enter,
    because rewind snapshots share stored floors.
    It asks the injected DungeonFactory for the biome's floors when the target floor is missing.
    The player arrives on the stairs or start tile, and a first visit resets per-floor counters.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.content.places import TEMPLE, TEMPLE_NAME
from aog.core.types import Point
from aog.ecs.base_system import BaseSystem
from aog.ecs.floor_state import FloorState
from aog.ecs.state_copier import StateCopier
from aog.ecs.world import World
from aog.factories.dungeon_factory import DungeonFactory
from aog.systems.bones.bone_rules import BoneRules
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.fov_system import FovSystem
from aog.systems.ranged.fletcher import Fletcher
from aog.systems.trade.shop_founder import ShopFounder
from aog.systems.twins.twin_rules import TwinRules
from aog.systems.webs.web_rules import WebRules


class FloorSystem(BaseSystem):
    def __init__(
        self,
        content: ContentRegistry,
        dungeon: DungeonFactory,
        fov: FovSystem,
        fletcher: Fletcher,
        webs: WebRules,
        founder: ShopFounder,
    ) -> None:
        super().__init__(content)
        self._dungeon = dungeon
        self._fov = fov
        self._fletcher = fletcher
        self._webs = webs
        self._founder = founder

    def enter(
        self,
        world: World,
        number: int,
        arriving_from_below: bool = False,
        arrival: Point | None = None,
    ) -> bool:
        """Leave the current floor and enter floor `number`; True on a first visit."""
        origin = world.floor
        if world.floor:
            BossRules.reset(world)
            left = world.floor_state
            world.floors[world.floor] = FloorState(
                left.game_map,
                left.name,
                world.entities[1:],
                world.floor_items,
                world.coffins,
                world.altars,
                world.shops,
                world.gold_piles,
                world.portals,
            )
        if number == TEMPLE and number not in world.floors:
            world.floors[number] = self._dungeon.build_temple(origin)
        if number not in world.floors:
            spec = self._content.floors[number - 1]
            built = self._dungeon.build_biome(world.seed, spec.biome, set(world.floors))
            self._founder.found(world.seed, world.hero, built)
            world.floors.update(built)
        target = world.floors[number]
        world.floor = number
        world.game_map = target.game_map
        player = world.player
        if arrival is None:
            stairs = target.game_map.stairs_down
            arrival = stairs if arriving_from_below else target.game_map.start
        assert arrival is not None
        player.position.move_to(*arrival)
        monsters = StateCopier.copy(target.monsters)
        for monster in monsters:
            monster.energy.energy = 0
            if monster.monster is not None:
                monster.monster.brain.settle()
                BoneRules.stand(monster)
                if monster.monster.champion is not None:
                    monster.monster.champion.settle()
        TwinRules.reunite(monsters)
        world.entities = [player] + monsters
        world.floor_items = dict(target.items)
        world.braziers = set(target.game_map.braziers)
        world.coffins = dict(target.coffins)
        world.altars = dict(target.altars)
        world.shops = dict(target.shops)
        world.portals = dict(target.portals)
        world.gold_piles = dict(target.gold)
        world.fog.clear()
        world.projectiles.clear()
        world.zones.clear()
        self._webs.furnish(world)
        world.echo = None
        first = number not in world.visited and number != TEMPLE
        world.visited.add(number)
        if first:
            world.floor_counters.clear()
        place = self._content.place_name(number)
        if number == TEMPLE:
            world.log(f"{TEMPLE_NAME}. It is very clean.")
        else:
            world.log(f"{place}: {target.name}." if first else f"You return to {place}.")
        if first:
            self._fletcher.work(world)
        self._fov.update(world)
        return first
