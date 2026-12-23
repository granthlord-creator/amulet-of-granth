"""
Classes or Structs:
    BaseScore: Abstract Builder with the note-writing helpers shared by the darker scores.

Purpose:
    This module keeps the scores of the deeper floors short and readable.
    Adding a note, a phrase, a held chord or a sound bed is the same work in every piece.
    The scores themselves are then only about the music.

Description:
    BaseScore uses the Template Method pattern: build clears the notes and calls the abstract write.
    A seeded random stream adds small human changes, so a score is the same every time.
    The result is a frozen MusicScore that can cross to a worker thread.
"""

from __future__ import annotations

import random
from abc import ABC, abstractmethod
from collections.abc import Iterable

from aog.audio.music.constants import DRONE, DRUM, WIND
from aog.audio.music.music_score import MusicScore
from aog.audio.music.note_event import NoteEvent

Phrase = tuple[tuple[float | None, float], ...]
FADE_SECONDS = 6.0


class BaseScore(ABC):
    name: str
    tempo: float
    loop_beats: float
    drive: float

    def __init__(self, seed: int = 1) -> None:
        self._seed = seed
        self._rng = random.Random(seed)
        self._notes: list[NoteEvent] = []

    @abstractmethod
    def write(self) -> None:
        """Add every note of the piece."""

    def build(self) -> MusicScore:
        self._rng = random.Random(self._seed)
        self._notes = []
        self.write()
        notes = tuple(sorted(self._notes, key=lambda n: n.start))
        return MusicScore(self.name, self.tempo, self.loop_beats, notes, self.drive)

    def add(
        self,
        voice: str,
        start: float,
        length: float,
        pitch: float,
        velocity: float,
        pan: float = 0.0,
    ) -> None:
        touch = 1.0 + self._rng.uniform(-0.07, 0.07)
        self._notes.append(NoteEvent(voice, start, length, pitch, velocity * touch, pan))

    def beds(self, drones: Iterable[tuple[int, float, float]], wind: float) -> None:
        """Drones as (pitch, velocity, pan) and wind, overlapping the loop point by one fade."""
        length = self.loop_beats + FADE_SECONDS * self.tempo / 60.0
        self._notes += [NoteEvent(DRONE, 0.0, length, p, v, pan) for p, v, pan in drones]
        self._notes.append(NoteEvent(WIND, 0.0, length, 0, wind))

    def chord(
        self, voice: str, start: float, length: float, pitches: Iterable[int], velocity: float
    ) -> None:
        """One held chord spread across the stereo field."""
        tones = tuple(pitches)
        for index, pitch in enumerate(tones):
            pan = -0.6 + 1.2 * index / max(1, len(tones) - 1)
            self.add(voice, start, length, pitch, velocity, pan)

    def phrase(
        self, voice: str, start: float, notes: Phrase, velocity: float, pan: float, tune: float = 0
    ) -> None:
        """A melody of (pitch, beats); None rests and tune shifts it by a fraction of a semitone."""
        for pitch, beats in notes:
            if pitch is not None:
                self.add(voice, start, beats * 0.95, pitch + tune, velocity, pan)
            start += beats

    def heartbeat(self, start: float, velocity: float, gap: float = 0.4) -> None:
        self.add(DRUM, start, 1.0, 0, velocity)
        self.add(DRUM, start + gap, 1.0, 0, velocity * 0.6)
