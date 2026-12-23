"""Complete legal chess rules engine with zero external dependencies.

Designed with simple flat integer arrays and explicit state transitions so the
logic can later be ported cleanly to OpenGOAL if desired.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

WHITE = 1
BLACK = -1

EMPTY = 0
PAWN = 1
KNIGHT = 2
BISHOP = 3
ROOK = 4
QUEEN = 5
KING = 6

WP, WN, WB, WR, WQ, WK = 1, 2, 3, 4, 5, 6
BP, BN, BB, BR, BQ, BK = -1, -2, -3, -4, -5, -6

CASTLE_WK = 1
CASTLE_WQ = 2
CASTLE_BK = 4
CASTLE_BQ = 8

START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1"

PIECE_TO_CHAR = {
    EMPTY: ".",
    WP: "P",
    WN: "N",
    WB: "B",
    WR: "R",
    WQ: "Q",
    WK: "K",
    BP: "p",
    BN: "n",
    BB: "b",
    BR: "r",
    BQ: "q",
    BK: "k",
}

CHAR_TO_PIECE = {v: k for k, v in PIECE_TO_CHAR.items() if k != EMPTY}

PROMO_CHAR_TO_TYPE = {
    "n": KNIGHT,
    "b": BISHOP,
    "r": ROOK,
    "q": QUEEN,
}

TYPE_TO_PROMO_CHAR = {v: k for k, v in PROMO_CHAR_TO_TYPE.items()}
TYPE_TO_SAN_CHAR = {
    KNIGHT: "N",
    BISHOP: "B",
    ROOK: "R",
    QUEEN: "Q",
    KING: "K",
}

KNIGHT_OFFSETS = (
    (-2, -1), (-2, 1), (-1, -2), (-1, 2),
    (1, -2), (1, 2), (2, -1), (2, 1),
)
KING_OFFSETS = (
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
)
BISHOP_DIRS = ((-1, -1), (-1, 1), (1, -1), (1, 1))
ROOK_DIRS = ((-1, 0), (1, 0), (0, -1), (0, 1))
QUEEN_DIRS = BISHOP_DIRS + ROOK_DIRS

# Castling-rights mask cleared whenever a piece moves from or is captured on a square.
_CASTLE_CLEAR = [15] * 64
_CASTLE_CLEAR[0] &= ~CASTLE_WQ   # a1
_CASTLE_CLEAR[4] &= ~(CASTLE_WK | CASTLE_WQ)  # e1
_CASTLE_CLEAR[7] &= ~CASTLE_WK   # h1
_CASTLE_CLEAR[56] &= ~CASTLE_BQ  # a8
_CASTLE_CLEAR[60] &= ~(CASTLE_BK | CASTLE_BQ)  # e8
_CASTLE_CLEAR[63] &= ~CASTLE_BK  # h8


def sq_index(file_idx: int, rank_idx: int) -> int:
    return rank_idx * 8 + file_idx


def sq_file(sq: int) -> int:
    return sq & 7


def sq_rank(sq: int) -> int:
    return sq >> 3


def sq_name(sq: int) -> str:
    return f"{chr(ord('a') + (sq & 7))}{1 + (sq >> 3)}"


def parse_sq(name: str) -> int:
    if len(name) != 2:
        raise ValueError(f"Invalid square name: {name!r}")
    f = ord(name[0].lower()) - ord("a")
    r = ord(name[1]) - ord("1")
    if not (0 <= f < 8 and 0 <= r < 8):
        raise ValueError(f"Invalid square name: {name!r}")
    return r * 8 + f


@dataclass(frozen=True, slots=True)
class Move:
    from_sq: int
    to_sq: int
    promo: int = 0

    def uci(self) -> str:
        suffix = TYPE_TO_PROMO_CHAR.get(self.promo, "")
        return f"{sq_name(self.from_sq)}{sq_name(self.to_sq)}{suffix}"

    @classmethod
    def from_uci(cls, uci_str: str) -> "Move":
        s = uci_str.strip().lower()
        if len(s) not in (4, 5):
            raise ValueError(f"Invalid UCI move: {uci_str!r}")
        from_sq = parse_sq(s[:2])
        to_sq = parse_sq(s[2:4])
        promo = 0
        if len(s) == 5:
            if s[4] not in PROMO_CHAR_TO_TYPE:
                raise ValueError(f"Invalid promotion piece in UCI move: {uci_str!r}")
            promo = PROMO_CHAR_TO_TYPE[s[4]]
        return cls(from_sq, to_sq, promo)


@dataclass(slots=True)
class _UndoEntry:
    move: Move
    moved_piece: int
    captured_piece: int
    captured_sq: int
    castle_rook_from: int
    castle_rook_to: int
    old_castling: int
    old_ep_sq: int
    old_halfmove: int
    old_fullmove: int
    old_white_king: int
    old_black_king: int
    pos_key: tuple


class Board:
    """Mutable chess board supporting fast make/unmake, FEN, SAN, and repetition tracking."""

    def __init__(self, fen: str = START_FEN) -> None:
        self.squares: list[int] = [EMPTY] * 64
        self.turn: int = WHITE
        self.castling: int = 0
        self.ep_sq: int = -1
        self.halfmove_clock: int = 0
        self.fullmove_number: int = 1
        self.white_king_sq: int = -1
        self.black_king_sq: int = -1
        self._undo_stack: list[_UndoEntry] = []
        self._repetition_counts: dict[tuple, int] = {}
        self.load_fen(fen)

    def clone(self) -> "Board":
        b = Board.__new__(Board)
        b.squares = self.squares.copy()
        b.turn = self.turn
        b.castling = self.castling
        b.ep_sq = self.ep_sq
        b.halfmove_clock = self.halfmove_clock
        b.fullmove_number = self.fullmove_number
        b.white_king_sq = self.white_king_sq
        b.black_king_sq = self.black_king_sq
        b._undo_stack = []
        b._repetition_counts = self._repetition_counts.copy()
        return b

    def load_fen(self, fen: str) -> None:
        parts = fen.strip().split()
        if len(parts) < 4:
            raise ValueError(f"Invalid FEN: {fen!r}")

        placement, side_str, castle_str, ep_str = parts[:4]
        halfmove = int(parts[4]) if len(parts) >= 5 else 0
        fullmove = int(parts[5]) if len(parts) >= 6 else 1

        ranks = placement.split("/")
        if len(ranks) != 8:
            raise ValueError(f"Invalid FEN placement: {placement!r}")

        squares = [EMPTY] * 64
        wk_sq = -1
        bk_sq = -1
        for fen_rank_idx, rank_str in enumerate(ranks):
            board_rank = 7 - fen_rank_idx
            file_idx = 0
            for ch in rank_str:
                if ch.isdigit():
                    file_idx += int(ch)
                elif ch in CHAR_TO_PIECE:
                    if file_idx >= 8:
                        raise ValueError(f"Rank overflow in FEN: {rank_str!r}")
                    sq = board_rank * 8 + file_idx
                    piece = CHAR_TO_PIECE[ch]
                    squares[sq] = piece
                    if piece == WK:
                        wk_sq = sq
                    elif piece == BK:
                        bk_sq = sq
                    file_idx += 1
                else:
                    raise ValueError(f"Unexpected FEN char {ch!r}")
            if file_idx != 8:
                raise ValueError(f"Incomplete rank in FEN: {rank_str!r}")

        if wk_sq == -1 or bk_sq == -1:
            raise ValueError("FEN must include both kings")

        if side_str == "w":
            turn = WHITE
        elif side_str == "b":
            turn = BLACK
        else:
            raise ValueError(f"Invalid active color in FEN: {side_str!r}")

        castling = 0
        if castle_str != "-":
            for ch in castle_str:
                if ch == "K":
                    castling |= CASTLE_WK
                elif ch == "Q":
                    castling |= CASTLE_WQ
                elif ch == "k":
                    castling |= CASTLE_BK
                elif ch == "q":
                    castling |= CASTLE_BQ
                else:
                    raise ValueError(f"Invalid castling char {ch!r}")

        ep_sq = -1 if ep_str == "-" else parse_sq(ep_str)

        self.squares = squares
        self.turn = turn
        self.castling = castling
        self.ep_sq = ep_sq
        self.halfmove_clock = halfmove
        self.fullmove_number = fullmove
        self.white_king_sq = wk_sq
        self.black_king_sq = bk_sq
        self._undo_stack.clear()
        self._repetition_counts.clear()
        key = self.position_key()
        self._repetition_counts[key] = 1

    def to_fen(self) -> str:
        rank_strs: list[str] = []
        for rank in range(7, -1, -1):
            empty_run = 0
            row = []
            for file_idx in range(8):
                piece = self.squares[rank * 8 + file_idx]
                if piece == EMPTY:
                    empty_run += 1
                else:
                    if empty_run:
                        row.append(str(empty_run))
                        empty_run = 0
                    row.append(PIECE_TO_CHAR[piece])
            if empty_run:
                row.append(str(empty_run))
            rank_strs.append("".join(row))

        side_str = "w" if self.turn == WHITE else "b"
        castle_chars = []
        if self.castling & CASTLE_WK:
            castle_chars.append("K")
        if self.castling & CASTLE_WQ:
            castle_chars.append("Q")
        if self.castling & CASTLE_BK:
            castle_chars.append("k")
        if self.castling & CASTLE_BQ:
            castle_chars.append("q")
        castle_str = "".join(castle_chars) if castle_chars else "-"
        ep_str = "-" if self.ep_sq == -1 else sq_name(self.ep_sq)
        return (
            f"{'/'.join(rank_strs)} {side_str} {castle_str} "
            f"{ep_str} {self.halfmove_clock} {self.fullmove_number}"
        )

    def _has_legal_ep_capture(self) -> bool:
        if self.ep_sq == -1:
            return False
        ep_f = sq_file(self.ep_sq)
        ep_r = sq_rank(self.ep_sq)
        pawn_rank = ep_r - self.turn
        friendly_pawn = PAWN * self.turn
        for df in (-1, 1):
            f = ep_f + df
            if 0 <= f < 8:
                from_sq = pawn_rank * 8 + f
                if self.squares[from_sq] == friendly_pawn:
                    if self._is_move_legal(Move(from_sq, self.ep_sq)):
                        return True
        return False

    def position_key(self) -> tuple:
        ep_key = self.ep_sq if self._has_legal_ep_capture() else -1
        return (tuple(self.squares), self.turn, self.castling, ep_key)

    def king_sq(self, side: int) -> int:
        return self.white_king_sq if side == WHITE else self.black_king_sq

    def is_square_attacked(self, sq: int, by_side: int) -> bool:
        """Return True if `sq` is attacked by any piece belonging to `by_side`."""
        sq_f = sq & 7
        sq_r = sq >> 3
        squares = self.squares

        # Pawn attacks: attacker pawn sits one rank behind relative to attacker direction.
        pawn_piece = PAWN * by_side
        attacker_pawn_rank = sq_r - by_side
        if 0 <= attacker_pawn_rank < 8:
            base = attacker_pawn_rank * 8
            if sq_f > 0 and squares[base + sq_f - 1] == pawn_piece:
                return True
            if sq_f < 7 and squares[base + sq_f + 1] == pawn_piece:
                return True

        # Knight attacks
        knight_piece = KNIGHT * by_side
        for df, dr in KNIGHT_OFFSETS:
            nf = sq_f + df
            nr = sq_r + dr
            if 0 <= nf < 8 and 0 <= nr < 8 and squares[nr * 8 + nf] == knight_piece:
                return True

        # King attacks
        king_piece = KING * by_side
        for df, dr in KING_OFFSETS:
            kf = sq_f + df
            kr = sq_r + dr
            if 0 <= kf < 8 and 0 <= kr < 8 and squares[kr * 8 + kf] == king_piece:
                return True

        # Diagonal sliders (Bishop / Queen)
        bishop_piece = BISHOP * by_side
        queen_piece = QUEEN * by_side
        for df, dr in BISHOP_DIRS:
            nf = sq_f + df
            nr = sq_r + dr
            while 0 <= nf < 8 and 0 <= nr < 8:
                p = squares[nr * 8 + nf]
                if p != EMPTY:
                    if p == bishop_piece or p == queen_piece:
                        return True
                    break
                nf += df
                nr += dr

        # Orthogonal sliders (Rook / Queen)
        rook_piece = ROOK * by_side
        for df, dr in ROOK_DIRS:
            nf = sq_f + df
            nr = sq_r + dr
            while 0 <= nf < 8 and 0 <= nr < 8:
                p = squares[nr * 8 + nf]
                if p != EMPTY:
                    if p == rook_piece or p == queen_piece:
                        return True
                    break
                nf += df
                nr += dr

        return False

    def is_in_check(self, side: int | None = None) -> bool:
        target_side = self.turn if side is None else side
        return self.is_square_attacked(self.king_sq(target_side), -target_side)

    def generate_pseudo_legal_moves(self) -> list[Move]:
        moves: list[Move] = []
        side = self.turn
        squares = self.squares
        promo_rank = 7 if side == WHITE else 0
        start_rank = 1 if side == WHITE else 6

        for sq in range(64):
            piece = squares[sq]
            if piece * side <= 0:
                continue

            ptype = abs(piece)
            f = sq & 7
            r = sq >> 3

            if ptype == PAWN:
                nr = r + side
                if 0 <= nr < 8:
                    fwd_sq = nr * 8 + f
                    if squares[fwd_sq] == EMPTY:
                        if nr == promo_rank:
                            for promo in (QUEEN, ROOK, BISHOP, KNIGHT):
                                moves.append(Move(sq, fwd_sq, promo))
                        else:
                            moves.append(Move(sq, fwd_sq))
                            if r == start_rank:
                                dbl_sq = (r + 2 * side) * 8 + f
                                if squares[dbl_sq] == EMPTY:
                                    moves.append(Move(sq, dbl_sq))

                    for df in (-1, 1):
                        nf = f + df
                        if 0 <= nf < 8:
                            cap_sq = nr * 8 + nf
                            target = squares[cap_sq]
                            if target * side < 0:
                                if nr == promo_rank:
                                    for promo in (QUEEN, ROOK, BISHOP, KNIGHT):
                                        moves.append(Move(sq, cap_sq, promo))
                                else:
                                    moves.append(Move(sq, cap_sq))
                            elif cap_sq == self.ep_sq:
                                moves.append(Move(sq, cap_sq))

            elif ptype == KNIGHT:
                for df, dr in KNIGHT_OFFSETS:
                    nf = f + df
                    nr = r + dr
                    if 0 <= nf < 8 and 0 <= nr < 8:
                        to_sq = nr * 8 + nf
                        if squares[to_sq] * side <= 0:
                            moves.append(Move(sq, to_sq))

            elif ptype in (BISHOP, ROOK, QUEEN):
                dirs = (
                    BISHOP_DIRS
                    if ptype == BISHOP
                    else (ROOK_DIRS if ptype == ROOK else QUEEN_DIRS)
                )
                for df, dr in dirs:
                    nf = f + df
                    nr = r + dr
                    while 0 <= nf < 8 and 0 <= nr < 8:
                        to_sq = nr * 8 + nf
                        target = squares[to_sq]
                        if target == EMPTY:
                            moves.append(Move(sq, to_sq))
                        else:
                            if target * side < 0:
                                moves.append(Move(sq, to_sq))
                            break
                        nf += df
                        nr += dr

            elif ptype == KING:
                for df, dr in KING_OFFSETS:
                    nf = f + df
                    nr = r + dr
                    if 0 <= nf < 8 and 0 <= nr < 8:
                        to_sq = nr * 8 + nf
                        if squares[to_sq] * side <= 0:
                            moves.append(Move(sq, to_sq))

                # Castling
                if side == WHITE and sq == 4:
                    if (
                        (self.castling & CASTLE_WK)
                        and squares[5] == EMPTY
                        and squares[6] == EMPTY
                        and squares[7] == WR
                        and not self.is_square_attacked(4, BLACK)
                        and not self.is_square_attacked(5, BLACK)
                        and not self.is_square_attacked(6, BLACK)
                    ):
                        moves.append(Move(4, 6))
                    if (
                        (self.castling & CASTLE_WQ)
                        and squares[3] == EMPTY
                        and squares[2] == EMPTY
                        and squares[1] == EMPTY
                        and squares[0] == WR
                        and not self.is_square_attacked(4, BLACK)
                        and not self.is_square_attacked(3, BLACK)
                        and not self.is_square_attacked(2, BLACK)
                    ):
                        moves.append(Move(4, 2))
                elif side == BLACK and sq == 60:
                    if (
                        (self.castling & CASTLE_BK)
                        and squares[61] == EMPTY
                        and squares[62] == EMPTY
                        and squares[63] == BR
                        and not self.is_square_attacked(60, WHITE)
                        and not self.is_square_attacked(61, WHITE)
                        and not self.is_square_attacked(62, WHITE)
                    ):
                        moves.append(Move(60, 62))
                    if (
                        (self.castling & CASTLE_BQ)
                        and squares[59] == EMPTY
                        and squares[58] == EMPTY
                        and squares[57] == EMPTY
                        and squares[56] == BR
                        and not self.is_square_attacked(60, WHITE)
                        and not self.is_square_attacked(59, WHITE)
                        and not self.is_square_attacked(58, WHITE)
                    ):
                        moves.append(Move(60, 58))

        return moves

    def _is_move_legal(self, move: Move) -> bool:
        us = self.turn
        self.make_move(move, track_repetition=False)
        legal = not self.is_in_check(us)
        self.unmake_move(track_repetition=False)
        return legal

    def generate_legal_moves(self) -> list[Move]:
        return [m for m in self.generate_pseudo_legal_moves() if self._is_move_legal(m)]

    def make_move(self, move: Move, track_repetition: bool = True) -> None:
        squares = self.squares
        side = self.turn
        moved_piece = squares[move.from_sq]
        ptype = abs(moved_piece)

        old_castling = self.castling
        old_ep_sq = self.ep_sq
        old_halfmove = self.halfmove_clock
        old_fullmove = self.fullmove_number
        old_wk = self.white_king_sq
        old_bk = self.black_king_sq

        captured_sq = move.to_sq
        captured_piece = squares[captured_sq]

        # En passant capture removes pawn behind ep_sq
        if ptype == PAWN and move.to_sq == self.ep_sq and captured_piece == EMPTY:
            captured_sq = move.to_sq - side * 8
            captured_piece = squares[captured_sq]
            squares[captured_sq] = EMPTY

        # Move piece (or promote)
        squares[move.from_sq] = EMPTY
        placed_piece = (move.promo * side) if move.promo else moved_piece
        squares[move.to_sq] = placed_piece

        # Castling rook relocation
        castle_rook_from = -1
        castle_rook_to = -1
        if ptype == KING and abs(move.to_sq - move.from_sq) == 2:
            if move.to_sq == 6:
                castle_rook_from, castle_rook_to = 7, 5
            elif move.to_sq == 2:
                castle_rook_from, castle_rook_to = 0, 3
            elif move.to_sq == 62:
                castle_rook_from, castle_rook_to = 63, 61
            elif move.to_sq == 58:
                castle_rook_from, castle_rook_to = 56, 59
            if castle_rook_from != -1:
                squares[castle_rook_to] = squares[castle_rook_from]
                squares[castle_rook_from] = EMPTY

        # King square update
        if moved_piece == WK:
            self.white_king_sq = move.to_sq
        elif moved_piece == BK:
            self.black_king_sq = move.to_sq

        # Castling rights update
        self.castling &= _CASTLE_CLEAR[move.from_sq] & _CASTLE_CLEAR[move.to_sq]

        # En passant square update
        if ptype == PAWN and abs(move.to_sq - move.from_sq) == 16:
            self.ep_sq = (move.from_sq + move.to_sq) >> 1
        else:
            self.ep_sq = -1

        # Clocks & turn
        if ptype == PAWN or captured_piece != EMPTY:
            self.halfmove_clock = 0
        else:
            self.halfmove_clock += 1

        if side == BLACK:
            self.fullmove_number += 1
        self.turn = -side

        pos_key = self.position_key() if track_repetition else ()
        if track_repetition:
            self._repetition_counts[pos_key] = self._repetition_counts.get(pos_key, 0) + 1

        self._undo_stack.append(
            _UndoEntry(
                move=move,
                moved_piece=moved_piece,
                captured_piece=captured_piece,
                captured_sq=captured_sq,
                castle_rook_from=castle_rook_from,
                castle_rook_to=castle_rook_to,
                old_castling=old_castling,
                old_ep_sq=old_ep_sq,
                old_halfmove=old_halfmove,
                old_fullmove=old_fullmove,
                old_white_king=old_wk,
                old_black_king=old_bk,
                pos_key=pos_key,
            )
        )

    def unmake_move(self, track_repetition: bool = True) -> None:
        entry = self._undo_stack.pop()
        if track_repetition and entry.pos_key:
            count = self._repetition_counts.get(entry.pos_key, 0)
            if count <= 1:
                self._repetition_counts.pop(entry.pos_key, None)
            else:
                self._repetition_counts[entry.pos_key] = count - 1

        squares = self.squares
        m = entry.move

        if entry.castle_rook_from != -1:
            squares[entry.castle_rook_from] = squares[entry.castle_rook_to]
            squares[entry.castle_rook_to] = EMPTY

        squares[m.from_sq] = entry.moved_piece
        squares[m.to_sq] = EMPTY
        if entry.captured_piece != EMPTY:
            squares[entry.captured_sq] = entry.captured_piece

        self.turn = -self.turn
        self.castling = entry.old_castling
        self.ep_sq = entry.old_ep_sq
        self.halfmove_clock = entry.old_halfmove
        self.fullmove_number = entry.old_fullmove
        self.white_king_sq = entry.old_white_king
        self.black_king_sq = entry.old_black_king

    def is_insufficient_material(self) -> bool:
        minors: list[tuple[int, int]] = []  # (piece, square)
        for sq, piece in enumerate(self.squares):
            if piece == EMPTY:
                continue
            ptype = abs(piece)
            if ptype in (PAWN, ROOK, QUEEN):
                return False
            if ptype in (KNIGHT, BISHOP):
                minors.append((piece, sq))
        if len(minors) <= 1:
            return True
        if len(minors) == 2:
            (p1, s1), (p2, s2) = minors
            if abs(p1) == BISHOP and abs(p2) == BISHOP:
                c1 = ((s1 >> 3) + (s1 & 7)) & 1
                c2 = ((s2 >> 3) + (s2 & 7)) & 1
                return c1 == c2
        return False

    def is_threefold_repetition(self) -> bool:
        key = self.position_key()
        return self._repetition_counts.get(key, 0) >= 3

    def game_result(self, legal_moves: list[Move] | None = None) -> tuple[bool, str, float | None]:
        """Return (is_over, reason, white_score) where white_score is 1.0, 0.5, 0.0, or None."""
        moves = self.generate_legal_moves() if legal_moves is None else legal_moves
        if not moves:
            if self.is_in_check():
                if self.turn == WHITE:
                    return True, "checkmate (Black wins)", 0.0
                return True, "checkmate (White wins)", 1.0
            return True, "stalemate", 0.5
        if self.halfmove_clock >= 100:
            return True, "50-move rule", 0.5
        if self.is_threefold_repetition():
            return True, "threefold repetition", 0.5
        if self.is_insufficient_material():
            return True, "insufficient material", 0.5
        return False, "", None

    def move_to_san(self, move: Move, legal_moves: Iterable[Move] | None = None) -> str:
        """Format a legal move into Standard Algebraic Notation (SAN)."""
        piece = self.squares[move.from_sq]
        ptype = abs(piece)
        is_capture = (
            self.squares[move.to_sq] != EMPTY
            or (ptype == PAWN and move.to_sq == self.ep_sq)
        )

        if ptype == KING and abs(move.to_sq - move.from_sq) == 2:
            san = "O-O" if (move.to_sq & 7) == 6 else "O-O-O"
        elif ptype == PAWN:
            if is_capture:
                san = f"{chr(ord('a') + (move.from_sq & 7))}x{sq_name(move.to_sq)}"
            else:
                san = sq_name(move.to_sq)
            if move.promo:
                san += f"={TYPE_TO_SAN_CHAR[move.promo]}"
        else:
            candidates = list(self.generate_legal_moves() if legal_moves is None else legal_moves)
            others = [
                m for m in candidates
                if m.to_sq == move.to_sq
                and m.from_sq != move.from_sq
                and self.squares[m.from_sq] == piece
            ]
            disambig = ""
            if others:
                same_file = any((m.from_sq & 7) == (move.from_sq & 7) for m in others)
                same_rank = any((m.from_sq >> 3) == (move.from_sq >> 3) for m in others)
                if not same_file:
                    disambig = chr(ord("a") + (move.from_sq & 7))
                elif not same_rank:
                    disambig = str(1 + (move.from_sq >> 3))
                else:
                    disambig = sq_name(move.from_sq)
            cap_str = "x" if is_capture else ""
            san = f"{TYPE_TO_SAN_CHAR[ptype]}{disambig}{cap_str}{sq_name(move.to_sq)}"

        self.make_move(move, track_repetition=False)
        in_check = self.is_in_check()
        has_reply = bool(self.generate_legal_moves()) if in_check else True
        self.unmake_move(track_repetition=False)

        if in_check:
            san += "#" if not has_reply else "+"
        return san

    def parse_move(self, text: str) -> Move:
        """Parse a user move in UCI (e2e4) or SAN (e4, Nf3, O-O, exd5, e8=Q)."""
        raw = text.strip()
        if not raw:
            raise ValueError("Empty move")

        legal = self.generate_legal_moves()

        # Try UCI first
        try:
            uci_move = Move.from_uci(raw)
            if uci_move in legal:
                return uci_move
        except ValueError:
            pass

        # Try SAN (strip check/mate annotations)
        cleaned = raw.rstrip("+#!?")
        for m in legal:
            san = self.move_to_san(m, legal).rstrip("+#")
            if san == cleaned:
                return m
        # Case-insensitive fallback for pawn/castling typos like o-o
        cleaned_lower = cleaned.lower()
        for m in legal:
            san = self.move_to_san(m, legal).rstrip("+#").lower()
            if san == cleaned_lower:
                return m

        raise ValueError(f"Illegal or unrecognized move: {text!r}")

    def ascii_board(self, perspective: int = WHITE) -> str:
        ranks = range(7, -1, -1) if perspective == WHITE else range(8)
        files = range(8) if perspective == WHITE else range(7, -1, -1)
        lines: list[str] = []
        for r in ranks:
            row = [PIECE_TO_CHAR[self.squares[r * 8 + f]] for f in files]
            lines.append(f"{r + 1}  {' '.join(row)}")
        file_labels = " ".join(chr(ord("a") + f) for f in files)
        lines.append(f"   {file_labels}")
        return "\n".join(lines)


def perft(board: Board, depth: int) -> int:
    """Count leaf nodes at `depth` for move-generation verification."""
    if depth == 0:
        return 1
    moves = board.generate_legal_moves()
    if depth == 1:
        return len(moves)
    total = 0
    for m in moves:
        board.make_move(m, track_repetition=False)
        total += perft(board, depth - 1)
        board.unmake_move(track_repetition=False)
    return total
