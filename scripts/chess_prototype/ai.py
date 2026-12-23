"""Chess AI implementations, including the calibrated ~175 Elo novice bot."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from .engine import (
    BISHOP,
    BLACK,
    EMPTY,
    KING,
    KNIGHT,
    PAWN,
    QUEEN,
    ROOK,
    WHITE,
    Board,
    Move,
    sq_file,
    sq_rank,
)

PIECE_VALUES = {
    EMPTY: 0,
    PAWN: 100,
    KNIGHT: 320,
    BISHOP: 330,
    ROOK: 500,
    QUEEN: 900,
    KING: 20000,
}

# Piece-square tables from White's perspective (rank 0 = rank 1, rank 7 = rank 8).
_PAWN_PST = (
     0,  0,  0,  0,  0,  0,  0,  0,
     5, 10, 10,-20,-20, 10, 10,  5,
     5, -5,-10,  0,  0,-10, -5,  5,
     0,  0,  0, 20, 20,  0,  0,  0,
     5,  5, 10, 25, 25, 10,  5,  5,
    10, 10, 20, 30, 30, 20, 10, 10,
    50, 50, 50, 50, 50, 50, 50, 50,
     0,  0,  0,  0,  0,  0,  0,  0,
)

_KNIGHT_PST = (
    -50,-40,-30,-30,-30,-30,-40,-50,
    -40,-20,  0,  5,  5,  0,-20,-40,
    -30,  5, 10, 15, 15, 10,  5,-30,
    -30,  0, 15, 20, 20, 15,  0,-30,
    -30,  5, 15, 20, 20, 15,  5,-30,
    -30,  0, 10, 15, 15, 10,  0,-30,
    -40,-20,  0,  0,  0,  0,-20,-40,
    -50,-40,-30,-30,-30,-30,-40,-50,
)

_BISHOP_PST = (
    -20,-10,-10,-10,-10,-10,-10,-20,
    -10,  5,  0,  0,  0,  0,  5,-10,
    -10, 10, 10, 10, 10, 10, 10,-10,
    -10,  0, 10, 10, 10, 10,  0,-10,
    -10,  5,  5, 10, 10,  5,  5,-10,
    -10,  0,  5, 10, 10,  5,  0,-10,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -20,-10,-10,-10,-10,-10,-10,-20,
)

_ROOK_PST = (
     0,  0,  0,  5,  5,  0,  0,  0,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
    -5,  0,  0,  0,  0,  0,  0, -5,
     5, 10, 10, 10, 10, 10, 10,  5,
     0,  0,  0,  0,  0,  0,  0,  0,
)

_QUEEN_PST = (
    -20,-10,-10, -5, -5,-10,-10,-20,
    -10,  0,  5,  0,  0,  0,  0,-10,
    -10,  5,  5,  5,  5,  5,  0,-10,
      0,  0,  5,  5,  5,  5,  0, -5,
     -5,  0,  5,  5,  5,  5,  0, -5,
    -10,  0,  5,  5,  5,  5,  0,-10,
    -10,  0,  0,  0,  0,  0,  0,-10,
    -20,-10,-10, -5, -5,-10,-10,-20,
)

_KING_MID_PST = (
     20, 30, 10,  0,  0, 10, 30, 20,
     20, 20,  0,  0,  0,  0, 20, 20,
    -10,-20,-20,-20,-20,-20,-20,-10,
    -20,-30,-30,-40,-40,-30,-30,-20,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
    -30,-40,-40,-50,-50,-40,-40,-30,
)

_PST_BY_TYPE = {
    PAWN: _PAWN_PST,
    KNIGHT: _KNIGHT_PST,
    BISHOP: _BISHOP_PST,
    ROOK: _ROOK_PST,
    QUEEN: _QUEEN_PST,
    KING: _KING_MID_PST,
}


def evaluate_board(board: Board) -> int:
    """Static evaluation in centipawns from `board.turn`'s perspective."""
    score = 0
    squares = board.squares
    for sq, piece in enumerate(squares):
        if piece == EMPTY:
            continue
        ptype = abs(piece)
        val = PIECE_VALUES[ptype]
        pst = _PST_BY_TYPE[ptype]
        if piece > 0:
            score += val + pst[sq]
        else:
            # Mirror vertically for Black
            mirrored = (7 - (sq >> 3)) * 8 + (sq & 7)
            score -= val + pst[mirrored]
    return score * board.turn


