"""
Classes or Structs:
    None (function that names the drawn effect of a missile).

Purpose:
    Spells, kunai and arrows all fly through the same projectile system.
    This lookup finds the drawn effect that belongs to each of them.
    Both the observer of impacts and the renderer of waiting missiles use it.

Description:
    The projectile_art function returns the spell's own key for magic.
    Kunai have their own effect, and arrows and bolts share the plain arrow.
    An unknown missile gives an empty string, which has no drawing.
"""

from __future__ import annotations

from aog.systems.crafts.constants import KUNAI_PAYLOAD
from aog.systems.elements.constants import BOLT_PAYLOAD as ELEMENT_BOLT
from aog.systems.elements.constants import ELEMENTS
from aog.systems.ranged.ammo_payload import ARROW_PAYLOAD, BOLT_PAYLOAD

PLAIN_ARROW = "ammo"
PAYLOAD_ART = {
    KUNAI_PAYLOAD: "kunai",
    ARROW_PAYLOAD: PLAIN_ARROW,
    BOLT_PAYLOAD: PLAIN_ARROW,
}
PAYLOAD_ART |= {ELEMENT_BOLT + element: ELEMENT_BOLT + element for element in ELEMENTS}


def projectile_art(payload_key: str, spell: str) -> str:
    return spell or PAYLOAD_ART.get(payload_key, "")
