"""
Classes or Structs:
    CountingEffect: Zone effect test double that counts the creatures it touches.

Purpose:
    This module tests that ground zones act once per turn on the owner's enemies only.
    Zones must run out after their duration and then call their expiry hook.
    A player's zone must never hurt the player.

Description:
    Tests use an open field from the GameKit and a private ZoneSystem with one registered effect.
    Ticks are driven directly through ZoneSystem.tick.
    The effect is a tiny Strategy that only records which entity ids it touched.
"""

from __future__ import annotations

from aog.systems.zones import BaseZoneEffect, ZoneEffectRegistry, ZoneSystem


class CountingEffect(BaseZoneEffect):
    key = "count"

    def __init__(self) -> None:
        self.touched: list[int] = []
        self.expired = 0

    def on_tick(self, world, zone, victim, events) -> None:
        self.touched.append(victim.eid)

    def on_expire(self, world, zone, events) -> None:
        self.expired += 1


def test_zone_ticks_enemies_and_expires(kit):
    world = kit.open_field(kit.world(9))
    effect = CountingEffect()
    registry = ZoneEffectRegistry()
    registry.register(effect)
    zones = ZoneSystem(registry)
    px, py = world.player.position.point
    goblin = kit.place(world, "goblin", (px + 2, py))
    tiles = tuple((px + dx, py) for dx in range(0, 3))
    zones.create(world, world.player, "count", tiles, 2, [])
    zones.tick(world, [])
    zones.tick(world, [])
    assert effect.touched == [goblin.eid, goblin.eid]
    assert not world.zones and effect.expired == 1
