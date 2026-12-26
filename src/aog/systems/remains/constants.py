"""
Classes or Structs:
    None (constants of the remains package).

Purpose:
    This module holds the numbers and words of the bodies that can rise again.
    Designers can tune how strong a risen monster is without reading the rules.
    Keeping them here avoids unexplained numbers in the code.

Description:
    RAISED_HEALTH_PCT is the share of full health that a risen monster starts with.
    RISEN_PREFIX is put before the name of whatever stands up again.
    RISE_REACH is how far a body may shift when somebody stands on it.
"""

from __future__ import annotations

RAISED_HEALTH_PCT = 50
RISEN_PREFIX = "Risen "
RISE_REACH = 1
