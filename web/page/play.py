"""
Classes or Structs:
    GameRequestHandler: Serves the web version with the file types browsers insist on.

Purpose:
    This script starts the web version on your own computer and opens it in the browser.
    A browser refuses to load the game from a double-clicked HTML file, so it needs a server.
    It only needs Python itself, no extra packages.

Description:
    The script wraps the standard library's web server around the folder it lies in.
    It listens on this computer only, so nobody else on the network can reach it.
    Press Ctrl+C to stop it.
"""

from __future__ import annotations

import argparse
import functools
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
# Browsers keep saves per address, so the port must stay the same between visits.
PORT = 8765


class GameRequestHandler(SimpleHTTPRequestHandler):
    # Windows can have wrong types in its registry, and browsers refuse those.
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".js": "text/javascript",
        ".mjs": "text/javascript",
        ".wasm": "application/wasm",
    }

    def end_headers(self) -> None:
        # Always ask for changes, so a new build is never mixed with an old one.
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, format: str, *args: object) -> None:
        """Stay quiet; the player does not need a list of requests."""


def main() -> None:
    parser = argparse.ArgumentParser(description="Play The Amulet of Granth in your browser")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--no-browser", action="store_true", help="only start the server")
    args = parser.parse_args()
    handler = functools.partial(GameRequestHandler, directory=str(FOLDER))
    address = f"http://localhost:{args.port}/"
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler) as server:
        print(f"The Amulet of Granth is running at {address}")
        print("Keep this window open while you play. Press Ctrl+C to stop.", flush=True)
        if not args.no_browser:
            webbrowser.open(address)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
