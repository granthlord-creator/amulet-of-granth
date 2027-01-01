"""
Classes or Structs:
    RelicBlows: Adds what relics do when the hero hits somebody.

Purpose:
    This module carries the relics that work through the blows of the hero.
    Soft Hands silence, the Thorn Ring draws blood and the belt of a champion adds weight.
    It also remembers the enemy in the spotlight.

Description:
    RelicBlows is stateless and is called by CombatSystem once for every weapon hit.
    Counters live in the FaithComponent, so they are rewound and saved with the hero.
    Bleeding uses the same fields and limits as every other wound.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import BLEED_MAX_STACKS, BLEED_TURNS
from aog.systems.faith import constants as c
from aog.systems.traits.modifiers import Modifiers


class RelicBlows:
    @staticmethod
    def factor(player: Entity, mods: Modifiers) -> float:
        """The weight of all the Champions on a Champion's Belt."""
        each, faith = mods.get(mk.CHAMPIONS_BELT), player.faith
        if not each or faith is None:
            return 1.0
        return 1 + min(c.CHAMPIONS_BELT_MAX, each * faith.trophies) / 100

    @staticmethod
    def spot(player: Entity, target: Entity) -> None:
        """Turn the spotlight to the enemy that was just hit."""
        if player.faith is not None:
            player.faith.last_hit = target.eid

    @staticmethod
    def landed(
        player: Entity, target: Entity, mods: Modifiers, unseen: bool, events: list[BaseEvent]
    ) -> None:
        """A melee hit or a shot has struck; unseen when the target had not noticed the hero."""
        faith = player.faith
        if faith is None or target.health.hp <= 0:
            return
        if unseen and mods.has(mk.SOFT_HANDS):
            target.status.buffs[c.GAGGED] = c.GAG_TURNS
            events.append(StatusAppliedEvent(target.eid, c.GAGGED, c.GAG_TURNS))
        if not mods.has(mk.THORN_RING):
            return
        faith.pricks = (faith.pricks + 1) % c.PRICKS
        if faith.pricks == 0:
            status = target.status
            status.bleed = min(BLEED_MAX_STACKS, status.bleed + c.PRICK_BLEED)
            status.bleed_turns = BLEED_TURNS
            events.append(StatusAppliedEvent(target.eid, "bleed", status.bleed))
