"""
Classes or Structs:
    MonsterBrain: Runs a monster's behaviours in order and falls back to the chase.

Purpose:
    This module gives each kind of monster its own way of fighting.
    The behaviours are listed by key in monsters json, so designers can mix them freely.
    A monster without any is a rusher that comes straight at the player.

Description:
    MonsterBrain implements the BaseMonsterAi Strategy as a Chain of Responsibility.
    The first behaviour that uses the action ends the chain, and ChaseAi is the last link.
    Frightened and rooted monsters skip their behaviours, and fear also breaks a call.
"""

from __future__ import annotations

from aog.ai.base_monster_ai import BaseMonsterAi
from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.bomber_behaviour import BomberBehaviour
from aog.ai.behaviours.caller_behaviour import CallerBehaviour
from aog.ai.behaviours.charger_behaviour import ChargerBehaviour
from aog.ai.behaviours.collector_behaviour import CollectorBehaviour
from aog.ai.behaviours.coward_behaviour import CowardBehaviour
from aog.ai.behaviours.feeder_behaviour import FeederBehaviour
from aog.ai.behaviours.flutter_behaviour import FlutterBehaviour
from aog.ai.behaviours.helper_behaviour import HelperBehaviour
from aog.ai.behaviours.mender_behaviour import MenderBehaviour
from aog.ai.behaviours.mourner_behaviour import MournerBehaviour
from aog.ai.behaviours.netter_behaviour import NetterBehaviour
from aog.ai.behaviours.phaser_behaviour import PhaserBehaviour
from aog.ai.behaviours.protector_behaviour import ProtectorBehaviour
from aog.ai.behaviours.queen_behaviour import QueenBehaviour
from aog.ai.behaviours.shooter_behaviour import ShooterBehaviour
from aog.ai.behaviours.slammer_behaviour import SlammerBehaviour
from aog.ai.behaviours.splitter_behaviour import SplitterBehaviour
from aog.ai.behaviours.thief_behaviour import ThiefBehaviour
from aog.ai.behaviours.toller_behaviour import TollerBehaviour
from aog.ai.behaviours.troll_king_behaviour import TrollKingBehaviour
from aog.ai.behaviours.weaver_behaviour import WeaverBehaviour
from aog.ai.blind_ai import BlindAi
from aog.ai.chase_ai import ChaseAi
from aog.ai.close_quarters import CloseQuarters
from aog.ai.decoyed_ai import DecoyedAi
from aog.ai.monster_caster_protocol import MonsterCasterProtocol
from aog.ai.turned_ai import TurnedAi
from aog.content.constants import (
    BOMBER,
    CALLER,
    CHARGER,
    COLLECTOR,
    COWARD,
    FEEDER,
    FLUTTER,
    HELPER,
    MENDER,
    MOURNER,
    NETTER,
    PHASER,
    PROTECTOR,
    QUEEN,
    SHOOTER,
    SLAMMER,
    SPLITTER,
    THIEF,
    TOLLER,
    TROLL_KING,
    WEAVER,
)
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.factories.monster_factory import MonsterFactory
from aog.systems.bones.bone_rules import BoneRules
from aog.systems.charges.charge_rules import ChargeRules
from aog.systems.cold_wave.cold_wave_caster import ColdWaveCaster
from aog.systems.combat_system import CombatSystem
from aog.systems.court.queen_attacks import QueenAttacks
from aog.systems.crafts.constants import CHAINED
from aog.systems.faith.duel_rules import DuelRules
from aog.systems.faith.silence_rules import SilenceRules
from aog.systems.projectiles.projectile_system import ProjectileSystem
from aog.systems.ranged.constants import BLINDED
from aog.systems.remains.remains_rules import RemainsRules
from aog.systems.trade.gold_system import GoldSystem
from aog.systems.webs.web_rules import WebRules
from aog.systems.zones.zone_system import ZoneSystem

HELD = frozenset({"rooted", "goaded"})
# A chained monster has no use for these, because they lead it away.
WANDERING = frozenset({CHARGER, COLLECTOR, COWARD, FEEDER, PHASER, PROTECTOR, THIEF})
# None of these can be done without making a sound.
VOICED = frozenset({CALLER, HELPER, MENDER, TOLLER})


class MonsterBrain(BaseMonsterAi):
    def __init__(
        self,
        combat: CombatSystem,
        caster: MonsterCasterProtocol,
        zones: ZoneSystem,
        monsters: MonsterFactory,
        projectiles: ProjectileSystem,
        charges: ChargeRules,
        gold: GoldSystem,
    ) -> None:
        self._chase = ChaseAi(combat, caster)
        self._turned = TurnedAi(combat)
        self._blind = BlindAi(combat)
        self._behaviours: dict[str, BaseBehaviour] = {
            SHOOTER: ShooterBehaviour(caster),
            COWARD: CowardBehaviour(),
            CALLER: CallerBehaviour(),
            PROTECTOR: ProtectorBehaviour(),
            HELPER: HelperBehaviour(),
            THIEF: ThiefBehaviour(combat, gold),
            TROLL_KING: TrollKingBehaviour(zones),
            FLUTTER: FlutterBehaviour(combat),
            SPLITTER: SplitterBehaviour(monsters),
            BOMBER: BomberBehaviour(zones),
            MENDER: MenderBehaviour(),
            CHARGER: ChargerBehaviour(charges),
            SLAMMER: SlammerBehaviour(zones),
            TOLLER: TollerBehaviour(RemainsRules(monsters), ColdWaveCaster(zones)),
            FEEDER: FeederBehaviour(),
            PHASER: PhaserBehaviour(),
            NETTER: NetterBehaviour(caster),
            WEAVER: WeaverBehaviour(WebRules(zones)),
            MOURNER: MournerBehaviour(),
            COLLECTOR: CollectorBehaviour(),
            QUEEN: QueenBehaviour(QueenAttacks(zones, projectiles)),
        }

    def act(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        assert monster.monster is not None
        if BoneRules.is_pile(monster) or DuelRules.watches(world, monster):
            return
        if DecoyedAi.try_act(world, monster, events):
            return
        if self._turned.try_act(world, monster, events):
            return
        lost = CloseQuarters.begin(world, monster)
        if not lost or "fear" in monster.status.buffs:
            self._decide(world, monster, events)
        CloseQuarters.end(world, monster)

    def _decide(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        assert monster.monster is not None
        buffs = monster.status.buffs
        if BLINDED in buffs and "fear" not in buffs:
            self._blind.act(world, monster, events)
            return
        if "fear" in buffs:
            monster.monster.brain.interrupt()
        elif not HELD & buffs.keys():
            muted = SilenceRules.muted(world, monster.position.point)
            if muted:
                monster.monster.brain.interrupt()
            for key in world.content.monsters[monster.monster.kind].behaviours:
                if CHAINED in buffs and key in WANDERING or muted and key in VOICED:
                    continue
                behaviour = self._behaviours.get(key)
                if behaviour is not None and behaviour.try_act(world, monster, events):
                    return
        self._chase.act(world, monster, events)
