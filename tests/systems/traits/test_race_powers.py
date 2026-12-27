"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the passive power of every race.
    Races have no button any more, so nothing on screen would show that one stopped working.
    They also cover the weaknesses that classes and races carry.

Description:
    Worlds are open fields, so walls never get in the way.
    Enemies get plenty of health, so they survive what is being measured.
    Rewinding is tested on a real timeline, because the Chronari depend on it.
"""

from __future__ import annotations


def field(kit, klass: str, race: str = "human", seed: int = 7):
    world = kit.open_field(kit.world(seed, klass, race))
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    return world


def foe(kit, world, dx: int, dy: int = 0, kind: str = "orc"):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = 500
    monster.awareness.notice((x, y))
    return monster


def charge(kit, race: str, steps: int, seed: int) -> int:
    world = field(kit, "berserker", race)
    world.player.progression.stats["dex"] = 60
    target = foe(kit, world, steps + 1)
    target.energy.energy = -5000
    for _ in range(steps):
        assert kit.perform(world, "move", 1, 0) is not None
    world.rng.seed(seed)
    kit.perform(world, "move", 1, 0)
    return 500 - target.health.hp


def test_a_minotaur_needs_a_run_up(kit):
    seeds = range(6)
    far = sum(charge(kit, "minotaur", 3, seed) for seed in seeds)
    near = sum(charge(kit, "minotaur", 1, seed) for seed in seeds)
    assert far > near * 1.3
    assert sum(charge(kit, "human", 3, s) for s in seeds) < far


def test_a_gargoyle_turns_to_stone_until_it_acts(kit):
    world = field(kit, "warrior", "gargoyle")
    kit.perform(world, "wait")
    assert "stone_stance" in world.player.status.buffs
    kit.perform(world, "wait")
    assert "stone_stance" in world.player.status.buffs
    kit.perform(world, "move", 1, 0)
    assert "stone_stance" not in world.player.status.buffs


def test_a_chronari_leaves_a_rewind_hasted(kit):
    for race in ("chronari", "human"):
        timeline = kit.timeline(5, "warrior", race)
        for _ in range(4):
            kit.step(timeline, "wait")
        assert timeline.rewind(2)
        assert ("haste" in timeline.world.player.status.buffs) == (race == "chronari")


def test_burning_blood_sets_attackers_on_fire(kit):
    for race in ("ashborn", "human"):
        world = field(kit, "warrior", race)
        world.player.progression.stats["dex"] = -50
        orc = foe(kit, world, 1)
        for _ in range(40):
            world.player.health.hp = 500
            kit.rules.combat.monster_attack(world, orc, world.player, [])
        assert ("burn" in orc.status.dots) == (race == "ashborn")


def test_an_elf_answers_a_dodge_with_a_crit(kit):
    world = field(kit, "rogue", "high_elf")
    world.player.progression.stats["dex"] = 60
    orc = foe(kit, world, 1)
    for _ in range(40):
        kit.rules.combat.monster_attack(world, orc, world.player, [])
    assert "keen_moment" in world.player.status.buffs


def test_enemies_lose_a_halfling_quickly(kit):
    knows = {}
    for race in ("halfling", "human"):
        world = field(kit, "warrior", race)
        orc = foe(kit, world, 9)
        px, py = world.player.position.point
        world.game_map.transparent[px + 4, :] = False
        world.game_map.walkable[px + 4, :] = False
        world.game_map.walkable[px + 4, py + 9] = True
        kit.rules.fov.update(world)
        for _ in range(4):
            kit.perform(world, "wait")
        knows[race] = orc.awareness.aware
    assert knows == {"halfling": False, "human": True}


def test_frail_heroes_gain_less_from_vitality(kit):
    gains = {}
    for klass in ("rogue", "warrior"):
        world = field(kit, klass)
        before = kit.rules.stats.max_hp(world.player)
        world.player.progression.stats["vit"] += 10
        gains[klass] = kit.rules.stats.max_hp(world.player) - before
    assert gains == {"rogue": 15, "warrior": 20}


def test_rogues_are_clumsy_with_two_handers(kit):
    damage = {}
    for klass in ("rogue", "alchemist"):
        player = field(kit, klass).player
        player.progression.stats["str"] = 0
        player.equipment.slots.clear()
        player.equipment.slots["hand1"] = "iron_greatsword"
        damage[klass] = kit.rules.stats.derive(player).phys_max
    assert damage["rogue"] < damage["alchemist"]
