"""
Classes or Structs:
    CryptProcessionScore: Builder that writes the music of the upper Crypts.

Purpose:
    This module sets the pace of a funeral that has been walking for a hundred years.
    A slow organ and one distant bell tell the player what kind of place this is.
    There is room to think in it, because the upper Crypts are only the beginning.

Description:
    CryptProcessionScore is a Builder on BaseScore in slow four-four time, in G minor.
    The organ holds one chord for two bars while the bell marks every fourth bar.
    A thin choir answers in the second half, and a soft drum keeps the steps of the bearers.
"""

from __future__ import annotations

from aog.audio.music.constants import BELL, CHOIR, DRUM, ORGAN
from aog.audio.music.scores.base_score import BaseScore, Phrase

BAR = 4
BARS = 32
# Pedal note and the chord above it, two bars each.
CHORDS = (
    (31, (55, 58, 62)),
    (31, (55, 60, 63)),
    (39, (55, 58, 63)),
    (38, (54, 57, 62)),
    (36, (55, 60, 63)),
    (34, (53, 58, 62)),
    (33, (54, 57, 63)),
    (38, (54, 57, 62)),
)
HYMN: Phrase = (
    ((74, 4), (72, 2), (70, 2), (72, 6), (None, 2))
    + ((70, 4), (69, 2), (67, 2), (66, 6), (None, 2))
    + ((67, 3), (70, 3), (75, 2), (74, 6), (None, 2))
    + ((72, 2), (70, 2), (69, 4), (67, 8))
)


class CryptProcessionScore(BaseScore):
    name = "crypt_procession"
    tempo = 54.0
    loop_beats = float(BAR * BARS)
    drive = 1.4

    def write(self) -> None:
        self.beds(((31, 0.6, -0.2),), wind=1.2)
        for index in range(BARS // 2):
            pedal, tones = CHORDS[index % len(CHORDS)]
            start = float(index * BAR * 2)
            self.add(ORGAN, start, 7.6, pedal, 0.8)
            self.chord(ORGAN, start, 7.4, tones, 0.42)
            if index >= BARS // 4:
                self.chord(CHOIR, start + 1.0, 7.5, tones, 0.35)
        self.phrase(ORGAN, float(BAR * BARS // 2), HYMN, 0.4, 0.3)
        for bar in range(0, BARS, 4):
            self.add(BELL, float(bar * BAR), 8.0, 43, 0.75, -0.35)
        for bar in range(BARS):
            self.add(DRUM, float(bar * BAR), 1.0, 0, 0.3)
