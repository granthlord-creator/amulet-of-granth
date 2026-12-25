"""
Classes or Structs:
    SpellStruckEvent: Event published for every creature a spell reaches.

Purpose:
    This event tells the interface who a spell has hit, and in which order.
    Damage events do not name their spell, and some spells do no damage at all.
    The rules never read it, so it exists only for the picture.

Description:
    SpellStruckEvent is a frozen slotted dataclass derived from BaseEvent.
    It names the caster, the spell and the victim.
    SpellExecutor adds it for direct victims, and ChainEffect for the ones a spell jumps to.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.base_event import BaseEvent


@dataclass(frozen=True, slots=True)
class SpellStruckEvent(BaseEvent):
    eid: int
    spell: str
    victim: int
