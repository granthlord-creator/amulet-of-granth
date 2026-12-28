"""
Classes or Structs:
    None. This module contains tests for the Elementalist from level 1 to level 20.

Purpose:
    These tests pin down marks, the five reactions and everything the class learns.
    The elements must take turns, and no enemy may be held in place forever.
    The numbers follow the table in docs/CLASS_PROGRESSION.md.

Description:
    Every test puts an Elementalist with the wanted elements and talents into an open field.
    Enemies get plenty of health, unless the test needs them to die.
    Marks are put on by hand where the way they got there doesn't matter.
"""

from __future__ import annotations

import pytest

from aog.events.element_reacted_event import ElementReactedEvent
from aog.systems.elements.constants import ELEMENTS, SETTLED, WALL
from aog.systems.elements.element_choice import ElementChoice
from aog.systems.elements.element_marks import ElementMarks


def mage(kit, *picks: str, seed: int = 7, race: str = "human"):
    world = kit.open_field(kit.world(seed, "elementalist", race))
    picks = tuple(f"element_{p}" if p in ELEMENTS else p for p in picks)
    world.player.progression.talents.extend(picks)
    world.player.progression.level = 15  # the bolt has its full range
    return world


def foe(kit, world, dx: int, dy: int = 0, kind: str = "orc", hp: int = 500, mark: str = ""):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = monster.health.base_max_hp = hp
    monster.awareness.notice((x, y))
    if mark:
        ElementMarks.put(monster, mark)
    return monster


def bolt(kit, world, target):
    return kit.perform(world, "ability", "elemental_bolt", *target.position.point)


def reactions(events) -> list[tuple[int, str, str]]:
    found = [e for e in events if isinstance(e, ElementReactedEvent)]
    return [(e.eid, e.first, e.second) for e in found]


def lost(monster) -> int:
    return monster.health.base_max_hp - monster.health.hp


def test_a_run_starts_with_two_different_elements(kit):
    timeline = kit.timeline(4, "elementalist")
    assert timeline.world.choice_waiting and len(timeline.world.open_step.options) == 5
    assert kit.step(timeline, "talent", "element_wind") is not None
    assert kit.step(timeline, "talent", "element_wind") is None
    assert "element_wind" not in [o.key for o in timeline.world.open_step.options]
    assert kit.step(timeline, "talent", "element_fire") is not None
    assert not timeline.world.choice_waiting
    assert ElementChoice.known(timeline.world.player) == ("wind", "fire")


def test_the_bolt_grows_from_a_weak_start(kit):
    world = mage(kit, "fire", "frost")
    ability, player = kit.rules.abilities.get("elemental_bolt"), world.player
    x, y = player.position.point
    seen = []
    for level in (1, 4, 5, 10, 15, 40):
        player.progression.level = level
        reach = ability.reach(player)
        assert ability.preview(world, player, (x, y + reach)).valid
        assert not ability.preview(world, player, (x + reach + 1, y)).valid
        seen.append((reach, ability.power(player) == kit.rules.stats.ability_damage(player, 3)))
    assert seen == [(4, False), (4, False), (5, False), (6, True), (7, True), (7, True)]


def test_the_bolt_switches_after_a_mark_but_not_after_a_reaction(kit):
    world = mage(kit, "fire", "frost")
    target, seen = foe(kit, world, 6), []
    for _ in range(4):
        target.status.buffs.pop("frozen", None)
        seen.append((ElementChoice.next(world.player), bool(reactions(bolt(kit, world, target)))))
    assert seen == [("fire", False), ("frost", True), ("frost", False), ("fire", True)]


def test_a_bolt_that_misses_leaves_the_element(kit):
    world = mage(kit, "fire", "frost")
    foe(kit, world, 6)
    x, y = world.player.position.point
    assert kit.perform(world, "ability", "elemental_bolt", x, y + 4) is not None
    assert ElementChoice.next(world.player) == "fire"


def test_fire_blows_up_even_when_the_blow_kills(kit):
    world = mage(kit, "fire", "frost")
    target = foe(kit, world, 4, hp=1, mark="frost")
    near, far = foe(kit, world, 5), foe(kit, world, 4, 3)
    bolt(kit, world, target)
    blast = kit.rules.stats.ability_damage(world.player, 4)
    assert not target.alive and lost(near) == blast and lost(far) == 0
    assert not ElementMarks.of(near)


