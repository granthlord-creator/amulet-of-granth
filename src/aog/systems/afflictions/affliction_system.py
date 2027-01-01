"""
Classes or Structs:
    AfflictionSystem: Applies and ticks damage over time, timed conditions and raw spell harm.

Purpose:
    This module is the one place where burning, rot, slows, freezes and roots are put on targets.
    Spells, special ammunition and monster casters all share the same rules for these effects.
    Damage over time ticks once per turn and can kill, just like poison and bleeding.

Description:
    AfflictionSystem stores damage over time in StatusComponent.dots and conditions in buffs.
    Monster conditions are translated through PLAYER_CONDITIONS when they land on the player.
    Every change appends a StatusAppliedEvent, DamageTickedEvent or AttackHitEvent for Observers.
"""

from __future__ import annotations

from aog.systems.faith.relic_guard import RelicGuard
from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.afflictions.poison_rules import PoisonRules
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.crafts.constants import BLADE_POISON, BLOOD_CURSE, HEAVY_CURSE_MULT, REND
from aog.systems.crafts.foe_strength import FoeStrength
from aog.systems.crafts.rampage import RampageRules
from aog.systems.crafts.shared_wounds import SharedWounds
from aog.systems.crafts.shrug_off import ShrugOff
from aog.systems.death_system import DeathSystem
from aog.systems.gear_traits.armour_traits import ArmourTraits
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.guard_rules import GuardRules
from aog.systems.trinkets.guard_traits import GuardTraits
from aog.systems.wound_rules import ATTACK, PHYSICAL, WoundRules

POWER = 0
TURNS = 1
PLAYER_CONDITIONS: dict[str, str] = {
    "slowed": "sloth",
    "frozen": "sloth",
    "rooted": "sloth",
    "grasped": "rooted",
    "hasted": "haste",
}
SHAKES = frozenset({"slowed", "frozen", "rooted", "grasped", "fear", "chained"})
STUNS = frozenset({"frozen", "rooted", "grasped"})
CHILL_KEYS = frozenset({"slowed", "frozen", "sloth"})


