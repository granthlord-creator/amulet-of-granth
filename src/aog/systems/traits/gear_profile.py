"""
Classes or Structs:
    GearProfile: Frozen summary of the kinds of gear the player is wearing.

Purpose:
    This module answers the gear questions that race and class rules care about.
    Heavy armour, shields, two-handed weapons and bare fists all change how a character fights.
    Working them out once keeps the stats system short and the rules easy to read.

Description:
    GearProfile is a frozen slotted dataclass built by the of class method from worn items.
    It adds up heavy pieces, burden and weapons, and notes a shield or a two-hander.
    The martial_arts method says whether a monk's unarmed bonuses are allowed right now.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.content_registry import ContentRegistry
from aog.ecs.entity import Entity

BODY_SLOT = "armor"


@dataclass(frozen=True, slots=True)
class GearProfile:
    weapons: int
    heavy_pieces: int
    burden: int
    noise: int
    shield: bool
    two_handed: bool
    body_armor: bool

    @classmethod
    def of(cls, player: Entity, content: ContentRegistry) -> GearProfile:
        assert player.equipment is not None
        slots = player.equipment.slots
        items = {slot: content.item(key) for slot, key in slots.items()}
        body = items.get(BODY_SLOT)
        return cls(
            weapons=sum(1 for item in items.values() if item.kind == "weapon"),
            heavy_pieces=sum(1 for item in items.values() if item.heavy),
            burden=sum(item.burden for item in items.values()),
            noise=sum(item.noise for item in items.values()),
            shield=any(item.shield for item in items.values()),
            two_handed=any(item.two_handed for item in items.values()),
            body_armor=body is not None,
        )

    def allows_martial_arts(self) -> bool:
        return self.weapons == 0 and not self.body_armor
