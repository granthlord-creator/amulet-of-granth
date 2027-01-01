"""
Classes or Structs:
    HarmReader: Tells what kind of harm ended a life.

Purpose:
    This module finds out whether fire, poison or a wound killed somebody.
    Veshka loves one way of dying and can't forgive another.
    Reading the events keeps every damage rule free of questions about gods.

Description:
    HarmReader looks at the events of the running action from the newest to the oldest.
    The last damage decides, and a spell or burst before it names the element.
    It is stateless and changes nothing.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.element_burst_event import ElementBurstEvent
from aog.events.projectile_impacted_event import ProjectileImpactedEvent
from aog.events.spell_released_event import SpellReleasedEvent
from aog.events.spell_struck_event import SpellStruckEvent
from aog.systems.wound_rules import KINDS

FIRE, POISON, BLOOD = "fire", "poison", "blood"
SPELLS = (SpellReleasedEvent, SpellStruckEvent, ProjectileImpactedEvent)


class HarmReader:
    @classmethod
    def last(cls, world: World, victim: int, events: list[BaseEvent]) -> str:
        """Fire, poison, blood or an empty text for anything else."""
        for index in range(len(events) - 1, -1, -1):
            event = events[index]
            if isinstance(event, DamageTickedEvent) and event.eid == victim:
                kind = KINDS.get(event.source, event.source)
                return BLOOD if event.source == "blood_curse" else kind
            if isinstance(event, AttackHitEvent) and event.defender == victim:
                return cls._magic(world, event.attacker, events[:index])
        return ""

    @staticmethod
    def _magic(world: World, striker: int, before: list[BaseEvent]) -> str:
        """The element of the spell or burst that a hit belongs to."""
        for event in reversed(before):
            if isinstance(event, ElementBurstEvent):
                return event.element
            if isinstance(event, SPELLS):
                spell = world.content.spells.get(event.spell)
                by_fire = spell is not None and FIRE in spell.schools
                key = getattr(event, "payload_key", "")
                return FIRE if by_fire or FIRE in key else ""
            if isinstance(event, AttackHitEvent) and event.attacker != striker:
                return ""
        return ""
