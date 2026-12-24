"""
Classes or Structs:
    None

Purpose:
    This module tests the habits that make monsters differ from each other.
    Shooters, cowards, callers and ambushers each have one rule the player can learn and use.
    It also checks that these habits rewind and replay exactly.

Description:
    Every scene is an open field with hand-placed monsters, so positions are exact.
    Time passes through wait commands or by asking the brain for a single action.
    The run tests compare world fingerprints after rewinding and after loading a save.
"""

from __future__ import annotations

import pytest

from aog.ai.auto_attack_strategy import AutoAttackStrategy
from aog.ai.auto_explore_strategy import AutoExploreStrategy
from aog.ai.behaviours.constants import CALL_RANGE, MAX_RETREATS, SHOOTER_HOLD_RANGE
from aog.ai.monster_brain import MonsterBrain
from aog.content.character_choice import CharacterChoice
from aog.content.constants import BEHAVIOURS
from aog.events.monster_called_event import MonsterCalledEvent
from aog.events.monster_calling_event import MonsterCallingEvent
from aog.persistence.save_record import SaveRecord
from aog.states.debug.arena_timeline_factory import ArenaTimelineFactory
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.timeline.world_fingerprint import WorldFingerprint


@pytest.fixture
def field(kit):
    world = kit.open_field(kit.world(7))
    world.player.health.hp = world.player.health.base_max_hp = 500
    return world


def put(kit, world, kind, dx, dy=0, aware=True):
    px, py = world.player.position.point
    monster = kit.place(world, kind, (px + dx, py + dy))
    if aware:
        monster.awareness.notice((px, py))
    return monster


def gap(world, monster):
    return monster.position.distance_to(world.player.position)


def act(kit, world, monster):
    events = []
    MonsterBrain(kit.rules.combat, kit.rules.spells).act(world, monster, events)
    return events


def test_every_behaviour_in_the_data_exists(kit):
    used = {key for m in kit.content.monsters.values() for key in m.behaviours}
    assert used == BEHAVIOURS


def test_shooters_back_off_every_second_action(kit, field):
    archer = put(kit, field, "goblin_archer", 2)
    act(kit, field, archer)
    assert gap(field, archer) == 3
    act(kit, field, archer)
    assert gap(field, archer) == 3
    act(kit, field, archer)
    assert gap(field, archer) == 4


def test_a_walking_hero_catches_a_shooter(kit, field):
    archer = put(kit, field, "goblin_archer", 4)
    for _ in range(12):
        dx = archer.position.x - field.player.position.x
        dy = archer.position.y - field.player.position.y
        kit.perform(field, "move", (dx > 0) - (dx < 0), (dy > 0) - (dy < 0))
        if archer.health.hp < archer.health.base_max_hp:
            return
    raise AssertionError("the archer was never caught")


def test_a_shooter_retreats_only_so_often(kit, field):
    archer = put(kit, field, "goblin_archer", 1)
    for _ in range(40):
        field.player.position.move_to(archer.position.x - 1, archer.position.y)
        act(kit, field, archer)
    assert archer.monster.brain.retreats == MAX_RETREATS and gap(field, archer) == 1


def test_shooters_approach_only_to_holding_range(kit, field):
    for kind in ("goblin_archer", "frost_shaman"):
        monster = put(kit, field, kind, 8, 3 if kind == "frost_shaman" else 0)
        for _ in range(30):
            act(kit, field, monster)
        assert gap(field, monster) == SHOOTER_HOLD_RANGE


def test_the_frost_shaman_stands_its_ground(kit, field):
    shaman = put(kit, field, "frost_shaman", 2)
    for _ in range(6):
        act(kit, field, shaman)
    assert gap(field, shaman) == 2


