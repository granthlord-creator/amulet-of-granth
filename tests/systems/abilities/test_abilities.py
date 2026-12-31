"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the shared rules of class abilities.
    They cover which class has what, recharging and refusals without a target.
    A broken shared rule would affect every class at once.

Description:
    The kit fixture supplies loaded content and wired rules.
    Worlds are open fields, so walls never get in the way.
    Enemies get plenty of health, so they survive what is being measured.
"""

from __future__ import annotations

from aog.persistence.save_record import SaveRecord
from aog.timeline.world_fingerprint import WorldFingerprint


def field(kit, klass: str, race: str = "human", seed: int = 7):
    world = kit.open_field(kit.world(seed, klass, race))
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    return world


def foe(kit, world, dx: int, dy: int = 0, kind: str = "orc", hp: int = 500):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    monster.awareness.notice((x, y))
    return monster


SETS = {
    "warrior": ("shield_bash", "brace", "switch"),
    "rogue": ("kunai", "poisoned_blade"),
    "berserker": ("rampage", "blood_call"),
    "paladin": ("holy_ground", "aegis"),
        "ranger": ("falcon", "disengage"),
    "monk": ("throw", "flowing_water"),
    "alchemist": ("bomb", "distill"),
    "blood_warlock": ("blood_curse", "blood_harvest"),
    "elementalist": ("elemental_bolt", "elemental_burst"),
}


def test_every_class_has_its_own_abilities(kit):
    registry = kit.rules.abilities
    for klass, keys in SETS.items():
        world = field(kit, klass)
        assert registry.for_player(world.player) == keys, klass
    assert registry.unavailable(world, world.player, "aegis") == "Unknown ability"
    everything = [key for keys in SETS.values() for key in keys] + ["cleave"]
    paths = kit.content.paths.values()
    everything += [o.key for p in paths for s in p.steps for o in s.options if o.ability]
    everything += [power.ability for god in kit.content.gods.values() for power in god.powers]
    assert sorted(everything) == sorted(registry.keys)


def test_abilities_refuse_without_targets(kit):
    for klass, key in (
        ("warrior", "shield_bash"),
        ("berserker", "blood_call"),
        ("monk", "throw"),
        ("alchemist", "bomb"),
        ("blood_warlock", "blood_curse"),
        ("blood_warlock", "blood_harvest"),
    ):
        world = field(kit, klass)
        assert kit.rules.abilities.unavailable(world, world.player, key) is not None, key
        x, y = world.player.position.point
        assert kit.perform(world, "ability", key) is None
        assert kit.perform(world, "ability", key, x + 1, y) is None


def test_humans_recharge_sooner(kit):
    left = {}
    for race in ("human", "high_elf"):
        world = field(kit, "berserker", race)
        assert kit.perform(world, "ability", "rampage") is not None
        left[race] = world.cooldowns["rampage"]
    assert left["human"] < left["high_elf"]


def test_targeted_abilities_can_aim_for_you(kit):
    for klass, key in (
        ("rogue", "kunai"),
        ("monk", "throw"),
        ("ranger", "falcon"),
        ("ranger", "disengage"),
        ("alchemist", "bomb"),
        ("blood_warlock", "blood_curse"),
    ):
        world = field(kit, klass)
        foe(kit, world, 1)
        tile = kit.rules.abilities.auto_tile(world, world.player, key)
        assert tile is not None and kit.perform(world, "ability", key, *tile) is not None, key


def test_every_class_replays_and_rewinds_its_abilities(kit):
    for klass in SETS:
        timeline = kit.timeline(23, klass)
        kit.play(timeline, 6, seed=2)
        used = 0
        for _ in range(12):
            world, player = timeline.world, timeline.world.player
            for key in kit.rules.abilities.for_player(player):
                tile = kit.rules.abilities.auto_tile(world, player, key) or ()
                used += kit.step(timeline, "ability", key, *tile) is not None
            kit.step(timeline, "wait")
        text = kit.serializer.to_record(timeline).to_json()
        loaded = kit.serializer.restore(SaveRecord.from_json(text))
        assert WorldFingerprint.of(loaded.world) == WorldFingerprint.of(timeline.world), klass
        aimed = ("monk", "ranger", "alchemist", "blood_warlock", "elementalist")
        assert used or klass in aimed, klass
