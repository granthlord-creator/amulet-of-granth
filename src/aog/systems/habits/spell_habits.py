"""
Classes or Structs:
    SpellHabits: How wands, orbs and magic traits change what a spell costs and gives back.

Purpose:
    This module gives casters a reason to mix spells and to finish enemies off.
    A wand rewards changing spells, and an orb pays for every spell that kills.
    It works for mana and for blood in the same way.

Description:
    SpellHabits is a stateless rule Strategy used by SpellCosts and SpellHarm.
    The last spell and the count of casts live in the StatusComponent of the caster.
    What a cast has cost waits in the stamps until the spell kills or is cast again.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.crafts.blood_debt import BloodDebt
from aog.systems.mana.mana_system import ManaSystem
from aog.systems.traits.modifiers import Modifiers

STUDIOUS = "studious"
CASTS = "casts"
THIRD = 3
STAFF_RESONANCE = 75


class SpellHabits:
    @staticmethod
    def cost_share(caster: Entity, mods: Modifiers, spell: str) -> float:
        """The part of its normal cost that the next cast of this spell takes."""
        status, share = caster.status, 1.0
        if status.last_spell and status.last_spell != spell:
            share *= 1 - mods.get(mk.WEAVE) / 100
        elif status.last_spell == spell:
            share *= 1 + mods.get(mk.FICKLE) / 100
        if mods.has(mk.RESONANT) and status.stamps.get(CASTS, 0) % THIRD == THIRD - 1:
            saved = STAFF_RESONANCE if mods.has(mk.FOCUS) else mods.get(mk.RESONANT)
            share *= 1 - saved / 100
        if STUDIOUS in status.buffs:
            share *= 1 - mods.get(mk.STUDIOUS) / 100
        return share

    @staticmethod
    def paid(caster: Entity, spell: str, mana: int, blood: int) -> None:
        """Remember a cast and what it cost."""
        status = caster.status
        status.buffs.pop(STUDIOUS, None)
        status.last_spell = spell
        status.stamps[CASTS] = status.stamps.get(CASTS, 0) + 1
        status.stamps[f"mana:{spell}"] = mana
        status.stamps[f"blood:{spell}"] = blood

    @staticmethod
    def killed(
        world: World,
        caster: Entity,
        mods: Modifiers,
        mana: ManaSystem,
        spell: str,
        max_hp: int,
        events: list[BaseEvent],
    ) -> None:
        """Reward the first kill of each cast."""
        stamps = caster.status.stamps
        points = stamps.pop(f"mana:{spell}", None)
        blood = stamps.pop(f"blood:{spell}", 0)
        if points is None or caster.is_echo or not caster.alive:
            return
        for key in world.cooldowns:
            if key != spell and mods.has(mk.RESTLESS):
                world.cooldowns[key] = max(0, world.cooldowns[key] - mods.get(mk.RESTLESS))
        share = mods.get(mk.HARVEST)
        mana.restore(caster, round(points * share / 100))
        SpellHabits._return_blood(caster, round(blood * share / 100), max_hp, events)

    @staticmethod
    def _return_blood(player: Entity, amount: int, max_hp: int, events: list[BaseEvent]) -> None:
        """Give health back, and strike as much from a Warlock's debt."""
        if BloodDebt.refund(player, amount, max_hp, events) or amount <= 0:
            return
        healed = min(amount, max_hp - player.health.hp)
        if healed > 0:
            player.health.hp += healed
            events.append(EntityHealedEvent(player.eid, healed))

    @staticmethod
    def school_pct(mods: Modifiers, schools: tuple[str, ...]) -> int:
        """Strength of a spell in the hands of a Fussy item, in percent of the normal one."""
        liked = {s: mods.get(f"fussy_{s}") for s in mk.FUSSY_SCHOOLS if mods.has(f"fussy_{s}")}
        if not liked:
            return 100
        best = max((liked.get(school, 0) for school in schools), default=0)
        return 100 + (best or -max(liked.values()))
