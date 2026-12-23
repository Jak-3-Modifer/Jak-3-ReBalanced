"""Tournament and Elo calibration benchmark for the chess AI prototype."""

from __future__ import annotations

import argparse
import math
import time

from .ai import BaseBot, Greedy1PlyBot, MinimaxBot, Novice400Bot, NoviceBot, RandomBot
from .engine import WHITE, Board


def expected_score(elo_a: float, elo_b: float) -> float:
    return 1.0 / (1.0 + 10.0 ** ((elo_b - elo_a) / 400.0))


def elo_diff_from_score(score: float) -> float:
    clamped = min(max(score, 0.005), 0.995)
    return -400.0 * math.log10((1.0 / clamped) - 1.0)


def play_game(white_bot: BaseBot, black_bot: BaseBot, max_plies: int = 220) -> tuple[float, str, int]:
    """Play one game and return (white_score, reason, plies)."""
    board = Board()
    plies = 0
    while plies < max_plies:
        legal = board.generate_legal_moves()
        over, reason, white_score = board.game_result(legal)
        if over and white_score is not None:
            return white_score, reason, plies
        bot = white_bot if board.turn == WHITE else black_bot
        move = bot.choose_move(board)
        board.make_move(move)
        plies += 1
    return 0.5, "ply limit draw", plies


def run_match(
    bot_a: BaseBot,
    bot_b: BaseBot,
    games: int = 100,
    max_plies: int = 220,
) -> dict[str, float]:
    """Play `games` alternating colors and return W/D/L and score statistics."""
    wins = 0
    draws = 0
    losses = 0
    total_plies = 0
    for i in range(games):
        a_is_white = (i % 2 == 0)
        if a_is_white:
            w_score, _, plies = play_game(bot_a, bot_b, max_plies=max_plies)
            a_score = w_score
        else:
            w_score, _, plies = play_game(bot_b, bot_a, max_plies=max_plies)
            a_score = 1.0 - w_score
        total_plies += plies
        if a_score == 1.0:
            wins += 1
        elif a_score == 0.5:
            draws += 1
        else:
            losses += 1

    score = (wins + 0.5 * draws) / games
    return {
        "games": games,
        "wins": wins,
        "draws": draws,
        "losses": losses,
        "score": score,
        "elo_diff": elo_diff_from_score(score),
        "avg_plies": total_plies / games,
    }


def measure_acpl(bot: BaseBot, ref_depth: int = 2, num_games: int = 6, max_plies: int = 60) -> float:
    """Estimate Average Centipawn Loss of `bot` vs a Minimax reference search."""
    ref = MinimaxBot(depth=ref_depth, seed=999)
    opponent = NoviceBot(elo=150, seed=42)
    losses: list[int] = []
    for g in range(num_games):
        board = Board()
        bot_is_white = (g % 2 == 0)
        for _ in range(max_plies):
            legal = board.generate_legal_moves()
            over, _, _ = board.game_result(legal)
            if over:
                break
            is_bot_turn = (board.turn == WHITE) == bot_is_white
            if is_bot_turn:
                scored = ref.score_all_moves(board)
                best_val = max(v for _, v in scored)
                chosen = bot.choose_move(board)
                chosen_val = next(v for m, v in scored if m == chosen)
                # Cap extreme mate swings at 1500 cp so ACPL stays interpretable.
                cp_loss = max(0, min(1500, best_val - chosen_val))
                losses.append(cp_loss)
                board.make_move(chosen)
            else:
                board.make_move(opponent.choose_move(board))
    return sum(losses) / len(losses) if losses else 0.0


def benchmark_target_elo(
    target_elo: int,
    games: int,
    seed: int,
    acpl_games: int,
    include_minimax: bool,
) -> None:
    t0 = time.perf_counter()
    bot = NoviceBot(elo=target_elo, seed=seed)
    rand_bot = RandomBot(seed=seed + 1)
    novice_bot = Novice400Bot(seed=seed + 2)
    greedy_bot = Greedy1PlyBot(seed=seed + 3)

    vs_random = run_match(bot, rand_bot, games=games)
    vs_novice = run_match(bot, novice_bot, games=games)
    vs_greedy = run_match(bot, greedy_bot, games=min(40, games))
    vs_d2 = None
    if include_minimax:
        d2_bot = MinimaxBot(depth=2, seed=seed + 4)
        vs_d2 = run_match(bot, d2_bot, games=min(20, games))
    acpl = measure_acpl(bot, ref_depth=2, num_games=acpl_games) if acpl_games > 0 else None
    elapsed = time.perf_counter() - t0

    est_from_random = rand_bot.target_elo + vs_random["elo_diff"]
    est_from_novice = novice_bot.target_elo + vs_novice["elo_diff"]
    blended_elo = 0.5 * est_from_random + 0.5 * est_from_novice

    print(f"=== {bot.name} Calibration Report ({elapsed:.2f}s) ===")
    print(
        f"vs {rand_bot.name} (~{rand_bot.target_elo} Elo): "
        f"W={vs_random['wins']} D={vs_random['draws']} L={vs_random['losses']} "
        f"| Score={vs_random['score']:.3f} | dElo={vs_random['elo_diff']:+.0f} "
        f"| Implied={est_from_random:.0f}"
    )
    print(
        f"vs {novice_bot.name} (~{novice_bot.target_elo} Elo): "
        f"W={vs_novice['wins']} D={vs_novice['draws']} L={vs_novice['losses']} "
        f"| Score={vs_novice['score']:.3f} | dElo={vs_novice['elo_diff']:+.0f} "
        f"| Implied={est_from_novice:.0f}"
    )
    print(
        f"vs {greedy_bot.name} (~{greedy_bot.target_elo} Elo): "
        f"W={vs_greedy['wins']} D={vs_greedy['draws']} L={vs_greedy['losses']} "
        f"| Score={vs_greedy['score']:.3f} | AvgPlies={vs_greedy['avg_plies']:.1f}"
    )
    if vs_d2 is not None:
        print(
            f"vs MinimaxD2 (~950 Elo): "
            f"W={vs_d2['wins']} D={vs_d2['draws']} L={vs_d2['losses']} "
            f"| Score={vs_d2['score']:.3f} | AvgPlies={vs_d2['avg_plies']:.1f}"
        )
    if acpl is not None:
        print(f"Estimated ACPL (vs Depth-2): {acpl:.1f} cp")
    print(f"Blended Rating Estimate:     {blended_elo:.0f} Elo (target: {target_elo})\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark and calibrate the 100-200 Elo chess AI.")
    parser.add_argument("--elos", type=int, nargs="+", default=[100, 150, 200], help="Target Elos in 100..200")
    parser.add_argument("--games", type=int, default=120, help="Games per matchup (default: 120)")
    parser.add_argument("--seed", type=int, default=150, help="Base RNG seed")
    parser.add_argument("--acpl-games", type=int, default=3, help="Games for depth-2 ACPL estimate (0 to skip)")
    parser.add_argument("--include-minimax", action="store_true", help="Also play vs MinimaxD2")
    args = parser.parse_args()

    for idx, elo in enumerate(args.elos):
        benchmark_target_elo(
            target_elo=elo,
            games=args.games,
            seed=args.seed + idx * 100,
            acpl_games=args.acpl_games,
            include_minimax=args.include_minimax,
        )


if __name__ == "__main__":
    main()
