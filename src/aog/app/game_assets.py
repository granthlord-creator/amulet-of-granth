"""
Classes or Structs:
    GameAssets: Everything built from the loaded content that screens share.

Purpose:
    This module bundles the rules, sprites and serializer that exist once content is loaded.
    Every screen after the boot screen needs some of them.
    Building them once avoids repainting sprites or rebuilding rules per run.

Description:
    GameAssets is a frozen slotted dataclass built on the main thread from a ContentRegistry.
    The build class method wires GameRules, the SpriteAtlas Flyweight and the TimelineSerializer.
    Content itself is loaded on a worker thread by LoadContentJob before this runs.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.content.content_registry import ContentRegistry
from aog.persistence.timeline_serializer import TimelineSerializer
from aog.rendering.item_icon_resolver import ItemIconResolver
from aog.rendering.sprites.sprite_atlas import SpriteAtlas
from aog.systems.game_rules import GameRules
from aog.ui.item_describer import ItemDescriber


@dataclass(frozen=True, slots=True)
class GameAssets:
    content: ContentRegistry
    rules: GameRules
    atlas: SpriteAtlas
    icons: ItemIconResolver
    describer: ItemDescriber
    serializer: TimelineSerializer

    @classmethod
    def build(cls, content: ContentRegistry) -> GameAssets:
        rules = GameRules.build(content)
        atlas = SpriteAtlas(content)
        return cls(
            content=content,
            rules=rules,
            atlas=atlas,
            icons=ItemIconResolver(atlas, content, rules.naming),
            describer=ItemDescriber(content, rules.naming),
            serializer=TimelineSerializer(rules),
        )