def test_a_hurt_goblin_fetches_two_friends_and_runs_only_once(kit, field):
    goblin = put(kit, field, "goblin", 1)
    friends = [put(kit, field, "skeleton", 6, dy, aware=False) for dy in (-1, 0, 1)]
    act(kit, field, goblin)
    assert gap(field, goblin) == 1 and not goblin.monster.brain.fled
    goblin.health.hp = 1
    for _ in range(8):
        act(kit, field, goblin)
        if any(f.awareness.aware for f in friends):
            break
    assert sum(f.awareness.aware for f in friends) == 2
    assert goblin.monster.brain.fled and goblin.monster.brain.flee_turns == 0
    before = gap(field, goblin)
    act(kit, field, goblin)
    assert gap(field, goblin) < before


def test_a_cornered_coward_fights(kit, field):
    goblin = put(kit, field, "goblin", 1)
    goblin.health.hp = 1
    x, y = goblin.position.point
    field.game_map.walkable[x + 1, y - 1 : y + 2] = False
    for dy in (-1, 1):
        field.game_map.walkable[x, y + dy] = False
    act(kit, field, goblin)
    assert goblin.position.point == (x, y) and goblin.monster.brain.flee_turns == 0


def test_rats_are_brave_in_threes(kit, field):
    rats = [put(kit, field, "rat", 1, dy) for dy in (-1, 0, 1)]
    rats[0].health.hp = 1
    act(kit, field, rats[0])
    assert not rats[0].monster.brain.fled
    rats[2].alive = False
    act(kit, field, rats[0])
    assert rats[0].monster.brain.fled


def test_a_dog_warns_for_one_action_and_then_wakes_the_neighbours(kit, field):
    dog = put(kit, field, "dog", 3)
    near = put(kit, field, "skeleton", 3 + CALL_RANGE, aware=False)
    far = put(kit, field, "skeleton", 4 + CALL_RANGE, aware=False)
    events = kit.perform(field, "wait")
    assert any(isinstance(e, MonsterCallingEvent) for e in events)
    assert dog.monster.brain.is_calling and not near.awareness.aware
    events = kit.perform(field, "wait")
    assert any(isinstance(e, MonsterCalledEvent) for e in events)
    assert near.awareness.aware and not far.awareness.aware


def test_one_bark_speaks_for_the_pack_and_lone_dogs_stay_silent(kit, field):
    dogs = [put(kit, field, "dog", 3, dy) for dy in (-1, 0, 1)]
    put(kit, field, "skeleton", 8, aware=False)
    events = [e for _ in range(4) for e in kit.perform(field, "wait")]
    assert sum(isinstance(e, MonsterCalledEvent) for e in events) == 1
    field.entities = [field.player, dogs[0]]
    dogs[0].monster.brain.called = False
    assert not any(isinstance(e, MonsterCallingEvent) for e in act(kit, field, dogs[0]))


@pytest.mark.parametrize("how", ["frozen", "fear", "death"])
def test_a_call_can_be_stopped(kit, field, how):
    dog = put(kit, field, "dog", 3)
    sleeper = put(kit, field, "skeleton", 9, aware=False)
    kit.perform(field, "wait")
    if how == "frozen":
        kit.rules.afflictions.apply_condition(dog, "frozen", 2, [])
    elif how == "fear":
        dog.status.buffs["fear"] = 2
    else:
        dog.alive = False
    for _ in range(2):
        kit.perform(field, "wait")
    assert not sleeper.awareness.aware and (how == "death" or dog.monster.brain.called)


def test_a_stunning_palm_stops_a_call(kit):
    world = kit.open_field(kit.world(7, "monk"))
    dog = put(kit, world, "dog", 1)
    dog.health.hp = dog.health.base_max_hp = 200
    dog.monster.brain.calling_since = world.time
    kit.rules.abilities.get("stunning_palm").activate(world, world.player, [])
    assert dog.monster.brain.called and not dog.monster.brain.is_calling


def test_vanishing_makes_a_dog_warn_again(kit):
    world = kit.open_field(kit.world(7, "rogue"))
    dog = put(kit, world, "dog", 3)
    put(kit, world, "skeleton", 9, aware=False)
    kit.perform(world, "wait")
    assert dog.monster.brain.is_calling
    kit.rules.abilities.get("vanish").activate(world, world.player, [])
    assert not dog.monster.brain.is_calling and not dog.monster.brain.called
    world.player.status.buffs.clear()
    dog.awareness.notice(world.player.position.point)
    events = kit.perform(world, "wait")
    assert any(isinstance(e, MonsterCallingEvent) for e in events)
    assert not any(isinstance(e, MonsterCalledEvent) for e in events)


