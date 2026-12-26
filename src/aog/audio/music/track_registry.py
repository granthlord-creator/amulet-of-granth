"""
Classes or Structs:
    TrackRegistry: Maps every MusicTrack to the score that writes it.

Purpose:
    This module is where a music track's name becomes actual notes.
    The audio service only knows track names, and the render job asks here for the score.
    Adding music for a new floor means adding one entry here and one score module.

Description:
    TrackRegistry is a Factory that holds a score Builder callable for each MusicTrack.
    Calling score builds a fresh frozen MusicScore, so it is safe to use on a worker thread.
    It refuses to build if a track has no score, which catches mistakes early in tests.
"""

from __future__ import annotations

from collections.abc import Callable

from aog.audio.music.music_score import MusicScore
from aog.audio.music.scores.ashen_boss_score import AshenBossScore
from aog.audio.music.scores.ashen_dread_score import AshenDreadScore
from aog.audio.music.scores.ashen_halls_score import AshenHallsScore
from aog.audio.music.scores.ashen_unease_score import AshenUneaseScore
from aog.audio.music.scores.crypt_hall_score import CryptHallScore
from aog.audio.music.scores.crypt_procession_score import CryptProcessionScore
from aog.audio.music.scores.crypt_vigil_score import CryptVigilScore
from aog.audio.music_track import MusicTrack


class TrackRegistry:
    def __init__(self) -> None:
        self._builders: dict[MusicTrack, Callable[[], MusicScore]] = {
            MusicTrack.ASHEN_HALLS: lambda: AshenHallsScore().build(),
            MusicTrack.ASHEN_UNEASE: lambda: AshenUneaseScore().build(),
            MusicTrack.ASHEN_DREAD: lambda: AshenDreadScore().build(),
            MusicTrack.ASHEN_BOSS: lambda: AshenBossScore().build(),
            MusicTrack.CRYPT_PROCESSION: lambda: CryptProcessionScore().build(),
            MusicTrack.CRYPT_VIGIL: lambda: CryptVigilScore().build(),
            MusicTrack.CRYPT_HALL: lambda: CryptHallScore().build(),
        }
        missing = set(MusicTrack) - set(self._builders)
        if missing:
            raise ValueError(f"music tracks without a score: {sorted(t.value for t in missing)}")

    def score(self, track: MusicTrack) -> MusicScore:
        return self._builders[track]()
