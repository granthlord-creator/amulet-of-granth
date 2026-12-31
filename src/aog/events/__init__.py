"""
Classes or Structs:
    None

Purpose:
    This package holds every event that game rules and the interface exchange.
    Events let combat, items and time report what happened without knowing who listens.
    Keeping one event per file makes each one easy to find by name.

Description:
    The module re-exports all event dataclasses so callers import them from aog.events.
    Every event is a frozen dataclass named in the past tense with an Event suffix.
    Rules collect events in a list and the game session publishes them on the EventBus.
"""

from __future__ import annotations

from aog.events.action_refused_event import ActionRefusedEvent
from aog.events.attack_hit_event import AttackHitEvent
from aog.events.attack_missed_event import AttackMissedEvent
from aog.events.bomb_exploded_event import BombExplodedEvent
from aog.events.cleave_swung_event import CleaveSwungEvent
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.echo_appeared_event import EchoAppearedEvent
from aog.events.echo_faded_event import EchoFadedEvent
from aog.events.element_burst_event import ElementBurstEvent
from aog.events.element_proc_triggered_event import ElementProcTriggeredEvent
from aog.events.element_reacted_event import ElementReactedEvent
from aog.events.entity_died_event import EntityDiedEvent
from aog.events.entity_healed_event import EntityHealedEvent
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.entity_teleported_event import EntityTeleportedEvent
from aog.events.favour_changed_event import FavourChangedEvent
from aog.events.floor_changed_event import FloorChangedEvent
from aog.events.fog_released_event import FogReleasedEvent
from aog.events.game_saved_event import GameSavedEvent
from aog.events.game_won_event import GameWonEvent
from aog.events.gear_enchanted_event import GearEnchantedEvent
from aog.events.inventory_changed_event import InventoryChangedEvent
from aog.events.item_dropped_event import ItemDroppedEvent
from aog.events.item_equipped_event import ItemEquippedEvent
from aog.events.item_identified_event import ItemIdentifiedEvent
from aog.events.item_moved_event import ItemMovedEvent
from aog.events.item_picked_up_event import ItemPickedUpEvent
from aog.events.item_unequipped_event import ItemUnequippedEvent
from aog.events.item_used_event import ItemUsedEvent
from aog.events.level_gained_event import LevelGainedEvent
from aog.events.loot_dropped_event import LootDroppedEvent
from aog.events.monster_called_event import MonsterCalledEvent
from aog.events.monster_calling_event import MonsterCallingEvent
from aog.events.monster_drummed_event import MonsterDrummedEvent
from aog.events.monster_noticed_event import MonsterNoticedEvent
from aog.events.monster_spoke_event import MonsterSpokeEvent
from aog.events.noise_shrieked_event import NoiseShriekedEvent
from aog.events.notice_raised_event import NoticeRaisedEvent
from aog.events.player_waited_event import PlayerWaitedEvent
from aog.events.spell_released_event import SpellReleasedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.events.time_rewound_event import TimeRewoundEvent

__all__ = [
    "ActionRefusedEvent",
    "AttackHitEvent",
    "AttackMissedEvent",
    "BombExplodedEvent",
    "CleaveSwungEvent",
    "DamageTickedEvent",
    "EchoAppearedEvent",
    "EchoFadedEvent",
    "ElementBurstEvent",
    "ElementProcTriggeredEvent",
    "ElementReactedEvent",
    "EntityDiedEvent",
    "EntityHealedEvent",
    "EntityMovedEvent",
    "EntityTeleportedEvent",
    "FavourChangedEvent",
    "FloorChangedEvent",
    "FogReleasedEvent",
    "GameSavedEvent",
    "GameWonEvent",
    "GearEnchantedEvent",
    "InventoryChangedEvent",
    "ItemDroppedEvent",
    "ItemEquippedEvent",
    "ItemIdentifiedEvent",
    "ItemMovedEvent",
    "ItemPickedUpEvent",
    "ItemUnequippedEvent",
    "ItemUsedEvent",
    "LevelGainedEvent",
    "LootDroppedEvent",
    "MonsterCalledEvent",
    "MonsterCallingEvent",
    "MonsterDrummedEvent",
    "MonsterNoticedEvent",
    "MonsterSpokeEvent",
    "NoiseShriekedEvent",
    "NoticeRaisedEvent",
    "PlayerWaitedEvent",
    "SpellReleasedEvent",
    "StatusAppliedEvent",
    "TimeRewoundEvent",
]
