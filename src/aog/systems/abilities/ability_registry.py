"""
Classes or Structs:
    AbilityRegistry: Owns every ability and charges their shared prices.

Purpose:
    This module is the one place that knows all class abilities.
    It answers which abilities a hero has, whether one is ready and what it costs.
    Commands, the hotbar and the Echo all ask it, so they can never disagree.

Description:
    AbilityRegistry is a Registry of BaseAbility Strategies that receive their systems here.
    A class lists keys, and an ability may hand its button to a variant that fits the gear.
    The recharge follows AbilityPace, and health paid for power is owed through BloodDebt.
"""

from __future__ import annotations

from aog.systems.faith.relic_pace import RelicPace
from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.abilities.absorb_ability import AbsorbAbility
from aog.systems.abilities.acid_flask_ability import AcidFlaskAbility
from aog.systems.abilities.aegis_ability import AegisAbility
from aog.systems.abilities.base_ability import BaseAbility
from aog.systems.abilities.base_targeted_ability import BaseTargetedAbility
from aog.systems.abilities.base_two_step_ability import BaseTwoStepAbility
from aog.systems.abilities.blood_call_ability import BloodCallAbility
from aog.systems.abilities.blood_curse_ability import BloodCurseAbility
from aog.systems.abilities.blood_harvest_ability import BloodHarvestAbility
from aog.systems.abilities.blood_terror_ability import BloodTerrorAbility
from aog.systems.abilities.bomb_ability import BombAbility
from aog.systems.abilities.brace_ability import BraceAbility
from aog.systems.abilities.caltrops_ability import CaltropsAbility
from aog.systems.abilities.chains_of_light_ability import ChainsOfLightAbility
from aog.systems.abilities.cleave_ability import CleaveAbility
from aog.systems.abilities.conduit_ability import ConduitAbility
from aog.systems.abilities.crimson_veil_ability import CrimsonVeilAbility
from aog.systems.abilities.decoy_ability import DecoyAbility
from aog.systems.abilities.disarm_ability import DisarmAbility
from aog.systems.abilities.disengage_ability import DisengageAbility
from aog.systems.abilities.distill_ability import DistillAbility
from aog.systems.abilities.divine.divine_abilities import DivineAbilities
from aog.systems.abilities.driving_shot_ability import DrivingShotAbility
from aog.systems.abilities.elemental_bolt_ability import ElementalBoltAbility
from aog.systems.abilities.elemental_burst_ability import ElementalBurstAbility
from aog.systems.abilities.elemental_wall_ability import ElementalWallAbility
from aog.systems.abilities.empty_step_ability import EmptyStepAbility
from aog.systems.abilities.execute_ability import ExecuteAbility
from aog.systems.abilities.falcon_ability import FalconAbility
from aog.systems.abilities.field_brew_ability import FieldBrewAbility
from aog.systems.abilities.holy_ground_ability import HolyGroundAbility
from aog.systems.abilities.hundred_palms_ability import HundredPalmsAbility
from aog.systems.abilities.judgement_ability import JudgementAbility
from aog.systems.abilities.kunai_ability import KunaiAbility
from aog.systems.abilities.lay_on_hands_ability import LayOnHandsAbility
from aog.systems.abilities.leap_ability import LeapAbility
from aog.systems.abilities.lunge_ability import LungeAbility
from aog.systems.abilities.mutagen_ability import MutagenAbility
from aog.systems.abilities.pinning_shot_ability import PinningShotAbility
from aog.systems.abilities.pressure_point_ability import PressurePointAbility
from aog.systems.abilities.prime_ability import PrimeAbility
from aog.systems.abilities.rend_ability import RendAbility
from aog.systems.abilities.ricochet_ability import RicochetAbility
from aog.systems.abilities.self_buff_ability import SelfBuffAbility
from aog.systems.abilities.self_buff_specs import SELF_BUFF_SPECS
from aog.systems.abilities.shadowstep_ability import ShadowstepAbility
from aog.systems.abilities.share_wounds_ability import ShareWoundsAbility
from aog.systems.abilities.shield_bash_ability import ShieldBashAbility
from aog.systems.abilities.shield_of_faith_ability import ShieldOfFaithAbility
from aog.systems.abilities.shrug_off_ability import ShrugOffAbility
from aog.systems.abilities.skullsplitter_ability import SkullsplitterAbility
from aog.systems.abilities.smoke_bomb_ability import SmokeBombAbility
from aog.systems.abilities.stone_breaker_ability import StoneBreakerAbility
from aog.systems.abilities.switch_ability import SwitchAbility
from aog.systems.abilities.tar_flask_ability import TarFlaskAbility
from aog.systems.abilities.throw_ability import ThrowAbility
from aog.systems.abilities.vein_rip_ability import VeinRipAbility
from aog.systems.abilities.volley_ability import VolleyAbility
from aog.systems.abilities.weapon_throw_ability import WeaponThrowAbility
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.ability_pace import AbilityPace
from aog.systems.crafts.blood_debt import BloodDebt
from aog.systems.crafts.brew_rules import BrewRules
from aog.systems.crafts.flask_rules import FlaskRules
from aog.systems.crafts.thrown_weapons import ThrownWeapons
from aog.systems.crafts.weapon_drills import WeaponDrills
from aog.systems.crafts.weapon_sets import WeaponSets
from aog.systems.elements.absorb_rules import AbsorbRules
from aog.systems.elements.burst_effects import BurstEffects
from aog.systems.elements.element_strike import ElementStrike
from aog.systems.facts.damage_forecast import DamageForecast
from aog.systems.facts.fact import Fact
from aog.systems.faith.power_memory import PowerMemory
from aog.systems.fov_system import FovSystem
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.ranged.ranged_system import RangedSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.targeting.target_preview import TargetPreview
from aog.systems.traits.oath_rules import OathRules
from aog.systems.wound_rules import WoundRules
from aog.systems.zones.zone_system import ZoneSystem


