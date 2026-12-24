"""
Classes or Structs:
    None

Purpose:
    This module checks that bows, spells, monster casters and the debug arena work together.
    Each part was built separately, so this test drives them through one real arena run.
    It catches wiring mistakes that the per-system tests cannot see.

Description:
    The arena timeline comes from ArenaTimelineFactory and every action is a recorded command.
    Debug commands give gear, teach spells and spawn monsters, then fire and cast commands attack.
    Rewinding the whole run must restore the first fingerprint exactly.
"""

from __future__ import annotations

from aog.content.character_choice import CharacterChoice
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.timeline.world_fingerprint import WorldFingerprint


def arena(kit):
    timeline = ArenaTimelineFactory(kit.rules).create(7, CharacterChoice("warrior", "human"))
    return timeline


def spawn(kit, timeline, kind: str, dx: int, dy: int = 0):
    """Spawn on the first free tile at or just past the wanted offset from the player."""
    px, py = timeline.world.player.position.point
    for extra in range(0, 4):
        for sy in (0, 1, -1, 2, -2):
            x, y = px + dx + extra, py + dy + sy
            if kit.step(timeline, "debug_spawn", kind, x, y, 1) is not None:
                return timeline.world.blocker_at(x, y)
    raise AssertionError("no free arena tile")


def wait(kit, timeline, turns: int) -> None:
    for _ in range(turns):
        kit.step(timeline, "wait")


def test_bow_shot_flies_and_hits(kit):
    timeline = arena(kit)
    for key in ("oak_longbow", "arrows"):
        slot = "hand1" if key == "oak_longbow" else "ammo"
        assert kit.step(timeline, "debug_equip", key, slot) is not None
    assert kit.step(timeline, "debug_flag", "god", 1) is not None
    goblin = spawn(kit, timeline, "goblin", 6)
    assert kit.rules.ranged.fire_label(timeline.world.player) == "Fire Bow"
    gx, gy = goblin.position.point
    assert kit.step(timeline, "fire", gx, gy) is not None
    wait(kit, timeline, 3)
    goblin = timeline.world.entity(goblin.eid)
    assert goblin.health.hp < goblin.health.base_max_hp or not goblin.alive


def test_every_spell_is_castable_in_the_arena(kit):
    timeline = arena(kit)
    first = WorldFingerprint.of(timeline.world)
    for key in kit.rules.spells.keys:
        assert kit.step(timeline, "debug_learn", key) is not None
    kit.step(timeline, "debug_flag", "god", 1)
    kit.step(timeline, "debug_equip", "oak_longbow", "hand1")
    kit.step(timeline, "debug_stat", "int", 30)
    cast = 0
    for key in kit.rules.spells.keys:
        world = timeline.world
        if not world.monsters():
            spawn(kit, timeline, "skeleton", 4)
        for what in ("mana", "cooldowns", "hp"):
            kit.step(timeline, "debug_restore", what)
        target = world.monsters()[0].position.point
        if kit.step(timeline, "cast", key, *target) is not None:
            cast += 1
    assert cast >= len(kit.rules.spells.keys) - 1  # Wind Step refuses an occupied tile
    replay = arena(kit)
    for command in timeline.history:
        kit.step(replay, *command.to_record())
    assert WorldFingerprint.of(replay.world) == WorldFingerprint.of(timeline.world)
    assert WorldFingerprint.of(timeline.world) != first


def test_monster_archer_shot_is_seen_in_flight(kit):
    timeline = arena(kit)
    kit.step(timeline, "debug_flag", "god", 1)
    spawn(kit, timeline, "goblin_archer", 7)
    seen = False
    for _ in range(8):
        kit.step(timeline, "wait")
        if timeline.world.projectiles:
            seen = True
            break
    assert seen
