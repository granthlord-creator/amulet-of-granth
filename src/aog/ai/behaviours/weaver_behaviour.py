"""
Classes or Structs:
    WeaverBehaviour: Spins a web between the spider and the hero.

Purpose:
    This module lets a spider shape the ground she fights on.
    A web in a corridor slows the hero down but never stops them.
    Fire clears the way, and so does walking around.

Description:
    WeaverBehaviour is a Strategy that spends one action on a web and then rests for some turns.
    WebRules chooses the tiles, preferring the narrowest place on the way to the hero.
    All other actions go to the chase, so a spider stays a fast melee fighter.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import WEB_COOLDOWN, WEB_KEY, WEB_RANGE
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.webs.web_rules import WebRules


class WeaverBehaviour(BaseBehaviour):
    def __init__(self, webs: WebRules) -> None:
        self._webs = webs

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        buffs, hero = monster.status.buffs, world.player.position
        if WEB_KEY in buffs or not world.is_visible(*monster.position.point):
            return False
        if not 2 <= monster.position.distance_to(hero) <= WEB_RANGE:
            return False
        if not self._webs.spin_before(world, monster, events):
            return False
        buffs[WEB_KEY] = WEB_COOLDOWN
        monster.awareness.last_seen = hero.point
        world.log(f"The {monster.name} spins a web across your way.")
        return True
