"""
Classes or Structs:
    LoadContentJob: Background job that reads the data files at startup.

Purpose:
    This module moves the startup file reading off the main thread.
    The window can show a loading screen while the JSON files are parsed.
    It is the first job the app submits to the task runner.

Description:
    LoadContentJob implements BaseJob and wraps a ContentLoader.
    Its run method returns the finished, immutable ContentRegistry.
    The main thread picks the result up from the task handle and builds the services.
"""

from __future__ import annotations

from aog.concurrency.base_job import BaseJob
from aog.concurrency.cancellation_token import CancellationToken
from aog.content.content_registry import ContentRegistry
from aog.factories.content_loader import ContentLoader


class LoadContentJob(BaseJob[ContentRegistry]):
    def __init__(self, loader: ContentLoader) -> None:
        self._loader = loader

    @property
    def key(self) -> str:
        return "load-content"

    def run(self, token: CancellationToken) -> ContentRegistry:
        return self._loader.load()
