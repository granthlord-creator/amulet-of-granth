"""
Classes or Structs:
    None

Purpose:
    These tests make sure that no area in the game hurts anyone through a wall.
    Spells, bombs, exploding ammo and holy light each work out their victims on their own.
    The marks shown while aiming must promise exactly what the blast then does.

Description:
    A wall runs from top to bottom of an open field, one tile east of the aimed tile.
    One monster stands on the near side and one right behind the wall.
    A second run without the wall proves that the far monster would have been hit.
"""

from __future__ import annotations

import pytest

from aog.ai.behaviours.bomber_behaviour import BomberBehaviour
from aog.events.bomb_exploded_event import BombExplodedEvent
from aog.systems.champions.champion_endings import ChampionEndings
from aog.systems.champions.constants import BURST_ZONE
from aog.world.tile_type import TileType

HEALTH = 500


def field(kit, walled: bool, class_key: str, wall_dx: int):
    world = kit.open_field(kit.world(3, class_key))
    game_map, (px, py) = world.game_map, world.player.position.point
    game_map.tiles[:] = TileType.FLOOR
    if walled:
        game_map.tiles[px + wall_dx, :] = TileType.WALL
    game_map.finalize()
    kit.rules.fov.update(world)
    world.player.mana.maximum = world.player.mana.current = 999
    world.player.progression.stats["int"] = 40
    return world, px, py


def hunter(kit, world, x: int, y: int):
    foe = kit.place(world, "hunter", (x, y))
    foe.health.hp = foe.health.base_max_hp = HEALTH
    foe.status.buffs["rooted"] = 50
    return foe


def hurt(foe) -> bool:
    return foe.health.hp < HEALTH


@pytest.mark.parametrize("walled", [True, False])
@pytest.mark.parametrize("spell", ["inferno", "fireball", "fetid_hands", "blizzard"])
def test_aimed_spells(kit, spell, walled):
    world, px, py = field(kit, walled, "blood_warlock", 4)
    # The far one is in reach without the wall, and right behind it otherwise.
    near = hunter(kit, world, px + 3, py)
    far = hunter(kit, world, px + (5 if walled else 4), py)
    world.player.spellbook.learn(spell)
    assert kit.perform(world, "cast", spell, px + 3, py) is not None
    for _ in range(4):
        kit.perform(world, "wait")
    assert hurt(near)
    assert hurt(far) is not walled


@pytest.mark.parametrize("walled", [True, False])
def test_a_nova_around_the_caster(kit, walled):
    world, px, py = field(kit, walled, "blood_warlock", 1)
    near, far = hunter(kit, world, px - 1, py), hunter(kit, world, px + 2, py)
    world.player.spellbook.learn("frost_nova")
    assert kit.perform(world, "cast", "frost_nova", px, py) is not None
    assert hurt(near) and hurt(far) is not walled


def test_the_preview_marks_only_what_is_hit(kit):
    world, px, py = field(kit, True, "alchemist", 4)
    bomb = kit.rules.abilities.get("bomb")
    marked = bomb.preview(world, world.player, (px + 3, py)).area
    assert {x for x, _ in marked} == {px + 2, px + 3}


def test_the_alchemists_bomb(kit):
    world, px, py = field(kit, True, "alchemist", 4)
    near = hunter(kit, world, px + 3, py)
    events = kit.perform(world, "ability", "bomb", px + 3, py)
    assert events is not None and any(isinstance(e, BombExplodedEvent) for e in events)
    assert hurt(near)


def test_holy_ground_and_bombs_mark_one_side_only(kit):
    world, px, py = field(kit, True, "paladin", 1)
    world.game_map.tiles[px, py - 1] = TileType.WALL
    world.game_map.finalize()
    assert kit.perform(world, "ability", "holy_ground") is not None
    zone = world.zones[-1]
    assert {x for x, _ in zone.tiles} == {px - 1, px}
    assert (zone.data["x"], zone.data["y"]) == (px, py)
    bomber = kit.place(world, "goblin_bomber", (px - 4, py))
    kit.rules.fov.update(world)
    assert BomberBehaviour(kit.rules.zones).try_act(world, bomber, [])
    assert max(x for x, _ in world.zones[-1].tiles) == px


def test_a_volatile_champion_bursts_on_its_side(kit, monkeypatch):
    world, px, py = field(kit, True, "warrior", 4)
    foe = hunter(kit, world, px + 3, py)
    monkeypatch.setattr(
        "aog.systems.champions.champion_endings.ChampionRules.has", lambda *_: True
    )
    ChampionEndings(kit.rules.zones).after(world, foe, [])
    zone = world.zones[-1]
    assert zone.effect_key == BURST_ZONE and max(x for x, _ in zone.tiles) == px + 3
