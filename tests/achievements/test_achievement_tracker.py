"""
Classes or Structs:
    FakeService: Achievement service that records unlocks in order.
    WaitRule: Rule that is met whenever the player waits.

Purpose:
    These tests check when achievements unlock and what a rewind does to them.
    Instant ones stay for good, while settled ones wait and can be lost.
    They also cover the sandless win and leaving the run.

Description:
    Runs are driven through a real Timeline, and its events are published on a real EventBus.
    A small rule that needs only a waited turn stands in for a long fight.
    Boss kills go through the real DeathSystem.
"""

from __future__ import annotations

import pytest

from aog.achievements import (
    AchievementCatalog,
    AchievementTemplate,
    AchievementTiming,
    AchievementTracker,
)
from aog.achievements.rules import BaseAchievementRule
from aog.core.event_bus import EventBus
from aog.events.entity_died_event import EntityDiedEvent
from aog.events.game_won_event import GameWonEvent
from aog.events.player_waited_event import PlayerWaitedEvent
from aog.timeline.timeline import MAX_SNAPSHOTS


class FakeService:
    def __init__(self) -> None:
        self.unlocked: list[str] = []

    def unlock(self, key: str) -> None:
        self.unlocked.append(key)

    def is_unlocked(self, key: str) -> bool:
        return key in self.unlocked

    def update(self) -> None:
        return None

    def shutdown(self) -> None:
        return None


class WaitRule(BaseAchievementRule):
    event_type = PlayerWaitedEvent

    def is_met(self, event, timeline) -> bool:
        return True


def waiting_catalog(timing: AchievementTiming) -> AchievementCatalog:
    return AchievementCatalog((AchievementTemplate("wait", "Wait", "Wait.", timing, WaitRule()),))


@pytest.fixture()
def run(kit):
    timeline = kit.timeline(3)
    kit.clear_monsters(timeline.world)
    bus, service = EventBus(), FakeService()

    def wait() -> None:
        bus.publish_all(kit.step(timeline, "wait"))

    return timeline, bus, service, wait


def test_an_instant_achievement_survives_a_rewind(run):
    timeline, bus, service, wait = run
    tracker = AchievementTracker(bus, timeline, service, waiting_catalog(AchievementTiming.INSTANT))
    wait()
    assert service.unlocked == ["wait"]
    timeline.rewind()
    tracker.update()
    wait()
    assert service.unlocked == ["wait"]


def test_a_settled_achievement_is_lost_with_its_turn(run):
    timeline, bus, service, wait = run
    tracker = AchievementTracker(bus, timeline, service, waiting_catalog(AchievementTiming.SETTLED))
    wait()
    tracker.update()
    assert service.unlocked == []
    timeline.rewind()
    tracker.finish()
    assert service.unlocked == []


def test_a_settled_achievement_unlocks_once_its_turn_is_final(run):
    timeline, bus, service, wait = run
    tracker = AchievementTracker(bus, timeline, service, waiting_catalog(AchievementTiming.SETTLED))
    for _ in range(MAX_SNAPSHOTS):
        wait()
        tracker.update()
    assert service.unlocked == []
    wait()
    tracker.update()
    assert service.unlocked == ["wait"]


def test_leaving_the_run_makes_a_settled_achievement_final(run):
    timeline, bus, service, wait = run
    tracker = AchievementTracker(bus, timeline, service, waiting_catalog(AchievementTiming.SETTLED))
    wait()
    tracker.finish()
    assert service.unlocked == ["wait"]


@pytest.mark.parametrize(
    ("kind", "expected"),
    [("grumhold", ["slay_grumhold"]), ("queen_ossaria", ["slay_ossaria"]), ("rat", [])],
)
def test_only_the_right_boss_counts(kit, run, kind, expected):
    timeline, bus, service, _ = run
    AchievementTracker(bus, timeline, service)
    boss = kit.spawn(timeline.world, kind)
    bus.publish(EntityDiedEvent(boss.eid))
    bus.publish(EntityDiedEvent(timeline.world.player.eid))
    assert service.unlocked == expected


def test_a_win_without_sand_counts(run):
    timeline, bus, service, wait = run
    tracker = AchievementTracker(bus, timeline, service)
    wait()
    bus.publish(GameWonEvent())
    tracker.finish()
    assert service.unlocked == ["sandless_win"]


@pytest.mark.parametrize("spend", ["rewind", "rest"])
def test_spending_sand_spoils_the_sandless_win_even_after_loading(kit, run, spend):
    timeline, _, _, wait = run
    wait()
    assert not timeline.sand_spent
    if spend == "rewind":
        timeline.rewind()
    else:
        timeline.world.player.health.hp = 1
        assert kit.step(timeline, "rest") is not None
    assert timeline.sand_spent
    if spend == "rewind":  # the wounds for the rest are not part of the replay
        timeline = kit.serializer.restore(kit.serializer.to_record(timeline))
        assert timeline.sand_spent
    bus, service = EventBus(), FakeService()
    tracker = AchievementTracker(bus, timeline, service)
    kit.step(timeline, "wait")
    bus.publish(GameWonEvent())
    tracker.finish()
    assert service.unlocked == []


def test_every_kill_achievement_names_a_real_monster(kit):
    for template in AchievementCatalog.shared():
        monster = getattr(template.rule, "monster", None)
        assert monster is None or monster in kit.content.monsters
