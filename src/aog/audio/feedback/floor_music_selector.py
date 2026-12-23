"""
Classes or Structs:
    FloorMusicSelector: Strategy that turns a floor number into the right music track.

Purpose:
    This module makes the music grow more uneasy as the player nears a biome's last floor.
    It reads the biomes from the floor data, so longer branches stretch the same build-up.
    Every floor gets music, because a biome without its own theme borrows the default one.

Description:
    FloorMusicSelector is a Strategy that measures how deep a floor lies within its biome.
    The last floor of a biome plays the boss stage, and the floors before share the calmer stages.
    It only reads the frozen ContentRegistry, so it has no state to keep in step with rewinds.
"""

from __future__ import annotations

from aog.audio.constants import BIOME_MUSIC, DEFAULT_MUSIC
from aog.audio.music_track import MusicTrack
from aog.content.content_registry import ContentRegistry


class FloorMusicSelector:
    def __init__(self, content: ContentRegistry) -> None:
        self._biomes = [floor.biome for floor in content.floors]

    def track(self, floor: int) -> MusicTrack:
        index = min(max(floor, 1), len(self._biomes)) - 1
        biome = self._biomes[index]
        first = last = index
        while first > 0 and self._biomes[first - 1] == biome:
            first -= 1
        while last + 1 < len(self._biomes) and self._biomes[last + 1] == biome:
            last += 1
        *build_up, boss = BIOME_MUSIC.get(biome, DEFAULT_MUSIC)
        if index == last:
            return boss
        return build_up[(index - first) * len(build_up) // (last - first)]
