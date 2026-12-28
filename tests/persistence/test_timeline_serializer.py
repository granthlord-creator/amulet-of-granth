"""
Classes or Structs:
    None

Purpose:
    This module tests that saved runs come back exactly as they were.
    A save holds the actions, the Sand, the explored map and a short summary of the hero.
    Restoring it must rebuild the identical world.

Description:
    Tests save a played Timeline to JSON through SaveRecord and restore it with TimelineSerializer.
    Fingerprints of the original and restored worlds must match.
    Save files with an old version number must be refused.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np
import pytest

from aog.content.character_choice import CharacterChoice
from aog.persistence.exploration_codec import ExplorationCodec
from aog.persistence.save_record import SaveRecord
from aog.persistence.save_repository import SaveRepository
from aog.persistence.save_summary import SaveSummary
from aog.timeline.world_fingerprint import WorldFingerprint
from aog.world.exploration_memory import ExplorationMemory


def test_replay_reproduces_state(kit):
    tl = kit.timeline(5)
    kit.play(tl, 200)
    text = kit.serializer.to_record(tl).to_json()
    again = kit.serializer.restore(SaveRecord.from_json(text))
    assert WorldFingerprint.of(again.world) == WorldFingerprint.of(tl.world)
    assert again.sand == tl.sand


def test_old_save_versions_are_refused():
    with pytest.raises(ValueError):
        SaveRecord.from_json(
            '{"version": 1, "seed": 1, "cls": "warrior", "actions": [], "sand": 3}'
        )


def test_repository_round_trip(tmp_path, kit):
    repository = SaveRepository(tmp_path / "save.json")
    assert not repository.has_valid_save()
    record = kit.serializer.to_record(kit.timeline(4))
    repository.write(record)
    assert repository.has_valid_save()
    assert repository.read() == record
    repository.delete()
    assert repository.read() is None


def test_an_older_job_never_undoes_a_newer_one(tmp_path, kit):
    repository = SaveRepository(tmp_path / "save.json")
    record = kit.serializer.to_record(kit.timeline(4))
    save, death = repository.claim(), repository.claim()
    repository.delete(death)
    repository.write(record, save)
    assert not repository.has_valid_save()
    repository.write(record, repository.claim())
    assert repository.has_valid_save()


def test_the_summary_names_the_hero(tmp_path, kit):
    repository = SaveRepository(tmp_path / "save.json")
    assert repository.summary() is None
    choice = CharacterChoice("monk", "orc", name="Grumbold")
    timeline = kit.serializer.new_timeline(4, choice)
    repository.write(kit.serializer.to_record(timeline))
    assert repository.summary() == SaveSummary(choice, 1, 1)


def test_a_name_comes_back_and_changes_nothing_else(kit):
    named = kit.serializer.new_timeline(4, CharacterChoice("monk", "orc", name="Grumbold"))
    record = SaveRecord.from_json(kit.serializer.to_record(named).to_json())
    for saved in (record, replace(record, checkpoint=None)):
        assert kit.serializer.restore(saved).choice == named.choice
    plain = kit.timeline(4, "monk", "orc")
    assert WorldFingerprint.of(plain.world) == WorldFingerprint.of(named.world)


def test_the_explored_map_survives(kit):
    memory, dice = ExplorationMemory(), np.random.default_rng(3)
    maps = {floor: dice.random((41 + floor, 23)) < 0.4 for floor in (1, 2, 16)}
    for floor, tiles in maps.items():
        memory.reveal(floor, tiles)
    memory.seen_items(2).add((4, 9))
    record = kit.serializer.draft(kit.timeline(4), memory).finish()
    again = ExplorationCodec.decode(SaveRecord.from_json(record.to_json()).explored)
    assert again.floors == (1, 2, 16) and again.seen_items(2) == {(4, 9)}
    assert all(np.array_equal(again.tiles(floor), tiles) for floor, tiles in maps.items())
