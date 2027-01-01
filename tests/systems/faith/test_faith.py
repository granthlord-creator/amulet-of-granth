"""
Classes or Structs:
    None

Purpose:
    This module tests how Hroth and Sister Hush judge what the hero does.
    Every deed has to be recognised, and the limits of each floor have to hold.
    Rewinding a deed must also take back what the god thought of it.

Description:
    Heroes are put on an open field from the GameKit and given a god directly.
    Monsters are weakened to one health so a single blow decides.
    Joining is tested through real commands on real altars.
"""

from __future__ import annotations

import pytest

from aog.components.faith_component import FaithComponent
from aog.content.constants import SLEEPING
from aog.ecs.world import World
from aog.events.favour_changed_event import FavourChangedEvent
from aog.factories.altar_planner import AltarPlanner
from aog.systems.faith.constants import DEEDS, LOUD_NOISE
from aog.world.tile_type import TileType


def field(kit, god: str, favour: int = 10, klass: str = "warrior") -> World:
    world = kit.open_field(kit.world(7, klass))
    world.game_map.tiles[:] = TileType.FLOOR
    world.floor_items.clear()
    world.hero.faith = FaithComponent(god, favour)
    return world


def victim(kit, world, dx: int, dy: int = 0, aware: bool = True, kind: str = "orc"):
    x, y = world.player.position.point
    monster = kit.place(world, kind, (x + dx, y + dy))
    monster.health.hp = 1
    if aware:
        monster.awareness.notice((x, y))
        monster.awareness.met = True
    return monster


def crowd(kit, world, count: int):
    places = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1)]
    return [victim(kit, world, *place) for place in places[:count]]


def slay(kit, world, monster) -> list:
    events: list = []
    monster.health.hp = 0
    kit.rules.combat._death.kill(world, monster, events)
    return events


def test_gods_only_care_about_deeds_that_exist(kit):
    for god in kit.content.gods.values():
        tastes = [*god.likes, god.love, god.dislike, god.hate]
        assert len(god.likes) == 2 and {taste.deed for taste in tastes} <= DEEDS
        assert len({taste.deed for taste in tastes}) == 5
        assert all(kit.rules.abilities.get(power.ability) for power in god.powers)


def test_hush_hates_noise_and_only_dislikes_fleeing(kit):
    hush = kit.content.gods["hush"]
    assert (hush.hate.deed, hush.dislike.deed) == ("loud_noise", "flee")


def test_hroth_likes_a_kill_in_a_crowd(kit):
    world = field(kit, "hroth")
    first, *_ = crowd(kit, world, 3)
    assert FavourChangedEvent("hroth", 1) in slay(kit, world, first)
    world = field(kit, "hroth")
    first, *_ = crowd(kit, world, 2)
    slay(kit, world, first)
    assert world.hero.faith.favour == 10


def test_likes_stop_at_four_per_floor(kit):
    world = field(kit, "hroth")
    crowd(kit, world, 2)
    for _ in range(6):
        slay(kit, world, victim(kit, world, 1, 1))
    assert world.hero.faith.favour == 14


def test_a_first_blow_on_someone_unaware_counts_as_unnoticed(kit):
    for god, change in (("hush", 1), ("hroth", -2)):
        world = field(kit, god)
        victim(kit, world, 1, aware=False)
        kit.perform(world, "move", 1, 0)
        assert world.kills == 1 and world.hero.faith.favour == 10 + change


def test_someone_who_lost_track_still_noticed_you_once(kit):
    world = field(kit, "hush")
    orc = victim(kit, world, 1)
    orc.awareness.forget()
    slay(kit, world, orc)
    assert world.hero.faith.favour == 10


def test_winning_against_four_is_loved_once_the_fight_is_over(kit):
    world = field(kit, "hroth")
    for orc in crowd(kit, world, 4):
        slay(kit, world, orc)
    before = world.hero.faith.favour
    kit.perform(world, "wait")
    assert world.hero.faith.favour == before
    for _ in range(4):
        kit.perform(world, "wait")
    assert world.hero.faith.favour == before + 3 and not world.hero.faith.foes


@pytest.mark.parametrize(("god", "change"), [("hroth", -25), ("hush", -2)])
def test_fleeing_by_the_stairs(kit, god, change):
    world = field(kit, god, 40)
    victim(kit, world, 3)
    world.game_map.tiles[world.player.position.point] = TileType.STAIRS_DOWN
    world.hero.faith.tally["1:left"] = 1
    assert kit.perform(world, "stairs") is not None
    assert world.floor == 2 and world.hero.faith.favour == 40 + change


def test_hush_loves_a_floor_that_never_noticed(kit):
    world = field(kit, "hush")
    sleeper = victim(kit, world, 4, aware=False)
    sleeper.monster.pastime.kind = SLEEPING
    sleeper.awareness.seen_asleep = True
    world.game_map.tiles[world.player.position.point] = TileType.STAIRS_DOWN
    kit.perform(world, "stairs")
    assert world.hero.faith.favour == 14


