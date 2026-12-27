"""
Classes or Structs:
    HolyGroundAbility: Blesses the tiles around a Paladin.

Purpose:
    This module lets the Paladin choose where a fight takes place.
    The blessed floor protects the hero and burns the enemies who step on it.
    It fails for the rest of a floor once the oath is broken.

Description:
    HolyGroundAbility lays a ground zone whose rules live in HolyGroundEffect.
    The burn is a share of the Paladin's maximum health at that moment.
    HolyGroundRules adds what the hero's talents change about it.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.crafts.constants import HOLY_BURN_PCT, HOLY_COLOR, HOLY_TURNS, HOLY_ZONE
from aog.systems.crafts.holy_ground_rules import REACH, HolyGroundRules
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.oath_rules import OathRules
from aog.systems.zones.zone_system import ZoneSystem
from aog.world.blast_area import BlastArea


class HolyGroundAbility(BaseAbility):
    key = "holy_ground"
    display_name = "Holy Ground"
    summary = "Bless 3x3 tiles: protects you, burns foes."
    cooldown = 20
    description = (
        "Holy Ground: bless the 3x3 tiles around you for 8 turns. "
        "You take 25% less damage there, and enemies burn, the undead and cultists most of all"
    )
    glyph = "HG"
    icon_color = HOLY_COLOR

    def __init__(self, stats: StatsSystem, zones: ZoneSystem, oath: OathRules) -> None:
        self._stats = stats
        self._zones = zones
        self._oath = oath

    def note(self, player: Entity) -> str:
        return f"Burns for {self._burn(player)} a turn."

    def _burn(self, player: Entity) -> int:
        full = max(1, self._stats.max_hp(player) * HOLY_BURN_PCT // 100)
        return HolyGroundRules.burn(self._stats.modifiers.of(player), full)

    def unavailable(self, world: World, player: Entity) -> str | None:
        return "Your oath is broken" if self._oath.is_broken(world, player) else None

    def activate(
        self, world: World, player: Entity, events: list[BaseEvent], tile: Point | None = None
    ) -> int:
        old, burn = HolyGroundRules.of(world, player), self._burn(player)
        if old is not None:
            world.zones.remove(old)
        data = HolyGroundRules.data(player, self._stats.modifiers.of(player), burn)
        tiles = BlastArea.square(world.game_map, player.position.point, int(data[REACH]))
        self._zones.create(
            world,
            player,
            HOLY_ZONE,
            tiles,
            HOLY_TURNS,
            events,
            power=burn,
            color=HOLY_COLOR,
            data=data,
        )
        world.log("The ground beneath you fills with light.")
        return self._stats.move_time(player)
