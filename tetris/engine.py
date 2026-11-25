from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
import random
from typing import Callable

WIDTH, HEIGHT = 10, 20
SHAPES: dict[str, tuple[tuple[int, int], ...]] = {
    "I": ((0, 1), (1, 1), (2, 1), (3, 1)),
    "O": ((0, 0), (1, 0), (0, 1), (1, 1)),
    "T": ((1, 0), (0, 1), (1, 1), (2, 1)),
    "S": ((1, 0), (2, 0), (0, 1), (1, 1)),
    "Z": ((0, 0), (1, 0), (1, 1), (2, 1)),
    "J": ((0, 0), (0, 1), (1, 1), (2, 1)),
    "L": ((2, 0), (0, 1), (1, 1), (2, 1)),
}
SCORES = (0, 100, 300, 500, 800)


@dataclass
class Piece:
    kind: str
    x: int = 3
    y: int = 0
    cells: list[tuple[int, int]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.cells:
            self.cells = list(SHAPES[self.kind])


@dataclass
class Game:
    board: list[list[str]] = field(default_factory=lambda: [[""] * WIDTH for _ in range(HEIGHT)])
    score: int = 0
    lines: int = 0
    level: int = 1
    active: Piece | None = None
    next_piece: Piece | None = None
    state: str = "start"
    bag: list[str] = field(default_factory=list)


def _draw_piece(game: Game, chooser: Callable[[list[str]], str] = random.choice) -> Piece:
    if not game.bag:
        game.bag = list(SHAPES)
        random.shuffle(game.bag)
    kind = game.bag.pop()
    return Piece(kind)


def new_game() -> Game:
    game = Game(state="playing")
    game.active = _draw_piece(game)
    game.next_piece = _draw_piece(game)
    return game


def collides(board: list[list[str]], piece: Piece, dx: int = 0, dy: int = 0,
             cells: list[tuple[int, int]] | None = None) -> bool:
    for cx, cy in cells if cells is not None else piece.cells:
        x, y = piece.x + cx + dx, piece.y + cy + dy
        if x < 0 or x >= WIDTH or y >= HEIGHT:
            return True
        if y >= 0 and board[y][x]:
            return True
    return False


def move(game: Game, dx: int, dy: int = 0) -> bool:
    if game.state != "playing" or game.active is None:
        return False
    if not collides(game.board, game.active, dx, dy):
        game.active.x += dx
        game.active.y += dy
        return True
    return False


def rotate(game: Game) -> bool:
    if game.state != "playing" or game.active is None:
        return False
    if game.active.kind == "O":
        return False
    rotated = [(3 - y, x) for x, y in game.active.cells]
    min_x, min_y = min(x for x, _ in rotated), min(y for _, y in rotated)
    cells = [(x - min_x, y - min_y) for x, y in rotated]
    for kick in (0, -1, 1, -2, 2):
        if not collides(game.board, game.active, kick, 0, cells):
            game.active.x += kick
            game.active.cells = cells
            return True
    return False


def lock_piece(game: Game) -> int:
    if game.active is None:
        return 0
    for cx, cy in game.active.cells:
        x, y = game.active.x + cx, game.active.y + cy
        if y < 0:
            game.state = "game_over"
            return 0
        game.board[y][x] = game.active.kind
    remaining = [row for row in game.board if any(cell == "" for cell in row)]
    cleared = HEIGHT - len(remaining)
    if cleared:
        game.board = [[""] * WIDTH for _ in range(cleared)] + remaining
        game.lines += cleared
        game.score += SCORES[min(cleared, 4)] * game.level
        game.level = game.lines // 10 + 1
    game.active = game.next_piece
    game.next_piece = _draw_piece(game)
    if game.active and collides(game.board, game.active):
        game.state = "game_over"
    return cleared


def tick(game: Game) -> int:
    if game.state != "playing" or game.active is None:
        return 0
    if move(game, 0, 1):
        return 0
    return lock_piece(game)


def hard_drop(game: Game) -> int:
    if game.state != "playing" or game.active is None:
        return 0
    distance = 0
    while move(game, 0, 1):
        distance += 1
    game.score += distance * 2
    return lock_piece(game)


def snapshot(game: Game) -> dict:
    return {
        "board": deepcopy(game.board), "score": game.score, "lines": game.lines,
        "level": game.level, "state": game.state,
        "active": ({"kind": game.active.kind, "x": game.active.x, "y": game.active.y,
                    "cells": game.active.cells} if game.active else None),
        "next": game.next_piece.kind if game.next_piece else None,
        "drop_interval": max(80, 850 - (game.level - 1) * 65),
    }
