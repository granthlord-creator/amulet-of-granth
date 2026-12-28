"""
Classes or Structs:
    FuryRules: Works out how much harder a wounded Berserker hits.

Purpose:
    This module is the one place that turns missing health into extra damage.
    Rampage, Old Wounds and Grudge all change the same number, so they are added up here.
    One hard cap keeps every combination of them within reach of the balance.

Description:
    FuryRules is stateless and reads the hero's health, buffs, modifiers and CraftComponent.
    Old Wounds looks at the lowest health of the last turns, which CraftClock writes down.
    The damage rules and the plates above the health bar both ask for the same percentage.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.bones.constants import BONE_PILE
from aog.systems.constants import RAMPAGE_FURY
from aog.systems.crafts.constants import FURY_CAP, GRUDGE_FURY, WOUND_MEMORY
from aog.systems.derived_stats import DerivedStats
from aog.systems.echo.constants import ERASED_WOUNDS
from aog.systems.traits.modifiers import Modifiers


class FuryRules:
    @classmethod
    def pct(cls, world: World, player: Entity, stats: DerivedStats) -> int:
        """Percent of extra damage that the hero's wounds give right now."""
        mods = stats.mods
        if not mods.has(mk.FURY) or stats.max_hp <= 0:
            return 0
        missing = max(0, stats.max_hp - cls.felt_health(player, mods)) * 100 // stats.max_hp
        fury = missing * mods.get(mk.FURY) / 100
        if "rampage" in player.status.buffs:
            fury *= RAMPAGE_FURY
        if mods.has(mk.GRUDGE) and cls.is_duel(world, player):
            fury *= GRUDGE_FURY
        return min(FURY_CAP, int(fury))

    @staticmethod
    def felt_health(player: Entity, mods: Modifiers) -> int:
        """The health that counts for Fury; old wounds still burn after healing."""
        health, craft = player.health.hp, player.craft
        if craft is not None and ERASED_WOUNDS in player.status.buffs:
            health = min(health, craft.erased_health)
        if craft is None or not mods.has(mk.OLD_WOUNDS):
            return health
        return min([health, *craft.wounds])

    @staticmethod
    def is_duel(world: World, player: Entity) -> bool:
        """Whether exactly one enemy that can fight stands next to the hero."""
        near = [
            m
            for m in world.monsters()
            if m.position.distance_to(player.position) == 1
            and m.monster is not None
            and m.monster.kind != BONE_PILE
            and world.spotted(m)
        ]
        return len(near) == 1

    @staticmethod
    def remember(player: Entity, mods: Modifiers) -> None:
        """Start a new turn in the memory of Old Wounds."""
        if player.craft is not None and mods.has(mk.OLD_WOUNDS):
            player.craft.wounds = [*player.craft.wounds, player.health.hp][-WOUND_MEMORY:]

    @staticmethod
    def suffer(player: Entity) -> None:
        """Lower this turn's memory when the hero was hurt after it began."""
        if player.craft is not None and player.craft.wounds:
            player.craft.wounds[-1] = min(player.craft.wounds[-1], player.health.hp)
