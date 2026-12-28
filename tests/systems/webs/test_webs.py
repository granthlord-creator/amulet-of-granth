"""
Classes or Structs:
    None

Purpose:
    This module checks that webs slow the hero, spare monsters and burn away.
    A web must never be a wall, and fire must always be an answer to it.
    Spiders that wait on a floor must already have a web beside them.

Description:
    The tests lay webs through WebRules and pass time with the real ZoneSystem.
    Fire comes from burning creatures and from fire spells of the hero.
    Floors are entered through the FloorSystem, so the webs arrive the normal way.
"""

from __future__ import annotations

import pytest

from aog.systems.crafts.constants import WEB
from aog.systems.webs.web_rules import WebRules


@pytest.fixture
def field(kit):
    world = kit.open_field(kit.world(5))
    x, y = world.player.position.point
    spider = kit.place(world, "cave_spider", (x + 5, y))
    WebRules(kit.rules.zones).spin_before(world, spider, [])
    return world


def webs(world):
    return [z for z in world.zones if z.effect_key == WEB]


def test_a_web_slows_the_hero_and_spares_monsters(kit, field):
    web = webs(field)[0]
    orc = kit.place(field, "orc", web.tiles[0])
    kit.rules.zones.tick(field, [])
    assert "slowed" not in orc.status.buffs and "sloth" not in field.player.status.buffs
    orc.alive = False
    field.player.position.move_to(*web.tiles[0])
    kit.rules.zones.tick(field, [])
    assert {"slowed", "sloth"} & set(field.player.status.buffs)
    assert webs(field)


def test_a_burning_creature_burns_the_web(kit, field):
    web = webs(field)[0]
    orc = kit.place(field, "orc", web.tiles[0])
    kit.rules.afflictions.apply_dot(orc, "burn", 3, 3, [])
    kit.rules.zones.tick(field, [])
    kit.rules.zones.tick(field, [])
    assert not webs(field)


def test_fire_burns_the_whole_web_but_only_where_it_touches(field):
    web = webs(field)[0]
    x, y = field.player.position.point
    assert not WebRules.burn(field, ((x - 5, y - 5),)) and webs(field)
    assert WebRules.burn(field, (web.tiles[-1],)) and not webs(field)


def test_a_fire_missile_burns_the_web_it_ends_on(kit, field):
    web = webs(field)[0]
    kit.place(field, "orc", web.tiles[0])
    spell = next(
        s
        for s in kit.content.spells.values()
        if "fire" in s.schools and s.is_projectile and not s.monster_only
    )
    kit.rules.spells.get(spell.key).cast(field, field.player, web.tiles[0], [])
    for _ in range(12):
        kit.rules.time._projectiles.advance(field, 100, [])
    assert not webs(field)


def test_waiting_spiders_have_webs_when_the_hero_arrives(kit):
    found = 0
    for seed in range(3):
        world = kit.world(seed)
        for floor in range(4, 13):
            kit.rules.floors.enter(world, floor)
            spiders = [m for m in world.monsters() if m.monster.kind == "cave_spider"]
            assert len(webs(world)) <= len(spiders)
            found += len(webs(world))
            walkable = world.game_map.walkable
            assert all(walkable[tile] for web in webs(world) for tile in web.tiles)
    assert found
