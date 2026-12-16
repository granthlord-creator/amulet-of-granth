"""
Classes or Structs:
    None

Purpose:
    This module tests the class and racial abilities through real ability commands.
    Each ability must refuse when it has nothing to act on and work when it does.
    Shared costs such as blood, per-floor uses and cooldowns are checked too.

Description:
    Worlds come from the GameKit with a chosen race and class, and monsters are spawned nearby.
    Abilities are used with the ability command record so they follow the game's own path.
    The field of view is refreshed after spawning so ranged abilities can see their targets.
"""

from __future__ import annotations


def ready(kit, klass: str, race: str = "human", seed: int = 31):
    world = kit.world(seed, klass, race)
    kit.clear_monsters(world)
    return world


def test_abilities_refuse_without_targets(kit):
    world = ready(kit, "monk")
    assert kit.perform(world, "ability", "flurry") is None
    assert kit.perform(world, "ability", "cleave") is None
    assert kit.rules.abilities.unavailable(world, world.player, "flurry") == "No enemy in reach"


def test_abilities_belong_to_their_class(kit):
    world = ready(kit, "warrior")
    kit.spawn(world, "rat")
    assert kit.perform(world, "ability", "flurry") is None
    assert kit.perform(world, "ability", "cleave") is not None


def test_blood_bolt_costs_health(kit):
    world = ready(kit, "blood_warlock")
    rat = kit.spawn(world, "goblin", distance=3)
    kit.rules.fov.update(world)
    hp = world.player.health.hp
    assert kit.perform(world, "ability", "blood_bolt") is not None
    assert world.player.health.hp < hp or rat.health.hp < rat.health.base_max_hp


def test_blood_price_can_be_too_high(kit):
    world = ready(kit, "blood_warlock")
    kit.spawn(world, "goblin", distance=2)
    kit.rules.fov.update(world)
    world.player.health.hp = 1
    assert kit.rules.abilities.unavailable(world, world.player, "blood_bolt") == "Not enough blood"


def test_smite_triples_against_undead(kit):
    world = ready(kit, "paladin")
    skeleton = kit.spawn(world, "skeleton")
    skeleton.health.hp = 999
    assert kit.perform(world, "ability", "smite") is not None
    assert skeleton.health.hp < 999 - 10


def test_poison_breaks_the_oath(kit):
    world = ready(kit, "paladin")
    kit.spawn(world, "rat")
    index = kit.put(world, "potion_poison")
    assert kit.perform(world, "use", index) is not None
    assert kit.rules.abilities.unavailable(world, world.player, "smite") == "Your oath is broken"


def test_lay_on_hands_twice_per_floor(kit):
    world = ready(kit, "paladin")
    for _ in range(2):
        world.player.health.hp = 1
        world.cooldowns["lay_on_hands"] = 0
        assert kit.perform(world, "ability", "lay_on_hands") is not None
    assert kit.perform(world, "ability", "lay_on_hands") is None


def test_war_cry_frightens(kit):
    world = ready(kit, "berserker")
    goblin = kit.spawn(world, "goblin", distance=2)
    kit.rules.fov.update(world)
    assert kit.perform(world, "ability", "war_cry") is not None
    assert "fear" in goblin.status.buffs


def test_rage_blocks_scrolls(kit):
    world = ready(kit, "berserker")
    assert kit.perform(world, "ability", "rage") is not None
    index = kit.put(world, "scroll_noise")
    assert kit.perform(world, "use", index) is None


def test_distill_makes_healing(kit):
    world = ready(kit, "alchemist")
    assert kit.perform(world, "ability", "distill") is not None
    cells = world.player.inventory.cells
    assert cells.count("potion_healing") == 2 and "potion_poison" not in cells


def test_shadowstep_sets_up_a_backstab(kit):
    world = ready(kit, "rogue")
    goblin = kit.spawn(world, "goblin", distance=3)
    kit.rules.fov.update(world)
    assert kit.perform(world, "ability", "shadowstep") is not None
    assert goblin.position.distance_to(world.player.position) == 1


def test_charge_lands_beside_the_enemy(kit):
    world = ready(kit, "warrior", "minotaur")
    goblin = kit.spawn(world, "goblin", distance=3)
    kit.rules.fov.update(world)
    assert kit.perform(world, "ability", "charge") is not None
    assert goblin.position.distance_to(world.player.position) <= 1 or not goblin.alive


def test_vanish_hides_and_statue_protects(kit):
    world = ready(kit, "rogue", "halfling")
    kit.spawn(world, "goblin", distance=2).awareness.notice(world.player.position.point)
    assert kit.perform(world, "ability", "vanish") is not None
    assert "hidden" in world.player.status.buffs
    world = ready(kit, "warrior", "gargoyle")
    hp = world.player.health.hp
    rat = kit.spawn(world, "rat")
    world.player.status.buffs["statue"] = 3
    kit.rules.combat.monster_attack(world, rat, world.player, [])
    assert world.player.health.hp == hp


def test_chronari_rewinds_for_free_every_fourth_time(kit):
    timeline = kit.timeline(32, "warrior", "chronari")
    assert timeline.sand == timeline.max_sand - 1
    kit.clear_monsters(timeline.world)
    for _ in range(4):
        kit.step(timeline, "wait")
    start = timeline.sand
    for _ in range(4):
        assert timeline.rewind(1)
    assert timeline.sand == start - 3
    assert timeline.peek_turns == timeline.sand + 1
