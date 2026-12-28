"""
Classes or Structs:
    BasePoolEffect: Abstract zone effect that hurts an enemy a little every turn.
    TarFireEffect: The flames on a pool of burning tar.
    AcidPoolEffect: Acid that burns enemies and eats their armour.
    ToxicCloudEffect: The potion of a bomb, still hanging in the air.

Purpose:
    This module holds what an Alchemist's pools and clouds do each turn.
    Enemies who walk in later suffer just like those who stood there from the start.
    The hero and an Echo can walk through all of them safely.

Description:
    Each effect is a small Strategy that ZoneSystem calls for every enemy on the tiles.
    The damage ignores Defense and was worked out when the flask burst.
    Tar that doesn't burn needs no effect here, because StickyTar holds the feet of enemies.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.systems.crafts.brew_rules import BrewRules
from aog.systems.crafts.constants import ACID, BURNING_TAR, CLOUD, SUNDERED
from aog.systems.death_system import DeathSystem
from aog.systems.wound_rules import WoundRules
from aog.systems.zones.base_zone_effect import BaseZoneEffect

LINGER = 2


class BasePoolEffect(BaseZoneEffect):
    harm: str = ""
    name: str = ""

    def __init__(self, death: DeathSystem) -> None:
        self._death = death

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        health, damage = victim.health, zone.power
        if health.gate:
            damage = min(damage, health.hp - health.gate)
        health.hp -= damage
        owner = world.actor(zone.owner_eid) or world.hero
        WoundRules.note(world, victim, damage, owner, self.name, self.harm)
        victim.awareness.notice(owner.position.point)
        events.append(DamageTickedEvent(victim.eid, damage, self.harm))
        if health.hp <= 0:
            self._death.kill(world, victim, events)


class TarFireEffect(BasePoolEffect):
    key = BURNING_TAR
    harm = "burn"
    name = "Burning tar"


class AcidPoolEffect(BasePoolEffect):
    key = ACID
    harm = "acid"
    name = "Acid"

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        buffs = victim.status.buffs
        buffs[SUNDERED] = max(LINGER, buffs.get(SUNDERED, 0))
        super().on_tick(world, zone, victim, events)


class ToxicCloudEffect(BaseZoneEffect):
    key = CLOUD

    def __init__(self, brews: BrewRules) -> None:
        self._brews = brews

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        self._brews.splash(victim, str(zone.data.get("brew", "")), zone.power, events)
