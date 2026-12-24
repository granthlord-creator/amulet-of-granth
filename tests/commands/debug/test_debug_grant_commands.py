"""
Classes or Structs:
    FakeSpell: Minimal spell stand-in with a key and a display name.
    FakeSpellRegistry: Test double exposing keys and get like SpellRegistry.

Purpose:
    This module tests the debug commands that grant spells, items and character growth.
    Learning all spells must teach every key the registry has, whatever spells exist.
    The armory must give and equip items by base key without losing displaced gear.

Description:
    A FakeSpellRegistry replaces the real one through dataclasses.replace on the frozen GameRules.
    Item commands run on an arena Timeline and inspect the bag and the worn slots.
    Level and stat commands are checked against the progression component.
"""

from __future__ import annotations

import dataclasses

from aog.commands.command_factory import CommandFactory
from aog.content.character_choice import CharacterChoice
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory


@dataclasses.dataclass(slots=True)
class FakeSpell:
    key: str
    display_name: str


class FakeSpellRegistry:
    def __init__(self, keys: tuple[str, ...]) -> None:
        self._spells = {key: FakeSpell(key, key.title()) for key in keys}

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._spells)

    def get(self, key: str) -> FakeSpell | None:
        return self._spells.get(key)


def arena(rules, class_key: str = "warrior"):
    return ArenaTimelineFactory(rules).create(7, CharacterChoice(class_key, "human"))


def step(tl, *record):
    return tl.step(CommandFactory.from_record(list(record)))


def test_learn_all_teaches_every_registry_key(kit):
    keys = tuple(f"spell_{i}" for i in range(11))
    rules = dataclasses.replace(kit.rules, spells=FakeSpellRegistry(keys))
    tl = arena(rules)
    tl.world.player.spellbook = None
    assert step(tl, "debug_learn", "all") is not None
    book = tl.world.player.spellbook
    assert book is not None and book.known == list(keys) and len(book.memorized) == 8


def test_learn_single_spell_and_refuse_unknown(kit):
    rules = dataclasses.replace(kit.rules, spells=FakeSpellRegistry(("ember", "gust")))
    tl = arena(rules)
    assert step(tl, "debug_learn", "gust") is not None
    assert step(tl, "debug_learn", "nonsense") is None
    assert tl.world.player.spellbook.known == ["gust"]


def test_learn_all_with_the_real_registry(kit):
    tl = arena(kit.rules)
    assert step(tl, "debug_learn", "all") is not None
    assert set(kit.rules.spells.keys) <= set(tl.world.player.spellbook.known)


def test_give_by_base_key_until_bag_is_full(kit):
    tl = arena(kit.rules)
    inventory = tl.world.player.inventory
    free = len(inventory.free_cells())
    weapons = [t.key for t in kit.content.items.values() if t.kind == "weapon"]
    given = sum(1 for key in weapons * 3 if step(tl, "debug_give", key) is not None)
    assert given == free and inventory.first_free() == -1
    assert step(tl, "debug_give", weapons[0]) is None
    assert step(tl, "debug_give", "not_an_item") is None


def test_equip_puts_item_in_first_allowed_slot_and_stashes_old_gear(kit):
    tl = arena(kit.rules)
    player = tl.world.player
    assert step(tl, "debug_equip", "iron_greatsword", "") is not None
    assert player.equipment.slots["hand1"] == "iron_greatsword" and "hand2" not in player.equipment
    assert "rusty_sword" in player.inventory.cells and "rusty_buckler" in player.inventory.cells
    template = kit.content.item("hide_boots")
    assert step(tl, "debug_equip", "hide_boots", template.slots[0]) is not None
    assert step(tl, "debug_equip", "hide_boots", "hand1") is None


def test_set_level_and_stats(kit):
    tl = arena(kit.rules)
    progression = tl.world.player.progression
    table = kit.content.progression
    assert step(tl, "debug_level", 6) is not None
    assert progression.level == 6 and progression.xp == table.xp_table[6]
    assert step(tl, "debug_level", 999) is not None and progression.level == table.max_level
    assert step(tl, "debug_stat", "int", 17) is not None and progression.stats["int"] == 17
    assert step(tl, "debug_stat", "luck", 5) is None


def test_restore_hp_and_cooldowns_and_mana_without_pool(kit):
    tl = arena(kit.rules)
    world = tl.world
    world.player.health.hp = 1
    world.cooldowns = {key: 5 for key in world.cooldowns}
    assert step(tl, "debug_restore", "hp") is not None
    assert world.player.health.hp == kit.rules.stats.max_hp(world.player)
    assert step(tl, "debug_restore", "cooldowns") is not None
    assert all(value == 0 for value in world.cooldowns.values())
    expected = getattr(world.player, "mana", None) is not None
    assert (step(tl, "debug_restore", "mana") is not None) == expected