def test_a_stopped_enemy_shrugs_off_the_next_freeze_and_root(kit):
    world = mage(kit, "frost", "earth")
    target = foe(kit, world, 5, mark="fire")
    bolt(kit, world, target)
    assert target.status.buffs[SETTLED] == 4 and "frozen" not in target.status.buffs
    ElementMarks.put(target, "fire")
    bolt(kit, world, target)
    assert "frozen" not in target.status.buffs and target.status.buffs["slowed"] == 1


def test_bosses_are_only_slowed(kit):
    world = mage(kit, "earth", "fire")
    target = foe(kit, world, 5, mark="fire")
    target.monster.boss = True
    bolt(kit, world, target)
    assert "rooted" not in target.status.buffs and SETTLED not in target.status.buffs


def test_lightning_jumps_and_wind_spreads_the_first_mark(kit):
    world = mage(kit, "lightning", "fire")
    target, other = foe(kit, world, 4, mark="fire"), foe(kit, world, 6, 1)
    bolt(kit, world, target)
    assert lost(other) == kit.rules.stats.ability_damage(world.player, 5)
    assert not ElementMarks.of(other)

    world = mage(kit, "wind", "fire")
    target, other = foe(kit, world, 4, mark="fire"), foe(kit, world, 5)
    bolt(kit, world, target)
    assert ElementMarks.of(other) == "fire" and not ElementMarks.of(target)


@pytest.mark.parametrize("element", ELEMENTS)
def test_every_burst_has_its_own_effect(kit, element):
    world = mage(kit, element)
    near, far = foe(kit, world, 1), foe(kit, world, 3)
    near.energy.energy = -50
    before = near.position.point
    assert kit.perform(world, "ability", "elemental_burst") is not None
    assert lost(near) >= kit.rules.stats.ability_damage(world.player, 5) and lost(far) == 0
    assert ElementMarks.of(near) == element
    status = near.status
    assert {
        "fire": "burn" in status.dots,
        "frost": "slowed" in status.buffs,
        "lightning": near.energy.energy < 40,
        "earth": "rooted" in status.buffs,
        "wind": near.position.point == (before[0] + 1, before[1]),  # the next enemy is in the way
    }[element]
    assert kit.perform(world, "ability", "elemental_burst") is None


def test_steps_into_a_wall_hurt_and_mark(kit):
    world = mage(kit, "fire", "frost", "elemental_wall")
    x, y = world.player.position.point
    target = foe(kit, world, 5)
    assert kit.perform(world, "ability", "elemental_wall", x + 3, y) is not None
    tiles = {t for z in world.zones if z.effect_key == WALL for t in z.tiles}
    assert tiles == {(x + 3, y - 1), (x + 3, y), (x + 3, y + 1)}
    assert ElementChoice.next(world.player) == "frost"
    while not lost(target):
        kit.rules.time.advance(world, 100, [])
    assert lost(target) == kit.rules.stats.ability_damage(world.player, 4)
    assert ElementMarks.of(target) == "fire"


def test_absorb_swallows_one_arrow_for_mana(kit):
    world = mage(kit, "fire", "frost", "absorb")
    player, archer = world.player, foe(kit, world, 4, kind="goblin_archer")
    archer.energy.energy = -1000
    kit.rules.mana.sync(player)
    player.mana.current = 0
    assert kit.perform(world, "ability", "absorb") is not None
    assert player.status.buffs["absorb"] == 4
    player.mana.current, before = 0, player.health.hp
    spell, events = kit.rules.spells.get("goblin_arrow"), []
    for gone in (False, True):
        spell.cast(world, archer, player.position.point, events)
        kit.rules.projectiles.release(world)
        kit.rules.projectiles.advance(world, 100, events)
        assert "absorb" not in player.status.buffs
        assert player.mana.current == kit.rules.mana.max_mana(player) // 4
        assert gone or player.health.hp == before


