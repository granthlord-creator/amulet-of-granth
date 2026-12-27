"""
Classes or Structs:
    None

Purpose:
    This module tests monsters that cast spells and shoot arrows at the player.
    Their missiles must be visible in flight, and a player who steps aside must be able to dodge.
    Monster casting must stay deterministic so replays, rewinds and peeks match exactly.

Description:
    Tests place caster monsters in an open field and let time pass with wait commands.
    Two cloned worlds driven by the same commands must end with identical fingerprints.
    A natural run is saved and replayed through the serializer and compared the same way.
"""

from __future__ import annotations

from aog.persistence.save_record import SaveRecord
from aog.systems.spells.constants import MONSTER_COOLDOWN_PREFIX
from aog.timeline.world_fingerprint import WorldFingerprint


def field_with(kit, kind: str, distance: int = 5, seed: int = 8):
    world = kit.open_field(kit.world(seed))
    px, py = world.player.position.point
    monster = kit.place(world, kind, (px + distance, py))
    monster.awareness.notice((px, py))
    return world, monster


def test_goblin_archer_shoots_a_visible_arrow(kit):
    world, archer = field_with(kit, "goblin_archer")
    seen = False
    for _ in range(6):
        kit.perform(world, "wait")
        seen = seen or any(p.owner_eid == archer.eid for p in world.projectiles)
    assert seen


def test_arrow_can_be_dodged(kit):
    world, archer = field_with(kit, "goblin_archer", distance=7)
    archer.status.buffs["rooted"] = 30
    for _ in range(10):
        kit.perform(world, "wait")
        if any(p.owner_eid == archer.eid for p in world.projectiles):
            break
    assert world.projectiles
    archer.status.buffs["cd_goblin_arrow"] = 99
    hp = world.player.health.hp
    kit.perform(world, "move", 0, 1)
    kit.perform(world, "move", 0, 1)
    assert world.player.health.hp == hp
    assert not [p for p in world.projectiles if p.owner_eid == archer.eid]


def test_caster_cooldowns_live_in_world_state(kit):
    world, shaman = field_with(kit, "frost_shaman")
    cooled = False
    for _ in range(8):
        kit.perform(world, "wait")
        cooled = cooled or any(key.startswith("cd_") for key in shaman.status.buffs)
    assert cooled


def test_monster_casting_is_deterministic(kit):
    world, _ = field_with(kit, "storm_caller")
    kit.place(world, "pyromancer", (world.player.position.x - 5, world.player.position.y))
    copy = world.clone()
    for target in (world, copy):
        for _ in range(8):
            kit.perform(target, "wait")
    assert WorldFingerprint.of(world) == WorldFingerprint.of(copy)


def test_replay_with_casters_matches(kit):
    tl = kit.timeline(12, "blood_warlock")
    kit.play(tl, 150, seed=3)
    text = kit.serializer.to_record(tl).to_json()
    again = kit.serializer.restore(SaveRecord.from_json(text))
    assert WorldFingerprint.of(again.world) == WorldFingerprint.of(tl.world)


def test_peek_matches_the_future_with_casters(kit):
    tl = kit.timeline(14)
    world = kit.open_field(tl.world)
    px, py = world.player.position.point
    for kind, dx in (("goblin_archer", 6), ("frost_shaman", -5)):
        kit.place(world, kind, (px + dx, py)).awareness.notice((px, py))
    preview = tl.peek(3)
    for frame in preview.frames:
        kit.step(tl, "wait")
        assert frame.player_hp == tl.world.player.health.hp
        assert frame.position_map() == {m.eid: m.position.point for m in tl.world.monsters()}


def test_casters_spawn_on_early_floors(kit):
    kinds = set()
    for seed in range(1, 30):
        world = kit.world(seed)
        kinds |= {m.monster.kind for m in world.monsters()}
        kinds |= {m.monster.kind for f in world.floors.values() for m in f.monsters}
    assert {"goblin_archer", "bog_witch"} <= kinds


def test_monsters_keep_their_own_pace_with_shared_spells(kit):
    for template in kit.content.spells.values():
        assert template.monster_cooldown <= template.cooldown, template.key
    world, caller = field_with(kit, "storm_caller")
    world.player.health.hp, waits = 900, []
    for _ in range(12):
        kit.perform(world, "wait")
        waits.append(caller.status.buffs.get(MONSTER_COOLDOWN_PREFIX + "spark", 0))
    assert 0 < max(waits) <= kit.content.spells["spark"].monster_cooldown + 1
