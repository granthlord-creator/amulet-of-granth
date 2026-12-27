"""
Classes or Structs:
    None

Purpose:
    This package holds the virtual instruments of the medieval score.
    The old band plays lute, drone, recorder, drum and wind, and deeper floors add strings,
    choir and glass.
    Each one turns a NoteEvent into a mono buffer of samples.

Description:
    Every instrument is a Strategy extending BaseInstrument and is looked up by its voice name.
    Instruments are stateless apart from their settings, so one instance renders every note.
    They are pure numpy code and run on a worker thread inside the RenderMusicJob.
"""

from __future__ import annotations
