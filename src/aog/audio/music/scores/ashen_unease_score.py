"""
Classes or Structs:
    AshenUneaseScore: Builder that writes the music of the middle floors of the Ashen Halls.

Purpose:
    This module keeps the minstrel's lament of the first floors but lets it turn sour.
    A flattened second creeps into the chords, and the recorder is slightly out of tune.
    A faint heartbeat replaces the steady drum, so the player feels watched.

Description:
    AshenUneaseScore is a Builder on BaseScore in three-four time, just faster than floor one.
    The lute keeps its arpeggios, while glass cries and distant voices appear between phrases.
    The melody quotes the first floor's opening and never reaches its final note.
"""

from __future__ import annotations

from aog.audio.music.constants import CHOIR, DRUM, GLASS, LUTE, RECORDER, SHIVER
from aog.audio.music.scores.base_score import BaseScore, Phrase

BAR = 3
CHORD_BEATS = 6
CHORDS = (
    (50, 57, 62, 65),
    (51, 58, 63, 67),
    (50, 57, 62, 65),
    (46, 53, 58, 62),
    (43, 50, 58, 62),
    (51, 58, 63, 67),
    (45, 52, 58, 61),
    (50, 56, 62, 65),
)
PATTERN = (0, 2, 1, 3, 2, 1)
FLAT = -0.18
MELODY: tuple[tuple[int, Phrase], ...] = (
    (0, ((69, 2), (67, 1), (65, 1), (63, 2))),
    (12, ((62, 1), (65, 1), (68, 3))),
    (24, ((70, 2), (69, 1), (67, 1), (63, 2))),
    (36, ((69, 2), (67, 1), (64, 1), (61, 2.5))),
)


class AshenUneaseScore(BaseScore):
    name = "ashen_unease"
    tempo = 63.0
    loop_beats = 96.0
    drive = 1.6

    def write(self) -> None:
        self.beds(((38, 1.0, -0.3), (45, 0.45, 0.3)), wind=1.3)
        for section in range(2):
            offset = section * 48.0
            self._lute(offset, section)
            for bar in range(16):
                if section or bar % 2 == 0:
                    self.heartbeat(offset + bar * BAR, 0.4 + 0.12 * section)
                if bar % 8 == 7:
                    self.add(DRUM, offset + bar * BAR + 2.5, 0.5, 1, 0.2, 0.3)
        for start, notes in MELODY:
            self.phrase(RECORDER, 48.0 + start, notes, 0.65, 0.25, FLAT)
        for start, pitch in ((16, 74), (40, 80), (66, 75), (88, 81)):
            self.add(GLASS, start, 7.0, pitch, 0.7, self._rng.uniform(-0.7, 0.7))
        self.chord(CHOIR, 30.0, 12.0, (57, 62, 63), 0.5)
        self.chord(CHOIR, 78.0, 12.0, (57, 61, 64), 0.6)
        self.chord(SHIVER, 84.0, 10.0, (74, 75), 0.35)

    def _lute(self, offset: float, section: int) -> None:
        r = self._rng
        for index, tones in enumerate(CHORDS):
            for bar in range(2):
                start = offset + index * CHORD_BEATS + bar * BAR
                for step, tone in enumerate(PATTERN):
                    skipped = 0.4 if not section and index < 2 else 0.22
                    if step and r.random() < skipped:
                        continue
                    drift = r.uniform(-0.03, 0.03) if step else 0.0
                    velocity = 0.62 if step == 0 else 0.5
                    self.add(LUTE, start + step * 0.5 + drift, 1.0, tones[tone], velocity, -0.25)
