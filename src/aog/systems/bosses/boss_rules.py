"""
Classes or Structs:
    BossRules: Answers whether a boss fight is under way and resets an abandoned one.

Purpose:
    This module tells the rest of the game when special boss rules apply.
    A fight starts when the boss notices the hero and ends with its death.
    Leaving the floor undoes all harm, so stairs can't wear a boss down.

Description:
    BossRules is a stateless helper that reads the boss flag on monsters.
    A provoked boss keeps the fight going even while it has lost sight of the hero.
    The reset puts the boss back on its throne with full health and a clear head.
"""

from __future__ import annotations

from aog.components.brain_component import BrainComponent
from aog.components.status_component import StatusComponent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.court.court_rules import CourtRules


class BossRules:
    @staticmethod
    def is_boss(entity: Entity) -> bool:
        return entity.monster is not None and entity.monster.boss

    @classmethod
    def opponent(cls, world: World) -> Entity | None:
        """The living boss that is fighting the hero right now."""
        for monster in world.monsters():
            if cls.is_boss(monster):
                assert monster.monster is not None
                if monster.awareness.aware or monster.monster.brain.provoked:
                    return monster
        return None

    @classmethod
    def fighting(cls, world: World) -> bool:
        return cls.opponent(world) is not None

    @classmethod
    def reset(cls, world: World) -> None:
        """Heal and calm every boss on the floor the hero is leaving."""
        throne = next(iter(world.game_map.monster_spots), None)
        for monster in world.monsters():
            if not cls.is_boss(monster):
                continue
            assert monster.monster is not None
            monster.health.hp = monster.health.base_max_hp
            monster.status = StatusComponent()
            monster.monster.brain = BrainComponent()
            monster.awareness.forget()
            if monster.monster.court is not None:
                CourtRules.dismiss(world)
            if throne is not None:
                monster.position.move_to(*throne)
