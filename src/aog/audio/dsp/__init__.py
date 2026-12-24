"""
Classes or Structs:
    None

Purpose:
    This package holds the small numpy building blocks used to synthesize audio.
    Recipes and instruments combine them instead of writing signal code by hand.
    Nothing here touches pygame, so every function is safe on a worker thread.

Description:
    The modules are function libraries: oscillators, envelopes, filters, reverb and mixing.
    The impact_layers and texture_layers modules build foley pieces such as thumps and clinks.
    Every function takes an explicit numpy Generator when it needs randomness, which keeps renders
    repeatable.
"""

from __future__ import annotations
