"""
Classes or Structs:
    CryptHallScore: Builder that writes the music of the Queen's hall.

Purpose:
    This module makes the last room of the Crypts sound like the funeral itself.
    Full organ, choir and marching drums arrive all at once at the open grave.
    The hymn from the first tombs returns here, loud and certain.

Description:
    CryptHallScore is a Builder on BaseScore in four-four time at the speed of a heavy march.
    Low strings drive eighth notes below the organ, and drums strike on the first and third beat.
    The middle part thins out to bell and choir, so the return of the hymn weighs more.
"""

from __future__ import annotations

from aog.audio.music.constants import BELL, CHOIR, DRUM, ORGAN, STRINGS
from aog.audio.music.scores.base_score import BaseScore
from aog.audio.music.scores.crypt_procession_score import CHORDS, HYMN

BAR = 4
PART_BARS = 16
FIGURE = (0, 0, 12, 0, 1, 0, 12, 7)


class CryptHallScore(BaseScore):
    name = "crypt_hall"
    tempo = 92.0
    loop_beats = float(BAR * PART_BARS * 3)
    drive = 2.1

    def write(self) -> None:
        self.beds(((31, 1.0, -0.3), (38, 0.5, 0.3)), wind=0.9)
        part_beats = BAR * PART_BARS
        for part in range(3):
            offset, quiet = float(part * part_beats), part == 1
            for index, (pedal, tones) in enumerate(CHORDS):
                start = offset + index * BAR * 2
                self.add(ORGAN, start, 7.6, pedal, 0.9)
                self.chord(CHOIR if quiet else ORGAN, start, 7.6, tones, 0.55)
                if not quiet:
                    self._march(start, pedal)
            for bar in range(0, PART_BARS, 2 if quiet else 4):
                self.add(BELL, offset + bar * BAR, 8.0, 43, 0.9, -0.3)
            if not quiet:
                self.phrase(ORGAN, offset, HYMN, 0.6, 0.3)
        self.phrase(CHOIR, float(part_beats * 2), HYMN, 0.6, -0.3)

    def _march(self, start: float, pedal: int) -> None:
        """Two bars of driving strings and drums."""
        for bar in range(2):
            begin = start + bar * BAR
            for step, interval in enumerate(FIGURE):
                accent = 0.8 if step % 4 == 0 else 0.5
                self.add(STRINGS, begin + step * 0.5, 0.36, pedal + 7 + interval, accent, -0.2)
            for beat, power in ((0.0, 0.9), (2.0, 0.7), (3.5, 0.4)):
                self.add(DRUM, begin + beat, 1.0, 0, power)
            self.add(DRUM, begin + 3.0, 0.5, 1, 0.4, 0.3)
