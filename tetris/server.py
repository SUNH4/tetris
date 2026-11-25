from __future__ import annotations

import json
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from tetris.engine import Game, hard_drop, move, new_game, rotate, snapshot, tick

ROOT = Path(__file__).resolve().parent
STATIC = ROOT.parent / "static"

game: Game = new_game()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC), **kwargs)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self) -> None:
        if self.path == "/api/state":
            self._json(snapshot(game))
            return
        if self.path == "/api/health":
            self._json({"ok": True, "python": "3.12"})
            return
        if self.path in ("/", "/index.html"):
            self.path = "/index.html"
            return super().do_GET()
        if self.path.startswith("/api/"):
            self._json({"error": "not found"}, 404)
            return
        return super().do_GET()

    def do_POST(self) -> None:
        global game
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
            action = payload.get("action")
        except (ValueError, json.JSONDecodeError):
            self._json({"error": "invalid JSON"}, 400)
            return
        if action == "start":
            game = new_game()
        elif action == "move":
            move(game, int(payload.get("dx", 0)), int(payload.get("dy", 0)))
        elif action == "soft_drop":
            if move(game, 0, 1):
                game.score += 1
            else:
                tick(game)
        elif action == "rotate":
            rotate(game)
        elif action == "tick":
            tick(game)
        elif action == "drop":
            hard_drop(game)
        elif action == "pause":
            if game.state == "playing":
                game.state = "paused"
            elif game.state == "paused":
                game.state = "playing"
        else:
            self._json({"error": "unknown action"}, 400)
            return
        self._json(snapshot(game))

    def _json(self, body: dict, status: int = 200) -> None:
        raw = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def main() -> None:
    host, port = "127.0.0.1", 8000
    print(f"Tetris SPA running at http://{host}:{port}", flush=True)
    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    main()
