"""
Classes or Structs:
    None

Purpose:
    These tests make sure that blood is shown only when somebody was hurt.
    An arrow that is dodged or caught by a shield must land clean.
    They also check that blood splashes back from a wall instead of vanishing in it.

Description:
    Events are published on the FeedbackRig in the order in which the rules send them.
    The tracks on the EffectStage tell whether a picture is played with its painted wound.
    No picture is drawn here, because the FrameBook has tests of its own.
"""

from __future__ import annotations

import pytest

from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from aog.events.projectile_impacted_event import ProjectileImpactedEvent
from aog.events.projectile_launched_event import ProjectileLaunchedEvent
from aog.systems.spells.constants import MISSILE_PAYLOAD
from effects.feedback_rig import FRAME, FeedbackRig

COLOR = (190, 235, 215)
NOBODY_HIT = -1


def landing(kit, outcome: str, art: str = "goblin_arrow", tiles: int = 4) -> set[bool]:
    """Shoot at the hero and return whether the landing was shown without blood."""
    rig = FeedbackRig(kit)
    archer, hero = rig.foe(tiles, 0, "goblin_archer"), rig.world.player
    x, y = hero.position.point
    target = NOBODY_HIT if outcome == "dodged" else hero.eid
    events = [
        ProjectileLaunchedEvent(900, MISSILE_PAYLOAD, archer.eid, x + tiles, y, art),
        ProjectileImpactedEvent(900, MISSILE_PAYLOAD, x, y, target, COLOR, art),
    ]
    if outcome == "blocked":
        events.append(AttackMissedEvent(archer.eid, hero.eid))
    if outcome in ("hit", "absorbed"):
        damage = 4 if outcome == "hit" else 0
        events.append(AttackHitEvent(archer.eid, hero.eid, damage, False, damage))
    rig.bus.publish_all(events)
    for _ in range(20):
        rig.session.update(FRAME)
        found = {t.bloodless for t in rig.stage.tracks if t.track.key == art}
        if found:
            return found
    raise AssertionError("the missile never landed")


@pytest.mark.parametrize("art", ["goblin_arrow", "bone_arrow", "orc_chain"])
@pytest.mark.parametrize("outcome", ["dodged", "blocked", "absorbed"])
def test_a_missile_that_hurts_nobody_lands_clean(kit, outcome, art):
    assert landing(kit, outcome, art) == {True}


@pytest.mark.parametrize("tiles", [0, 1, 4])
def test_an_arrow_that_hits_draws_blood(kit, tiles):
    assert landing(kit, "hit", tiles=tiles) == {False}


def test_other_spells_keep_their_whole_picture(kit):
    assert landing(kit, "dodged", "firebolt") == {False}


@pytest.mark.parametrize(("walled", "mirrored"), [(False, False), (True, True)])
def test_blood_splashes_back_from_a_wall(kit, walled, mirrored):
    rig = FeedbackRig(kit)
    foe = rig.foe(1, 0)
    x, y = foe.position.point
    rig.world.game_map.walkable[x + 1, y] = not walled
    rig.bus.publish(AttackHitEvent(rig.world.player.eid, foe.eid, 5, False, 0))
    rig.run(0.1)
    gore = [t for t in rig.stage.tracks if t.track.key.startswith("gore")]
    assert gore and {t.mirrored for t in gore} == {mirrored}
