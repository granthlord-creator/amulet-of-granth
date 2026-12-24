"""
Classes or Structs:
    None

Purpose:
    This package saves and loads runs.
    A save only stores the seed, class, command records and Sands of Time left, and loading replays
    them.
    File access runs in background jobs so the window never stalls on disk.

Description:
    SaveRecord is the frozen save format and SaveRepository reads and writes it atomically.
    TimelineSerializer converts between timelines and records by replaying commands.
    Job classes wrap saving, loading, checking for a save and starting a new game for the
    TaskRunner.
"""

from __future__ import annotations

from aog.persistence.save_record import SAVE_VERSION, SaveRecord
from aog.persistence.save_repository import SaveRepository
from aog.persistence.timeline_serializer import TimelineSerializer

__all__ = ["SAVE_VERSION", "SaveRecord", "SaveRepository", "TimelineSerializer"]
