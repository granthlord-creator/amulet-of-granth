"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests keep strong spells scarce but never impossible.
    Tier 2 grows with depth, and the best spells stay just above never on every floor.
    A tier 3 spell in the early Dungeon should take about fifty runs to see.

Description:
    The exact odds are read from the floors, so no test waits for a lucky roll.
    A scripted random stream forces the rare results.
    One larger sample checks that the rolled shares follow the odds.
"""

from __future__ import annotations

import random
from collections import Counter

import pytest

from aog.factories.spell_tome_table import DUO_GROUP, GROUPS, SpellTomeTable

EARLY_FLOORS = 7
FINDS_ON_EARLY_FLOORS = 31  # three on each floor and about ten from monsters


class ScriptedRandom(random.Random):
    """Always rolls the same ticket."""

    def __init__(self, ticket: float) -> None:
        super().__init__(1)
        self.ticket = ticket

    def random(self) -> float:
        return self.ticket


def test_every_kind_of_spell_can_drop_everywhere(kit):
    odds = [floor.spell_odds for floor in kit.content.floors]
    assert all(len(row) == GROUPS and min(row) > 0 for row in odds)
    second = [row[1] for row in odds]
    assert second == sorted(second) and len(set(second[:EARLY_FLOORS])) == 1
    assert len({row[2:] for row in odds}) == 1  # the best spells never get likelier
    assert all(row[0] > row[1] > row[2] > row[DUO_GROUP] for row in odds)


def test_an_early_tier_three_takes_about_fifty_runs(kit):
    early = [floor.spell_odds for floor in kit.content.floors[:EARLY_FLOORS]]
    chance = sum(row[2] + row[DUO_GROUP] for row in early) / EARLY_FLOORS / 100
    assert 40 <= 1 / (chance * FINDS_ON_EARLY_FLOORS) <= 60


@pytest.mark.parametrize("group", range(GROUPS))
def test_a_lucky_roll_on_the_first_floor(kit, group):
    table, odds = SpellTomeTable(kit.content), kit.content.floors[0].spell_odds
    ticket = (sum(odds[:group]) + odds[group] / 2) / 100
    key = table.roll(1, ScriptedRandom(ticket))
    assert table.group(kit.content.item(key).teaches) == group
    assert table.roll(1, ScriptedRandom((sum(odds) + 0.001) / 100)) is None


def test_shares_follow_the_odds(kit):
    loot, rng, table = kit.rules.loot.factory, random.Random(3), SpellTomeTable(kit.content)
    rolls, seen = 20000, Counter()
    for _ in range(rolls):
        key = loot.random_consumable(24, rng)
        teaches = kit.content.item(key).teaches if key else ""
        seen[table.group(teaches) if teaches else None] += 1
    odds = kit.content.floors[23].spell_odds
    assert abs(seen[0] / rolls * 100 - odds[0]) < 1.5
    assert abs(seen[1] / rolls * 100 - odds[1]) < 1
