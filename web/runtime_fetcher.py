"""
Classes or Structs:
    RuntimeFetcher: Downloads Python for the browser and the libraries the game needs.

Purpose:
    This module collects everything a browser needs to run Python, so the page works offline.
    Every file is pinned to one version and checked, so a build never changes by surprise.
    Downloads are kept, so only the first build is slow.

Description:
    RuntimeFetcher takes Pyodide from npm, its wheels from the Pyodide CDN and tcod from PyPI.
    Without the CDN it falls back to the full Pyodide archive on GitHub, which is much larger.
    The install method also writes a lock file that lists only the packages that are shipped.
"""

from __future__ import annotations

import hashlib
import json
import logging
import shutil
import tarfile
import urllib.request
from pathlib import Path
from typing import Any
from urllib.error import URLError

logger = logging.getLogger(__name__)

PYODIDE = "314.0.8"
CORE_URL = f"https://registry.npmjs.org/pyodide/-/pyodide-{PYODIDE}.tgz"
CORE_SHA = "9a52704e0ae5b07aaacb8e4fed9f1658e8024694a078695ea45ac79dee4cefcb"
CDN_URL = f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE}/full/"
ARCHIVE_URL = (
    f"https://github.com/pyodide/pyodide/releases/download/{PYODIDE}/pyodide-{PYODIDE}.tar.bz2"
)
TCOD_FILE = "tcod-21.2.2-cp310-abi3-pyemscripten_2026_0_wasm32.whl"
TCOD_URL = (
    "https://files.pythonhosted.org/packages/65/cb/"
    f"cbf3c2d1ed85996d34f02a8bacfe027beabce9b5c64e71aa6b370bf82de5/{TCOD_FILE}"
)
TCOD_SHA = "d431355a9f9c7be27a7bd58c92cfa2fe79392bd2a6b08d5c3e8a28df8d3e9204"
CORE_FILES = ("pyodide.mjs", "pyodide.asm.mjs", "pyodide.asm.wasm", "python_stdlib.zip")
LOCK_FILE = "pyodide-lock.json"
PACKAGES = ("numpy", "pygame-ce", "cffi", "pycparser", "attrs", "typing-extensions")


class RuntimeFetcher:
    def __init__(self, cache: Path) -> None:
        self._cache = cache / f"pyodide-{PYODIDE}"

    def install(self, target: Path) -> None:
        """Put the browser's Python and the pinned wheels into the target folder."""
        self._cache.mkdir(parents=True, exist_ok=True)
        target.mkdir(parents=True)
        core = self._cache / "core.tgz"
        if not self._is_good(core, CORE_SHA):
            self._download(CORE_URL, core, CORE_SHA)
        with tarfile.open(core) as archive:
            for name in (*CORE_FILES, LOCK_FILE):
                self._extract(archive, f"package/{name}", target / name)
        lock = json.loads((target / LOCK_FILE).read_text(encoding="utf-8"))
        lock["packages"] = {name: lock["packages"][name] for name in PACKAGES}
        for package in lock["packages"].values():
            # Pyodide also lists optional extras, such as six for attrs, which are not shipped.
            package["depends"] = [name for name in package["depends"] if name in PACKAGES]
        self._fetch_wheels(lock["packages"])
        tcod = self._cache / TCOD_FILE
        if not self._is_good(tcod, TCOD_SHA):
            self._download(TCOD_URL, tcod, TCOD_SHA)
        lock["packages"]["tcod"] = self._tcod_entry()
        for package in lock["packages"].values():
            shutil.copy(self._cache / package["file_name"], target)
        (target / LOCK_FILE).write_text(json.dumps(lock), encoding="utf-8")

    def _fetch_wheels(self, packages: dict[str, Any]) -> None:
        missing = {
            package["file_name"]: package["sha256"]
            for package in packages.values()
            if not self._is_good(self._cache / package["file_name"], package["sha256"])
        }
        try:
            for name, sha in missing.items():
                self._download(CDN_URL + name, self._cache / name, sha)
        except URLError as error:
            logger.warning("the Pyodide CDN is out of reach (%s)", error)
            self._fetch_from_archive(missing)

    def _fetch_from_archive(self, missing: dict[str, str]) -> None:
        logger.warning("downloading the full Pyodide archive instead, about 340 MB")
        with (
            urllib.request.urlopen(ARCHIVE_URL) as response,
            tarfile.open(fileobj=response, mode="r|bz2") as archive,
        ):
            for member in archive:
                name = Path(member.name).name
                source = archive.extractfile(member) if name in missing else None
                if source is not None:
                    (self._cache / name).write_bytes(source.read())
        for name, sha in missing.items():
            self._check(self._cache / name, sha)

    def _download(self, url: str, path: Path, sha: str) -> None:
        logger.info("downloading %s", path.name)
        with urllib.request.urlopen(url) as response, path.open("wb") as file:
            shutil.copyfileobj(response, file)
        self._check(path, sha)

    @staticmethod
    def _extract(archive: tarfile.TarFile, name: str, path: Path) -> None:
        source = archive.extractfile(name)
        assert source is not None
        path.write_bytes(source.read())

    @staticmethod
    def _is_good(path: Path, sha: str) -> bool:
        return path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == sha

    def _check(self, path: Path, sha: str) -> None:
        if not self._is_good(path, sha):
            path.unlink(missing_ok=True)
            raise RuntimeError(f"{path.name} is missing or damaged, please build again")

    @staticmethod
    def _tcod_entry() -> dict[str, Any]:
        return {
            "name": "tcod",
            "version": TCOD_FILE.split("-")[1],
            "file_name": TCOD_FILE,
            "install_dir": "site",
            "sha256": TCOD_SHA,
            "package_type": "package",
            "imports": ["tcod"],
            "depends": ["numpy", "cffi", "attrs", "typing-extensions"],
            "unvendored_tests": False,
        }
