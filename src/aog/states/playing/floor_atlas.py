"""
Classes or Structs:
    FloorAtlas: Lists the visited floors, what the player knows there and whether a way leads there.

Purpose:
    This module answers where the hero could travel.
    It only uses ground the player has explored, so the list never gives a secret away.
    A floor that was reached by magic alone may have no known way, and then it says so.

Description:
    FloorAtlas reads the GameSession and searches each floor with the PathFinder.
    It follows the stairs away from the current floor and stops where the known ground ends.
    The answer is built once when the window opens, because nothing moves while it is open.
"""

from __future__ import annotations

import numpy as np

from aog.ai.path_finder import PathFinder
from aog.content.places import TEMPLE
from aog.core.types import Point
from aog.ecs.world import World
from aog.factories.shop_placer import ShopPlacer
from aog.rendering.altar_renderer import SIGN_PREFIX
from aog.rendering.shop_renderer import SIGN_PREFIX as SHOP_SIGN
from aog.states.playing.game_session import GameSession
from aog.ui.portal_names import PORTAL_COLOR, SHORT
from aog.ui.travel.known_floor import KnownFloor, KnownPlace
from aog.world.game_map import GameMap

PORTAL_SIGN = "portal"


class FloorAtlas:
    def __init__(self, session: GameSession) -> None:
        self._session = session

    @property
    def _world(self) -> World:
        return self._session.world

    def floors(self) -> tuple[KnownFloor, ...]:
        """Every visited floor from the top down."""
        entries = self._entries()
        return tuple(self._floor(n, entries.get(n)) for n in self._listed())

    def _listed(self) -> list[int]:
        """The temple is only listed while the hero is in it; its portal is listed elsewhere."""
        world = self._world
        return sorted(n for n in world.visited if n != TEMPLE or world.in_temple)

    def place(self, floor: int, spot: Point, label: str) -> KnownPlace:
        """A spot the hero has been to, such as where the last trip began."""
        return KnownPlace(floor, spot, label, self._leads(floor, self._entries().get(floor), spot))

    def _entries(self) -> dict[int, Point]:
        """Where the hero would arrive on each floor that a known way leads to."""
        world = self._world
        here = world.floor
        found = {here: world.player.position.point}
        if world.in_temple:
            here = world.depth
            ends = world.floors[here].portals.items()
            found[here] = next(spot for spot, leads in ends if leads == TEMPLE)
        for step in (-1, 1):
            number, at = here, found[here]
            while number + step in self._world.visited:
                game_map = self._map(number)
                leave = game_map.stairs_down if step > 0 else game_map.stairs_up
                if leave is None or not self._leads(number, at, leave):
                    break
                number += step
                arrival = self._map(number)
                at = arrival.start if step > 0 else arrival.stairs_down
                if at is None:
                    break
                found[number] = at
        return found

    def _floor(self, number: int, entry: Point | None) -> KnownFloor:
        world = self._world
        current = number == world.floor
        altars = world.altars if current else world.floors[number].altars
        explored = self._explored(number)
        places = []
        for spot, key in sorted(altars.items()):
            if not explored[spot]:
                continue
            god = world.content.gods[key]
            places.append(
                KnownPlace(
                    number,
                    spot,
                    god.name.split()[-1],
                    self._leads(number, entry, spot),
                    f"{SIGN_PREFIX}{key}",
                    god.color,
                )
            )
        places += self._shops(number, entry) + self._portals(number, entry)
        name = world.content.place_name(number)
        arrival = KnownPlace(number, None, name, entry is not None)
        return KnownFloor(arrival, world.floors[number].name, current, tuple(places))

    def _portals(self, number: int, entry: Point | None) -> list[KnownPlace]:
        """Trips end at a portal and never inside it."""
        world = self._world
        current = number == world.floor
        portals = world.portals if current else world.floors[number].portals
        seen = [spot for spot in portals if self._explored(number)[spot] and not world.in_temple]
        return [
            KnownPlace(
                number, spot, SHORT, self._leads(number, entry, spot), PORTAL_SIGN, PORTAL_COLOR
            )
            for spot in seen
        ]

    def _shops(self, number: int, entry: Point | None) -> list[KnownPlace]:
        """Every merchant the hero has seen here, with what the purse would pay for."""
        world, trade = self._world, self._session.rules.trade
        shops = world.shops if number == world.floor else world.floors[number].shops
        found = []
        for spot, shop in shops.items():
            if not self._explored(number)[spot]:
                continue
            kind, front = world.content.shops.kinds[shop.kind], ShopPlacer.front(spot)
            left, paid = trade.affordable(world, shop)
            about = f"{kind.name}: you can afford {paid} of its {left} goods"
            leads = self._leads(number, entry, front)
            sign = f"{SHOP_SIGN}{shop.kind}"
            found.append(KnownPlace(number, front, kind.short, leads, sign, kind.color, about))
        return found

    def _leads(self, number: int, start: Point | None, goal: Point) -> bool:
        if start is None:
            return False
        if start == goal:
            return True
        ground = self._map(number).walkable & self._explored(number)
        return bool(ground[goal]) and bool(PathFinder.path(ground, start, goal))

    def _map(self, number: int) -> GameMap:
        world = self._world
        return world.game_map if number == world.floor else world.floors[number].game_map

    def _explored(self, number: int) -> np.ndarray:
        shape = self._map(number).walkable.shape
        return self._session.exploration.explored(number, shape)
