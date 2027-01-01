"""
Classes or Structs:
    ChaseAi: Monster behaviour that attacks when adjacent and otherwise hunts the player.

Purpose:
    This module is the default monster brain.
    Monsters chase you while they can see you and head to where they last saw you when they cannot.
    A frightened monster runs away first, and one that finds nobody at the last spot gives up.

Description:
    ChaseAi implements the BaseMonsterAi Strategy using the injected CombatSystem for attacks.
    Paths are found with A star while treating other monsters as walls.
    Casters try the injected MonsterCasterProtocol first, and rooted monsters never step.
"""

from __future__ import annotations

from aog.systems.faith.constants import FACE_TURNS
from aog.ai.base_monster_ai import BaseMonsterAi
from aog.ai.close_quarters import CloseQuarters
from aog.ai.flee_ai import FleeAi
from aog.ai.monster_caster_protocol import MonsterCasterProtocol, NullMonsterCaster
from aog.ai.path_finder import PathFinder
from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.constants import TERRIFIED
from aog.systems.crafts.light_chains import LightChains
from aog.systems.constants import ELUSIVE_TURNS


class ChaseAi(BaseMonsterAi):
    def __init__(self, combat: CombatSystem, caster: MonsterCasterProtocol | None = None) -> None:
        self._combat = combat
        self._flee = FleeAi()
        self._caster = caster or NullMonsterCaster()

    def act(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        player = world.player
        position, awareness = monster.position, monster.awareness
        if "fear" in monster.status.buffs and self._flee.try_flee(world, monster, events):
            return
        if TERRIFIED in monster.status.buffs:
            return  # Nowhere to run, so it cowers.
        if position.distance_to(player.position) <= 1:
            strength = CloseQuarters.blow_pct(world, monster)
            if strength:
                self._combat.monster_attack(world, monster, player, events, strength)
            return
        if world.is_visible(position.x, position.y):
            awareness.last_seen, awareness.lost_turns = player.position.point, 0
        elif self._slips_away(player, monster):
            return
        goaded = "goaded" in monster.status.buffs
        if goaded:
            awareness.last_seen = player.position.point
        elif self._caster.try_cast(world, monster, events):
            return
        if "rooted" in monster.status.buffs:
            return
        goal = awareness.last_seen or player.position.point
        if position.point == goal:
            awareness.forget()
            return
        self.step_toward(world, monster, goal, events)

    @staticmethod
    def step_toward(
        world: World, monster: Entity, goal: Point, events: list[BaseEvent]
    ) -> None:
        """Take one step on the shortest way around the other monsters."""
        position = monster.position
        others = [m.position.point for m in world.monsters() if m is not monster]
        others = [point for point in others if point != goal]
        path = PathFinder.path(world.game_map.walkable, position.point, goal, others)
        if path:
            nx, ny = path[0]
            free = world.blocker_at(nx, ny) is None
            if free and not LightChains.holds(world, monster, (nx, ny)):
                events.append(EntityMovedEvent(monster.eid, position.x, position.y))
                position.move_to(nx, ny)

    def _slips_away(self, player: Entity, monster: Entity) -> bool:
        """Out of sight, an elusive hero is forgotten long before the trail ends."""
        awareness = monster.awareness
        awareness.lost_turns += 1
        mods, patience = self._combat.traits(player), 0
        if mods.has(mk.BLANK_FACE):
            patience = FACE_TURNS
        elif mods.has(mk.ELUSIVE):
            patience = ELUSIVE_TURNS
        if not patience or awareness.lost_turns < patience or BossRules.is_boss(monster):
            return False
        awareness.forget()
        return True
