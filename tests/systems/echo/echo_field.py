"""
Classes or Structs:
    None (shared helpers for the tests of the class Echoes).

Purpose:
    This module sets up the small fights that the Echo tests need.
    Every class Echo starts from an open field, a few enemies and a short rewind.
    Sharing the set-up keeps each test about one single rule.

Description:
    The helpers build on the kit fixture and always use the same seed.
    Enemies are frozen unless a test wakes them, so nothing moves by itself.
    Upgrades are added to the hero's talents directly, whatever the hero's level is.
"""

from __future__ import annotations


def field(kit, class_key, *talents, race_key="human"):
    timeline = kit.timeline(3, class_key, race_key)
    world = kit.open_field(timeline.world)
    world.player.progression.talents.extend(talents)
    world.player.health.hp = world.player.health.base_max_hp = 300
    return timeline


def foe(kit, timeline, dx, dy=0, hp=500, kind="goblin", still=True, aware=True):
    px, py = timeline.world.player.position.point
    monster = kit.place(timeline.world, kind, (px + dx, py + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    if still:
        monster.status.buffs["frozen"] = 99
    if aware:
        monster.awareness.notice((px, py))
    return monster


def lost(timeline, monster):
    """How much health an enemy has lost by now."""
    health = timeline.world.entity(monster.eid).health
    return health.base_max_hp - health.hp


def rewind(kit, timeline, *turns):
    """Play these turns and take all of them back."""
    for turn in turns:
        assert kit.step(timeline, *turn) is not None, turn
    timeline.sand = 9
    for _ in turns:
        assert timeline.rewind(1)