class BaseBot:
    name: str = "BaseBot"
    target_elo: int = 0

    def choose_move(self, board: Board) -> Move:
        raise NotImplementedError


class RandomBot(BaseBot):
    """Uniform random legal mover (~35 Elo floor baseline)."""

    name = "RandomBot"
    target_elo = 35

    def __init__(self, seed: int | None = None) -> None:
        self.rng = random.Random(seed)

    def choose_move(self, board: Board) -> Move:
        moves = board.generate_legal_moves()
        if not moves:
            raise ValueError("No legal moves available")
        return self.rng.choice(moves)


MIN_NOVICE_ELO = 100
MAX_NOVICE_ELO = 200


@dataclass
class NoviceConfig:
    """Tunable parameters for the 100-200 Elo novice chess AI."""

    impulsive_move_prob: float = 0.515
    mate_vision_prob: float = 0.365
    hang_awareness: float = 0.0825
    capture_weight: float = 0.50
    check_bonus: float = 45.5
    castling_bonus: float = 33.0
    forward_bonus: float = 8.25
    early_king_penalty: float = 20.5
    noise_sigma: float = 265.0
    temperature: float = 190.0


# Calibrated endpoint configurations for 100 Elo and 200 Elo.
_CONFIG_100_ELO = NoviceConfig(
    impulsive_move_prob=0.67,
    mate_vision_prob=0.23,
    hang_awareness=0.035,
    capture_weight=0.36,
    check_bonus=36.0,
    castling_bonus=26.0,
    forward_bonus=6.5,
    early_king_penalty=16.0,
    noise_sigma=315.0,
    temperature=225.0,
)

_CONFIG_200_ELO = NoviceConfig(
    impulsive_move_prob=0.36,
    mate_vision_prob=0.50,
    hang_awareness=0.13,
    capture_weight=0.64,
    check_bonus=55.0,
    castling_bonus=40.0,
    forward_bonus=10.0,
    early_king_penalty=25.0,
    noise_sigma=215.0,
    temperature=155.0,
)

Elo175Config = NoviceConfig


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def config_for_elo(elo: int | float) -> NoviceConfig:
    """Build a calibrated `NoviceConfig` for any target Elo in [100, 200]."""
    if not (MIN_NOVICE_ELO <= elo <= MAX_NOVICE_ELO):
        raise ValueError(
            f"Target Elo must be within {MIN_NOVICE_ELO}..{MAX_NOVICE_ELO}, got {elo!r}"
        )
    t = (float(elo) - MIN_NOVICE_ELO) / (MAX_NOVICE_ELO - MIN_NOVICE_ELO)
    return NoviceConfig(
        impulsive_move_prob=_lerp(_CONFIG_100_ELO.impulsive_move_prob, _CONFIG_200_ELO.impulsive_move_prob, t),
        mate_vision_prob=_lerp(_CONFIG_100_ELO.mate_vision_prob, _CONFIG_200_ELO.mate_vision_prob, t),
        hang_awareness=_lerp(_CONFIG_100_ELO.hang_awareness, _CONFIG_200_ELO.hang_awareness, t),
        capture_weight=_lerp(_CONFIG_100_ELO.capture_weight, _CONFIG_200_ELO.capture_weight, t),
        check_bonus=_lerp(_CONFIG_100_ELO.check_bonus, _CONFIG_200_ELO.check_bonus, t),
        castling_bonus=_lerp(_CONFIG_100_ELO.castling_bonus, _CONFIG_200_ELO.castling_bonus, t),
        forward_bonus=_lerp(_CONFIG_100_ELO.forward_bonus, _CONFIG_200_ELO.forward_bonus, t),
        early_king_penalty=_lerp(_CONFIG_100_ELO.early_king_penalty, _CONFIG_200_ELO.early_king_penalty, t),
        noise_sigma=_lerp(_CONFIG_100_ELO.noise_sigma, _CONFIG_200_ELO.noise_sigma, t),
        temperature=_lerp(_CONFIG_100_ELO.temperature, _CONFIG_200_ELO.temperature, t),
    )


