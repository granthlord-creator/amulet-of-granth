"""
Classes or Structs:
    None

Purpose:
    This module tests the relics of all eight gods.
    It covers the offer, who may wear them and what each of them does.
    A relic is only worth its slot if its one sentence is true.

Description:
    Every test puts a hero with enough Favour on an open field and dresses them in one relic.
    Situations are built by hand, so no dice decide the outcome.
    The helpers come from the tests of the gods themselves.
"""

from __future__ import annotations

import pytest

from aog.ai.chase_ai import ChaseAi
from aog.content.constants import SLEEPING
from aog.systems.faith.blessed_hide import BlessedHide
from aog.systems.faith.relic_guard import RelicGuard
from aog.systems.projectiles.projectile_system import ProjectileSystem
from tests.systems.faith.test_faith import field, slay, victim
from tests.systems.faith.test_second_gifts import near, sturdy, use


def wearing(kit, god: str, relic: str, favour: int = 60, klass: str = "warrior"):
    world = field(kit, god, favour, klass)
    world.hero.faith.relic_offered = True
    item = kit.content.item(relic)
    world.hero.equipment.slots[item.slots[0]] = relic
    return world


def mods(kit, world):
    return kit.rules.modifiers.of(world.hero)


def test_every_god_has_three_relics_nobody_else_can_wear(kit):
    for god in kit.content.gods.values():
        assert len(god.relics) == 3 and god.relic_line
        for key in god.relics:
            item = kit.content.item(key)
            assert item.unique and item.relic == god.key and not item.resists and item.weight == 0
            assert item.kind not in ("weapon", "offhand", "helmet")
            assert set(item.mods) == {key}
            world = field(kit, god.key, 59)
            assert "devout" in kit.rules.gear_rules.forbidden(world.hero, key)
            world.hero.faith.favour = 60
            assert kit.rules.gear_rules.forbidden(world.hero, key) is None


def test_the_offer_comes_once_and_one_is_kept(kit):
    world = field(kit, "ulla", 60)
    kit.perform(world, "wait")
    assert world.item_offers == [kit.content.gods["ulla"].relics]
    kit.perform(world, "take", 1)
    assert "old_bandages" in world.hero.inventory.cells and not world.item_offers
    kit.perform(world, "wait")
    assert not world.item_offers


def test_a_relic_slips_off_and_goes_home(kit):
    world = wearing(kit, "ulla", "marching_boots")
    world.hero.faith.favour = 59
    kit.perform(world, "wait")
    assert "boots" not in world.hero.equipment.slots
    index = world.hero.inventory.cells.index("marching_boots")
    assert kit.perform(world, "equip", index, "boots") is None
    assert kit.perform(world, "destroy_inv", index) is None
    world.hero.faith.favour = 60
    assert kit.perform(world, "equip", index, "boots") is not None
    world.altars[world.player.position.point] = "hroth"
    kit.perform(world, "pray", "hroth")
    worn = world.hero.equipment.slots.values()
    assert "marching_boots" not in [*worn, *world.hero.inventory.cells]


def test_second_pair_of_hands(kit):
    world = wearing(kit, "gorrum", "second_hands")
    world.hero.equipment.slots.pop("hand2", None)
    world.hero.equipment.slots.update(armor="iron_chainmail", helmet="iron_helm")
    world.hero.inventory.cells[0] = "scroll_enchant_armor"
    kit.perform(world, "use", 0)
    slots = world.hero.equipment.slots
    assert slots["armor"].endswith("+1") and slots["helmet"] == "iron_helm+1"


def test_sooty_belt_keeps_temper_through_the_fight(kit):
    world = wearing(kit, "gorrum", "sooty_belt")
    orc = sturdy(kit, world, 1)
    kit.perform(world, "wait")
    use(kit, world, "temper")
    for _ in range(12):
        kit.perform(world, "wait")
    assert "temper" in world.hero.status.buffs
    world.hero.health.hp = 50
    slay(kit, world, orc)
    for _ in range(9):
        kit.perform(world, "wait")
    assert "temper" not in world.hero.status.buffs


