"""
Classes or Structs:
    SaveDraft: Frozen copy of a run that still has to be packed for its save file.

Purpose:
    This module splits saving into a quick part and a slow part.
    Copying the run takes a few milliseconds and happens between two frames.
    Packing the world takes longer, so it is left to a worker thread and never stutters.

Description:
    SaveDraft holds a SaveRecord without its checkpoint and the raw Checkpoint next to it.
    The finish method packs the world with the WorldCodec and returns the complete record.
    Nothing in a draft is shared with the running game except data that never changes.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from aog.persistence.save_record import SaveRecord
from aog.persistence.world_codec import WorldCodec
from aog.timeline.checkpoint import Checkpoint


@dataclass(frozen=True, slots=True)
class SaveDraft:
    record: SaveRecord
    checkpoint: Checkpoint

    def finish(self) -> SaveRecord:
        return replace(self.record, checkpoint=WorldCodec.encode(self.checkpoint))
