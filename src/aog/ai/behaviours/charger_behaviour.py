"""
Classes or Structs:
    ChargerBehaviour: Rushes at the hero as soon as they are close enough.

Purpose:
    This module lets a monster close the last few tiles to archers and casters at once.
    Stepping aside does not help, so the hero has to stop it, block the way or take the hit.
    A recharge keeps the charge a single shock instead of the monster's normal attack.

Description:
    ChargerBehaviour is a Strategy that MonsterBrain runs for the charger behaviour.
    ChargeRules decides whether the way is free and carries out the run.
    Rooted, frozen, blinded, chained and frightened monsters never get this far.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.charges.charge_rules import ChargeRules
from aog.systems.charges.constants import CHARGE_COOLDOWN, CHARGE_KEY


class ChargerBehaviour(BaseBehaviour):
    def __init__(self, charges: ChargeRules) -> None:
        self._charges = charges

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        if CHARGE_KEY in monster.status.buffs or not world.spotted(monster):
            return False
        landing = self._charges.landing(world, monster)
        if landing is None:
            return False
        monster.awareness.last_seen = world.player.position.point
        monster.status.buffs[CHARGE_KEY] = CHARGE_COOLDOWN
        self._charges.run(world, monster, landing, events)
        return True
