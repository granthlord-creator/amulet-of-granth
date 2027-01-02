"""
Classes or Structs:
    None (pytest functions).

Purpose:
    These tests protect the pictures of the class abilities and of plain blows.
    Each class must see its own drawings when it acts.
    Blood must follow the rules of time and disappear with a rewound death.

Description:
    FeedbackRig plays real commands, so the events come from the real rules.
    The tests look at the EffectStage and never at pixels.
    The rewind test goes through the timeline like the player does.
"""

from __future__ import annotations

import pytest

from aog.effects.vfx.constants import CASTER, TARGET, VICTIM
from aog.effects.vfx.effect_book import EffectBook
from aog.rendering.hero_pose import HeroPose
from effects.feedback_rig import FeedbackRig

SELF = [
    ("warrior", "brace"),
    ("warrior", "switch"),
    ("berserker", "rampage"),
    ("berserker", "blood_call"),
    ("paladin", "holy_ground"),
    ("paladin", "aegis"),
    ("monk", "flowing_water"),
]


def test_every_class_ability_has_a_drawing(kit):
    book = EffectBook.shared()
    assert [key for key in kit.rules.abilities.keys if book.get(key) is None] == []


@pytest.mark.parametrize(("class_key", "ability"), SELF)
def test_abilities_play_on_the_hero(kit, class_key, ability):
    rig = FeedbackRig(kit, class_key)
    rig.foe(2, 0)
    assert rig.act("ability", ability)
    playing = [t for t in rig.stage.tracks if t.track.key == ability]
    assert any(t.track.anchor in (CASTER, TARGET) for t in playing)


def test_shield_bash_turns_towards_its_victim(kit):
    rig = FeedbackRig(kit)
    foe = rig.foe(-1, 0)
    assert rig.act("ability", "shield_bash", *foe.position.point)
    playing = [t for t in rig.stage.tracks if t.track.key == "shield_bash"]
    assert any(t.track.anchor == CASTER and t.mirrored for t in playing)
    assert any(t.track.anchor == VICTIM and t.anchor.eid == foe.eid for t in playing)


def test_a_bomb_flies_before_it_explodes(kit):
    rig = FeedbackRig(kit, "alchemist")
    rig.foe(4, 0)
    x, y = rig.world.player.position.point
    assert rig.act("ability", "bomb", x + 4, y)
    hero = rig.session.visuals.get(rig.world.player.eid)
    assert hero is not None and hero.pose is HeroPose.THROW
    assert rig.stage.flights and "bomb" not in rig.shown()
    rig.run(0.3)
    assert not rig.stage.flights and "bomb" in rig.shown()


def test_blows_leave_blood_in_the_colour_of_the_victim(kit):
    rig = FeedbackRig(kit)
    foe = rig.foe(1, 0, "slime")
    for _ in range(12):
        rig.act("move", 1, 0)
        rig.run(0.1)
        gore = [t for t in rig.stage.tracks if t.owner == foe.eid]
        if gore:
            break
    assert gore and {t.tint for t in gore} == {kit.content.monsters["slime"].blood}
    rig.run(1.5)
    assert any(stain.owner == foe.eid for stain in rig.stage.stains)


def test_a_rewound_death_takes_its_blood_back(kit):
    rig = FeedbackRig(kit)
    foe = rig.foe(1, 0, "goblin", hp=1)
    blows = 0
    while foe.alive:
        rig.act("move", 1, 0)
        blows += 1
        assert blows < 12
    assert [figure.kind for figure in rig.stage.fallen] == ["goblin"]
    rig.run(1.5)
    assert any(stain.owner == foe.eid for stain in rig.stage.stains)
    rig.session.timeline.owned_sand = 1
    assert rig.session.rewind()
    assert not any(stain.owner == foe.eid for stain in rig.stage.stains)


def test_a_rewind_takes_back_only_the_blood_of_its_turn(kit):
    rig = FeedbackRig(kit)
    foe = rig.foe(1, 0)
    spilled: list[int] = []
    for _ in range(30):
        rig.world.player.health.hp = 500
        x, y = foe.position.point
        px, py = rig.world.player.position.point
        rig.act("move", x - px, y - py)
        rig.run(1.5)
        spilled.append(len(rig.stage.stains))
        if len(spilled) > 1 and 0 < spilled[-2] < spilled[-1]:
            break
    assert 0 < spilled[-2] < spilled[-1]
    rig.session.timeline.owned_sand = 1
    assert rig.session.rewind()
    assert len(rig.stage.stains) == spilled[-2]
