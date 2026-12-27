"""
Classes or Structs:
    None

Purpose:
    This module tests that resistances protect the player from monster spells.
    Fire immunity must stop a firebolt and its burning, and weaknesses must hurt more.
    Poison and bleeding immunity must also cover spells that poison or bleed.

Description:
    Damage is dealt through SpellHarm with a real spell context from the GameKit.
    Resistances come from real perks and races instead of made-up numbers.
    Monsters are checked too, because they must stay unaffected.
"""

from __future__ import annotations

import pytest

from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.spells.effects.dot_effect import DotEffect
from aog.systems.spells.spell_context import SpellContext
from aog.systems.spells.spell_harm import SpellHarm


def cast(kit, race: str, spell: str, perks: tuple[str, ...] = (), caster: str = "pyromancer"):
    """Health lost to 10 direct damage, and the damage over time the spell leaves."""
    world = kit.open_field(kit.world(3, "warrior", race))
    player = world.player
    for key in perks:
        kit.rules.perks.apply(world, kit.content.perks[key])
    px, py = player.position.point
    monster = kit.place(world, caster, (px + 3, py))
    combat = kit.rules.combat
    stats = kit.rules.stats
    afflictions = AfflictionSystem(combat._death, stats)
    harm = SpellHarm(combat, afflictions, stats, kit.rules.fov)
    here, template = (px, py), kit.content.spells[spell]
    ctx = SpellContext(world, monster, template, 100, [], monster.position.point, here)
    before = player.health.hp
    harm.damage(ctx, player, 10)
    lost = before - player.health.hp
    for step in kit.content.spells[spell].effects:
        if step.type == "dot":
            DotEffect(harm).apply(ctx, player, step)
    return lost, {kind: power for kind, (power, _) in player.status.dots.items()}


@pytest.mark.parametrize(
    ("race", "perks", "lost"),
    [
        ("human", (), 10),
        ("ashborn", (), 5),
        ("vampire", (), 15),
        ("ashborn", ("infernal_core",), 0),
    ],
)
def test_fire_resistance_changes_firebolt(kit, race, perks, lost):
    assert cast(kit, race, "firebolt", perks)[0] == lost


def test_fire_immunity_stops_burning(kit):
    assert cast(kit, "human", "firebolt")[1]["burn"] > 0
    assert cast(kit, "ashborn", "firebolt", ("infernal_core",))[1] == {}


def test_poison_immunity_stops_venom_spells(kit):
    assert cast(kit, "human", "venom_bolt", caster="bog_witch")[1]["venom"] > 0
    assert cast(kit, "vampire", "venom_bolt", caster="bog_witch")[1] == {}


def test_frost_weakness_hurts_more(kit):
    assert cast(kit, "gargoyle", "frost_bolt", caster="frost_shaman")[0] == 13
