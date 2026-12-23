"""Unit tests for the chess engine and ~175 Elo AI prototype."""

from __future__ import annotations

import io
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

from .ai import MAX_NOVICE_ELO, MIN_NOVICE_ELO, Elo175Bot, NoviceBot, config_for_elo
from .engine import START_FEN, Board, Move, perft
from .play import run_uci_loop


class EngineRulesTests(unittest.TestCase):
    def test_start_perft(self) -> None:
        board = Board(START_FEN)
        self.assertEqual(perft(board, 1), 20)
        self.assertEqual(perft(board, 2), 400)
        self.assertEqual(perft(board, 3), 8902)

    def test_kiwipete_perft(self) -> None:
        # Standard Chess Programming Wiki perft position 2
        board = Board("r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1")
        self.assertEqual(perft(board, 1), 48)
        self.assertEqual(perft(board, 2), 2039)
        self.assertEqual(perft(board, 3), 97862)

    def test_ep_discovered_check_is_illegal(self) -> None:
        # White king on a5, White pawn on b5, Black pawn just moved c7->c5, Black rook on h5.
        # En passant b5xc6 would expose White king on rank 5 to the Black rook!
        board = Board("8/8/8/KPp4r/8/8/8/7k w - c6 0 1")
        legal_ucis = {m.uci() for m in board.generate_legal_moves()}
        self.assertNotIn("b5c6", legal_ucis)

    def test_castling_blocked_by_attack_and_rook_capture_clears_rights(self) -> None:
        # Bishop on a3 attacks f8, preventing Black kingside castling
        board = Board("r3k2r/8/8/8/8/B7/8/R3K2R b KQkq - 0 1")
        legal_ucis = {m.uci() for m in board.generate_legal_moves()}
        self.assertNotIn("e8g8", legal_ucis)
        self.assertIn("e8c8", legal_ucis)

        # Capturing h8 rook clears Black kingside castling right
        board2 = Board("r3k2r/8/8/8/8/8/1B6/4K3 w kq - 0 1")
        board2.make_move(Move.from_uci("b2h8"))
        self.assertNotIn("k", board2.to_fen().split()[2])
        self.assertIn("q", board2.to_fen().split()[2])

    def test_promotion_and_san_roundtrip(self) -> None:
        board = Board("7k/4P3/8/8/8/8/8/4K3 w - - 0 1")
        move = board.parse_move("e8=Q+")
        self.assertEqual(move.uci(), "e7e8q")
        self.assertEqual(board.move_to_san(move), "e8=Q+")

    def test_insufficient_material_and_threefold(self) -> None:
        # Same-color bishops -> insufficient material
        self.assertTrue(Board("8/8/8/2b5/8/4B3/8/K6k w - - 0 1").is_insufficient_material())
        # Opposite-color bishops -> sufficient material
        self.assertFalse(Board("8/8/8/2b5/8/5B2/8/K6k w - - 0 1").is_insufficient_material())

        # Threefold repetition via knight shuffling
        board = Board()
        cycle = ["g1f3", "g8f6", "f3g1", "f6g8"]
        for _ in range(2):
            for uci in cycle:
                board.make_move(Move.from_uci(uci))
        over, reason, score = board.game_result()
        self.assertTrue(over)
        self.assertEqual(reason, "threefold repetition")
        self.assertEqual(score, 0.5)

    def test_fen_roundtrip(self) -> None:
        fen = "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3"
        self.assertEqual(Board(fen).to_fen(), fen)


class Elo175BotTests(unittest.TestCase):
    def test_bot_returns_legal_moves_and_handles_forced_mate_sometimes(self) -> None:
        board = Board()
        bot = Elo175Bot(seed=175)
        for _ in range(20):
            legal = board.generate_legal_moves()
            over, _, _ = board.game_result(legal)
            if over:
                break
            m = bot.choose_move(board)
            self.assertIn(m, legal)
            board.make_move(m)

    def test_mate_in_one_spotted_probabilistically_not_never_not_always(self) -> None:
        # White has Qa8# available among several legal moves.
        fen = "6k1/5ppp/8/8/8/8/8/Q3K3 w - - 0 1"
        mate_hits = 0
        trials = 100
        for seed in range(trials):
            board = Board(fen)
            bot = Elo175Bot(seed=seed)
            if bot.choose_move(board).uci() == "a1a8":
                mate_hits += 1
        self.assertGreater(mate_hits, 35)
        self.assertLess(mate_hits, 95)

    def test_elo_range_100_to_200_and_monotonic_config(self) -> None:
        c100 = config_for_elo(MIN_NOVICE_ELO)
        c150 = config_for_elo(150)
        c200 = config_for_elo(MAX_NOVICE_ELO)
        self.assertGreater(c100.impulsive_move_prob, c150.impulsive_move_prob)
        self.assertGreater(c150.impulsive_move_prob, c200.impulsive_move_prob)
        self.assertLess(c100.mate_vision_prob, c150.mate_vision_prob)
        self.assertLess(c150.mate_vision_prob, c200.mate_vision_prob)
        self.assertGreater(c100.noise_sigma, c200.noise_sigma)

        with self.assertRaises(ValueError):
            NoviceBot(elo=99)
        with self.assertRaises(ValueError):
            NoviceBot(elo=201)

        bot = NoviceBot(elo=120, seed=11)
        self.assertEqual(bot.target_elo, 120)
        bot.set_elo(190)
        self.assertEqual(bot.target_elo, 190)
        self.assertEqual(bot.name, "NoviceBot-190")

    def test_uci_loop_and_setoption_elo(self) -> None:
        bot = NoviceBot(elo=150, seed=7)
        cmds = (
            "uci\n"
            "setoption name UCI_Elo value 180\n"
            "isready\n"
            "position startpos moves e2e4 e7e5\n"
            "go movetime 50\n"
            "quit\n"
        )
        buf = io.StringIO()
        with patch("sys.stdin", io.StringIO(cmds)), redirect_stdout(buf):
            run_uci_loop(bot)
        out = buf.getvalue()
        self.assertIn("option name UCI_Elo type spin default 150 min 100 max 200", out)
        self.assertIn("uciok", out)
        self.assertIn("readyok", out)
        self.assertIn("bestmove ", out)
        self.assertEqual(bot.target_elo, 180)


if __name__ == "__main__":
    unittest.main()