class AfflictionSystem:
    def __init__(self, death: DeathSystem, stats: StatsSystem) -> None:
        self._stats = stats
        self._death = death
        self._wounds = SharedWounds(death)

    @staticmethod
    def apply_dot(
        target: Entity,
        kind: str,
        power: int,
        turns: int,
        events: list[BaseEvent],
        stack: bool = False,
    ) -> None:
        """Start or refresh a damage-over-time effect; stacking adds power, else keeps the best."""
        if not target.alive or power <= 0 or turns <= 0 or ShrugOff.ignores(target, kind):
            return
        old = target.status.dots.get(kind)
        if old is None:
            target.status.dots[kind] = [power, turns]
        else:
            if stack and target.is_player:
                old[POWER] = PoisonRules.stack(old[POWER], power)
            else:
                old[POWER] = old[POWER] + power if stack else max(old[POWER], power)
            old[TURNS] = max(old[TURNS], turns)
        events.append(StatusAppliedEvent(target.eid, kind, target.status.dots[kind][POWER]))

    def apply_condition(
        self, target: Entity, key: str, turns: int, events: list[BaseEvent]
    ) -> None:
        """Put a timed condition such as slowed, frozen, rooted or hasted on a creature."""
        if not target.alive or turns <= 0 or ShrugOff.ignores(target, key):
            return
        if target.is_player:
            mapped = PLAYER_CONDITIONS.get(key)
            mods = self._stats.modifiers.of(target)
            if mapped is None or (key in STUNS and GuardRules.steady(target)):
                return
            if key in ("rooted", "grasped") and mods.has(mk.SURE_FOOTED):
                return
            if key in SHAKES:
                turns = ArmourTraits.lasting(mods, turns)
            key = mapped
        elif key == "frozen" and target.monster is not None:
            target.monster.brain.interrupt()
        if key in SHAKES:
            turns = ChampionRules.control(target, turns)
        buffs = target.status.buffs
        buffs[key] = max(buffs.get(key, 0), turns)
        events.append(StatusAppliedEvent(target.eid, key, turns))

    def chill(
        self,
        world: World,
        target: Entity,
        turns: int,
        freeze_pct: int,
        freeze_turns: int,
        events: list[BaseEvent],
    ) -> bool:
        """Slow a creature and roll the freeze chance; True when it froze."""
        self.apply_condition(target, "slowed", turns, events)
        if freeze_pct <= 0 or world.rng.random() * 100 >= freeze_pct:
            return False
        self.apply_condition(target, "frozen", freeze_turns, events)
        return True

    @staticmethod
    def is_chilled(target: Entity) -> bool:
        return bool(CHILL_KEYS & set(target.status.buffs))

    def harm(
        self,
        world: World,
        attacker: Entity,
        target: Entity,
        amount: int,
        events: list[BaseEvent],
        cause: str = ATTACK,
        kind: str = PHYSICAL,
    ) -> int:
        """Deal raw spell damage to any creature, killing it when its health runs out."""
        if not target.alive or amount <= 0:
            return 0
        passed = 0
        if target.is_player:
            worn = self._stats.derive(target)
            amount = FoeStrength.soften(attacker, amount)
            amount = ArmourTraits.wary(world, target, attacker, amount, worn.mods)
            amount = SetupTraits.soften(attacker, amount, worn.mods)
            amount = RelicGuard.spotlight(target, attacker, amount, worn.mods)
            amount = GuardTraits.soften(world, target, amount, worn, melee=False)
            amount, passed = SharedWounds.split(world, target, attacker, amount)
            amount = GuardRules.soften(world, target, amount)
        target.health.hp -= amount
        WoundRules.note(world, target, amount, attacker, cause, kind)
        events.append(AttackHitEvent(attacker.eid, target.eid, amount, False, amount))
        if target.health.hp <= 0:
            self._death.kill(world, target, events)
        self._wounds.settle(world, passed, events)
        return amount

    def tick_dots(self, world: World, target: Entity, events: list[BaseEvent]) -> None:
        dots = target.status.dots
        for kind in sorted(dots):
            if not target.alive:
                return
            entry = dots.get(kind)
            if entry is None:
                continue
            power = entry[POWER]
            if kind == BLADE_POISON:
                power *= 1 + self._steps_taken(target) + target.status.spiked
                target.status.spiked = 0
            if kind == BLOOD_CURSE and self._weighs_alone(world):
                power *= HEAVY_CURSE_MULT
            power = PoisonRules.felt(target, kind, power)
            if target.is_player:
                mods = self._stats.modifiers.of(target)
                power = RelicGuard.bandaged(target, power, mods, self._stats.max_hp(target))
            target.health.hp -= power
            WoundRules.tick(world, target, power, kind)
            events.append(DamageTickedEvent(target.eid, power, kind))
            entry[TURNS] -= 1
            if target.health.hp <= 0 and not target.is_player:
                self._death.kill(world, target, events)
                if kind == REND and not target.alive:
                    RampageRules.feed(world.hero, self._stats.modifiers.of(world.hero))
            if entry[TURNS] <= 0:
                dots.pop(kind, None)

    def _weighs_alone(self, world: World) -> bool:
        """Whether a Heavy Curse is the only one, which makes it bleed much more."""
        if not self._stats.modifiers.of(world.hero).has(mk.HEAVY_CURSE):
            return False
        return sum(BLOOD_CURSE in m.status.dots for m in world.monsters()) == 1

    @staticmethod
    def _steps_taken(target: Entity) -> int:
        """Tiles walked since the last turn, which drive a blade's poison deeper."""
        trail, here = target.status.poison_trail, target.position.point
        target.status.poison_trail = here
        if trail is None:
            return 0
        return max(abs(trail[0] - here[0]), abs(trail[1] - here[1]))
