"""
Classes or Structs:
    LuredFoes: Knows which enemies run after a Rogue's Echo instead of the Rogue.

Purpose:
    This module makes the Fall Guy believable to the enemies that saw the Rogue.
    They follow the Echo wherever it runs, even out of sight, while the Rogue is hidden.
    Whoever the Rogue strikes learns the truth and turns around.

Description:
    LuredFoes is stateless and reads the foes list of the EchoState.
    FoePicker asks it before its own rule about who is nearer.
    A follower always knows where the Echo is, so its memory of the last seen tile is renewed.
"""

from __future__ import annotations

from collections.abc import Iterable

from aog.core.base_event import BaseEvent
from aog.ecs.echo_state import EchoState
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent

FALL_GUY = "rogue"
HIDDEN = "hidden"


class LuredFoes:
    @staticmethod
    def follows(world: World, echo: EchoState, monster: Entity) -> bool:
        if echo.kind != FALL_GUY or not echo.active:
            return False
        if monster.eid not in echo.foes and HIDDEN not in world.hero.status.buffs:
            return False
        monster.awareness.last_seen = echo.body.position.point
        monster.awareness.lost_turns = 0
        return True

    @staticmethod
    def undeceive(world: World, echo: EchoState, events: Iterable[BaseEvent]) -> None:
        """Let everyone the hero has hit see through the trick."""
        if not echo.foes:
            return
        hero = world.hero.eid
        hits = (event for event in events if isinstance(event, AttackHitEvent))
        struck = {hit.defender for hit in hits if hit.attacker == hero}
        echo.foes = [eid for eid in echo.foes if eid not in struck]
