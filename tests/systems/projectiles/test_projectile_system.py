"""
Classes or Structs:
    RecordingPayload: Minimal payload that records hits and deals fixed damage.

Purpose:
    This module tests that projectiles really travel over time instead of hitting at once.
    A slow projectile must be visible mid-flight and hit the first enemy in its path.
    Piercing projectiles must hit every enemy on the line, and monsters can sidestep.

Description:
    Tests use an open field from the GameKit and a private PayloadRegistry and ProjectileSystem.
    Time is advanced directly through ProjectileSystem.advance in whole turns.
    The payload Strategy is a tiny test double that only lowers health and records hits.
"""

from __future__ import annotations

from aog.core.constants import TICK
from aog.systems.projectiles import BaseProjectilePayload, PayloadRegistry, ProjectileSystem
from aog.systems.projectiles.threat_forecast import ThreatForecast
from aog.world.line_of_fire import LineOfFire


class RecordingPayload(BaseProjectilePayload):
    key = "test"

    def __init__(self) -> None:
        self.hits: list[int] = []
        self.ended = 0

    def on_hit(self, world, projectile, target, events) -> None:
        self.hits.append(target.eid)
        target.health.hp -= 1

    def on_end(self, world, projectile, point, events) -> None:
        self.ended += 1


def setup(kit, seed: int = 5):
    world = kit.open_field(kit.world(seed))
    payload = RecordingPayload()
    registry = PayloadRegistry()
    registry.register(payload)
    return world, payload, ProjectileSystem(registry)


def test_slow_projectile_is_seen_mid_flight(kit):
    world, payload, system = setup(kit)
    px, py = world.player.position.point
    goblin = kit.place(world, "goblin", (px + 6, py))
    path = LineOfFire.trace(world.game_map, (px, py), goblin.position.point, 10)
    events: list = []
    system.launch(world, world.player, "test", path, 2, events)
    system.advance(world, TICK, events)
    assert world.projectiles and world.projectiles[0].point == (px + 2, py)
    assert payload.hits == []
    system.advance(world, 2 * TICK, events)
    assert payload.hits == [goblin.eid]
    assert not world.projectiles and payload.ended == 1


def test_piercing_projectile_hits_every_enemy(kit):
    world, payload, system = setup(kit)
    px, py = world.player.position.point
    first = kit.place(world, "goblin", (px + 2, py))
    second = kit.place(world, "goblin", (px + 4, py))
    path = LineOfFire.trace(world.game_map, (px, py), (px + 4, py), 6)
    system.launch(world, world.player, "test", path, 10, [], pierce=True)
    system.advance(world, TICK, [])
    assert payload.hits == [first.eid, second.eid]


def test_target_that_moves_away_is_missed(kit):
    world, payload, system = setup(kit)
    px, py = world.player.position.point
    goblin = kit.place(world, "goblin", (px + 6, py))
    path = LineOfFire.trace(world.game_map, (px, py), goblin.position.point, 6)
    system.launch(world, world.player, "test", path, 2, [])
    system.advance(world, TICK, [])
    goblin.position.move_to(px + 6, py + 1)
    system.advance(world, 3 * TICK, [])
    assert payload.hits == [] and not world.projectiles


def test_monster_shots_pass_through_other_monsters(kit):
    world, payload, system = setup(kit)
    px, py = world.player.position.point
    shooter = kit.place(world, "goblin", (px + 4, py))
    kit.place(world, "goblin", (px + 2, py))
    path = LineOfFire.trace(world.game_map, shooter.position.point, (px, py), 8)
    system.launch(world, shooter, "test", path, 10, [])
    system.advance(world, TICK, [])
    assert payload.hits == []
    system.release(world)
    system.advance(world, TICK, [])
    assert payload.hits == [world.player.eid]


def test_forecast_shows_the_coming_tiles_and_a_sidestep_dodges(kit):
    world, payload, system = setup(kit)
    px, py = world.player.position.point
    shooter = kit.place(world, "goblin", (px + 6, py))
    path = LineOfFire.trace(world.game_map, shooter.position.point, (px, py), 8)
    shot = system.launch(world, shooter, "test", path, 4, [])
    forecast = ThreatForecast.of(world, shot, TICK)
    assert forecast.soon == tuple((px + d, py) for d in (5, 4, 3, 2))
    assert (px, py) in forecast.later and ThreatForecast.hostile(world) == [shot]
    system.release(world)
    system.advance(world, TICK, [])
    assert shot.point == forecast.soon[-1]
    world.player.position.move_to(px, py + 1)
    system.advance(world, 3 * TICK, [])
    assert payload.hits == []
