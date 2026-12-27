"""
Classes or Structs:
    Banner: A large centred message shown for a few seconds.

Purpose:
    This module announces big moments such as a new floor, a level-up or victory.
    Only one banner shows at a time, and a new one replaces the old.
    It fades out by itself once its time runs out.

Description:
    Banner is a small mutable class holding the text and the remaining seconds.
    The show method starts a banner and hide removes it at once.
    The HUD reads it every frame, and update counts its time down.
"""

from __future__ import annotations


class Banner:
    def __init__(self) -> None:
        self.text = ""
        self.time = 0.0

    @property
    def visible(self) -> bool:
        return self.time > 0

    def show(self, text: str, seconds: float) -> None:
        self.text, self.time = text, seconds

    def hide(self) -> None:
        self.time = 0.0

    def update(self, dt: float) -> None:
        self.time = max(0.0, self.time - dt)