def test_bombs_are_hated_unless_they_are_silenced(kit):
    world = field(kit, "hush", 60, "alchemist")
    x, y = world.player.position.point
    victim(kit, world, 7, kind="ogre").health.hp = 500
    assert kit.perform(world, "ability", "bomb", x + 4, y) is not None
    assert world.hero.faith.favour == 35
    world.cooldowns.clear()
    assert kit.perform(world, "ability", "silence", x + 4, y) is not None
    assert kit.perform(world, "ability", "bomb", x + 4, y) is not None
    assert world.hero.faith.favour == 35


def test_an_unknown_scroll_of_noise_is_forgiven(kit):
    for known, favour in ((False, 40), (True, 15)):
        world = field(kit, "hush", 40)
        index = kit.put(world, "scroll_noise")
        world.identification.known.discard("scroll_noise")
        if known:
            world.identification.learn("scroll_noise")
        assert kit.perform(world, "use", index) is not None
        assert world.hero.faith.favour == favour


def test_favour_never_leaves_its_range_and_powers_follow_it(kit):
    world, ledger = field(kit, "hush", 30), kit.rules.faith.ledger
    assert "silence" in kit.rules.abilities.for_player(world.hero)
    ledger.judge(world, LOUD_NOISE, 1, [])
    assert world.hero.faith.favour == 5
    ledger.judge(world, LOUD_NOISE, 1, [])
    assert world.hero.faith.favour == -20
    assert "silence" not in kit.rules.abilities.for_player(world.hero)
    assert kit.rules.modifiers.blessing(world.hero) is None


def test_showman_grows_with_the_crowd_up_to_its_limit(kit):
    world = field(kit, "hroth")
    pct = kit.rules.combat.outgoing
    stats = kit.rules.stats.derive(world.hero)
    target = crowd(kit, world, 2)[0]
    assert pct.boost(world, world.hero, target, stats, True).factor == pytest.approx(1.06)
    for distance in range(2, 8):
        victim(kit, world, distance, 2)
    assert pct.boost(world, world.hero, target, stats, True).factor == pytest.approx(1.15)


def test_discretion_hides_a_death_from_busy_monsters(kit):
    for god, noticed in (("hroth", True), ("hush", False)):
        world = field(kit, god)
        guard = victim(kit, world, 3, aware=False)
        slay(kit, world, victim(kit, world, 2))
        assert guard.awareness.aware is noticed


def test_discretion_shows_in_the_stealth_breakdown(kit):
    plain = kit.rules.stats.derive(kit.world(7).hero).stealth
    world = field(kit, "hush")
    derived = kit.rules.stats.derive(world.hero)
    assert derived.stealth == plain + 5
    assert kit.rules.breakdown.breakdown(world, "stealth").total == derived.stealth


def altars_of(kit, seed: int) -> dict[str, tuple[int, tuple[int, int]]]:
    """Where a run hides its altars: the floor and the tile of every god."""
    world = kit.world(seed)
    return {
        god: (number, spot)
        for number, state in world.floors.items()
        for spot, god in state.altars.items()
    }


def at_altar(kit, god: str):
    timeline = kit.timeline(11)
    world, (floor, spot) = timeline.world, altars_of(kit, 11)[god]
    kit.rules.floors.enter(world, floor)
    kit.clear_monsters(world)
    world.player.position.move_to(*spot)
    return timeline


def test_joining_takes_a_turn_and_can_be_rewound(kit):
    timeline = at_altar(kit, "hroth")
    assert kit.step(timeline, "pray", "nobody") is None
    before = timeline.world.time
    assert kit.step(timeline, "pray", "hroth") is not None
    faith = timeline.world.hero.faith
    assert (faith.god, faith.favour) == ("hroth", 10) and timeline.world.time > before
    assert kit.step(timeline, "pray", "hroth") is None
    timeline.undo_turns(1)
    assert timeline.world.hero.faith is None and timeline.world.time == before


def test_changing_gods_starts_over(kit):
    timeline = at_altar(kit, "hush")
    timeline.world.hero.faith = FaithComponent("hroth", 60)
    kit.step(timeline, "pray", "hush")
    faith = timeline.world.hero.faith
    assert (faith.god, faith.favour, faith.tally) == ("hush", 10, {})


def test_four_or_five_altars_stand_between_the_fourth_and_ninth_floor(kit):
    planner = AltarPlanner(kit.content)
    seen = {god: set() for god in kit.content.gods}
    for seed in range(300):
        found = [god for floor in range(1, 26) for god in planner.on_floor(seed, floor)]
        assert len(found) in (4, 5) and len(set(found)) == len(found)
        for floor in range(1, 26):
            for god in planner.on_floor(seed, floor):
                seen[god].add(floor)
    assert all(floors == set(range(4, 10)) for floors in seen.values())


@pytest.mark.parametrize("seed", range(4))
def test_altars_can_be_reached_and_stay_where_they_are(kit, seed):
    found = altars_of(kit, seed)
    assert len(found) in (4, 5) and found == altars_of(kit, seed)
    world = kit.world(seed)
    for god, (floor, spot) in found.items():
        kit.rules.floors.enter(world, floor)
        distances = world.game_map.distances_from(*world.game_map.start)
        assert world.altars[spot] == god and distances[spot] < 10_000
        assert spot not in world.floor_items and world.blocker_at(*spot) is None
        kit.rules.floors.enter(world, 1)
        assert not world.altars
