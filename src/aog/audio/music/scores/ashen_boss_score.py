"""
Classes or Structs:
    AshenBossScore: Builder that writes the music of the last floor of the Ashen Halls.

Purpose:
    This module makes the final floor of the biome feel like the hunt is over.
    Driving strings, pounding drums and a full choir replace the lonely lute.
    The melody of the first floor returns as a battle theme, so the journey comes full circle.

Description:
    AshenBossScore is a Builder on BaseScore in fast four-four time with three parts.
    It opens with strings and drums, adds choir and melody, then drops and builds to the loop.
    A raised seventh and a flattened second pull hard towards D, which keeps the tension high.
"""

from __future__ import annotations

from aog.audio.music.constants import CHOIR, DRUM, GLASS, LUTE, SHIVER, STRINGS
from aog.audio.music.scores.base_score import BaseScore, Phrase

BAR = 4
PART_BARS = 16
# Bass root and choir chord, two bars each.
CHORDS = (
    (38, (62, 65, 69)),
    (38, (62, 65, 70)),
    (39, (63, 67, 70)),
    (38, (62, 65, 69)),
    (34, (62, 65, 70)),
    (43, (62, 67, 70)),
    (45, (61, 64, 69)),
    (39, (61, 66, 69)),
)
FIGURE = (0, 0, 12, 0, 1, 0, 12, 3)
THEME: Phrase = (
    ((69, 4), (67, 2), (65, 2), (64, 2), (62, 6))
    + ((67, 4), (70, 2), (67, 2), (65, 2), (69, 6))
    + ((74, 4), (72, 2), (70, 2), (67, 4), (70, 4))
    + ((69, 4), (73, 4), (76, 4), (75, 4))
)
BOOMS = (0.0, 1.5, 2.0, 3.5)


class AshenBossScore(BaseScore):
    name = "ashen_boss"
    tempo = 116.0
    loop_beats = float(BAR * PART_BARS * 3)
    drive = 2.4

    def write(self) -> None:
        self.beds(((38, 1.0, -0.3), (26, 1.0, 0.0)), wind=1.0)
        part_beats = BAR * PART_BARS
        for part in range(3):
            offset = float(part * part_beats)
            self._strings(offset, part)
            self._drums(offset, part)
            self._choir(offset, part)
            self.add(GLASS, offset + part_beats - 10.0, 10.0, 79 + part, 1.0, 0.5 - 0.5 * part)
            self.chord(SHIVER, offset + part_beats - 12.0, 12.0, (74, 75, 81), 0.6)
        self.phrase(STRINGS, float(part_beats), THEME, 0.85, 0.35)
        self.phrase(LUTE, float(part_beats), THEME, 0.8, -0.35)

    def _strings(self, offset: float, part: int) -> None:
        for bar in range(PART_BARS):
            root = CHORDS[bar // 2][0]
            quiet = part == 2 and bar < 8
            for step, interval in enumerate(FIGURE):
                if quiet and step % 2:
                    continue
                accent = 0.9 if step in (0, 3, 6) else 0.6
                velocity = accent * (0.6 if quiet else 1.0)
                start = offset + bar * BAR + step * 0.5
                self.add(STRINGS, start, 0.32, root + interval, velocity, -0.25)

    def _drums(self, offset: float, part: int) -> None:
        for bar in range(PART_BARS):
            start = offset + bar * BAR
            if part == 2 and bar < 8:
                self.heartbeat(start, 0.8, 0.5)
                continue
            for beat in BOOMS:
                self.add(DRUM, start + beat, 1.0, 0, 1.0 if beat == 0.0 else 0.7)
            for beat in (1.0, 3.0):
                self.add(DRUM, start + beat, 0.5, 1, 0.55, 0.25)
            if bar % 4 == 3:
                for step in range(4):
                    self.add(DRUM, start + 3.0 + step * 0.25, 0.5, step % 2, 0.6, -0.25)

    def _choir(self, offset: float, part: int) -> None:
        for index, (_, tones) in enumerate(CHORDS):
            if part == 0 and index < 4:
                continue
            velocity = 0.7 if part == 1 else 0.5 + 0.05 * index
            self.chord(CHOIR, offset + index * 8.0, 9.5, tones, velocity)