def test_forked_bolt_hits_a_second_enemy_for_half(kit):
    world = mage(kit, "fire", "frost", "forked_bolt")
    target, other = foe(kit, world, 4), foe(kit, world, 6)
    bolt(kit, world, target)
    assert lost(other) == max(1, lost(target) // 2)
    assert ElementMarks.of(other) == "fire" and ElementChoice.next(world.player) == "frost"


def test_quick_change_readies_the_burst(kit):
    world = mage(kit, "fire", "frost", "quick_change")
    target = foe(kit, world, 4, mark="frost")
    world.cooldowns["elemental_burst"] = 6
    bolt(kit, world, target)
    assert world.cooldowns["elemental_burst"] == 0


def test_prime_marks_a_group_without_hurting(kit):
    world = mage(kit, "fire", "frost", "prime")
    group = [foe(kit, world, 6), foe(kit, world, 7, 1, mark="frost")]
    x, y = world.player.position.point
    assert kit.perform(world, "ability", "prime", x + 2, y + 4) is None
    assert not reactions(kit.perform(world, "ability", "prime", x + 6, y))
    assert [ElementMarks.of(m) for m in group] == ["fire", "fire"]
    assert not any(lost(m) for m in group)
    assert ElementChoice.next(world.player) == "frost"


def test_bolts_bursts_and_spells_come_from_the_crystal(kit):
    world = mage(kit, "fire", "frost", "conduit")
    x, y = world.player.position.point
    far = foe(kit, world, 8)
    rules, player = kit.rules, world.player
    assert not rules.abilities.preview(world, player, "elemental_bolt", (x + 8, y)).valid
    assert kit.perform(world, "ability", "conduit", x + 4, y) is not None
    far.position.move_to(x + 8, y)
    path = rules.abilities.preview(world, player, "elemental_bolt", (x + 8, y)).path
    assert path[0] == (x + 5, y)
    player.spellbook.learn("frost_bolt")
    path = rules.spells.preview(world, player, "frost_bolt", (x + 8, y)).path
    assert path[0] == (x + 5, y)
    bolt(kit, world, far)
    assert lost(far)
    far.position.move_to(x + 5, y + 1)
    before = lost(far)
    assert kit.perform(world, "ability", "elemental_burst") is not None
    assert lost(far) > before


def test_a_third_element_joins_the_turn(kit):
    timeline = kit.timeline(4, "elementalist")
    progress = timeline.world.player.progression
    progress.level = 20
    picks = ("element_fire", "element_frost", "absorb", "primer", "forked_bolt", "prime")
    for key in (*picks, "twice_fused", "devotion"):
        assert kit.step(timeline, "talent", key) is not None
    assert not timeline.world.choice_waiting
    progress.talents[-1] = "third_element"
    assert [o.key for o in timeline.world.open_step.options][-1] == "element_wind"
    assert len(timeline.world.open_step.options) == 3
    assert kit.step(timeline, "talent", "element_earth") is not None
    turns = []
    for _ in range(4):
        turns.append(ElementChoice.next(timeline.world.player))
        ElementChoice.switch(timeline.world.player)
    assert turns == ["fire", "frost", "earth", "fire"]


def test_devotion_makes_your_own_elements_cheaper(kit):
    player, costs = mage(kit, "fire", "frost", "devotion").player, kit.rules.spells.costs
    spells = kit.content.spells
    assert costs.mana_cost(player, spells["firebolt"]) == 6
    assert costs.mana_cost(player, spells["boulder"]) == spells["boulder"].mana


def test_spells_mark_and_react_only_for_an_elementalist(kit):
    for class_key, expected in (("elementalist", 1), ("alchemist", 0)):
        world = kit.open_field(kit.world(7, class_key))
        world.player.progression.talents += ["element_fire", "element_frost"]
        world.player.spellbook.learn("frost_bolt")
        world.player.progression.stats["int"] = 30
        target = foe(kit, world, 4, mark="fire")
        events = kit.perform(world, "cast", "frost_bolt", *target.position.point)
        assert len(reactions(events)) == expected


def test_blood_and_poison_tomes_are_useless(kit):
    player, learning = mage(kit, "fire", "frost").player, kit.rules.spells.learning
    assert learning.problem(player, "venom_bolt") and learning.problem(player, "blood_lance")
    assert learning.problem(player, "firebolt") is None


def test_aiming_tells_what_will_happen(kit):
    world = mage(kit, "frost", "fire")
    target = foe(kit, world, 4)
    look = kit.rules.abilities.preview

    def note() -> str:
        return look(world, world.player, "elemental_bolt", target.position.point).note

    assert note() == "leaves a frost mark"
    ElementMarks.put(target, "fire")
    assert note() == "FREEZES"
    target.status.buffs[SETTLED] = 3
    assert note() == "slows it"
