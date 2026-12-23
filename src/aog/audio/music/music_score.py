"""
Classes or Structs:
    MusicScore: A finished piece: its tempo, loop length and every note.

Purpose:
    This module is the value a score Builder hands to the MusicRenderer.
    It fixes the loop length so the music can repeat without a gap.
    Being frozen, it can be rendered on a worker thread without any locking.

Description:
    MusicScore is a frozen slotted dataclass holding NoteEvent values and its mastering drive.
    The seconds_per_beat and loop_seconds properties convert beats to time.
    Notes may ring past the loop end, and the renderer wraps that tail back into the head.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.audio.music.constants import MASTER_DRIVE
from aog.audio.music.note_event import NoteEvent


@dataclass(frozen=True, slots=True)
class MusicScore:
    name: str
    tempo_bpm: float
    loop_beats: float
    notes: tuple[NoteEvent, ...]
    drive: float = MASTER_DRIVE

    @property
    def seconds_per_beat(self) -> float:
        return 60.0 / self.tempo_bpm

    @property
    def loop_seconds(self) -> float:
        return self.loop_beats * self.seconds_per_beat
