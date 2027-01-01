"""
Classes or Structs:
    FaithSystem: Lets the hero join a god and tells that god what the hero has done.

Purpose:
    This module is the one place where the game's rules and the gods meet.
    It turns kills, fights and stairs into deeds, and passes them to the ledger.
    Everything a god gives or takes hangs on the FaithComponent that it looks after.

Description:
    FaithSystem is a Facade over the small classes of this package.
    DeathSystem, BaseCommand, the stairs and the Timeline each call one method of it.
    It runs on the main thread inside a command, so a rewind takes back all of it.
"""

from __future__ import annotations

from aog.components.faith_component import FaithComponent
from aog.content.constants import SLEEPING
from aog.content.content_registry import ContentRegistry
from aog.content.god_template import GodTemplate
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.favour_changed_event import FavourChangedEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.factories.monster_factory import MonsterFactory
from aog.systems.faith import constants as c
from aog.systems.faith.deed_watch import DeedWatch
from aog.systems.faith.displeasure import Displeasure
from aog.systems.faith.duel_rules import DuelRules
from aog.systems.faith.encore_rules import EncoreRules
from aog.systems.faith.favour_ledger import FavourLedger
from aog.systems.faith.foe_watch import FoeWatch
from aog.systems.faith.fresh_gear import FreshGear
from aog.systems.faith.finishing import Finishing
from aog.systems.faith.healing_ban import HealingBan
from aog.systems.faith.kill_judge import KillJudge
from aog.systems.faith.last_gifts import LastGifts
from aog.systems.faith.pledge import Pledge
from aog.systems.faith.redcaps import Redcaps
from aog.systems.faith.relic_rules import RelicRules
from aog.systems.faith.relic_turns import RelicTurns
from aog.systems.faith.temple_hall import TempleHall
from aog.systems.faith.wrath_guest import WrathGuest
from aog.systems.faith.yesterdays import Yesterdays
from aog.systems.stats_system import StatsSystem


