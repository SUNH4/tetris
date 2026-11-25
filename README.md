# Tetris SPA

A browser-based single-page Tetris served by Python 3.12 using the standard library. The client changes start, playing, paused, and game-over views without a full page reload.

## Run

```bash
cd /home/entryha/prj/tetris
uv sync
uv run tetris
```

Then open http://127.0.0.1:8000. You can also run the module directly with `uv run python -m tetris.server`.

## Controls

- Move: Left/Right arrows or A/D
- Rotate: Up, W, or X
- Soft drop: Down or S
- Hard drop: Space
- Pause/resume: P or Escape

## Files

- `tetris/engine.py`: board model, tetrominoes, movement, rotation, collision, score, levels, line clear.
- `tetris/server.py`: HTTP server and JSON API endpoints for client-side state changes.
- `static/index.html`: SPA structure.
- `static/style.css`: desktop and responsive mobile styling.
- `static/app.js`: canvas drawing, `requestAnimationFrame` loop, input and SPA state views.
- `tests/test_engine.py`: game logic tests.
- `tests/test_server.py`: HTTP, SPA, state and pause/resume tests.
