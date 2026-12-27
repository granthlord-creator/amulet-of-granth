"""
Classes or Structs:
    None (package marker that re-exports the renderers of ailments).

Purpose:
    This package shows on a creature's body what is wrong with it.
    Ice, stone, roots, stars and small signs say it without a single word.
    The rest of the rendering code only sees the few classes below.

Description:
    Ailments reads a creature's status and names what can be seen of it.
    CoatRenderer covers the body itself, and AilmentRenderer adds what surrounds it.
    Everything here only reads the world and is drawn on the main thread.
"""

from __future__ import annotations

from aog.rendering.ailments.ailment_renderer import AilmentRenderer
from aog.rendering.ailments.ailments import Ailments
from aog.rendering.ailments.coat_renderer import CoatRenderer
from aog.rendering.ailments.wound_renderer import WoundRenderer

__all__ = ["AilmentRenderer", "Ailments", "CoatRenderer", "WoundRenderer"]
