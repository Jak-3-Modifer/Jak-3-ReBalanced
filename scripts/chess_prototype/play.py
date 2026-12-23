"""Interactive CLI and UCI interface for the ~175 Elo chess AI prototype."""

from __future__ import annotations

import argparse
import sys

from .ai import (
    MAX_NOVICE_ELO,
    MIN_NOVICE_ELO,
    BaseBot,
    Elo175Bot,
    Greedy1PlyBot,
    MinimaxBot,
    Novice400Bot,
    NoviceBot,
    RandomBot,
    evaluate_board,
)
from .engine import BLACK, WHITE, Board, Move


def run_uci_loop(bot: BaseBot) -> None:
    """Minimal UCI protocol loop so external chess GUIs can run the bot."""
    board = Board()
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        tokens = line.split()
        cmd = tokens[0]

        if cmd == "uci":
            print(f"id name {bot.name} (Range {MIN_NOVICE_ELO}-{MAX_NOVICE_ELO} Elo)")
            print("id author Jak-3-ReBalanced Prototype")
            if isinstance(bot, NoviceBot):
                print("option name UCI_LimitStrength type check default true")
                print(
                    f"option name UCI_Elo type spin default {bot.target_elo} "
                    f"min {MIN_NOVICE_ELO} max {MAX_NOVICE_ELO}"
                )
            print("uciok", flush=True)
        elif cmd == "setoption":
            # Parse: setoption name <Name> value <Value>
            if isinstance(bot, NoviceBot) and "name" in tokens and "value" in tokens:
                name_idx = tokens.index("name") + 1
                val_idx = tokens.index("value") + 1
                opt_name = " ".join(tokens[name_idx : val_idx - 1]).lower()
                if opt_name == "uci_elo" and val_idx < len(tokens):
                    try:
                        requested = int(tokens[val_idx])
                        clamped = max(MIN_NOVICE_ELO, min(MAX_NOVICE_ELO, requested))
                        bot.set_elo(clamped)
                    except ValueError:
                        pass
        elif cmd == "isready":
            print("readyok", flush=True)
        elif cmd == "ucinewgame":
            board = Board()
        elif cmd == "position":
            idx = 1
            if idx < len(tokens) and tokens[idx] == "startpos":
                board = Board()
                idx += 1
            elif idx < len(tokens) and tokens[idx] == "fen":
                idx += 1
                fen_parts: list[str] = []
                while idx < len(tokens) and tokens[idx] != "moves":
                    fen_parts.append(tokens[idx])
                    idx += 1
                board = Board(" ".join(fen_parts))
            if idx < len(tokens) and tokens[idx] == "moves":
                for uci_move in tokens[idx + 1 :]:
                    board.make_move(Move.from_uci(uci_move))
        elif cmd == "go":
            legal = board.generate_legal_moves()
            if not legal:
                print("bestmove 0000", flush=True)
            else:
                move = bot.choose_move(board)
                print(f"bestmove {move.uci()}", flush=True)
        elif cmd == "quit":
            break


def run_cli_game(bot: BaseBot, human_side: int | None, fen: str | None) -> None:
    """Play an interactive terminal game against `bot` (or watch AI vs AI)."""
    board = Board(fen) if fen else Board()
    perspective = WHITE if human_side is None else human_side

    print(f"Chess Prototype | Opponent: {bot.name} (~{bot.target_elo} Elo)")
    if human_side is not None:
        side_label = "White" if human_side == WHITE else "Black"
        print(f"You are playing {side_label}. Enter moves in SAN (e4, Nf3, O-O) or UCI (e2e4).")
        print("Commands: moves, fen, eval, quit")

    while True:
        print()
        print(board.ascii_board(perspective=perspective))
        legal = board.generate_legal_moves()
        over, reason, _ = board.game_result(legal)
        if over:
            print(f"\nGame over: {reason}")
            print(f"Final FEN: {board.to_fen()}")
            break

        turn_name = "White" if board.turn == WHITE else "Black"
        is_human_turn = human_side is not None and board.turn == human_side

        if not is_human_turn:
            move = bot.choose_move(board)
            san = board.move_to_san(move, legal)
            board.make_move(move)
            print(f"{turn_name} ({bot.name}) plays: {san} ({move.uci()})")
            continue

        while True:
            try:
                raw = input(f"\n{board.fullmove_number}. {turn_name} move> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting.")
                return

            low = raw.lower()
            if low in ("quit", "exit", "q"):
                return
            if low == "fen":
                print(board.to_fen())
                continue
            if low == "eval":
                cp = evaluate_board(board)
                print(f"Static eval (from {turn_name}): {cp:+d} cp")
                continue
            if low == "moves":
                sans = sorted(board.move_to_san(m, legal) for m in legal)
                print("Legal moves:", ", ".join(sans))
                continue

            try:
                move = board.parse_move(raw)
                san = board.move_to_san(move, legal)
                board.make_move(move)
                print(f"You played: {san} ({move.uci()})")
                break
            except ValueError as err:
                print(f"Invalid move: {err}")


def build_bot(name: str, seed: int | None, elo: int = 150) -> BaseBot:
    key = name.lower()
    if key == "novice":
        return NoviceBot(elo=elo, seed=seed)
    if key in ("175", "elo175"):
        return Elo175Bot(seed=seed)
    if key == "random":
        return RandomBot(seed=seed)
    if key == "novice400":
        return Novice400Bot(seed=seed)
    if key == "greedy":
        return Greedy1PlyBot(seed=seed)
    if key == "minimax2":
        return MinimaxBot(depth=2, seed=seed)
    raise ValueError(f"Unknown bot {name!r}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Play against the configurable 100-200 Elo chess AI prototype.")
    parser.add_argument("--side", choices=("white", "black", "ai"), default="white")
    parser.add_argument(
        "--bot",
        choices=("novice", "elo175", "random", "novice400", "greedy", "minimax2"),
        default="novice",
    )
    parser.add_argument(
        "--elo",
        type=int,
        default=150,
        help=f"Target Elo for novice bot ({MIN_NOVICE_ELO}-{MAX_NOVICE_ELO}, default: 150)",
    )
    parser.add_argument("--fen", type=str, default=None, help="Optional starting FEN")
    parser.add_argument("--seed", type=int, default=None, help="RNG seed for reproducible games")
    parser.add_argument("--uci", action="store_true", help="Run in UCI engine mode")
    args = parser.parse_args()

    bot = build_bot(args.bot, args.seed, elo=args.elo)
    if args.uci:
        run_uci_loop(bot)
        return

    human_side: int | None
    if args.side == "white":
        human_side = WHITE
    elif args.side == "black":
        human_side = BLACK
    else:
        human_side = None
    run_cli_game(bot, human_side=human_side, fen=args.fen)


if __name__ == "__main__":
    main()