class FaithSystem:
    def __init__(
        self, content: ContentRegistry, stats: StatsSystem, monsters: MonsterFactory
    ) -> None:
        self._content = content
        self._stats = stats
        self.ledger = FavourLedger(content, Displeasure(stats, WrathGuest(content, monsters)))
        self.redcaps = Redcaps(stats)
        self.encores = EncoreRules(stats.modifiers)
        self.yesterdays = Yesterdays(self.ledger, stats)
        self._kills = KillJudge(content, stats, self.ledger)
        self._pledge = Pledge(content, stats, self.ledger)
        self._watch = DeedWatch(content, stats)
        self.finishing = Finishing(content)
        self._relics = RelicTurns(stats)
        self.hall = TempleHall(content, self.ledger)

    def altar_here(self, world: World) -> GodTemplate | None:
        """The god whose altar the hero stands on."""
        return self._content.gods.get(world.altars.get(world.hero.position.point, ""))

    def first_favour(self, hero: Entity) -> int:
        """Paladins are used to gods, so a new one trusts them sooner."""
        progression = hero.progression
        devoted = progression is not None and progression.class_key == c.PALADIN
        return c.PALADIN_FAVOUR if devoted else c.JOIN_FAVOUR

    def join(self, world: World, god: GodTemplate, events: list[BaseEvent]) -> bool:
        """Follow the god from now on; a god who is left behind is angry once."""
        hero = world.hero
        old = self.ledger.god_of(hero.faith)
        if old is god:
            return False
        DuelRules.end(world)
        if old is not None:
            world.log(f"You turn your back on {old.name}.")
            world.log(old.says(old.wrath_line), heard=True)
            self.ledger.displeasure.strike(world, old.key, events)
            RelicRules.give_back(world, events)
        favour = self.first_favour(hero)
        if world.in_temple and old is None:
            favour = max(favour, c.TEMPLE_FAVOUR)
        hero.faith = (hero.faith or FaithComponent()).follow(god.key, favour)
        FreshGear.know(hero, self._content)
        world.log(f"You now follow {god.name}, {god.title}.")
        world.log(god.says(god.greeting))
        events.append(FavourChangedEvent(god.key, favour))
        return True

    def hates(self, world: World, deed: str) -> str | None:
        """The name of the hero's god if this deed is the one it can't forgive."""
        god = self.ledger.god_of(world.hero.faith)
        return god.name if god is not None and deed and god.hate.deed == deed else None

    def on_kill(self, world: World, victim: Entity, events: list[BaseEvent]) -> None:
        """Judge a kill while the others in the fight still stand as they did."""
        faith = world.hero.faith
        if faith is None or victim.monster is None:
            return
        woke = any(isinstance(e, MonsterNoticedEvent) and e.eid == victim.eid for e in events)
        if victim.awareness.met or woke:
            victim.awareness.met = True
            faith.foes.add(victim.eid)
            faith.foe_turn = world.turn
        self._kills.judge(world, victim, events)
        self.redcaps.grow(world, victim)
        self.encores.fell(world, victim)
        faith.trophies += victim.monster.champion is not None

    def settle(self, world: World, events: list[BaseEvent]) -> None:
        """After an action: let monsters remember the hero and see whether a fight is over."""
        hero, faith = world.hero, world.hero.faith
        hero.faint = False
        for monster in world.monsters():
            self._remember(world, monster)
        self.hall.settle(world)
        if faith is None:
            return
        DuelRules.settle(world)
        HealingBan.settle(hero, events)
        self._watch.read(world, events)
        self.yesterdays.check(world, events)
        self._judge_deeds(world, faith, events)
        foes = FoeWatch.after(world)
        if foes:
            faith.foes |= {m.eid for m in foes if FoeWatch.counts(m)}
            faith.foe_turn = world.turn
            if not faith.low and hero.health.hp * 2 < self._stats.max_hp(hero):
                faith.low = True
                self._relics.medal(world)
        elif world.turn - faith.foe_turn >= c.FIGHT_OVER_TURNS:
            self._end_fight(world, faith, events)
        self._relics.settle(world, len(foes), events)
        RelicRules.settle(world, self.ledger.god_of(faith), events)

    def _judge_deeds(
        self, world: World, faith: FaithComponent, events: list[BaseEvent]
    ) -> None:
        """Pass on what happened, unless the hero didn't live to hear the verdict."""
        deeds, faith.deeds = faith.deeds, []
        for deed in deeds if world.hero.alive else ():
            self.ledger.judge(world, deed, world.floor, events)

    @staticmethod
    def _remember(world: World, monster: Entity) -> None:
        """Note who has seen the hero coming, and who was asleep or hit first."""
        awareness = monster.awareness
        if awareness.aware:
            hurt = monster.health.hp < monster.health.base_max_hp
            awareness.ambushed = awareness.ambushed or (hurt and not awareness.met)
            awareness.met, awareness.seen_asleep = True, False
            return
        assert monster.monster is not None
        if monster.monster.pastime.kind == SLEEPING and world.spotted(monster):
            awareness.seen_asleep = True

    def leave(self, world: World, down: bool, events: list[BaseEvent]) -> None:
        """Judge a whole floor at the moment the hero takes its stairs."""
        faith = world.hero.faith
        if faith is None:
            return
        self.step_out(world, events)
        self._pledge.leave(world, down, events)

    def step_out(self, world: World, events: list[BaseEvent]) -> None:
        """The fight and the trail of the hero end here, whichever way they go."""
        faith = world.hero.faith
        if faith is None:
            return
        if not FoeWatch.after(world):
            self._end_fight(world, faith, events)
        faith.end_fight()
        faith.fallen.clear()
        faith.greeted.clear()
        faith.days.clear()
        DuelRules.end(world)

    def arrive(self, world: World, first: bool) -> None:
        """Called on the new floor."""
        if first:
            self._pledge.arrive(world)

    def _end_fight(self, world: World, faith: FaithComponent, events: list[BaseEvent]) -> None:
        """A fight is won against everyone in it who is dead now."""
        fallen = [m for m in world.entities[1:] if m.eid in faith.foes and not m.alive]
        fair = sum(not m.awareness.ambushed for m in fallen)
        won = (
            (c.CROWD_BEATEN, len(fallen) >= c.CROWD),
            (c.FAIR_FIGHT, fair >= c.FAIR_FOES),
            (c.BLOODIED_WIN, bool(fallen) and faith.low),
            (c.VARIED_FIGHT, bool(fallen) and len(faith.uses) >= c.VARIED_USES),
        )
        silenced = bool(fallen) and len(fallen) == len(faith.foes)
        faith.end_fight()
        if silenced and world.hero.alive:
            LastGifts.unwitnessed(world, self._stats.modifiers.of(world.hero), events)
        for deed, true in won:
            if true:
                self.ledger.judge(world, deed, world.floor, events)
