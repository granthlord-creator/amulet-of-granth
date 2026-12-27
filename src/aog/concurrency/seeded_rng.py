"""
Classes or Structs:
    None

Purpose:
    This module gives every job and generator its own deterministic random stream.
    Rewind, peek and save replay all depend on the same seed giving the same world.
    Deriving a stream from the game seed and a job key keeps results independent of thread timing.

Description:
    The derive_rng function builds a random.Random seeded with the text seed colon key.
    The same seed and key always produce the same sequence on every machine.
    The global random module is never used for game logic.
"""

from __future__ import annotations

import random


def derive_rng(seed: int, key: str) -> random.Random:
    """A private random stream for one job, derived from the game seed."""
    return random.Random(f"{seed}:{key}")
