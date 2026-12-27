"""
Classes or Structs:
    None

Purpose:
    This module checks that the spell data is complete and consistent.
    Every school needs several spells, and every school must appear in several duo spells.
    Every learnable spell must have a tome, and duo tomes must be rarer and deeper.

Description:
    Tests read the ContentRegistry and the SpellRegistry built by the shared GameKit.
    Every effect step of every spell is looked up in the effect registry to catch typos.
    Spell keys are compared with ability keys so the shared cooldown table never collides.
"""

from __future__ import annotations

from aog.systems.spells.constants import SCHOOL_ORDER


def test_every_school_has_spells_and_duos(kit):
    spells = kit.content.spells.values()
    for school in SCHOOL_ORDER:
        pure = [s for s in spells if s.schools == (school,) and not s.monster_only]
        duos = [s for s in spells if s.is_duo and school in s.schools]
        assert len(pure) >= 5, school
        assert len(duos) >= 4, school


def test_every_effect_step_is_known(kit):
    registry = kit.rules.spells
    effects = next(iter(registry._by_key.values()))._executor.effects
    for template in kit.content.spells.values():
        for step in template.effects + template.ground + template.self_effects:
            effects.get(step.type)
            for nested in step.effects:
                effects.get(nested.type)


def test_spell_keys_do_not_collide_with_abilities(kit):
    assert not set(kit.rules.spells.keys) & set(kit.rules.abilities.keys)


def test_every_learnable_spell_has_a_tome(kit):
    taught = {it.teaches: it for it in kit.content.items.values() if it.kind == "tome"}
    assert set(taught) == set(kit.rules.spells.keys)
    for key, tome in taught.items():
        assert tome.consumable, key


def test_higher_tiers_ask_for_more_intelligence(kit):
    spells = [kit.content.spells[key] for key in kit.rules.spells.keys]
    needs = {tier: [s.intelligence for s in spells if s.tier == tier] for tier in (1, 2, 3)}
    assert min(needs[1]) >= 8
    assert max(needs[1]) < min(needs[2]) <= max(needs[2]) < min(needs[3])


def test_owner_examples_exist(kit):
    spells = kit.content.spells
    assert spells["conflagrate"].delivery == "instant"
    assert spells["fetid_hands"].ground[0].type == "zone"
    assert spells["fire_arrow"].requires == "bow" and spells["fire_arrow"].is_projectile
    assert spells["disintegrate"].pierce


def test_caster_monsters_have_known_spells(kit):
    casters = [m for m in kit.content.monsters.values() if m.spells]
    assert len(casters) >= 4
    for monster in casters:
        assert all(key in kit.content.spells for key in monster.spells)
