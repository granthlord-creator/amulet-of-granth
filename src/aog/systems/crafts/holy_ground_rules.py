"""
Classes or Structs:
    HolyGroundRules: Knows how long a Holy Ground lasts and where it lies.

Purpose:
    This module is the one place that changes a blessed floor after it was laid.
    Faithful Shield renews it, Crusade moves it and Sanctuary keeps it until the hero leaves.
    A Paladin never has two of them, and a broken oath takes every kind away.

Description:
    HolyGroundRules is stateless and works on the ground zones in the World.
    The zone's data says whether it follows its owner and whether it waits for them to leave.
    The zone keeps its full burn in the data too, because a renewed Sanctuary burns again.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.systems.crafts.constants import (
    CRUSADE_BURN_PCT,
    HOLY_GROUNDS,
    HOLY_RADIUS,
    HOLY_TURNS,
    HOLY_ZONE,
    WIDE_ART,
    WIDE_RADIUS,
)
from aog.systems.traits.modifiers import Modifiers
from aog.world.blast_area import BlastArea

BURN, FOLLOWS, LASTING, REACH = "burn", "follows", "lasting", "reach"


class HolyGroundRules:
    @staticmethod
    def of(world: World, owner: Entity) -> GroundZone | None:
        zones = (z for z in world.zones if z.effect_key == HOLY_ZONE)
        return next((z for z in zones if z.owner_eid == owner.eid), None)

    @staticmethod
    def burn(mods: Modifiers, power: int) -> int:
        """The burn of one turn; a ground that moves with the hero is weaker."""
        return max(1, power * CRUSADE_BURN_PCT // 100) if mods.has(mk.CRUSADE) else power

    @staticmethod
    def data(owner: Entity, mods: Modifiers, power: int) -> dict[str, int | str]:
        """What a new ground has to remember about the hero's talents."""
        x, y = owner.position.point
        wide = mods.has(mk.WIDE_BLESSING)
        data: dict[str, int | str] = {
            "x": x,
            "y": y,
            BURN: power,
            REACH: WIDE_RADIUS if wide else HOLY_RADIUS,
            FOLLOWS: int(mods.has(mk.CRUSADE)),
            LASTING: int(mods.has(mk.SANCTUARY)),
        }
        if wide:
            data["spell"] = WIDE_ART
        return data

    @classmethod
    def renew(cls, world: World, owner: Entity) -> bool:
        """Give the ground under the hero its full time and burn back."""
        zone = cls.of(world, owner)
        if zone is None or not zone.covers(owner.position.point):
            return False
        zone.turns_left, zone.power = HOLY_TURNS, int(zone.data[BURN])
        return True

    @classmethod
    def follow(cls, world: World) -> None:
        """Lay the ground of a Crusade under its owner again after every move."""
        for zone in world.zones:
            if zone.effect_key != HOLY_ZONE or not zone.data.get(FOLLOWS):
                continue
            owner = world.actor(zone.owner_eid)
            if owner is None or owner.position.point == (zone.data["x"], zone.data["y"]):
                continue
            zone.data["x"], zone.data["y"] = owner.position.point
            zone.tiles = cls.tiles(world, zone.data)

    @staticmethod
    def tiles(world: World, data: dict[str, int | str]) -> tuple[Point, ...]:
        """The floor around the middle of a ground."""
        here = int(data["x"]), int(data["y"])
        square = BlastArea.square(world.game_map, here, int(data[REACH]))
        return tuple(t for t in square if bool(world.game_map.walkable[t]))

    @staticmethod
    def age(world: World, zone: GroundZone) -> None:
        """A Sanctuary stops burning after its normal time and ends when its owner is gone."""
        if not zone.data.get(LASTING):
            return
        owner = world.actor(zone.owner_eid)
        if owner is None or not zone.covers(owner.position.point):
            zone.turns_left = 0
            world.log("You leave your Sanctuary, and its light goes out.")
        elif zone.turns_left <= 0:
            zone.turns_left, zone.power = 1, 0

    @classmethod
    def holds_recharge(cls, world: World, player: Entity, key: str) -> bool:
        """Holy Ground only starts to recharge once a Sanctuary has ended."""
        if key != HOLY_ZONE:
            return False
        zone = cls.of(world, player)
        return zone is not None and bool(zone.data.get(LASTING))

    @staticmethod
    def banish(world: World) -> None:
        world.zones = [z for z in world.zones if z.effect_key not in HOLY_GROUNDS]
