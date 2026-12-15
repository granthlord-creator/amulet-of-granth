"""
Classes or Structs:
    None

Purpose:
    This module tests that saved runs come back exactly as they were.
    A save stores only the seed, the class, the actions and the Sand.
    Replaying those actions must rebuild the identical world.

Description:
    Tests save a played Timeline to JSON through SaveRecord and restore it with TimelineSerializer.
    Fingerprints of the original and restored worlds must match.
    Save files with an old version number must be refused.
"""

from __future__ import annotations

import pytest

from aog.persistence.save_record import SaveRecord
from aog.persistence.save_repository import SaveRepository
from aog.timeline.world_fingerprint import WorldFingerprint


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
