"""
Classes or Structs:
    None

Purpose:
    This module tests the Polytheistic Temple and the portal that leads there.
    The temple is the one place where every god can be met, so nobody may ever miss it.
    It must also stay free of tricks, because nothing in there should be worth farming.

Description:
    A real dungeon is built for a few seeds to look for the portal.
    Most tests open a portal under the hero of a plain test floor.
    The commands are the same ones that the player uses.
"""

from __future__ import annotations

import numpy as np
import pytest

from aog.content.places import TEMPLE, TEMPLE_NAME
from aog.factories.portal_placer import PortalPlacer
from aog.systems.faith.constants import JOIN_FAVOUR, TEMPLE_FAVOUR, WRATH_AT
from aog.world.generators.temple_plan import TemplePlan
from tests.systems.faith.test_faith import field

HOME = 12


def visit(kit, god: str = "", favour: int = 40):
    """A hero who has just stepped into the temple from Dungeon 12."""
    world = field(kit, god or "hush", favour)
    if not god:
        world.hero.faith = None
    world.floors[HOME] = world.floors.pop(world.floor)
    world.floor = HOME
    world.portals[world.hero.position.point] = TEMPLE
    assert kit.perform(world, "portal") is not None
    return world


def stand(world, god: str) -> None:
    spot = next(spot for spot, key in world.altars.items() if key == god)
    world.hero.position.move_to(*spot)


def test_every_run_has_one_portal_that_can_be_reached(kit):
    placer = PortalPlacer(kit.content)
    floors = {placer.temple_floor(seed) for seed in range(80)}
    assert floors == {10, 11, 12, 13, 14}
    for seed in (3, 4):
        built = kit.rules.floors._dungeon.build_biome(seed, "dungeon", set())
        found = [(n, spot) for n, state in built.items() for spot in state.portals]
        assert len(found) == 1 and found[0][0] == placer.temple_floor(seed)
        game_map = built[found[0][0]].game_map
        assert game_map.distances_from(*game_map.start)[found[0][1]] < np.iinfo(np.int32).max


def test_some_gods_have_an_altar_early(kit):
    built = kit.rules.floors._dungeon.build_biome(5, "dungeon", set())
    altars = [(n, god) for n, state in built.items() for god in state.altars.values()]
    assert len(altars) in (4, 5) and len({god for _, god in altars}) == len(altars)
    assert all(4 <= number <= 9 for number, _ in altars)


def test_all_gods_stand_in_the_hall(kit):
    world = visit(kit)
    assert world.in_temple and world.depth == HOME and not world.monsters()
    assert set(world.altars.values()) == set(kit.content.gods)
    assert not world.floor_items and not world.gold_piles
    way = world.game_map.distances_from(*world.hero.position.point)
    assert all(way[spot] < np.iinfo(np.int32).max for spot in world.altars)
    for spot in world.altars:
        assert not world.game_map.walkable[spot[0], spot[1] - 1]
    assert kit.content.place_name(TEMPLE) == TEMPLE_NAME


def test_the_portal_leads_back_to_the_same_tile(kit):
    world = visit(kit, "hush")
    visited = world.turn
    assert kit.perform(world, "portal") is not None
    assert world.floor == HOME and world.turn > visited
    here = world.hero.position.point
    assert world.portals == {here: TEMPLE}
    kit.perform(world, "portal")
    assert world.in_temple and world.hero.position.point == TemplePlan.portal()


def test_a_first_god_trusts_sooner_in_the_temple(kit):
    world = visit(kit)
    stand(world, "veshka")
    kit.perform(world, "pray", "veshka")
    assert world.hero.faith.favour == TEMPLE_FAVOUR
    stand(world, "aldren")
    kit.perform(world, "pray", "aldren")
    assert world.hero.faith.god == "aldren" and world.hero.faith.favour == JOIN_FAVOUR


def test_wrath_waits_outside(kit):
    world = visit(kit, "ulla")
    stand(world, "tamsin")
    kit.perform(world, "pray", "tamsin")
    assert world.hero.faith.owed == ["ulla"] and not world.hero.status.poison
    world.hero.position.move_to(*TemplePlan.portal())
    kit.perform(world, "portal")
    assert world.hero.faith.owed == []
    assert any("Ulla has waited" in text for text in world.messages.recent(12))


def test_no_favour_is_earned_in_the_hall(kit):
    world = visit(kit, "gorrum")
    ledger, god = kit.rules.faith.ledger, kit.content.gods["gorrum"]
    ledger.judge(world, god.love.deed, world.floor, [])
    assert world.hero.faith.favour == 40
    world.hero.faith.favour = WRATH_AT + 20
    ledger.judge(world, god.hate.deed, world.floor, [])
    assert world.hero.faith.owed == ["gorrum"]


@pytest.mark.parametrize("favour, mood", [(5, 0), (30, 1), (75, 2)])
def test_the_own_god_says_what_they_think(kit, favour, mood):
    world = visit(kit, "ulla", favour)
    line = kit.content.gods["ulla"].hall[mood]
    assert any(line in text for text in world.messages.recent(8))


def test_rivals_talk_once_per_visit(kit):
    world = visit(kit)
    spots = {god: spot for spot, god in world.altars.items()}
    (ax, ay), (bx, by) = spots["veshka"], spots["ulla"]
    world.hero.position.move_to((ax + bx) // 2, max(ay, by) + 2)
    for _ in range(2):
        kit.perform(world, "wait")
    told = [text for text in world.messages.recent(20) if "bleeding" in text]
    assert len(told) == 1
    world.hero.position.move_to(*TemplePlan.portal())
    kit.perform(world, "portal")
    kit.perform(world, "portal")
    assert not any(key.startswith("talk:") for key in world.floor_counters)
