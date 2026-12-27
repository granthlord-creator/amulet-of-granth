"""
Classes or Structs:
    PaceTraits: Traits that depend on moving, standing still or changing weapons.

Purpose:
    This module covers the traits that are about time and footwork.
    Steady rewards an archer who holds still, and Quick-handed one who swaps weapons.
    Springing gives back the step after a kill.

Description:
    PaceTraits is a stateless rule Strategy called by the commands of the hero.
    The steady_aim buff is set after a turn without a step and removed by the next step.
    All of it lives in the buffs of the hero, so rewinding works by itself.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.crafts.constants import CRANE
from aog.systems.gear_traits.constants import NERVOUS, SPRINGING, STEADY_AIM
from aog.systems.traits.modifiers import Modifiers
from aog.systems.habits.constants import FIST_STEP, VAULTING
from aog.systems.trinkets.constants import SLIPPERY

HANDS = frozenset({"hand1", "hand2"})
FREE_STEPS = ("free_move", CRANE, SPRINGING, SLIPPERY, FIST_STEP, VAULTING)
FREE_HITS = ("free_move", CRANE)


class PaceTraits:
    @staticmethod
    def free_step(player: Entity) -> bool:
        """Spend one reason, and only one, why the next step takes no time."""
        return PaceTraits._spend(player, FREE_STEPS)

    @staticmethod
    def free_hit(player: Entity) -> bool:
        """Spend one reason why the next attack takes no time."""
        return PaceTraits._spend(player, FREE_HITS)

    @staticmethod
    def _spend(player: Entity, reasons: tuple[str, ...]) -> bool:
        ready = next((key for key in reasons if key in player.status.buffs), None)
        if ready is None:
            return False
        del player.status.buffs[ready]
        return True

    @staticmethod
    def settle(player: Entity, mods: Modifiers, moved: bool) -> None:
        """Note whether the hero stood still for this turn."""
        if moved or not mods.has(mk.STEADY):
            player.status.buffs.pop(STEADY_AIM, None)
        else:
            player.status.buffs[STEADY_AIM] = 1

    @staticmethod
    def shake(world: World, player: Entity, mods: Modifiers) -> None:
        """Nervous boots hurry while an enemy that noticed the hero is in sight."""
        watched = mods.has(mk.NERVOUS) and any(
            monster.awareness.aware and world.spotted(monster) for monster in world.monsters()
        )
        if watched:
            player.status.buffs[NERVOUS] = 1
        else:
            player.status.buffs.pop(NERVOUS, None)

    @staticmethod
    def may_leave(world: World, player: Entity, mods: Modifiers, tile: Point) -> bool:
        """A Clingy shield never lets go of an enemy next to its hero."""
        if not mods.has(mk.CLINGY):
            return True
        beside = [
            m.position.point
            for m in world.monsters()
            if world.spotted(m) and m.position.distance_to(player.position) <= 1
        ]
        return all(max(abs(x - tile[0]), abs(y - tile[1])) <= 1 for x, y in beside)

    @staticmethod
    def shot_factor(player: Entity, mods: Modifiers) -> float:
        return 1 + mods.get(mk.STEADY) / 100 if STEADY_AIM in player.status.buffs else 1.0

    @staticmethod
    def swap_time(mods: Modifiers, slot: str, usual: int) -> int:
        return 0 if slot in HANDS and mods.has(mk.QUICK_HANDED) else usual
