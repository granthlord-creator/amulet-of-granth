"""
Classes or Structs:
    CryptVigilScore: Builder that writes the music of the deeper Crypts.

Purpose:
    This module takes the hymn of the upper Crypts and lets it go bad.
    The chords no longer resolve, and voices lean on notes that hurt.
    The player should feel that somebody down there has noticed the footsteps.

Description:
    CryptVigilScore is a Builder on BaseScore in slow four-four time over a lowered second.
    Trembling strings and bowed glass surround the organ, and the choir carries clusters.
    The bell comes twice as often as before, with a heartbeat below it in the second half.
"""

from __future__ import annotations

from aog.audio.music.constants import BELL, CHOIR, GLASS, ORGAN, SHIVER
from aog.audio.music.scores.base_score import BaseScore, Phrase

BAR = 4
BARS = 32
CHORDS = (
    (31, (55, 58, 62)),
    (32, (56, 60, 63)),
    (31, (55, 58, 61)),
    (30, (54, 57, 60)),
    (36, (55, 60, 63)),
    (32, (56, 59, 63)),
    (33, (55, 57, 63)),
    (30, (54, 57, 62)),
)
CLUSTERS = ((67, 68), (72, 73), (66, 67), (69, 70))
LAMENT: Phrase = (
    ((74, 3), (75, 1), (74, 4), (None, 4), (70, 2), (68, 6))
    + ((None, 4), (67, 3), (68, 1), (66, 8), (None, 4))
    + ((73, 2), (74, 6), (None, 2), (68, 6))
)


class CryptVigilScore(BaseScore):
    name = "crypt_vigil"
    tempo = 60.0
    loop_beats = float(BAR * BARS)
    drive = 1.6

    def write(self) -> None:
        self.beds(((31, 0.8, -0.3), (37, 0.35, 0.4)), wind=1.5)
        for index in range(BARS // 2):
            pedal, tones = CHORDS[index % len(CHORDS)]
            start = float(index * BAR * 2)
            self.add(ORGAN, start, 7.8, pedal, 0.85)
            self.chord(ORGAN, start + 0.5, 6.0, tones, 0.36)
            if index % 2:
                self.chord(CHOIR, start + 2.0, 8.0, CLUSTERS[index // 2 % 4], 0.42)
            if index % 4 == 2:
                self.chord(SHIVER, start, 8.0, (74 + index // 4, 75 + index // 4), 0.4)
        self.phrase(CHOIR, float(BAR * BARS // 4), LAMENT, 0.5, -0.4)
        for start, pitch in ((22, 80), (58, 78), (90, 81), (116, 79)):
            self.add(GLASS, start, 7.0, pitch, 0.7, self._rng.uniform(-0.7, 0.7))
        for bar in range(0, BARS, 2):
            self.add(BELL, float(bar * BAR), 8.0, 43 if bar % 4 == 0 else 42, 0.7, -0.35)
        for bar in range(BARS // 2, BARS):
            self.heartbeat(float(bar * BAR), 0.4)
