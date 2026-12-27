"""
Classes or Structs:
    None

Purpose:
    This module tests how ammunition stacks are counted, spent and merged.
    A bare ammunition key must mean a full default stack, which debug grants rely on.
    Merging must respect the stack cap and keep enchanted ammunition apart.

Description:
    Tests call ItemStacks from the shared GameRules directly on item key strings.
    No world is needed, because stacks live entirely inside item keys.
    The cap is read from the ranged package constant.
"""

from __future__ import annotations

from aog.systems.item_stacks import MAX_STACK


def test_bare_key_is_a_full_stack(kit):
    stacks = kit.rules.ranged.stacks
    assert stacks.count("arrows") == kit.content.items["arrows"].stack
    assert stacks.count("arrows*7") == 7
    assert stacks.count("oak_hunting_bow") == 1
    assert stacks.count(None) == 0


def test_spend_counts_down_to_nothing(kit):
    stacks = kit.rules.ranged.stacks
    assert stacks.spend("bolts") == "bolts*19"
    assert stacks.spend("bolts*2", 2) is None
    assert stacks.with_count("bolts*3", 20) == "bolts"


def test_merge_caps_and_returns_the_rest(kit):
    stacks = kit.rules.ranged.stacks
    assert stacks.merge("arrows*5", "arrows*6") == ("arrows*11", None)
    merged, rest = stacks.merge("arrows*90", "arrows")
    assert stacks.count(merged) == MAX_STACK
    assert stacks.count(rest) == 90 + 30 - MAX_STACK


def test_same_kind_ignores_counts_only(kit):
    stacks = kit.rules.ranged.stacks
    assert stacks.same_kind("arrows*3", "arrows")
    assert not stacks.same_kind("arrows", "arrows+1")
    assert not stacks.same_kind("arrows", "bolts")
    assert not stacks.same_kind("iron_dagger", "iron_dagger")