def test_measuring_ring_keeps_gear_fresh(kit):
    world = wearing(kit, "gorrum", "measuring_ring")
    world.hero.inventory.cells[0] = "steel_helm"
    kit.perform(world, "equip", 0, "helmet")
    assert world.hero.faith.fresh["steel_helm"] == 5


def test_felt_slippers_and_loud_shirt(kit):
    for god, relic, asleep, awake in (
        ("hush", "felt_slippers", 0.0, None),
        ("hroth", "loud_shirt", None, 100.0),
    ):
        world = wearing(kit, god, relic)
        sleeper = victim(kit, world, 2, aware=False)
        sleeper.monster.pastime.kind = SLEEPING
        walker = victim(kit, world, 0, 2, aware=False)
        walker.monster.pastime.settle()
        kit.rules.fov.update(world)
        chances = [kit.rules.stealth.notice_chance(world, m) for m in (sleeper, walker)]
        for chance, expected in zip(chances, (asleep, awake)):
            assert chance == expected if expected is not None else 0 < chance < 100


def test_first_blow_at_a_loud_shirt_misses(kit):
    world = wearing(kit, "hroth", "loud_shirt")
    orc = sturdy(kit, world, 1)
    worn = mods(kit, world)
    assert RelicGuard.spoils(world.hero, orc, worn) and not RelicGuard.spoils(
        world.hero, orc, worn
    )


def test_soft_hands_silence(kit):
    world = wearing(kit, "hush", "soft_hands")
    orc = sturdy(kit, world, 1, aware=False)
    kit.perform(world, "move", 1, 0)
    assert orc.health.hp < 500 and "gagged" in orc.status.buffs


def test_blank_face_ends_the_search(kit):
    world = wearing(kit, "hush", "blank_face")
    orc = sturdy(kit, world, 6)
    chase = orc.awareness
    world.hero.position.move_to(*near(world, -3))
    world.visible[:] = False
    ai = ChaseAi.__new__(ChaseAi)
    ai._combat = kit.rules.combat
    assert not ai._slips_away(world.hero, orc) and ai._slips_away(world.hero, orc)
    assert not chase.aware


def test_green_thumb_and_thorns(kit):
    world = wearing(kit, "veshka", "green_thumb")
    orc = victim(kit, world, 2)
    orc.status.bleed_turns = 3
    slay(kit, world, orc)
    assert world.hero.faith.redcaps == {(world.floor, *near(world, 2))}
    world = wearing(kit, "veshka", "thorn_ring")
    orc = sturdy(kit, world, 1)
    bled = []
    for _ in range(3):
        kit.perform(world, "move", 1, 0)
        bled.append(orc.status.bleed > 0)
    assert bled == [False, False, True]


def test_kitchen_apron_serves_twice(kit):
    world = wearing(kit, "veshka", "kitchen_apron")
    hero = world.hero
    hero.health.hp = 10
    hero.inventory.cells[0] = "potion_healing"
    kit.perform(world, "use", 0)
    healed = hero.health.hp
    assert hero.faith.apron >= (healed - 11) // 2
    for _ in range(6):
        kit.perform(world, "wait")
    assert hero.health.hp >= min(healed + hero.faith.apron, kit.rules.stats.max_hp(hero))


def test_night_lamp_burns_twice(kit):
    world = wearing(kit, "aldren", "night_lamp")
    stats = kit.rules.stats.derive(world.hero)
    left = [BlessedHide.soften(world, world.hero, 999, stats) for _ in range(3)]
    assert left[0] == left[1] == stats.max_hp // 3 and left[2] == 999


def test_sleepless_flare(kit):
    world = wearing(kit, "aldren", "sleepless_ring")
    orc, bones = sturdy(kit, world, 2), sturdy(kit, world, 0, 2, kind="skeleton")
    kit.rules.fov.update(world)
    use(kit, world, "flare")
    assert "burn" in bones.status.dots and "burn" not in orc.status.dots


