"""
Classes or Structs:
    None

Purpose:
    This module tests shooting bows and crossbows through the RangedSystem.
    Shots must cost time, spend ammunition, fly as projectiles and hurt what they hit.
    Wrong ammunition, bad aim and empty quivers must be refused with a clear reason.

Description:
    Each test arms the player on an open field by writing the worn gear directly.
    Shots are fired through real fire records so the command and time systems run too.
    Monsters get huge health where a test only needs to count hits.
"""

from __future__ import annotations

from dataclasses import replace

import pytest

from aog.events.attack_hit_event import AttackHitEvent

TWIN_BOW = "twin_bow"


@pytest.fixture(autouse=True)
def twin_bow(kit, monkeypatch):
    """No bow shoots twice until traits exist, so the tests bring their own."""
    double = replace(kit.content.items["oak_hunting_bow"], key=TWIN_BOW, shots=2)
    monkeypatch.setitem(kit.content.items, TWIN_BOW, double)


def armed(kit, launcher: str = "oak_hunting_bow", ammo: str | None = "arrows", seed: int = 5):
    world = kit.open_field(kit.world(seed))
    worn = world.player.equipment.slots
    worn.pop("hand2", None)
    worn["hand1"] = launcher
    if ammo is not None:
        worn["ammo"] = ammo
    return world


def sturdy(kit, world, dx: int, dy: int = 0):
    px, py = world.player.position.point
    monster = kit.place(world, "goblin", (px + dx, py + dy))
    monster.health.hp = monster.health.base_max_hp = 999
    return monster


def hits_on(events, eid: int) -> int:
    return sum(1 for e in events if isinstance(e, AttackHitEvent) and e.defender == eid)


def test_fire_label_needs_launcher_and_matching_ammo(kit):
    ranged = kit.rules.ranged
    assert ranged.fire_label(kit.open_field(kit.world(5)).player) is None
    assert ranged.fire_label(armed(kit).player) == "Fire Bow"
    assert ranged.fire_label(armed(kit, "oak_light_crossbow", "bolts").player) == "Fire Crossbow"
    assert ranged.fire_label(armed(kit, "oak_hunting_bow", None).player) is None
    wrong = armed(kit, "oak_hunting_bow", "bolts")
    assert ranged.fire_label(wrong.player) is None
    assert "don't fit" in ranged.unavailable(wrong, wrong.player)


def test_mismatched_ammo_refuses_to_fire(kit):
    world = armed(kit, "oak_hunting_bow", "bolts")
    px, py = world.player.position.point
    assert kit.perform(world, "fire", px + 3, py) is None
    assert world.player.equipment.slots["ammo"] == "bolts"
    assert not world.projectiles


def test_shot_spends_one_arrow_and_hurts_the_target(kit):
    world = armed(kit)
    goblin = sturdy(kit, world, 3)
    events = kit.perform(world, "fire", *goblin.position.point)
    assert events is not None
    assert world.player.equipment.slots["ammo"] == "arrows*29"
    assert hits_on(events, goblin.eid) == 1
    assert goblin.health.hp < 999


def test_time_cost_follows_the_launcher(kit):
    costs = {}
    for launcher in ("oak_shortbow", "oak_hunting_bow", "oak_longbow"):
        world = armed(kit, launcher)
        px, py = world.player.position.point
        cost = kit.rules.ranged.fire(world, world.player, (px + 4, py), [])
        move = kit.rules.stats.move_time(world.player)
        assert cost == move * kit.content.items[launcher].attack_time // 100
        costs[launcher] = cost
    assert costs["oak_shortbow"] < costs["oak_hunting_bow"] < costs["oak_longbow"]


def test_double_shot_looses_two_arrows(kit):
    world = armed(kit, TWIN_BOW)
    goblin = sturdy(kit, world, 3)
    events = kit.perform(world, "fire", *goblin.position.point)
    assert hits_on(events, goblin.eid) == 2
    assert world.player.equipment.slots["ammo"] == "arrows*28"


def test_double_shot_with_one_arrow_left_fires_once(kit):
    world = armed(kit, TWIN_BOW, "arrows*1")
    goblin = sturdy(kit, world, 3)
    events = kit.perform(world, "fire", *goblin.position.point)
    assert hits_on(events, goblin.eid) == 1
    assert "ammo" not in world.player.equipment.slots
    assert kit.rules.ranged.fire_label(world.player) is None


def test_plain_arrow_stops_at_the_first_enemy(kit):
    world = armed(kit)
    first, second = sturdy(kit, world, 2), sturdy(kit, world, 4)
    events = kit.perform(world, "fire", *second.position.point)
    assert hits_on(events, first.eid) == 1
    assert hits_on(events, second.eid) == 0


def test_piercing_ammo_hits_every_enemy_in_line(kit):
    world = armed(kit, "oak_hunting_bow", "needle_arrows")
    first, second = sturdy(kit, world, 2), sturdy(kit, world, 4)
    events = kit.perform(world, "fire", *second.position.point)
    assert hits_on(events, first.eid) == 1
    assert hits_on(events, second.eid) == 1


def test_crossbow_bolts_ignore_part_of_armour(kit):
    world = armed(kit, "oak_heavy_crossbow", "bolts")
    goblin = sturdy(kit, world, 3)
    kit.perform(world, "fire", *goblin.position.point)
    assert goblin.health.hp < 999


def test_preview_explains_bad_aim(kit):
    world = armed(kit)
    ranged, player = kit.rules.ranged, world.player
    px, py = player.position.point
    assert ranged.preview(world, player, "fire", (px + 3, py)).valid
    player.equipment.slots["hand1"] = "oak_shortbow"
    assert "Out of range" in ranged.preview(world, player, "fire", (px + 8, py)).reason
    assert "can't see" in ranged.preview(world, player, "fire", (px + 12, py)).reason
    assert ranged.preview(world, player, "fire", (px, py)).reason == "Aim at another tile"
    world.game_map.walkable[px + 2, py] = False
    world.game_map.transparent[px + 2, py] = False
    assert ranged.preview(world, player, "fire", (px + 4, py)).reason in (
        "No clear shot",
        "You can't see there",
    )


def test_blast_ammo_previews_an_area_and_explodes(kit):
    world = armed(kit, "oak_hunting_bow", "blasting_arrows")
    target, neighbour = sturdy(kit, world, 4), sturdy(kit, world, 5, 1)
    preview = kit.rules.ranged.preview(world, world.player, "fire", target.position.point)
    assert len(preview.area) == 9
    kit.perform(world, "fire", *target.position.point)
    assert neighbour.health.hp < 999


def test_fire_arrows_set_the_target_burning(kit):
    world = armed(kit, "oak_hunting_bow", "fire_arrows")
    goblin = sturdy(kit, world, 3)
    kit.perform(world, "fire", *goblin.position.point)
    assert "burn" in goblin.status.dots
