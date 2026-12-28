"""
Classes or Structs:
    None (tests for the Paladin's Echo).

Purpose:
    These tests make sure that the beam really joins the Paladin and the Echo.
    Whoever stands between them burns, and the beam moves with both of them.
    Nothing may be left on the floor when the Echo is gone.

Description:
    The Paladin walks away in the erased turns, so the Echo and the hero are apart.
    The burn is compared with that of normal Holy Ground.
    The upgrades change the tiles, the time or who may cross.
"""

from __future__ import annotations

from aog.ai.chase_ai import ChaseAi
from aog.systems.crafts.constants import HOLY_BURN_PCT
from aog.systems.crafts.light_bridge import LightBridge
from aog.systems.traits.guard_rules import GuardRules
from systems.echo.echo_field import field, foe, lost, rewind

STEPS = (("move", 1, 0),) * 4


def bridged(kit, *talents):
    """The Echo walks four steps to the right while the hero stays."""
    tl = field(kit, "paladin", *talents)
    rewind(kit, tl, *STEPS)
    return tl


def test_the_beam_reaches_from_hero_to_echo_and_follows_both(kit):
    tl = bridged(kit)
    x, y = tl.world.player.position.point
    kit.step(tl, "wait")
    kit.step(tl, "wait")
    beam = LightBridge.of(tl.world)
    assert set(beam.tiles) == {(x + i, y) for i in range(3)}
    assert GuardRules.on_holy_ground(tl.world, tl.world.player)
    kit.step(tl, "move", 0, 1)
    ends = tl.world.player.position.point, tl.world.echo.body.position.point
    assert ends[0] == (x, y + 1) and set(ends) <= set(LightBridge.of(tl.world).tiles)


def test_it_burns_at_double_strength_and_goes_with_the_echo(kit):
    tl = bridged(kit)
    victim = foe(kit, tl, 1)
    for _ in range(2):
        kit.step(tl, "wait")
    burn = kit.rules.stats.max_hp(tl.world.player) * HOLY_BURN_PCT // 100
    assert LightBridge.of(tl.world).power == 2 * burn
    assert lost(tl, victim) >= burn
    while tl.world.echo.active:
        kit.step(tl, "wait")
    assert LightBridge.of(tl.world) is None


def test_a_wide_bridge_covers_the_tiles_beside_the_line(kit):
    tl = bridged(kit, "wide_bridge")
    x, y = tl.world.player.position.point
    kit.step(tl, "wait")
    kit.step(tl, "wait")
    tiles = set(LightBridge.of(tl.world).tiles)
    assert {(x + 1, y - 1), (x + 1, y), (x + 1, y + 1)} <= tiles


def test_a_pillar_stands_three_turns_longer(kit):
    turns = []
    for talents in ((), ("pillar",)):
        tl = bridged(kit, *talents)
        kit.step(tl, "wait")
        count = 1
        while tl.world.echo.active:
            kit.step(tl, "wait")
            count += 1
        turns.append(count)
    assert turns[1] == turns[0] + 3


def test_nobody_crosses_a_toll_beam(kit):
    crossed = []
    for talents in ((), ("toll",)):
        tl = field(kit, "paladin", "pillar", *talents)
        rewind(kit, tl, *STEPS)
        for _ in range(3):
            kit.step(tl, "wait")
        x, y = tl.world.player.position.point
        walker = foe(kit, tl, 2, 1, still=False)
        for _ in range(3):
            ChaseAi.step_toward(tl.world, walker, (x + 2, y - 3), [])
            if walker.position.point in LightBridge.of(tl.world).tiles:
                break
        beam = set(LightBridge.of(tl.world).tiles)
        crossed.append(walker.position.point in beam)
    assert crossed == [True, False]


def test_nobody_slips_between_the_corners_of_a_toll_beam(kit):
    tl = field(kit, "paladin", "pillar", "toll")
    rewind(kit, tl, *((("move", 1, 1),) * 4))
    for _ in range(4):
        kit.step(tl, "wait")
    x, y = tl.world.player.position.point
    walker = foe(kit, tl, 1, 2)
    walker.position.move_to(x + 2, y + 1)
    LightBridge.turn_back(tl.world, walker, (x + 1, y + 2), [])
    assert walker.position.point == (x + 1, y + 2)


def test_crossing_strikes_everyone_on_the_beam_once_per_echo(kit):
    tl = field(kit, "paladin", "crossing", "pillar")
    assert kit.step(tl, "ability", "crossing") is None
    rewind(kit, tl, *STEPS)
    victims = [foe(kit, tl, 1), foe(kit, tl, 2)]
    for victim in victims:
        victim.position.y += 3
    for _ in range(4):
        kit.step(tl, "wait")
    x, y = tl.world.player.position.point
    for i, victim in enumerate(victims, 1):
        tl.world.entity(victim.eid).position.move_to(x + i, y)
    assert kit.step(tl, "ability", "crossing") is not None
    assert all(lost(tl, victim) for victim in victims)
    hero, echo = tl.world.player.position, tl.world.echo.body.position
    assert hero.distance_to(echo) <= 1 and hero.x > x + 2
    assert kit.step(tl, "ability", "crossing") is None
