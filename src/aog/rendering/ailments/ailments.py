"""
Classes or Structs:
    Ailments: Names what can be seen of a creature's status.

Purpose:
    This module decides which looks and signs a creature carries right now.
    A few looks change the whole body, so only the strongest one is shown.
    Everything without a natural look gets a small sign beside the creature.

Description:
    Ailments holds plain lookups from status keys to looks and signs.
    A creature in debt with its time is stunned, exactly as the combat rules see it.
    The renderers ask it once per creature and frame and keep nothing.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.systems.constants import SPIRIT_WARD
from aog.systems.crafts.constants import STONE_PROOF

ICE, STONE, FIRE, VENOM, CHILL = "ice", "stone", "fire", "venom", "chill"
POISONS = ("venom", "poison_dot", "blade_poison", "rot")
WOUNDS = ("blood", "rend", "blood_curse")
HARD = frozenset({ICE, STONE})
# Status key to the sign it shows, the most useful ones first.
SIGNS: dict[str, str] = {
    "pressured": "turned",
    "terrified": "fear",
    "fear": "fear",
    "blinded": "blind",
    "disarmed": "disarmed",
    "doomed": "doom",
    "falcon_mark": "aim",
    "marked_later": "aim",
    "goaded": "anger",
    "chained": "chain",
    "hex": "hex",
    "melted": "broken",
    "sundered": "broken",
    "battered": "broken",
    "kindled": "aim",
    "numbed": "weak",
    "weakened": "weak",
    "hasted": "fast",
    "drummed": "fast",
    "mourned": "anger",
    SPIRIT_WARD: "guard",
}
MAX_SIGNS = 3


class Ailments:
    @staticmethod
    def stunned(entity: Entity) -> bool:
        return entity.monster is not None and entity.energy.energy < 0

    @classmethod
    def coat(cls, entity: Entity) -> str:
        """The one look that covers the body, or nothing."""
        status = entity.status
        if "frozen" in status.buffs:
            return ICE
        if STONE_PROOF in status.buffs and cls.stunned(entity):
            return STONE
        if "burn" in status.dots:
            return FIRE
        if cls.poisoned(entity):
            return VENOM
        return CHILL if "slowed" in status.buffs or "sloth" in status.buffs else ""

    @classmethod
    def is_still(cls, entity: Entity) -> bool:
        """Ice and stone don't breathe."""
        return cls.coat(entity) in HARD

    @staticmethod
    def poisoned(entity: Entity) -> bool:
        return entity.status.poison_turns > 0 or any(k in entity.status.dots for k in POISONS)

    @staticmethod
    def bleeding(entity: Entity) -> bool:
        return entity.status.bleed_turns > 0 or any(k in entity.status.dots for k in WOUNDS)

    @staticmethod
    def signs(entity: Entity) -> tuple[str, ...]:
        """Signs beside a monster; the hero's effects are listed on the screen instead."""
        if entity.monster is None:
            return ()
        found = dict.fromkeys(sign for key, sign in SIGNS.items() if key in entity.status.buffs)
        return tuple(found)[:MAX_SIGNS]
