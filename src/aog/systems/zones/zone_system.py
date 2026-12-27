"""
Classes or Structs:
    ZoneSystem: Creates lingering ground effects and ticks them once per turn.

Purpose:
    This module runs area effects that stay on the map for several turns.
    Each turn every enemy of the zone's owner standing inside it is affected.
    Zones end on their own, and leaving the floor clears them.

Description:
    ZoneSystem stores GroundZone data in the World and is ticked by TimeSystem every TICK.
    What a zone does is delegated to the BaseZoneEffect Strategy found in the ZoneEffectRegistry.
    Victims are visited in entity id order, so replays and rewinds stay deterministic.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Color, Point
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.zone_created_event import ZoneCreatedEvent
from aog.systems.zones.zone_effect_registry import ZoneEffectRegistry


class ZoneSystem:
    def __init__(self, effects: ZoneEffectRegistry) -> None:
        self.effects = effects

    def create(
        self,
        world: World,
        owner: Entity,
        effect_key: str,
        tiles: tuple[Point, ...],
        turns: int,
        events: list[BaseEvent],
        *,
        power: int = 0,
        color: Color = (120, 160, 80),
        data: dict[str, int | str] | None = None,
        hurts_all: bool = False,
    ) -> GroundZone:
        """Lay a zone on the walkable tiles given; it first acts on the next turn tick."""
        game_map = world.game_map
        tiles = tuple(t for t in tiles if game_map.in_bounds(*t) and bool(game_map.walkable[t]))
        zone = GroundZone(
            zid=world.new_effect_id(),
            owner_eid=owner.eid,
            effect_key=effect_key,
            tiles=tiles,
            turns_left=max(1, turns),
            power=power,
            hurts_player=not owner.is_player,
            hurts_all=hurts_all,
            color=color,
            data=dict(data or {}),
        )
        world.zones.append(zone)
        events.append(ZoneCreatedEvent(zone.zid, effect_key, color, tiles))
        return zone

    @staticmethod
    def waiting(world: World, owner: Entity, effect_key: str) -> bool:
        """Whether a zone of this kind laid by the owner has not run out yet."""
        return any(z.effect_key == effect_key and z.owner_eid == owner.eid for z in world.zones)

    def victims(self, world: World, zone: GroundZone) -> list[Entity]:
        party = [e for e in world.party() if zone.covers(e.position.point)]
        if zone.hurts_player and not zone.hurts_all:
            return party
        monsters = sorted(
            (m for m in world.monsters() if zone.covers(m.position.point)), key=lambda m: m.eid
        )
        return party + monsters if zone.hurts_all else monsters

    def tick(self, world: World, events: list[BaseEvent]) -> None:
        for zone in list(world.zones):
            effect = self.effects.get(zone.effect_key)
            if effect is not None:
                for victim in self.victims(world, zone):
                    if victim.alive:
                        effect.on_tick(world, zone, victim, events)
            zone.turns_left -= 1
            if effect is not None:
                effect.on_turn(world, zone)
            if zone.turns_left <= 0:
                world.zones.remove(zone)
                if effect is not None:
                    effect.on_expire(world, zone, events)
