"""
Classes or Structs:
    MenderBehaviour: Heals and shields goblins from behind them.

Purpose:
    This module makes the Goblin Shaman the first target in any goblin fight.
    Its magic only reaches other goblins, so alone it is a weak fighter.
    It needs the player in sight, so healing never happens unseen.

Description:
    MenderBehaviour is a Strategy that MonsterBrain runs for the mender behaviour.
    It heals the most wounded goblin nearby, or shields the one closest to the player.
    HitGuard reads the shield buff, and RetreatStep keeps the shaman out of reach.
"""
from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import (
    GOBLIN_TAG,
    MEND_BELOW_PCT,
    MEND_COOLDOWN,
    MEND_KEY,
    MEND_PCT,
    MEND_RANGE,
    SHOOTER_HOLD_RANGE,
)
from aog.ai.behaviours.retreat_step import RetreatStep
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import MONSTER_BUFFS, SPIRIT_WARD


class MenderBehaviour(BaseBehaviour):
    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        friends = self._friends(world, monster)
        if not friends or not world.spotted(monster):
            return False
        monster.awareness.last_seen = world.player.position.point
        if RetreatStep.try_step(world, monster, events):
            return True
        if MEND_KEY not in monster.status.buffs and self._help(world, monster, friends, events):
            monster.status.buffs[MEND_KEY] = MEND_COOLDOWN
            return True
        return 1 < monster.position.distance_to(world.player.position) <= SHOOTER_HOLD_RANGE

    @staticmethod
    def _help(
        world: World, monster: Entity, friends: list[Entity], events: list[BaseEvent]
    ) -> bool:
        def health_pct(friend: Entity) -> int:
            return friend.health.hp * 100 // friend.health.base_max_hp

        weakest = min(friends, key=lambda m: (health_pct(m), m.eid))
        if health_pct(weakest) <= MEND_BELOW_PCT:
            health = weakest.health
            healed = min(
                health.base_max_hp - health.hp, max(1, health.base_max_hp * MEND_PCT // 100)
            )
            health.hp += healed
            events.append(EntityHealedEvent(weakest.eid, healed))
            world.log(f"The {monster.name} heals the {weakest.name} for {healed}.", heard=True)
            return True
        bare = [m for m in friends if SPIRIT_WARD not in m.status.buffs]
        if not bare:
            return False
        hero = world.player.position
        front = min(bare, key=lambda m: (m.position.distance_to(hero), m.eid))
        front.status.buffs[SPIRIT_WARD] = MONSTER_BUFFS[SPIRIT_WARD].turns
        events.append(StatusAppliedEvent(front.eid, "ward", 0))
        world.log(f"The {monster.name} shields the {front.name}.", heard=True)
        return True

    @staticmethod
    def _friends(world: World, monster: Entity) -> list[Entity]:
        return [
            m
            for m in world.monsters()
            if m is not monster
            and m.monster is not None
            and m.awareness.aware
            and GOBLIN_TAG in world.content.monsters[m.monster.kind].tags
            and m.position.distance_to(monster.position) <= MEND_RANGE
        ]
