"""
Classes or Structs:
    CloseQuarters: Makes archers and casters clumsy when the hero stands next to them.

Purpose:
    This module rewards the hero for reaching an enemy that fights from afar.
    Without it an archer would be more dangerous up close than at a distance.
    Melee monsters and bosses are not touched by it.

Description:
    CloseQuarters is a stateless rule set that counts in the BrainComponent.
    The first action next to the hero is lost, and after that only every second one is a weak blow.
    MonsterBrain calls begin and end around each action, and ChaseAi asks before it strikes.
"""

from __future__ import annotations

from aog.content.constants import BOMBER, MENDER, SHOOTER, TOLLER
from aog.ecs.entity import Entity
from aog.ecs.world import World

CLUMSY = frozenset({SHOOTER, BOMBER, MENDER, TOLLER})
WEAK_BLOW_PCT = 50


class CloseQuarters:
    @staticmethod
    def clumsy(world: World, monster: Entity) -> bool:
        assert monster.monster is not None
        behaviours = world.content.monsters[monster.monster.kind].behaviours
        return not CLUMSY.isdisjoint(behaviours)

    @classmethod
    def begin(cls, world: World, monster: Entity) -> bool:
        """Count one action next to the hero; True when this one is lost."""
        assert monster.monster is not None
        brain = monster.monster.brain
        if not cls._pressed(world, monster) or not cls.clumsy(world, monster):
            brain.pressed = 0
            return False
        brain.pressed += 1
        if brain.pressed > 1:
            return False
        brain.backed_off = False
        return True

    @classmethod
    def end(cls, world: World, monster: Entity) -> None:
        """Whoever got away is caught off guard again the next time."""
        assert monster.monster is not None
        if not cls._pressed(world, monster):
            monster.monster.brain.pressed = 0

    @classmethod
    def blow_pct(cls, world: World, monster: Entity) -> int:
        """How much of its damage a blow deals now; zero means that it can't strike."""
        assert monster.monster is not None
        if not cls.clumsy(world, monster):
            return 100
        return 0 if monster.monster.brain.pressed % 2 else WEAK_BLOW_PCT

    @staticmethod
    def _pressed(world: World, monster: Entity) -> bool:
        return monster.position.distance_to(world.player.position) <= 1
