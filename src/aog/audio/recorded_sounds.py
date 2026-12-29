"""
Classes or Structs:
    RecordedSounds: Hands out the recorded sound effects, one cue at a time.

Purpose:
    This module brings real recordings into a game that otherwise makes its own sounds.
    A cue with recordings no longer needs to be synthesized at all.
    Loading a little each frame keeps the window smooth.

Description:
    RecordedSounds is an Iterator over the sound files in the data folder.
    A file is named after its cue and its take, such as hit_blade_2.ogg.
    It only gives out paths, and the effects player in use loads them.
"""

from __future__ import annotations

from collections import deque
from pathlib import Path

from aog.audio.sound_cue import SoundCue

SOUNDS_DIR = Path(__file__).resolve().parents[1] / "data" / "sounds"


class RecordedSounds:
    def __init__(self, folder: Path = SOUNDS_DIR) -> None:
        self._files = {
            cue: tuple(sorted(folder.glob(f"{cue.value}_[0-9].ogg"))) for cue in SoundCue
        }
        self._waiting = deque(cue for cue in SoundCue if self._files[cue])

    @property
    def cues(self) -> frozenset[SoundCue]:
        """Every cue that has at least one recording."""
        return frozenset(cue for cue, files in self._files.items() if files)

    def next_files(self) -> tuple[SoundCue, tuple[Path, ...]] | None:
        """The next cue with the files of all its takes, or None when there are no more."""
        if not self._waiting:
            return None
        cue = self._waiting.popleft()
        return cue, self._files[cue]