class NoviceBot(BaseBot):
    """Primary configurable chess AI supporting a target rating of 100-200 Elo.

    Behaves like a true beginner across the 100-200 Elo band:
    - Notices immediate captures and checks, though often ignores recapture danger.
    - Spots mate-in-1 probabilistically (~23% at 100 Elo up to ~50% at 200 Elo).
    - Exhibits high move-evaluation noise and frequent impulsive/oversight moves.
    """

    def __init__(
        self,
        elo: int = 150,
        seed: int | None = None,
        config: NoviceConfig | None = None,
    ) -> None:
        self.rng = random.Random(seed)
        self.target_elo = int(round(elo))
        self.cfg = config if config is not None else config_for_elo(elo)
        self.name = f"NoviceBot-{self.target_elo}"

    def set_elo(self, elo: int) -> None:
        """Reconfigure this bot's playing strength within 100-200 Elo."""
        self.cfg = config_for_elo(elo)
        self.target_elo = int(round(elo))
        self.name = f"NoviceBot-{self.target_elo}"

    def _score_move(self, board: Board, move: Move) -> tuple[float, bool]:
        """Return (novice_score, is_immediate_mate) for `move`."""
        us = board.turn
        moved_piece = board.squares[move.from_sq]
        moved_type = abs(moved_piece)

        captured_piece = board.squares[move.to_sq]
        if moved_type == PAWN and move.to_sq == board.ep_sq and captured_piece == EMPTY:
            captured_type = PAWN
        else:
            captured_type = abs(captured_piece)

        score = 0.0
        if captured_type != EMPTY:
            score += PIECE_VALUES[captured_type] * self.cfg.capture_weight

        if move.promo:
            score += (PIECE_VALUES[move.promo] - PIECE_VALUES[PAWN]) * 0.75

        # Mild forward bias for pawns and minor pieces; slight king-safety instinct early.
        rank_delta = (sq_rank(move.to_sq) - sq_rank(move.from_sq)) * us
        if moved_type == KING:
            if abs(move.to_sq - move.from_sq) == 2:
                score += self.cfg.castling_bonus
            elif board.fullmove_number <= 12 and not board.is_in_check(us):
                score -= self.cfg.early_king_penalty
        elif rank_delta > 0:
            score += self.cfg.forward_bonus * rank_delta

        # Small central preference so opening play resembles a human beginner.
        to_f = sq_file(move.to_sq)
        to_r = sq_rank(move.to_sq)
        if 2 <= to_f <= 5 and 2 <= to_r <= 5 and moved_type != KING:
            score += 12.0

        board.make_move(move, track_repetition=False)
        is_mate = False
        try:
            opp_in_check = board.is_in_check(-us)
            if opp_in_check:
                opp_moves = board.generate_legal_moves()
                if not opp_moves:
                    is_mate = True
                else:
                    score += self.cfg.check_bonus
            elif board.is_insufficient_material():
                score -= 20.0

            # Imperfect danger awareness: occasionally notices destination is attacked.
            if self.rng.random() < self.cfg.hang_awareness:
                if board.is_square_attacked(move.to_sq, -us):
                    effective_type = move.promo if move.promo else moved_type
                    score -= PIECE_VALUES[effective_type] * 0.65
        finally:
            board.unmake_move(track_repetition=False)

        score += self.rng.gauss(0.0, self.cfg.noise_sigma)
        return score, is_mate

    def choose_move(self, board: Board) -> Move:
        moves = board.generate_legal_moves()
        if not moves:
            raise ValueError("No legal moves available")
        if len(moves) == 1:
            return moves[0]

        scored: list[tuple[Move, float, bool]] = []
        mate_moves: list[Move] = []
        for m in moves:
            s, is_mate = self._score_move(board, m)
            scored.append((m, s, is_mate))
            if is_mate:
                mate_moves.append(m)

        if mate_moves and self.rng.random() < self.cfg.mate_vision_prob:
            return self.rng.choice(mate_moves)

        # Occasional impulsive/oversight move typical of ~175 Elo beginners.
        if self.rng.random() < self.cfg.impulsive_move_prob:
            return self.rng.choice(moves)

        # Softmax sampling over noisy novice scores.
        temp = max(1.0, self.cfg.temperature)
        max_s = max(s for _, s, _ in scored)
        weights = [math.exp(max(-30.0, (s - max_s) / temp)) for _, s, _ in scored]
        total_w = sum(weights)
        r = self.rng.random() * total_w
        acc = 0.0
        for (m, _, _), w in zip(scored, weights):
            acc += w
            if acc >= r:
                return m
        return scored[-1][0]