def test_taking_the_stairs_drops_a_call(kit):
    world = kit.world(3)
    dog = kit.spawn(world, "dog", 2)
    dog.monster.brain.calling_since = world.time
    kit.rules.floors.enter(world, 2)
    kit.rules.floors.enter(world, 1)
    again = world.entity(dog.eid)
    assert not again.monster.brain.is_calling and not again.monster.brain.called


def test_lingering_damage_drives_a_snake_out_of_hiding(kit, field):
    snake = put(kit, field, "deathadder", 6, aware=False)
    kit.rules.afflictions.apply_dot(snake, "burn", 1, 3, [])
    kit.perform(field, "wait")
    assert not snake.awareness.lurking and field.spotted(snake)


def test_an_ambusher_hides_until_the_hero_is_close(kit, field):
    snake = put(kit, field, "deathadder", 4, aware=False)
    assert snake.awareness.lurking
    for _ in range(10):
        kit.perform(field, "wait")
    assert snake.awareness.lurking and gap(field, snake) == 4
    assert AutoExploreStrategy.visible_monsters(field) == []
    assert AutoExploreStrategy.visible_hints(field) == {(field.floor, snake.eid)}
    assert AbilityTargeting.nearest_visible(field, field.player, 8) is None


def test_an_ambusher_strikes_at_once(kit, field):
    snake = put(kit, field, "deathadder", 2, aware=False)
    kit.perform(field, "move", 1, 0)
    assert not snake.awareness.lurking and snake.awareness.aware
    assert any("strikes from hiding" in line for line in field.messages.lines)
    assert gap(field, snake) == 1


def test_a_hidden_hero_walks_past_and_a_blow_reveals_the_snake(kit, field):
    snake = put(kit, field, "deathadder", 1, aware=False)
    field.player.status.buffs["hidden"] = 9
    kit.perform(field, "wait")
    assert snake.awareness.lurking
    kit.perform(field, "move", 1, 0)
    assert not snake.awareness.lurking


@pytest.mark.parametrize("seed", range(4))
def test_every_turn_with_behaviours_rewinds_exactly(kit, seed):
    timeline = ArenaTimelineFactory(kit.rules).create(seed, CharacterChoice("rogue"))
    px, py = timeline.world.player.position.point
    for i, kind in enumerate(("dog", "goblin_archer", "goblin", "deathadder", "skeleton")):
        assert kit.step(timeline, "debug_spawn", kind, px + 3, py - 2 + i, 1) is not None
    timeline.world.monsters()[2].health.hp = 1
    for _ in range(20):
        if not timeline.world.player.alive:
            break
        timeline.sand = 3
        before = WorldFingerprint.of(timeline.world)
        kit.step(timeline, "wait")
        assert timeline.rewind()
        assert WorldFingerprint.of(timeline.world) == before
        kit.step(timeline, "wait")


@pytest.mark.parametrize("seed", range(3))
def test_a_real_run_with_behaviours_loads_exactly(kit, seed):
    timeline, attack = kit.timeline(seed, "warrior"), AutoAttackStrategy()
    explore, seen = AutoExploreStrategy(), set()
    explored = timeline.world.visible.copy()
    for _ in range(300):
        world = timeline.world
        if not world.player.alive:
            break
        if world.stat_points:
            kit.step(timeline, "stat", "vit")
        choice = attack.decide(world) or explore.decide(world, explored, seen)
        seen.add(world.player.position.point)
        kit.step(timeline, *(("wait",) if choice.is_stop else ("move", *choice.direction)))
        explored |= timeline.world.visible
    assert timeline.world.kills
    text = kit.serializer.to_record(timeline).to_json()
    copy = kit.serializer.restore(SaveRecord.from_json(text))
    assert WorldFingerprint.of(copy.world) == WorldFingerprint.of(timeline.world)
