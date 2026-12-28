"""
Classes or Structs:
    WebZoneEffect: Slows the hero in a web and burns the web when fire touches it.

Purpose:
    This module makes a web a cost and not a wall.
    The hero can always walk through it, only slower.
    Burning creatures and burning ground clear webs, whoever lit them.

Description:
    WebZoneEffect is a zone effect Strategy that applies the slowed condition each turn.
    Only the hero's side is caught, because monster zones spare monsters.
    After each turn it looks for fire on its tiles and ends the web if there is any.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.bosses.constants import COALS_ZONE
from aog.systems.crafts.constants import BURNING_TAR, WEB
from aog.systems.elements.constants import WALL
from aog.systems.spells.constants import ZONE_EFFECT
from aog.systems.webs.constants import FIRE_SCHOOL, WEB_SLOW
from aog.systems.zones.base_zone_effect import BaseZoneEffect

FIRES = frozenset({COALS_ZONE, BURNING_TAR})


class WebZoneEffect(BaseZoneEffect):
    key = WEB

    def __init__(self, content: ContentRegistry, afflictions: AfflictionSystem) -> None:
        self._content = content
        self._afflictions = afflictions

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        self._afflictions.apply_condition(victim, "slowed", WEB_SLOW, events)

    def on_turn(self, world: World, zone: GroundZone) -> None:
        if not self._on_fire(world, zone):
            return
        zone.turns_left = 0
        if any(world.is_visible(*tile) for tile in zone.tiles):
            world.log("The web burns away.")

    def _on_fire(self, world: World, web: GroundZone) -> bool:
        creatures = (*world.party(), *world.monsters())
        if any("burn" in c.status.dots and web.covers(c.position.point) for c in creatures):
            return True
        return any(self._burns(z) and set(z.tiles) & set(web.tiles) for z in world.zones)

    def _burns(self, zone: GroundZone) -> bool:
        if zone.effect_key in FIRES:
            return True
        if zone.effect_key == WALL:
            return zone.data.get("element") == FIRE_SCHOOL
        spell = self._content.spells.get(str(zone.data.get("spell", "")))
        return zone.effect_key == ZONE_EFFECT and spell is not None and FIRE_SCHOOL in spell.schools
