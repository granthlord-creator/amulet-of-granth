"""
Classes or Structs:
    None

Purpose:
    These tests check difficult traits and traits that reward a setup.
    Every difficult trait must show both its good side and its price in play.
    A setup trait must do nothing until its condition is met.

Description:
    Heroes stand on an open field next to enemies with a lot of health.
    Crits are switched off, so two hits with the same seed can be compared.
    Traits are worn through real item keys, so their data is tested as well.
"""

from __future__ import annotations

import pytest

from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.traits.outgoing_damage_rules import OutgoingDamageRules
from aog.systems.trinkets.guard_traits import GuardTraits


@pytest.fixture(autouse=True)
def steady_dice(monkeypatch):
    monkeypatch.setattr(OutgoingDamageRules, "is_crit", staticmethod(lambda *_: False))


def field(kit, weapon: str = "elven_sword", klass: str = "warrior", **worn: str):
    world = kit.open_field(kit.world(3, klass))
    slots = world.player.equipment.slots
    slots.pop("hand2", None)
    slots["hand1"] = weapon
    slots.update(worn)
    world.player.health.hp = kit.rules.stats.max_hp(world.player)
    return world


def foe(kit, world, dx: int = 1, dy: int = 0, hp: int = 5000, aware: bool = True):
    x, y = world.player.position.point
    monster = kit.place(world, "orc", (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    monster.combat.base_defense = 0
    if aware:
        monster.awareness.notice((x, y))
        monster.status.buffs["frozen"] = 99
    world.visible[:] = True
    return monster


def hit(kit, weapon: str = "elven_sword", ready: tuple[str, ...] = (), **worn: str) -> int:
    world = field(kit, weapon, **worn)
    world.player.status.buffs.update(dict.fromkeys(ready, 1))
    target = foe(kit, world)
    kit.perform(world, "move", 1, 0)
    return 5000 - target.health.hp


def test_a_boastful_weapon_is_heard(kit):
    boastful = "elven_sword@awakened5.boastful"
    assert hit(kit, boastful) == pytest.approx(hit(kit) * 1.25, rel=0.08)
    world = field(kit, boastful)
    foe(kit, world, hp=1)
    near, far = foe(kit, world, -9, aware=False), foe(kit, world, -34, aware=False)
    kit.perform(world, "move", 1, 0)
    assert near.awareness.aware and not far.awareness.aware


def test_a_jealous_weapon_wants_to_be_the_only_one(kit):
    jealous, plain = "elven_sword@awakened5.jealous", hit(kit)
    assert hit(kit, jealous) == pytest.approx(plain * 1.4, rel=0.08)
    assert hit(kit, jealous, helmet="steel_helm@awakened3.watchful") == plain


def test_an_impatient_weapon_hates_waiting(kit):
    impatient, plain = "elven_sword@awakened5.impatient", hit(kit)
    quick, usual = (
        kit.rules.stats.derive(field(kit, w).player).attack_time for w in (impatient, "elven_sword")
    )
    assert quick == usual * 80 // 100
    world = field(kit, impatient)
    target = foe(kit, world)
    kit.perform(world, "wait")
    kit.perform(world, "move", 1, 0)
    first = 5000 - target.health.hp
    kit.perform(world, "move", 1, 0)
    assert first == pytest.approx(plain / 2, rel=0.12)
    assert 5000 - target.health.hp - first == pytest.approx(plain, rel=0.2)


def test_a_clingy_shield_does_not_let_go(kit):
    world = field(kit, hand2="steel_buckler@awakened3.clingy")
    usual = field(kit, hand2="steel_buckler").player
    assert (
        kit.rules.stats.derive(world.player).block - kit.rules.stats.derive(usual).block == 20
    )
    assert kit.perform(world, "move", -1, 0) is not None
    foe(kit, world)
    start, time = world.player.position.point, world.time
    assert kit.perform(world, "move", -1, 0) is None
    assert (world.player.position.point, world.time) == (start, time)
    assert kit.perform(world, "move", 0, 1) is not None  # Still next to the enemy.


def test_heavy_hearted_and_thin_skinned_armour(kit):
    plate, heavy = (
        kit.content.item(k) for k in ("steel_plate", "steel_plate@awakened3.heavy_hearted")
    )
    assert heavy.defense == round(plate.defense * 1.5)
    assert heavy.stats["spd"] == plate.stats["spd"] - 2
    thin = field(kit, armor="silk_robe@awakened3.thin_skinned")
    robe = field(kit, armor="silk_robe")
    new, old = (kit.rules.stats.derive(w.player) for w in (thin, robe))
    assert new.dodge == old.dodge + 15
    assert GuardTraits.soften(thin, thin.player, 50, new, []) == 60


def test_a_proud_helmet_spoils_potions(kit):
    healed = []
    for helmet in ("steel_helm", "steel_helm@awakened3.proud"):
        world = field(kit, helmet=helmet)
        world.player.health.hp = 1
        world.identification.learn("potion_healing")
        kit.perform(world, "use", kit.put(world, "potion_healing"))
        healed.append(world.player.health.hp - 1)
    assert healed[1] == pytest.approx(healed[0] / 2, abs=1)


def test_showy_gloves_live_for_the_crit(kit):
    showy = "steel_gauntlets@awakened3.showy"
    assert hit(kit, gloves=showy) == pytest.approx(
        hit(kit, gloves="steel_gauntlets") * 0.8, rel=0.08
    )
    mods = kit.rules.modifiers.of(field(kit, gloves=showy).player)
    assert SetupTraits.show(mods, crit=True) == 1.5


def test_nervous_boots_run_from_watching_eyes(kit):
    world = field(kit, boots="steel_greaves@awakened3.nervous")
    calm = kit.rules.stats.derive(world.player)
    kit.perform(world, "wait")
    assert kit.rules.stats.derive(world.player).speed == calm.speed
    watcher = foe(kit, world, 5)
    kit.perform(world, "wait")
    assert kit.rules.stats.derive(world.player).speed == calm.speed + 2
    watcher.alive = False
    for _ in range(2):  # A quick hero waits for less than a whole turn.
        kit.perform(world, "wait")
    assert kit.rules.stats.derive(world.player).speed == calm.speed


def test_a_dramatic_cape_makes_a_scene(kit):
    for cape, spreads in (("cape@awakened3.dramatic.dex:1", True), ("", False)):
        world = field(kit, **({"cape": cape} if cape else {}))
        first, near = foe(kit, world, 1, aware=False), foe(kit, world, 7, aware=False)
        far = foe(kit, world, 12, aware=False)
        events: list = []
        kit.rules.stealth._make_a_scene(world, first, events)
        assert near.awareness.aware == spreads and not far.awareness.aware
        assert any(isinstance(e, MonsterNoticedEvent) for e in events) == spreads


def test_a_greedy_belt_wants_a_second_potion(kit):
    left = 0
    world = field(kit, belt="belt@awakened3.greedy.str:1")
    world.identification.learn("potion_might")
    cells = world.player.inventory.cells
    for _ in range(400):
        cells[:] = [None] * len(cells)
        cells[0] = "potion_might*3"
        assert kit.perform(world, "use", 0) is not None
        left += kit.rules.ranged.stacks.count(cells[0])
    assert 0.18 < (800 - left) / 400 < 0.32


def test_a_grudging_amulet_forbids_rest(kit):
    plain, proud = field(kit), field(kit, amulet="amulet@awakened3.grudging.str:1")
    tops = [kit.rules.stats.max_hp(w.player) for w in (plain, proud)]
    assert tops[1] == pytest.approx(tops[0] * 1.3, abs=1)
    for world, refused in ((plain, False), (proud, True)):
        world.player.health.hp = 5
        assert (kit.rules.rests.refusal(world) is not None) == refused


def test_ringing_tipsy_and_their_setups(kit):
    ringing = "steel_gauntlets@awakened3.ringing"
    plain = hit(kit, gloves="steel_gauntlets")
    assert hit(kit, gloves=ringing) == plain
    assert hit(kit, gloves=ringing, ready=("ringing",)) == pytest.approx(plain * 1.4, rel=0.08)
    world = field(kit, gloves="hardened_gloves@awakened3.tipsy")
    before = kit.rules.stats.derive(world.player).damage_pct
    world.identification.learn("potion_healing")
    world.player.health.hp = 1
    kit.perform(world, "use", kit.put(world, "potion_healing"))
    assert kit.rules.stats.derive(world.player).damage_pct == before + 25


def test_festering_brittle_and_smouldering_need_a_wound(kit):
    world = field(
        kit,
        ring1="ring@awakened3.festering.str:1",
        ring2="ring@awakened3.brittle.str:1",
        cape="cape@awakened3.smouldering.dex:1",
    )
    mods, target = kit.rules.modifiers.of(world.player), foe(kit, world)
    target.status.buffs.clear()
    assert SetupTraits.factor(target, mods) == 1 and SetupTraits.keen(target, mods) == 0
    assert SetupTraits.soften(target, 50, mods) == 50
    target.status.dots["venom"] = [2, 3]
    target.status.buffs["frozen"] = 2
    assert SetupTraits.factor(target, mods) == pytest.approx(1.2)
    assert SetupTraits.keen(target, mods) == 25
    target.status.dots["burn"] = [2, 3]
    assert SetupTraits.soften(target, 50, mods) == 40


def test_every_difficult_trait_names_its_price(kit):
    traits = [*kit.content.ranks.catalog.traits.values()]
    traits += kit.content.trinkets.catalog.traits.values()
    hard = [t for t in traits if t.difficult]
    assert len(hard) == 14 and all(t.price for t in hard)
    assert len(traits) == 80 and not any(t.price for t in traits if not t.difficult)
