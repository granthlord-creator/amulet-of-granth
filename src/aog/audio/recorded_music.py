"""
Classes or Structs:
    RecordedMusic: Loads music tracks that were rendered ahead of time.

Purpose:
    This module lets a build ship finished music instead of composing it on every launch.
    Composing takes far too long in a web browser, which has no spare threads for it.
    A build without music files simply composes every track as before.

Description:
    RecordedMusic is a small Repository over the ogg files in the music folder.
    A file is named after its track, such as ashen_halls.ogg.
    It is used only on the main thread, which owns the mixer.
"""

from __future__ import annotations

from pathlib import Path

import pygame

from aog.audio.music_track import MusicTrack

MUSIC_DIR = Path(__file__).resolve().parents[1] / "data" / "music"


class RecordedMusic:
    def __init__(self, folder: Path = MUSIC_DIR) -> None:
        paths = {track: folder / f"{track.value}.ogg" for track in MusicTrack}
        self._files = {track: path for track, path in paths.items() if path.is_file()}

    @property
    def tracks(self) -> frozenset[MusicTrack]:
        """Every track that has a finished file."""
        return frozenset(self._files)

    def load(self, track: MusicTrack) -> pygame.mixer.Sound | None:
        """The finished track, or None when it still has to be composed."""
        path = self._files.get(track)
        return pygame.mixer.Sound(path) if path is not None else None
