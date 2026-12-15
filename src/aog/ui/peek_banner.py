"""
Classes or Structs:
    PeekBanner: Tells the player what waiting would do, according to the peek preview.

Purpose:
    This module sums up the peek-the-future power in one line.
    It warns in red when waiting would kill you and otherwise shows your future health.
    Without Sand it says that the future is hidden.

Description:
    PeekBanner reads a FuturePreview made in the background by the PeekService.
    While the preview is still being computed it draws nothing, so the frame never waits.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.ecs.world import World
from aog.rendering.constants import CYAN, GREY, RED, SCREEN_WIDTH
from aog.rendering.text_renderer import TextRenderer
from aog.timeline.future_preview import FuturePreview


class PeekBanner:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text

    @staticmethod
    def message(world: World, preview: FuturePreview) -> tuple[str, tuple[int, int, int]]:
        frames = preview.frames
        n = len(frames)
        turns = f"{n} turn{'s' * (n > 1)}"
        if not frames:
            return "PEEK: no Sands left, the future is hidden", GREY
        if not frames[-1].player_alive:
            return f"PEEK: if you wait {turns}, YOU DIE", RED
        return (
            f"PEEK: if you wait {turns}, HP {world.player.health.hp} -> {frames[-1].player_hp}",
            CYAN,
        )

    def draw(self, screen: pygame.Surface, world: World, preview: FuturePreview | None) -> None:
        if preview is None:
            return
        text, color = self.message(world, preview)
        self._text.draw(screen, text, (SCREEN_WIDTH // 2, 70), color, 26, center=True)