class Elo175Bot(NoviceBot):
    """Convenience subclass of `NoviceBot` fixed at 175 Elo."""

    def __init__(self, seed: int | None = None, config: NoviceConfig | None = None) -> None:
        super().__init__(elo=175, seed=seed, config=config)
        self.name = "Elo175Bot"


class Novice400Bot(NoviceBot):
    """Intermediate ~400 Elo beginner baseline used for Elo ladder calibration."""

    def __init__(self, seed: int | None = None) -> None:
        super().__init__(
            elo=400,
            seed=seed,
            config=NoviceConfig(
                impulsive_move_prob=0.12,
                mate_vision_prob=0.80,
                hang_awareness=0.35,
                capture_weight=0.85,
                noise_sigma=110.0,
                temperature=80.0,
            ),
        )
        self.name = "Novice400Bot"


class Greedy1PlyBot(BaseBot):
    """Deterministic 1-ply material+PST evaluator with basic hang avoidance (~920 Elo)."""

    name = "Greedy1PlyBot"
    target_elo = 920

    def __init__(self, seed: int | None = None) -> None:
        self.rng = random.Random(seed)

    def choose_move(self, board: Board) -> Move:
        moves = board.generate_legal_moves()
        if not moves:
            raise ValueError("No legal moves available")

        us = board.turn
        best_score = -10**9
        best_moves: list[Move] = []

        for m in moves:
            board.make_move(m)
            opp_moves = board.generate_legal_moves()
            over, _, _ = board.game_result(opp_moves)
            if over:
                if not opp_moves and board.is_in_check(-us):
                    score = 100000
                else:
                    score = 0
            else:
                # evaluate_board is from opponent's turn perspective, so negate it.
                score = -evaluate_board(board)
                # Penalize leaving moved piece en prise.
                if board.is_square_attacked(m.to_sq, -us):
                    moved_type = abs(board.squares[m.to_sq])
                    score -= int(PIECE_VALUES[moved_type] * 0.75)
            board.unmake_move()

            if score > best_score:
                best_score = score
                best_moves = [m]
            elif score == best_score:
                best_moves.append(m)

        return self.rng.choice(best_moves)


class MinimaxBot(BaseBot):
    """Alpha-beta minimax search bot used for Elo calibration and ACPL analysis."""

    def __init__(self, depth: int = 2, seed: int | None = None) -> None:
        self.depth = depth
        self.name = f"MinimaxD{depth}"
        self.target_elo = 950 if depth == 2 else 1200
        self.rng = random.Random(seed)

    def _order_moves(self, board: Board, moves: list[Move]) -> list[Move]:
        squares = board.squares

        def key(m: Move) -> int:
            cap = abs(squares[m.to_sq])
            mover = abs(squares[m.from_sq])
            score = 0
            if cap:
                score += 10 * PIECE_VALUES[cap] - PIECE_VALUES[mover]
            if m.promo:
                score += PIECE_VALUES[m.promo]
            return -score

        return sorted(moves, key=key)

    def _alphabeta(self, board: Board, depth: int, alpha: int, beta: int, ply: int) -> int:
        moves = board.generate_legal_moves()
        if not moves:
            if board.is_in_check():
                return -100000 + ply
            return 0
        if board.halfmove_clock >= 100 or board.is_threefold_repetition() or board.is_insufficient_material():
            return 0
        if depth <= 0:
            return evaluate_board(board)

        best = -10**9
        for m in self._order_moves(board, moves):
            board.make_move(m)
            val = -self._alphabeta(board, depth - 1, -beta, -alpha, ply + 1)
            board.unmake_move()
            if val > best:
                best = val
            if val > alpha:
                alpha = val
            if alpha >= beta:
                break
        return best

    def score_all_moves(self, board: Board) -> list[tuple[Move, int]]:
        moves = self._order_moves(board, board.generate_legal_moves())
        results: list[tuple[Move, int]] = []
        for m in moves:
            board.make_move(m)
            val = -self._alphabeta(board, self.depth - 1, -10**9, 10**9, 1)
            board.unmake_move()
            results.append((m, val))
        return results

    def choose_move(self, board: Board) -> Move:
        scored = self.score_all_moves(board)
        if not scored:
            raise ValueError("No legal moves available")
        best_val = max(v for _, v in scored)
        best_moves = [m for m, v in scored if v == best_val]
        return self.rng.choice(best_moves)
