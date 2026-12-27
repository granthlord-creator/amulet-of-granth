"""
Classes or Structs:
    None (pytest test functions for the numbers in spell tooltips).

Purpose:
    This module casts every spell and compares what happens with what its tooltip said.
    A tooltip with a wrong number is worse than one without any.
    It also keeps the tooltips in the short form that the game's owner asked for.

Description:
    Spells are cast at an orc with a lot of health on an open field.
    Damage over time is read from the orc's status right after the hit.
    The hero is clever and rich enough to never fail a cast.
"""

from __future__ import annotations

import re

from aog.events.attack_hit_event import AttackHitEvent
from aog.rendering.pixel_font.glyphs import GLYPHS
from aog.systems.facts.damage_forecast import DamageForecast
from aog.ui.facts.skill_lines import SkillLines
from aog.ui.facts.spell_facts import DOT_LABELS, SpellFacts

HEALTH, WITS = 100_000, 40


def arena(kit, key, class_key="warrior"):
    world = kit.open_field(kit.world(1, class_key))
    player = world.player
    player.progression.stats["int"] = WITS
    player.health.base_max_hp = player.health.hp = 5000
    if player.mana is not None:
        player.mana.current = 500
    player.spellbook.known.append(key)
    x, y = player.position.point
    orc = kit.place(world, "orc", (x + 1, y))
    orc.health.base_max_hp = orc.health.hp = HEALTH
    orc.awareness.aware = True
    return world, orc


def facts(kit, world, key):
    template = kit.content.spells[key]
    found = SpellFacts(DamageForecast(kit.rules.stats), world, world.player, template)
    return {fact.label: fact.value for fact in found.lines()}


def castable(kit):
    return [
        key
        for key, spell in kit.content.spells.items()
        if not spell.monster_only and key != "fire_arrow"
    ]


def test_every_spell_deals_the_damage_it_promises(kit):
    checked = 0
    for key in castable(kit):
        spell = kit.content.spells[key]
        if not spell.effects or not any(step.type == "damage" for step in spell.effects):
            continue
        world, orc = arena(kit, key, "blood_warlock" if spell.hp_cost else "warrior")
        promised = int(re.match(r"\d+", facts(kit, world, key)["Damage"]).group())
        aim = (0, 0) if spell.is_self_cast else orc.position.point
        events = kit.perform(world, "cast", key, *aim) or []
        for _ in range(3):
            if any(isinstance(e, AttackHitEvent) and e.defender == orc.eid for e in events):
                break
            events += kit.perform(world, "wait") or []
        hits = [e for e in events if isinstance(e, AttackHitEvent) and e.defender == orc.eid]
        assert hits, key
        assert hits[0].damage == promised, key
        checked += 1
    assert checked > 25


def test_burns_and_poisons_are_as_strong_as_promised(kit):
    checked = 0
    for key in castable(kit):
        spell = kit.content.spells[key]
        dots = [step for step in spell.effects if step.type == "dot"]
        if not dots or spell.is_projectile:
            continue
        world, orc = arena(kit, key, "blood_warlock" if spell.hp_cost else "warrior")
        promised = facts(kit, world, key)
        aim = (0, 0) if spell.is_self_cast else orc.position.point
        assert kit.perform(world, "cast", key, *aim) is not None, key
        for step in dots:
            kind = step.text("kind", "burn")
            power = orc.status.dots[kind][0]
            assert promised[DOT_LABELS[kind]].startswith(f"{power} a turn"), key
        checked += 1
    assert checked > 5


def test_frost_bolt_reads_like_the_example(kit):
    world, _ = arena(kit, "frost_bolt")
    texts = [text for text, _ in SkillLines.spell(world, kit.rules, "frost_bolt")]
    assert re.fullmatch(r"Damage: \d+", texts[0])
    assert texts[1:] == [
        "Slow: 3 turns",
        "Freeze: 15% chance, 2 turns",
        "Cost: 6 Mana",
        "Cooldown: 2 turns",
        "Range: 8 tiles",
    ]


def test_requirements_show_only_when_they_are_not_met(kit):
    world, _ = arena(kit, "inferno")
    assert not any("Intelligence" in t for t, _ in SkillLines.spell(world, kit.rules, "inferno"))
    world.player.progression.stats["int"] = 1
    assert any("Intelligence" in t for t, _ in SkillLines.spell(world, kit.rules, "inferno"))


def test_every_skill_says_something_with_known_letters(kit):
    world, _ = arena(kit, "frost_bolt")
    texts = [t for key in castable(kit) for t, _ in SkillLines.spell(world, kit.rules, key)]
    for class_key in kit.content.classes:
        hero = kit.open_field(kit.world(1, class_key))
        for key in kit.rules.abilities.keys:
            ability = kit.rules.abilities.get(key)
            lines = SkillLines.ability(hero, kit.rules, ability)
            assert lines, key
            texts += [text for text, _ in lines]
    assert not set("".join(texts)) - set(GLYPHS) - {" "}


def test_facts_never_change_the_world(kit):
    world, _ = arena(kit, "frost_bolt")
    before = dict(world.player.progression.stats), world.rng.getstate()
    for key in castable(kit):
        SkillLines.spell(world, kit.rules, key)
    assert before == (dict(world.player.progression.stats), world.rng.getstate())