class AbilityRegistry:
    def __init__(
        self,
        content: ContentRegistry,
        combat: CombatSystem,
        stats: StatsSystem,
        fov: FovSystem,
        zones: ZoneSystem,
        projectiles: ProjectileSystem,
        sets: WeaponSets,
        brews: BrewRules,
        oath: OathRules,
        thrown: ThrownWeapons,
        strike: ElementStrike,
        bursts: BurstEffects,
        absorb: AbsorbRules,
        afflictions: AfflictionSystem,
        ranged: RangedSystem,
    ) -> None:
        self._stats, self._forecast = stats, DamageForecast(stats)
        drills, flasks = WeaponDrills(stats), FlaskRules(stats, zones)
        abilities: list[BaseAbility] = [
            CleaveAbility(content, combat, stats, drills),
            ShieldBashAbility(combat, stats, drills),
            BraceAbility(content, stats),
            SwitchAbility(sets, stats),
            WeaponThrowAbility(combat, stats, sets, thrown),
            LungeAbility(combat, stats),
            ExecuteAbility(combat, stats),
            DisarmAbility(stats),
            HolyGroundAbility(stats, zones, oath),
            AegisAbility(stats),
            JudgementAbility(combat, stats),
            LayOnHandsAbility(combat, stats),
            ChainsOfLightAbility(stats, afflictions),
            ShieldOfFaithAbility(stats),
            BloodCallAbility(stats),
            LeapAbility(combat, stats, fov),
            SkullsplitterAbility(combat, stats),
            RendAbility(combat, stats),
            ShrugOffAbility(stats),
            KunaiAbility(stats, projectiles),
            SmokeBombAbility(stats, fov),
            CaltropsAbility(stats, zones),
            ShadowstepAbility(stats, fov),
            DecoyAbility(stats, zones),
            ThrowAbility(combat, stats, fov),
            EmptyStepAbility(stats, fov),
            HundredPalmsAbility(combat, stats),
            PressurePointAbility(stats),
            StoneBreakerAbility(combat, stats),
            BombAbility(content, combat, stats, brews, flasks),
            DistillAbility(content, stats),
            TarFlaskAbility(stats, flasks),
            MutagenAbility(stats),
            AcidFlaskAbility(stats, flasks),
            FieldBrewAbility(content, stats),
            BloodCurseAbility(stats),
            BloodHarvestAbility(combat, stats),
            CrimsonVeilAbility(stats),
            VeinRipAbility(combat, stats),
            BloodTerrorAbility(stats),
            ShareWoundsAbility(stats),
            FalconAbility(stats),
            DisengageAbility(ranged, stats, fov),
            VolleyAbility(ranged),
            PinningShotAbility(ranged),
            RicochetAbility(ranged),
            DrivingShotAbility(ranged),
            ElementalBoltAbility(stats, projectiles),
            ElementalBurstAbility(strike, bursts),
            ElementalWallAbility(stats, zones),
            AbsorbAbility(stats, absorb),
            PrimeAbility(stats),
            ConduitAbility(stats, zones),
            *DivineAbilities.build(stats, zones, afflictions),
        ]
        abilities += [SelfBuffAbility(spec, stats) for spec in SELF_BUFF_SPECS]
        self._by_key = {a.key: a for a in abilities}

    def get(self, key: str) -> BaseAbility | None:
        return self._by_key.get(key)

    @property
    def keys(self) -> tuple[str, ...]:
        return tuple(self._by_key)

    def for_player(self, player: Entity) -> tuple[str, ...]:
        keys = self._stats.modifiers.ability_keys(player)
        return tuple(self._by_key[k].variant(player) for k in keys if k in self._by_key)

    def other_forms(self, player: Entity) -> tuple[tuple[int, str, str], ...]:
        """Buttons that change with the gear: the number, the hidden ability and its gear."""
        return tuple(
            (number, key, gear)
            for number, shown in enumerate(self.for_player(player), start=1)
            for ability in self._by_key.values()
            if shown in dict(ability.forms)
            for key, gear in ability.forms
            if key != shown
        )

    def pace(self, player: Entity, ability: BaseAbility) -> int:
        """Turns this hero needs before the ability is ready again."""
        return AbilityPace.turns(self._stats.modifiers.of(player), ability.cooldown)

    def _new_pace(self, player: Entity, ability: BaseAbility) -> int:
        """The waiting time that starts now, shorter for a New Idea."""
        turns, mods = self.pace(player, ability), self._stats.modifiers.of(player)
        if mods.has(mk.NEW_IDEA):
            turns = PowerMemory.pace(player, ability.key, turns)
        return RelicPace.wait(player, mods, turns) if turns else turns

    def facts(self, world: World, player: Entity, ability: BaseAbility) -> tuple[Fact, ...]:
        """The numbers of an ability in the hands of this hero."""
        return ability.facts(world, player, self._forecast)

    def blood_cost(self, player: Entity, ability: BaseAbility) -> int:
        if not ability.hp_cost_pct:
            return 0
        stats = self._stats.derive(player)
        cost = stats.max_hp * ability.hp_cost_pct * stats.mods.pct(mk.BLOOD_COST_PCT) / 100
        return max(1, round(cost))

    def unavailable(
        self,
        world: World,
        player: Entity,
        key: str,
        tile: Point | None = None,
        source: Point | None = None,
    ) -> str | None:
        ability = self.get(key)
        if ability is None or key not in self.for_player(player):
            return "Unknown ability"
        if world.cooldowns.get(key, 0) > 0:
            return "Not ready"
        if ability.hp_cost_pct and player.health.hp <= self.blood_cost(player, ability):
            return "Not enough blood"
        reason = ability.unavailable(world, player)
        if reason is not None or tile is None or not isinstance(ability, BaseTargetedAbility):
            return reason
        if self.needs_source(world, player, key, source):
            return "Choose an enemy first"
        preview = self.look(world, player, ability, tile, source)
        return None if preview.valid else preview.reason

    def needs_source(
        self, world: World, player: Entity, key: str, source: Point | None = None
    ) -> bool:
        """Whether the next click still has to name the enemy that is meant."""
        ability = self.get(key)
        return isinstance(ability, BaseTwoStepAbility) and ability.must_choose(
            world, player, source
        )

    @staticmethod
    def look(
        world: World,
        player: Entity,
        ability: BaseTargetedAbility,
        tile: Point,
        source: Point | None,
    ) -> TargetPreview:
        """What the ability would do on this tile, whether or not it is ready."""
        if source is not None and isinstance(ability, BaseTwoStepAbility):
            return ability.preview_from(world, player, tile, source)
        return ability.preview(world, player, tile)

    @staticmethod
    def activate(
        world: World,
        player: Entity,
        ability: BaseAbility,
        events: list[BaseEvent],
        tile: Point | None = None,
        source: Point | None = None,
    ) -> int:
        """Perform an ability that was found available, and return its time cost."""
        if source is not None and tile is not None and isinstance(ability, BaseTwoStepAbility):
            return ability.activate_from(world, player, events, tile, source)
        return ability.activate(world, player, events, tile)

    def preview(
        self,
        world: World,
        player: Entity,
        key: str,
        tile: Point,
        source: Point | None = None,
    ) -> TargetPreview:
        """TargetingProviderProtocol: what aiming the ability at this tile would do."""
        ability = self.get(key)
        if not isinstance(ability, BaseTargetedAbility):
            return TargetPreview(reason="Unknown ability")
        reason = self.unavailable(world, player, key)
        preview = self.look(world, player, ability, tile, source)
        return preview if reason is None else TargetPreview(reason=reason)

    def auto_tile(
        self, world: World, player: Entity, key: str, source: Point | None = None
    ) -> Point | None:
        ability = self.get(key)
        if source is not None and isinstance(ability, BaseTwoStepAbility):
            return ability.auto_tile_from(world, player, source)
        if not isinstance(ability, BaseTargetedAbility):
            return None
        return ability.auto_tile(world, player)

    def spend(self, world: World, player: Entity, ability: BaseAbility) -> int:
        """Pay the shared costs of an ability and return the blood spent."""
        world.cooldowns[ability.key] = self._new_pace(player, ability)
        cost = self.blood_cost(player, ability)
        player.health.hp -= cost
        WoundRules.note(world, player, cost, player, ability.display_name, "blood")
        BloodDebt.owe(player, cost)
        return cost
