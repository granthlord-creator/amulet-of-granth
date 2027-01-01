"""
Classes or Structs:
    RangedSystem: Fires the equipped bow or crossbow with the ammunition in the ammo slot.

Purpose:
    This module turns the player's default attack into an aimed shot when a launcher is ready.
    Bows and crossbows differ in speed, power and shots per volley, and ammunition adds effects.
    Arrows and bolts fly as projectiles, so they take time to arrive and can miss.

Description:
    RangedSystem satisfies TargetingProviderProtocol so the targeting overlay can preview shots.
    It registers its arrow and bolt payload Strategies with the shared PayloadRegistry.
    Fire spends ammunition from the stack key in the ammo slot and returns the shot's time cost.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.content.item_template import ItemTemplate
from aog.core.base_event import BaseEvent
from aog.core.constants import TICK
from aog.core.item_key import ItemKey
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.projectile import SEEKS, Projectile
from aog.ecs.world import World
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.combat_system import CombatSystem
from aog.systems.damage_scaling import DamageScaling
from aog.systems.death_system import DeathSystem
from aog.systems.gear_traits.pace_traits import PaceTraits
from aog.systems.gear_traits.setup_traits import SetupTraits
from aog.systems.habits.magazine import Magazine
from aog.systems.habits.shot_habits import ShotHabits
from aog.systems.habits.step_habits import StepHabits
from aog.systems.item_stacks import ItemStacks
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.ranged.ammo_effects import BLAST_RADIUS, AmmoEffects
from aog.systems.ranged.ammo_payload import ARROW_PAYLOAD, BOLT_PAYLOAD, AmmoPayload
from aog.systems.ranged.ammo_recovery import AmmoRecovery
from aog.systems.ranged.constants import VOLLEY_RADIUS
from aog.systems.ranged.distance_rules import DistanceRules
from aog.systems.ranged.ranged_aim import DEFAULT_REACH, RangedAim
from aog.systems.ranged.ranged_hit_resolver import RangedHitResolver
from aog.systems.ranged.ranged_loadout import AMMO_SLOT, RangedLoadout
from aog.systems.ranged.seeking_flight import SeekingFlight
from aog.systems.ranged.skirmish_rules import SkirmishRules
from aog.systems.ranged.trick_shot import TrickHandler, TrickShot
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.world.blast_area import BlastArea
from aog.world.line_of_fire import LineOfFire

FIRE_SLOT = "fire"
STAGGER = TICK // 2
BLAST = "blast"


class RangedSystem:
    def __init__(
        self,
        content: ContentRegistry,
        combat: CombatSystem,
        stats: StatsSystem,
        projectiles: ProjectileSystem,
        afflictions: AfflictionSystem,
        death: DeathSystem,
    ) -> None:
        self._content = content
        self._stats = stats
        self._projectiles = projectiles
        self.stacks = ItemStacks(content)
        self.recovery = AmmoRecovery(content, self.stacks)
        effects = AmmoEffects(combat, afflictions)
        resolver = RangedHitResolver(content, combat, stats, death, effects)
        self.resolver = resolver
        self.tricks: dict[str, TrickHandler] = {}
        for key in (ARROW_PAYLOAD, BOLT_PAYLOAD):
            projectiles.payloads.register(
                AmmoPayload(key, content, resolver, effects, self.recovery, self.tricks)
            )

    def loadout(self, player: Entity) -> RangedLoadout:
        return RangedLoadout.of(player, self._content)

    def fire_label(self, player: Entity) -> str | None:
        """The hotbar label such as Fire Bow when a launcher and ammo are ready, else None."""
        return self.loadout(player).label

    def unavailable(self, world: World, player: Entity, tile: Point | None = None) -> str | None:
        loadout = self.loadout(player)
        if tile is None:
            return loadout.problem
        return self._check(world, player, loadout, tile)[1]

    def preview(self, world: World, player: Entity, key: str, tile: Point) -> TargetPreview:
        loadout = self.loadout(player)
        path, reason = self._check(world, player, loadout, tile)
        if reason is not None:
            return TargetPreview(reason=reason)
        area: tuple[Point, ...] = ()
        if loadout.ammo is not None and loadout.ammo.ammo_effect == "blast":
            area = BlastArea.square(
                world.game_map, tile, BLAST_RADIUS, player.position.point
            )
        mods = self._stats.modifiers.of(player)
        note = DistanceRules.note(mods, player.position.point, tile)
        if Magazine.left(world, player, mods) == 0:
            note = "Empty: this turn goes into reloading"
        return TargetPreview(LineOfFire.until(path, tile), area, valid=True, note=note)

    def _check(
        self, world: World, player: Entity, loadout: RangedLoadout, tile: Point
    ) -> tuple[tuple[Point, ...], str | None]:
        farther = self._stats.modifiers.of(player).get(mk.EAGLE_EYE)
        return RangedAim.check(world, player, loadout, tile, farther)

    def fire(
        self,
        world: World,
        player: Entity,
        tile: Point,
        events: list[BaseEvent],
        trick: TrickShot | None = None,
    ) -> int | None:
        """Shoot at tile and return the time cost, or None when the shot is not possible."""
        loadout = self.loadout(player)
        path, reason = self._check(world, player, loadout, tile)
        launcher, ammo, ammo_key = loadout.launcher, loadout.ammo, loadout.ammo_key
        if reason is not None or launcher is None or ammo is None or ammo_key is None:
            return None
        mods = self._stats.modifiers.of(player)
        if trick is None and Magazine.left(world, player, mods) == 0:
            Magazine.reload(world, player)
            return self._stats.move_time(player)
        shots = max(1, min(launcher.shots, self.stacks.count(ammo_key))) if trick is None else 1
        payload, data = self._missile(player, loadout, trick)
        skewers = trick is None and mods.has(mk.SKEWER)
        through = launcher.pierce or ammo.pierce or skewers
        second = 0 if through or ammo.ammo_effect == BLAST else mods.get(mk.PIERCING)
        power = self.shot_power(player, loadout)
        for volley in range(shots):
            projectile = self._projectiles.launch(
                world,
                player,
                payload,
                path,
                launcher.velocity or ammo.velocity or 6,
                events,
                power=power,
                pierce=through or second > 0,
                max_hits=second,
                color=ammo.color,
                style=ammo.style,
                data=data,
            )
            if projectile is not None:
                projectile.budget = -volley * STAGGER
        self._spend(world, player, ammo_key, shots)
        if shots > 1:
            world.log(f"You loose {shots} {ammo.name.lower()} at once!")
        if trick is not None:
            return Magazine.trick_time(mods, self._shot_time(player, launcher))
        cost = self._shot_time(player, launcher)
        StepHabits.shot(player, mods)
        Magazine.shoot(world, player, mods, cost)
        return cost

    def loose(
        self, world: World, shooter: Entity, foe: Entity, events: list[BaseEvent], share: int = 100
    ) -> bool:
        """Send one free missile that finds this enemy wherever it is; False when it can't."""
        loadout = self.loadout(shooter)
        path = SeekingFlight.path(world, shooter.position.point, foe.position.point)
        if not loadout.ready or loadout.ammo is None or not path:
            return False
        payload, data = self._missile(shooter, loadout, None)
        data |= {"share": share, SEEKS: foe.eid}
        self._projectiles.launch(
            world,
            shooter,
            payload,
            path,
            SeekingFlight.speed(path),
            events,
            power=self.shot_power(shooter, loadout),
            color=loadout.ammo.color,
            style=loadout.ammo.style,
            data=data,
        )
        return True

    def rain(
        self, world: World, player: Entity, tile: Point, events: list[BaseEvent], trick: TrickShot
    ) -> int:
        """Let one missile come down on a whole group at once; the shot must be possible."""
        loadout = self.loadout(player)
        assert loadout.launcher is not None and loadout.ammo_key is not None
        payload, data = self._missile(player, loadout, trick)
        power, start = self.shot_power(player, loadout), player.position.point
        shot = Projectile(
            world.new_effect_id(), player.eid, payload, start, (tile,), 1, power, data=data
        )
        area = BlastArea.square(world.game_map, tile, VOLLEY_RADIUS)
        for foe in [m for m in world.monsters() if m.position.point in area]:
            shot.hit_eids.append(foe.eid)
            self.resolver.strike(world, shot, foe, events)
        self._projectiles.payloads.get(payload).on_end(world, shot, tile, events)
        self._spend(world, player, loadout.ammo_key, 1)
        mods = self._stats.modifiers.of(player)
        return Magazine.trick_time(mods, self._shot_time(player, loadout.launcher))

    def _missile(
        self, player: Entity, loadout: RangedLoadout, trick: TrickShot | None
    ) -> tuple[str, dict[str, int | str]]:
        """The payload of the next missile and everything it has to remember in flight."""
        launcher, ammo = loadout.launcher, loadout.ammo
        assert launcher is not None and ammo is not None
        data: dict[str, int | str] = {
            "ammo": ItemKey.parse(loadout.ammo_key).kind_text,
            "ap": min(100, launcher.armor_pierce + ammo.armor_pierce),
            "returning": self._stats.modifiers.of(player).get(mk.RETURNING),
        }
        if trick is not None:
            data.update(trick.data())
        else:
            data.update(ShotHabits.data(self._stats.modifiers.of(player)))
        return (BOLT_PAYLOAD if launcher.launcher == "crossbow" else ARROW_PAYLOAD), data

    def _shot_time(self, player: Entity, launcher: ItemTemplate) -> int:
        usual = self._stats.move_time(player) * launcher.attack_time // 100
        return SkirmishRules.shot_time(player, usual)

    def shot_power(self, player: Entity, loadout: RangedLoadout) -> int:
        """Damage of one missile before armour: launcher, enchantment, ammo and Dexterity."""
        launcher, ammo = loadout.launcher, loadout.ammo
        if launcher is None or ammo is None or loadout.launcher_key is None:
            return 0
        stats = self._stats.derive(player)
        plus = ItemKey.parse(loadout.launcher_key).plus
        power = launcher.ranged_attack + plus + ammo.ranged_attack
        shot = DamageScaling.shot(power, stats.dexterity, launcher.launcher)
        return max(1, int(shot * PaceTraits.shot_factor(player, stats.mods)))

    def reach(self, player: Entity) -> int:
        """How many tiles the hero's launcher shoots, or zero without one."""
        launcher = self.loadout(player).launcher
        if launcher is None:
            return 0
        farther = self._stats.modifiers.of(player).get(mk.EAGLE_EYE)
        return (launcher.reach or DEFAULT_REACH) + farther

    def damage_text(self, player: Entity) -> str:
        """The damage of one shot for the interface, or nothing without a loaded launcher."""
        loadout = self.loadout(player)
        power = self.shot_power(player, loadout) if loadout.ready else 0
        if not power:
            return ""
        mods = self._stats.modifiers.of(player)
        return "-".join(str(SetupTraits.shown(p, mods)) for p in (power, power + 2))

    def _spend(self, world: World, player: Entity, ammo_key: str, shots: int) -> None:
        assert player.equipment is not None
        left = self.stacks.spend(ammo_key, shots)
        if left is None:
            del player.equipment.slots[AMMO_SLOT]
            world.log(f"You shoot your last {self._content.item(ammo_key).name.lower()}.")
        else:
            player.equipment.slots[AMMO_SLOT] = left
