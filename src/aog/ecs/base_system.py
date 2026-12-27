"""
Classes or Structs:
    BaseSystem: Common parent of the rule systems, holding the content registry.

Purpose:
    This module gives every rule system the same way to reach content templates.
    Systems receive their dependencies through constructors instead of global tables.
    A shared parent keeps those constructors short and consistent.

Description:
    BaseSystem stores the injected ContentRegistry as a protected attribute.
    Systems are stateless apart from their collaborators, so one instance serves every world.
    All mutable state lives in the World passed to each method.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry


class BaseSystem:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    @property
    def content(self) -> ContentRegistry:
        return self._content
