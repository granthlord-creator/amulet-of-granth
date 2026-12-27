"""
Classes or Structs:
    None (package marker for charging monsters).

Purpose:
    This package holds the rules of a monster that runs at its prey.
    A charge comes without a warning and can't be dodged, but it needs a free way.
    Keeping it apart lets later monsters charge as well.

Description:
    The constants module holds the reach, the strength and the recharge.
    ChargeRules checks the way and carries out the run.
    ChargerBehaviour decides when a monster does it.
"""

from __future__ import annotations
