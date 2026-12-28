"""
Classes or Structs:
    RangedHitResolver: Resolves one arrow or bolt striking a creature.

Purpose:
    This module decides how much a missile hurts when it finally arrives.
    Shots can crit, heal through lifesteal, earn experience and kill like any melee blow.
    Crossbow bolts and bodkin points ignore part of the target's armour.

Description:
    RangedHitResolver leaves the numbers of the hit to MissileStrike, which thrown knives share.
    The projectile carries the shot's power and armour pierce, frozen at the moment it was loosed.
    Kills go through the DeathSystem, and AmmoEffects adds bleeding, burning or freezing.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.events.attack_missed_event import AttackMissedEvent
from aog.systems.combat_system import CombatSystem
from aog.systems.death_system import DeathSystem
from aog.systems.echo.constants import MARKED_LATER, SURE, TOMORROW
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.habits.shot_habits import ShotHabits
from aog.systems.ranged.ammo_effects import AmmoEffects
from aog.systems.ranged.constants import FALCON_MARK
from aog.systems.ranged.distance_rules import DistanceRules
from aog.systems.ranged.missile_strike import MissileStrike
from aog.systems.ranged.trick_shot import TrickHandler
from aog.systems.stats_system import StatsSystem


class RangedHitResolver:
    def __init__(
        self,
        content: ContentRegistry,
        combat: CombatSystem,
        stats: StatsSystem,
        death: DeathSystem,
        effects: AmmoEffects,
    ) -> None:
        self._content = content
        self._combat = combat
        self._missiles = MissileStrike(combat, stats, death)
        self._effects = effects
        self.landed: TrickHandler | None = None

    def strike(
        self,
        world: World,
        projectile: Projectile,
        target: Entity,
        events: list[BaseEvent],
        share: int = 100,
        measured: Point | None = None,
        split: bool = False,
    ) -> int:
        """Hurt the target and return the damage; the distance may be measured to another tile."""
        player = world.actor(projectile.owner_eid) or world.player
        if not world.hero.alive or not target.alive:
            return 0
        rng = world.rng
        if TOMORROW not in player.status.buffs and self._goes_wide(world, player):
            target.awareness.notice(player.position.point)
            events.append(AttackMissedEvent(player.eid, target.eid))
            world.log(f"{EchoRules.owner(player)} shot goes wide of the {target.name}.")
            return 0
        ammo = self._content.item(str(projectile.data.get("ammo", "arrows")))
        power = (projectile.power + rng.randint(0, 2)) * share / 100
        power *= int(projectile.data.get("share", 100)) / 100
        if not projectile.data.get("flat"):
            mods, end = self._combat.traits(player), measured or target.position.point
            pct = DistanceRules.pct(mods, projectile.origin, end)
            if self._is_certain(player, target):
                pct = max(pct, DistanceRules.most(mods))
            power *= max(100, pct) / 100 if projectile.data.get(mk.REPEL) else pct / 100
            power *= ShotHabits.factor(projectile, target)
        sure = target.status.buffs.pop(FALCON_MARK, 0) > 0
        sure = sure or player.status.buffs.get(TOMORROW) == SURE
        pierce = min(100, max(0, int(projectile.data.get("ap", 0))))
        missile = "bolt" if ammo.launcher == "crossbow" else "arrow"
        silent = self._missiles.is_silent(player, target)
        damage = self._missiles.hit(world, player, target, power, pierce, missile, events, sure)
        sharp = ShotHabits.sharpen(ammo, projectile)
        self._effects.on_hit(world, player, target, sharp, damage, events)
        self._missiles.finish(world, player, target, events, silent)
        if self.landed is not None and TOMORROW in player.status.buffs and not split:
            self.landed(world, projectile, target, events)
        return damage

    @staticmethod
    def _is_certain(player: Entity, target: Entity) -> bool:
        """Whether the shot counts as a long one from any distance."""
        return TOMORROW in player.status.buffs or MARKED_LATER in target.status.buffs

    def _goes_wide(self, world: World, player: Entity) -> bool:
        """Heroes who never learned to aim miss a share of their shots."""
        wide = self._combat.traits(player).get(mk.INACCURATE)
        return wide > 0 and world.rng.random() * 100 < wide