def test_bookmark_hurries_one_power(kit):
    world = wearing(kit, "ozmund", "bookmark")
    kit.perform(world, "wait")
    floor, key = world.hero.faith.bookmark
    assert floor == world.floor and key in kit.rules.modifiers.ability_keys(world.hero)
    world.cooldowns[key] = 9
    kit.perform(world, "wait")
    assert world.cooldowns[key] == 7


def test_inky_ring_saves_one_scroll_per_floor(kit):
    world = wearing(kit, "ozmund", "inky_ring")
    cells = world.hero.inventory.cells
    cells[0] = "scroll_fog"
    kit.perform(world, "use", 0)
    assert cells[0] == "scroll_fog"
    kit.perform(world, "use", 0)
    assert cells[0] is None


def test_dog_eared_cape_gains_from_misses(kit):
    world = wearing(kit, "ozmund", "dog_eared_cape")
    orc = sturdy(kit, world, 5)
    world.cooldowns.update({"cleave": 3, "never_mind": 9})
    shots: ProjectileSystem = kit.rules.projectiles
    shot = shots.launch(world, orc, "nothing", (near(world, 4, 1), near(world, 3, 1)), 1, [])
    shots._end(world, shot, [], landed=False)
    assert world.cooldowns["never_mind"] == 7 and world.cooldowns["cleave"] == 3


def test_champions_belt_and_spotlight(kit):
    world = wearing(kit, "hroth", "champions_belt")
    orc, stats = sturdy(kit, world, 1), kit.rules.stats.derive(world.hero)
    boost = kit.rules.combat.outgoing.boost
    plain = boost(world, world.hero, orc, stats, True).factor
    for beaten, extra in ((2, 1.06), (50, 1.3)):
        world.hero.faith.trophies = beaten
        factor = boost(world, world.hero, orc, stats, True).factor
        assert factor == pytest.approx(plain * extra)
    world = wearing(kit, "hroth", "spotlight")
    one, other = sturdy(kit, world, 1), sturdy(kit, world, -1)
    kit.perform(world, "move", 1, 0)
    worn = mods(kit, world)
    hurt = [RelicGuard.spotlight(world.hero, m, 100, worn) for m in (one, other)]
    assert hurt == [100, 75]


def test_dented_medal_readies_the_longest_wait(kit):
    world = wearing(kit, "ulla", "dented_medal")
    sturdy(kit, world, 1)
    world.cooldowns["walk_it_off"] = 20
    world.hero.health.hp = kit.rules.stats.max_hp(world.hero) // 2 - 1
    kit.perform(world, "wait")
    assert world.cooldowns["walk_it_off"] == 0


def test_old_bandages_hold_at_a_quarter(kit):
    world = wearing(kit, "ulla", "old_bandages")
    hero, most = world.hero, kit.rules.stats.max_hp(world.hero)
    hero.health.hp = most // 4 + 2
    hero.status.poison, hero.status.poison_turns = 9, 5
    hero.status.dots["burn"] = [9, 5]
    for _ in range(3):
        kit.perform(world, "wait")
    assert hero.health.hp == most // 4


def test_marching_boots_hurry_the_hurt(kit):
    world = wearing(kit, "ulla", "marching_boots")
    whole = kit.rules.stats.derive(world.hero).speed
    world.hero.health.hp = 1
    assert kit.rules.stats.derive(world.hero).speed == whole * 115 // 100


def test_old_locket_shares_the_pain(kit):
    world = wearing(kit, "tamsin", "old_locket")
    foes = [sturdy(kit, world, 3), sturdy(kit, world, -3)]
    world.hero.faith.kept = 20
    kit.rules.fov.update(world)
    assert use(kit, world, "give_it_back", *near(world, 3)) is not None
    assert [m.health.hp for m in foes] == [490, 490]


def test_second_thoughts_ready_one_power(kit):
    world = wearing(kit, "tamsin", "second_thoughts")
    world.hero.faith.second_thought = True
    sturdy(kit, world, 1)
    for waits in (False, True):
        use(kit, world, "lend_me_tomorrow")
        assert (world.cooldowns["lend_me_tomorrow"] > 0) is waits
        world.hero.status.buffs.clear()

