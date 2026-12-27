"""
Classes or Structs:
    None (pytest test functions for the numbers and texts of abilities, talents and tomes).

Purpose:
    This module uses melee abilities and compares the blows with the range in the tooltip.
    It also checks that one skill is never described in two different ways.
    Tomes and talent cards repeat texts, and copies drift apart when nobody watches them.

Description:
    Blows land on an orc without Defense, and lucky crits are left out.
    The hero repeats each ability with many random seeds.
    Texts are compared straight from the loaded content.
"""

from __future__ import annotations

import re

import pytest

from aog.events.attack_hit_event import AttackHitEvent
from aog.systems.facts.damage_forecast import DamageForecast

BLOWS = {"skullsplitter": "berserker", "shield_bash": "warrior", "stone_breaker": "monk"}


@pytest.mark.parametrize("key", BLOWS)
def test_blows_stay_inside_the_promised_range(kit, key):
    seen = set()
    for seed in range(1, 25):
        world = kit.open_field(kit.world(seed, BLOWS[key]))
        player = world.player
        player.progression.talents.append(key)
        x, y = player.position.point
        orc = kit.place(world, "orc", (x + 1, y))
        orc.combat.base_defense, orc.health.hp = 0, 9000
        orc.awareness.aware = True
        facts = kit.rules.abilities.facts(world, player, kit.rules.abilities.get(key))
        span = next(fact.value for fact in facts if fact.label == "Damage")
        low, high = (int(n) for n in (re.findall(r"\d+", span) * 2)[:2])
        for event in kit.perform(world, "ability", key, *orc.position.point) or []:
            if isinstance(event, AttackHitEvent) and event.defender == orc.eid:
                if not event.crit:
                    assert low <= event.damage <= high, (key, seed, span)
                    seen.add(event.damage)
    assert seen


def test_a_span_of_one_number_is_one_number():
    assert DamageForecast.span(4, 4) == "4"
    assert DamageForecast.span(4, 6) == "4-6"


def test_talent_cards_say_the_same_as_the_ability(kit):
    checked = 0
    for steps in kit.content.paths.values():
        for step in steps.steps:
            for talent in step.options:
                ability = kit.rules.abilities.get(talent.key)
                if ability is not None:
                    assert talent.desc == ability.description, talent.key
                    checked += 1
    assert checked > 20


def test_tomes_say_the_same_as_their_spell(kit):
    tomes = [item for item in kit.content.items.values() if item.teaches]
    assert tomes
    for tome in tomes:
        assert tome.desc == kit.content.spells[tome.teaches].desc, tome.key


def test_brace_shows_both_guards_whatever_is_in_hand(kit):
    world = kit.open_field(kit.world(1))
    brace = kit.rules.abilities.get("brace")
    texts = [fact.text for fact in kit.rules.abilities.facts(world, world.player, brace)]
    assert texts == [
        "With a shield:",
        "Damage taken: -40%",
        "Without a shield:",
        "Damage taken: -20% and can't be pushed or stunned.",
        "Duration: 5 turns",
    ]
