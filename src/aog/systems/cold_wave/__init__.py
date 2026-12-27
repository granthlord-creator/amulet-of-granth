"""
Classes or Structs:
    None (package marker of the Bone Priest's waves of cold).

Purpose:
    This package holds the cold that spirals out from a priest of the dead.
    One file knows the shape, one what it does to a hero and one when it starts.
    The bell of the same priest lives with the other monster behaviours.

Description:
    SpiralShape is pure geometry, and ColdWaveEffect is a zone Strategy that uses it.
    ColdWaveCaster lays the zone through the ZoneSystem.
    Everything lives in the World, so nothing here keeps state of its own.
"""

from __future__ import annotations
