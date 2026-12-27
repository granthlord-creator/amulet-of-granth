"""
Classes or Structs:
    None

Purpose:
    This package holds the background jobs that synthesize the game's audio.
    Rendering every sound and the music takes seconds, which must never freeze the window.
    The jobs run on the TaskRunner while the player is still on the title screen.

Description:
    Each job extends BaseJob, derives its own seeded random stream and returns read-only arrays.
    The AudioService polls their TaskHandles each frame and installs finished results.
    The jobs never touch pygame, because the mixer belongs to the main thread.
"""

from __future__ import annotations
