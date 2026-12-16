"""
Classes or Structs:
    AshenHallsScore: Builder that writes the music of the first floor, the Ashen Halls.

Purpose:
    This module composes a slow, brooding medieval piece for the first floor.
    It is in D Dorian in three-four time over a drone of D and A, like an old minstrel's lament.
    The first half is lute alone, and in the second half a recorder sings over a frame drum.

Description:
    AshenHallsScore uses the Builder pattern, adding drone, wind, lute, drum and recorder parts.
    Lute arpeggios follow an eight-chord progression with small seeded changes in timing and touch.
    The drone and wind run past the loop end so the renderer can cross-fade them over the seam.
"""

from __future__ import annotations

import random

from aog.audio.music.constants import DRONE, DRUM, LUTE, RECORDER, WIND
from aog.audio.music.music_score import MusicScore
from aog.audio.music.note_event import NoteEvent

TEMPO = 60.0
BEATS_PER_BAR = 3
BARS_PER_CHORD = 2
FADE_BEATS = 6.0

CHORDS: dict[str, tuple[int, int, int, int]] = {
    "Dm": (50, 57, 62, 65),
    "C": (48, 55, 60, 64),
    "Am": (45, 52, 57, 60),
    "F": (41, 48, 53, 57),
    "G": (43, 50, 55, 59),
}
PROGRESSION = ("Dm", "C", "Dm", "Am", "F", "G", "Am", "Dm")
PATTERNS = ((0, 1, 2, 3, 2, 1), (0, 2, 1, 3, 1, 2))

MELODY: tuple[tuple[tuple[int | None, float], ...], ...] = (
    ((69, 2), (67, 1), (65, 1), (64, 1), (62, 1)),
    ((64, 1.5), (65, 0.5), (67, 1), (64, 3)),
    ((62, 1), (65, 1), (69, 1), (72, 2), (71, 1)),
    ((69, 3), (None, 1), (67, 1), (64, 1)),
    ((65, 2), (69, 1), (72, 2), (67, 1)),
    ((71, 2), (74, 1), (72, 1), (71, 2)),
    ((69, 2), (67, 1), (65, 1), (64, 2)),
    ((62, 5), (None, 1)),
)


class AshenHallsScore:
    def __init__(self, seed: int = 1) -> None:
        self._rng = random.Random(seed)
        self._notes: list[NoteEvent] = []

    @property
    def section_beats(self) -> float:
        return len(PROGRESSION) * BARS_PER_CHORD * BEATS_PER_BAR

    def build(self) -> MusicScore:
        self._notes = []
        loop = self.section_beats * 2
        self._add_beds(loop)
        for section in range(2):
            offset = section * self.section_beats
            self._add_lute(offset, second=section == 1)
            self._add_drum(offset, second=section == 1)
        self._add_melody(self.section_beats)
        notes = tuple(sorted(self._notes, key=lambda n: n.start))
        return MusicScore("ashen_halls", TEMPO, loop, notes)

    def _add_beds(self, loop: float) -> None:
        length = loop + FADE_BEATS
        self._notes += [
            NoteEvent(DRONE, 0.0, length, 38, 1.0, -0.3),
            NoteEvent(DRONE, 0.0, length, 45, 0.7, 0.3),
            NoteEvent(WIND, 0.0, length, 0, 1.0, 0.0),
        ]

    def _add_lute(self, offset: float, second: bool) -> None:
        r = self._rng
        base_velocity = 0.55 if second else 0.7
        for chord_index, name in enumerate(PROGRESSION):
            tones = CHORDS[name]
            for bar in range(BARS_PER_CHORD):
                bar_number = chord_index * BARS_PER_CHORD + bar
                start = offset + bar_number * BEATS_PER_BAR
                sparse = not second and bar_number < 4
                for step, index in enumerate(PATTERNS[bar]):
                    if sparse and step % 2:
                        continue
                    if step and r.random() < 0.12:
                        continue
                    accent = 1.0 if step == 0 else 0.8
                    velocity = (base_velocity + r.uniform(-0.08, 0.08)) * accent
                    when = start + step * 0.5 + (r.uniform(-0.015, 0.015) if step else 0.0)
                    self._notes.append(NoteEvent(LUTE, when, 1.0, tones[index], velocity, -0.25))
                if not second and bar_number >= 8 and bar == 0:
                    self._notes.append(
                        NoteEvent(LUTE, start + 1.5, 1.5, tones[3] + 12, 0.45, 0.35)
                    )

    def _add_drum(self, offset: float, second: bool) -> None:
        bars = len(PROGRESSION) * BARS_PER_CHORD
        for bar in range(bars):
            start = offset + bar * BEATS_PER_BAR
            if second or bar % 2 == 0:
                self._notes.append(NoteEvent(DRUM, start, 1.0, 0, 0.6 if second else 0.35, 0.0))
            if second and bar % 2 == 1:
                self._notes.append(NoteEvent(DRUM, start + 2.0, 0.5, 1, 0.3, 0.1))
            if bar % 4 == 3:
                self._notes.append(NoteEvent(DRUM, start + 2.5, 0.5, 1, 0.22, 0.1))

    def _add_melody(self, offset: float) -> None:
        when = offset
        for phrase in MELODY:
            for pitch, beats in phrase:
                if pitch is not None:
                    velocity = 0.75 + self._rng.uniform(-0.05, 0.05)
                    self._notes.append(
                        NoteEvent(RECORDER, when, beats * 0.95, pitch, velocity, 0.2)
                    )
                when += beats
