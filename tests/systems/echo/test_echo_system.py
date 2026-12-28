"""
Classes or Structs:
    None

Purpose:
    This module tests what an Echo does once the player acts after a rewind.
    It must repeat the erased turns exactly, with half the power, and then fade.
    Its kills must reward the real player and it must never copy items.

Description:
    Tests build a small open field with the GameKit and rewind real timeline turns.
    Damage is compared with the same seeded blow struck by the player.
    Monsters are placed by hand so every fight is predictable.
"""

from __future__ import annotations

import pytest

from aog.ecs.echo_scope import EchoScope
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.echo.foe_picker import FoePicker


def field(kit, class_key="warrior", race_key="human"):
    timeline = kit.timeline(3, class_key, race_key)
    kit.open_field(timeline.world)
    return timeline


def dummy(kit, timeline, dx, dy=0, hp=500):
    """A sturdy enemy that does not act."""
    px, py = timeline.world.player.position.point
    monster = kit.place(timeline.world, "goblin", (px + dx, py + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    monster.status.buffs["frozen"] = 99
    monster.awareness.notice((px, py))
    return monster


def test_rewinds_in_a_row_make_one_echo_at_the_recorded_places(kit):
    tl = field(kit)
    x, y = tl.world.player.position.point
    for _ in range(3):
        kit.step(tl, "move", 1, 0)
    for _ in range(3):
        assert tl.rewind(1)
    assert tl.world.echo is None and tl.echo_turns == 3
    for turn in (1, 2, 3):
        kit.step(tl, "move", 0, 1)
        echo = tl.world.echo
        assert echo.body.position.point == (x + turn, y)
        assert echo.active == (turn < 3)
    assert tl.world.player.position.point == (x, y + 3)


def test_echo_blow_lands_on_the_same_tile_for_half_damage(kit):
    tl = field(kit)
    monster = dummy(kit, tl, 1)
    kit.step(tl, "move", 1, 0)
    assert tl.world.entity(monster.eid).health.hp < 500
    tl.rewind(1)
    kit.step(tl, "wait")
    dealt = 500 - tl.world.entity(monster.eid).health.hp
    assert dealt > 0
    full = kit.rules.stats.derive(tl.world.player)
    assert dealt <= (full.phys_max * 2 + full.elemental) // 2


def test_echo_misses_when_the_enemy_is_gone(kit):
    tl = field(kit)
    monster = dummy(kit, tl, 1)
    kit.step(tl, "move", 1, 0)
    tl.rewind(1)
    x, y = tl.world.player.position.point
    tl.world.entity(monster.eid).position.move_to(x + 4, y)
    kit.step(tl, "wait")
    assert tl.world.entity(monster.eid).health.hp == 500
    assert any("empty air" in line for line in tl.world.messages.lines)


def test_final_damage_is_halved_once(kit):
    results = []
    for is_echo in (False, True):
        world = kit.open_field(kit.world(3))
        x, y = world.player.position.point
        monster = kit.place(world, "skeleton", (x + 1, y))
        monster.health.hp = 500
        world.player.is_echo = is_echo
        kit.rules.combat.player_attack(world, world.player, monster, [])
        results.append(500 - monster.health.hp)
    assert results[1] == max(1, results[0] // 2)


@pytest.mark.parametrize("class_key", ["warrior", "rogue", "paladin", "monk"])
def test_echo_has_half_the_defenses(kit, class_key):
    player = kit.world(1, class_key).player
    full = kit.rules.stats.derive(player)
    player.is_echo = True
    weak = kit.rules.stats.derive(player)
    assert weak.max_hp == full.max_hp // 2
    assert weak.defense == EchoRules._share(full.defense)
    assert weak.stealth == EchoRules._share(full.stealth)
    assert (weak.speed, weak.attack_time) == (full.speed, full.attack_time)


def test_a_kill_by_the_echo_rewards_the_real_player(kit):
    tl = field(kit)
    monster = dummy(kit, tl, 1)
    kit.step(tl, "move", 1, 0)
    tl.rewind(1)
    tl.world.entity(monster.eid).health.hp = 1
    kit.step(tl, "wait")
    assert not tl.world.entity(monster.eid).alive
    assert tl.world.player.progression.xp > 0 and tl.world.kills == 1


def test_monsters_can_cut_the_echo_down(kit):
    tl = field(kit)
    kit.step(tl, "wait")
    tl.rewind(1)
    world = tl.world
    kit.rules.echoes.summon(world, tl._recording)
    x, y = world.player.position.point
    world.player.position.move_to(x - 6, y)
    kit.rules.fov.update(world)
    monster = kit.place(world, "hunter", (x + 1, y))
    assert FoePicker.pick(world, monster) is world.echo.body
    hero_hp, echo_hp = world.player.health.hp, world.echo.body.health.hp
    for _ in range(40):
        if not world.echo.active:
            break
        with EchoScope(world, world.echo):
            kit.rules.combat.monster_attack(world, monster, world.player, [])
    assert echo_hp == kit.rules.stats.max_hp(world.player) // 2
    assert not world.echo.active and world.player.alive
    assert world.player.health.hp == hero_hp
    assert FoePicker.pick(world, monster) is world.player


def test_echo_arrows_cost_nothing_and_leave_nothing(kit):
    tl = field(kit, "ranger")
    slots = tl.world.player.equipment.slots
    slots.clear()
    slots["hand1"], slots["ammo"] = "oak_longbow", "arrows*20"
    monster = dummy(kit, tl, 4)
    target = monster.position.point
    assert kit.step(tl, "fire", *target) is not None
    tl.rewind(1)
    for _ in range(4):
        kit.step(tl, "wait")
    assert tl.world.entity(monster.eid).health.hp < 500
    assert tl.world.player.equipment.slots["ammo"] == "arrows*20"
    assert not tl.world.floor_items or tl.world.floor_items.keys().isdisjoint({target})


def test_echo_stops_at_the_stairs(kit):
    tl = kit.timeline(8)
    kit.clear_monsters(tl.world)
    tl.world.player.position.move_to(*tl.world.game_map.stairs_down)
    kit.step(tl, "wait")
    kit.step(tl, "stairs")
    tl.rewind(2)
    assert tl.echo_turns == 1
    kit.step(tl, "stairs")
    assert tl.world.floor == 2 and tl.world.echo is None
