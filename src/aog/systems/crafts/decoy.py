"""
Classes or Structs:
    Decoy: Knows which enemies are fooled by the Rogue's dummy.

Purpose:
    This module decides who attacks the dummy instead of the hero.
    Only enemies that are already fighting can be fooled, and only while they can see it.
    A boss sees through the trick after two turns.

Description:
    The dummy is a ground zone on a single tile, so it runs out and rewinds by itself.
    The lure method returns the tile a monster wants to attack, or None when it isn't fooled.
    Fooled enemies stay aware of the hero, which is why nobody can backstab them.
"""

from __future__ import annotations

from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.bones.bone_rules import BoneRules
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.constants import SIGHT_RADIUS
from aog.systems.crafts.constants import DECOY, DECOY_BOSS_TURNS, DECOY_TURNS
from aog.world.line_of_fire import LineOfFire


class Decoy:
    @staticmethod
    def lure(world: World, monster: Entity) -> Point | None:
        """The tile of the dummy this monster falls for right now."""
        if not world.zones or not monster.awareness.aware or "fear" in monster.status.buffs:
            return None
        if BoneRules.is_pile(monster):
            return None
        wise = DECOY_TURNS - DECOY_BOSS_TURNS if BossRules.is_boss(monster) else 0
        start = monster.position.point
        for zone in world.zones:
            if zone.effect_key != DECOY or zone.turns_left <= wise or not zone.tiles:
                continue
            spot = zone.tiles[0]
            if Decoy.beside(start, spot) or LineOfFire.clear_shot(
                world.game_map, start, spot, SIGHT_RADIUS
            ):
                return spot
        return None

    @staticmethod
    def beside(one: Point, other: Point) -> bool:
        return max(abs(one[0] - other[0]), abs(one[1] - other[1])) <= 1
