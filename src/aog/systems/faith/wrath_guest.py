"""
Classes or Structs:
    WrathGuest: Sends an enemy after the hero on behalf of an angry god.

Purpose:
    This module brings the guests of Hroth and Tamsin onto the floor.
    One sends a Champion, and the other returns somebody the hero has already killed.
    The guest arrives out of sight, so there is a moment to get ready.

Description:
    WrathGuest builds the monster with the MonsterFactory and crowns it with the
    ChampionPromoter.
    The place and the kind are drawn from the world's own random numbers, so a replay agrees.
    The monster knows where the hero is and comes at once.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.factories.champion_promoter import ChampionPromoter
from aog.factories.monster_factory import MonsterFactory
from aog.systems.faith.constants import GUEST_DISTANCE


class WrathGuest:
    def __init__(self, content: ContentRegistry, monsters: MonsterFactory) -> None:
        self._content = content
        self._monsters = monsters
        self._promoter = ChampionPromoter(content)

    def champion(self, world: World) -> Entity | None:
        """A Champion of a kind that lives on this floor."""
        never = self._content.champions.never
        spec = self._content.floors[world.floor - 1]
        kinds = sorted({entry.key for entry in spec.monsters if entry.key not in never})
        kinds = [k for k in kinds if not self._content.monsters[k].boss]
        if not kinds:
            return None
        guest = self._send(world, world.rng.choice(kinds))
        if guest is not None:
            level = max(world.floor, self._content.champions.first_floor + 1)
            self._promoter.promote([[guest]], level, world.rng)
        return guest

    def returned(self, world: World, kind: str) -> Entity | None:
        """Somebody who was killed before; beating them again earns nothing."""
        guest = self._send(world, kind) if kind in self._content.monsters else None
        if guest is not None and guest.monster is not None:
            guest.monster.raised = True
        return guest

    def _send(self, world: World, kind: str) -> Entity | None:
        spot = self._arrival(world)
        if spot is None:
            return None
        eid = max(e.eid for e in world.entities) + 1
        guest = self._monsters.create(kind, spot, eid)
        guest.awareness.notice(world.hero.position.point)
        world.entities.append(guest)
        return guest

    @staticmethod
    def _arrival(world: World) -> Point | None:
        """A free tile a short walk away, out of sight when there is one."""
        near, far = GUEST_DISTANCE
        steps = world.game_map.distances_from(*world.hero.position.point)
        spots = [
            (int(x), int(y))
            for x, y in zip(*((steps >= near) & (steps <= far)).nonzero(), strict=True)
            if world.game_map.walkable[x, y] and world.blocker_at(int(x), int(y)) is None
        ]
        hidden = [spot for spot in spots if not world.is_visible(*spot)]
        return world.rng.choice(hidden or spots) if spots else None
