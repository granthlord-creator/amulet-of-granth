"""
Classes or Structs:
    AshenDreadScore: Builder that writes the music of the last floors before the biome's boss.

Purpose:
    This module tells the player that something large is close.
    The lute has almost fallen silent, and low strings creep forward under trembling high ones.
    The old melody returns only once, slow and badly out of tune.

Description:
    AshenDreadScore is a Builder on BaseScore in four-four time with a drone a tritone apart.
    A string figure in eighth notes grows from single strokes to a steady crawl over the loop.
    Choir clusters, glass cries and a double heartbeat fill the space around it.
"""

from __future__ import annotations

from aog.audio.music.constants import CHOIR, DRUM, GLASS, LUTE, RECORDER, SHIVER, STRINGS
from aog.audio.music.scores.base_score import BaseScore, Phrase

BAR = 4
BARS = 32
CRAWL = (
    (38, 38, 39, 38, 38, 41, 39, 38),
    (38, 38, 39, 38, 44, 43, 39, 38),
    (36, 36, 39, 36, 36, 41, 39, 36),
    (37, 37, 40, 37, 43, 40, 39, 37),
)
SPARSE_STEPS = frozenset({0, 2, 3})
CLUSTERS = ((57, 62, 63), (56, 62, 65), (55, 60, 63), (57, 61, 64))
BROKEN_LUTE = ((62, 68), (63, 69), (60, 66), (61, 67))
GHOST: Phrase = ((69, 3), (67, 2), (65, 2), (63, 3), (62, 2), (None, 2), (61, 5))


class AshenDreadScore(BaseScore):
    name = "ashen_dread"
    tempo = 76.0
    loop_beats = float(BAR * BARS)
    drive = 1.8

    def write(self) -> None:
        self.beds(((38, 1.0, -0.3), (44, 0.4, 0.4), (26, 0.8, 0.0)), wind=1.6)
        for bar in range(BARS):
            self._crawl(bar)
            self.heartbeat(bar * BAR, 0.6 + 0.2 * bar / BARS)
            if bar >= BARS // 2:
                self.heartbeat(bar * BAR + 2.0, 0.45)
                self.add(DRUM, bar * BAR + 3.5, 0.5, 1, 0.3, 0.3)
        for index in range(8):
            start = index * 16.0
            self.chord(CHOIR, start + 4.0, 13.0, CLUSTERS[index % 4], 0.55 + 0.04 * index)
            low, high = BROKEN_LUTE[index % 4]
            self.add(LUTE, start + 7.0, 1.5, low, 0.55, -0.4)
            self.add(LUTE, start + 7.75, 2.0, high, 0.45, 0.4)
            if index % 2:
                pitch = 74 + index
                self.chord(SHIVER, start + 6.0, 10.0, (pitch, pitch + 1), 0.5)
        for start, pitch in ((12, 81), (44, 77), (75, 84), (107, 79)):
            self.add(GLASS, start, 8.0, pitch, 0.9, self._rng.uniform(-0.8, 0.8))
        self.phrase(RECORDER, 66.0, GHOST, 0.5, 0.3, -0.35)

    def _crawl(self, bar: int) -> None:
        full = bar % 16 >= 8
        for step, pitch in enumerate(CRAWL[bar // 2 % 4]):
            if not full and step not in SPARSE_STEPS:
                continue
            accent = 0.75 if step % 4 == 0 else 0.5
            growth = 0.75 + 0.35 * bar / BARS
            self.add(STRINGS, bar * BAR + step * 0.5, 0.36, pitch, accent * growth, -0.2)
