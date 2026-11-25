import unittest

from tetris.engine import Game, Piece, WIDTH, HEIGHT, collides, hard_drop, lock_piece, move, new_game, rotate, tick


class EngineTests(unittest.TestCase):
    def test_new_game_has_valid_board_and_next_piece(self):
        game = new_game()
        self.assertEqual((len(game.board), len(game.board[0])), (HEIGHT, WIDTH))
        self.assertEqual(game.state, "playing")
        self.assertIn(game.active.kind, "IOTSZJL")
        self.assertIsNotNone(game.next_piece)

    def test_piece_respects_wall_and_floor(self):
        game = Game(state="playing", active=Piece("O", x=0))
        self.assertFalse(move(game, -1))
        game.active.x = 3
        game.active.y = 18
        self.assertTrue(collides(game.board, game.active, dy=1))

    def test_rotation_changes_piece_without_leaving_board(self):
        game = Game(state="playing", active=Piece("T"))
        before = list(game.active.cells)
        self.assertTrue(rotate(game))
        self.assertNotEqual(game.active.cells, before)
        game.active.x = 0
        self.assertTrue(rotate(game))
        self.assertGreaterEqual(game.active.x, 0)

    def test_hard_drop_locks_piece_and_spawns_next(self):
        game = new_game()
        old_active = game.active
        hard_drop(game)
        self.assertTrue(any(any(row) for row in game.board))
        self.assertIsNot(game.active, old_active)
        self.assertIsNotNone(game.next_piece)

    def test_line_clear_scores_and_updates_level(self):
        game = Game(state="playing", active=Piece("O", x=4, y=18), next_piece=Piece("I"))
        game.board[19] = ["X"] * 10
        game.board[19][4] = game.board[19][5] = ""
        cleared = hard_drop(game)
        self.assertEqual(cleared, 1)
        self.assertEqual(game.score, 100)
        self.assertEqual(game.lines, 1)
        self.assertEqual(game.board[0].count(""), WIDTH)
        self.assertEqual(sum(bool(c) for c in game.board[19]), 2)

    def test_multi_line_score_table(self):
        game = Game(state="playing", active=Piece("O", x=4, y=18), next_piece=Piece("T"))
        for y in (18, 19):
            game.board[y] = ["X"] * 10
            game.board[y][4] = game.board[y][5] = ""
        hard_drop(game)
        self.assertEqual((game.lines, game.score), (2, 300))

    def test_tick_gravity_and_pause_state(self):
        game = Game(state="playing", active=Piece("O"))
        self.assertEqual(tick(game), 0)
        self.assertEqual(game.active.y, 1)
        game.state = "paused"
        self.assertFalse(move(game, 1))
        self.assertEqual(game.active.x, 3)

    def test_locking_above_top_ends_game(self):
        game = Game(state="playing", active=Piece("O", y=-1))
        lock_piece(game)
        self.assertEqual(game.state, "game_over")


if __name__ == "__main__":
    unittest.main()
