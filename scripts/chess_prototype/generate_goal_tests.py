"""Generate developer-only GOAL parity tests; Python is NOT a game dependency.

Run from the repository root. Tests load only the chess engine excerpt, without
loading a level or modifying player saves. The reference is engine.py.
"""
from pathlib import Path
import random

from .engine import Board, perft


def position(b):
    return b.squares + [b.turn, b.castling, b.ep_sq, b.halfmove_clock,
                        (b.fullmove_number - 1) * 2 + (b.turn == -1)]


def main():
    source = Path('goal_src/jak3/levels/wascity/waswide-obs.gc').read_text()
    engine = source[source.index(';; In-game port of scripts/chess_prototype/'):
                    source.index(';; Hero Mode post-Pregame chess interface.')]
    Path('out/chess-goal-engine-test.gc').write_text('(in-package goal)\n' + engine)
    fens = [
        'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1',
        'r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1',
        '8/8/8/KPp4r/8/8/8/7k w - c6 0 1',
        'r3k2r/8/8/8/8/B7/8/R3K2R b KQkq - 0 1',
        'r3k2r/8/8/8/8/8/1B6/4K3 w kq - 0 1',
        '7k/4P3/8/8/8/8/8/4K3 w - - 0 1',
        '4k3/8/8/8/8/8/4p3/7K b - - 0 1',
        '8/8/8/2b5/8/4B3/8/K6k w - - 0 1',
        '8/8/8/2b5/8/5B2/8/K5k1 w - - 0 1',
        '7k/5Q2/6K1/8/8/8/8/8 b - - 0 1',
        '7k/6Q1/6K1/8/8/8/8/8 b - - 0 1',
        '4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1',
        'r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1',
    ]
    rng = random.Random(10200)
    b = Board()
    for i in range(100):
        legal = b.generate_legal_moves()
        if b.game_result(legal)[0]:
            b = Board()
            legal = b.generate_legal_moves()
        b.make_move(rng.choice(legal))
        if i % 4 == 0:
            fens.append(b.to_fen())
    lines = ['(in-package goal)', '(define *chess-test-failures* 0)',
             "(define *chess-test-position* (new 'static 'array int 69))",
             "(define *chess-test-tree* (new 'static 'array int 276))",
             "(define *chess-test-tree-moves* (new 'static 'array int 1024))",
             '''(defun chess-test-equal ((actual int) (expected int) (label string))
  (when (!= actual expected)
    (+! *chess-test-failures* 1)
    (format #t "[chess-test] FAIL ~A actual=~D expected=~D~%" label actual expected))
  (none))''',
             '(define-extern chess-test-perft (function (pointer int) int int))',
             '''(defun chess-test-perft ((b (pointer int)) (depth int))
  (if (= depth 0) 1
      (let* ((moves (&-> *chess-test-tree-moves* (* depth 256))) (child (&-> *chess-test-tree* (* depth 69)))
             (count (hero-chess-generate b moves)) (total 0))
        (dotimes (i count)
          (hero-chess-copy! child b)
          (hero-chess-make! child (-> moves i))
          (+! total (chess-test-perft child (- depth 1))))
        total)))''']
    common_count = len(lines)
    for idx, fen in enumerate(fens):
        b = Board(fen)
        vals = position(b)
        moves = b.generate_legal_moves()
        data = vals + [len(moves), int(b.is_in_check()), int(b.is_insufficient_material())]
        for move in moves:
            data.append(move.from_sq + 64 * move.to_sq + 4096 * move.promo)
            b.make_move(move, track_repetition=False)
            data.extend(position(b))
            b.unmake_move(track_repetition=False)
        lines.append(f"(define *chess-fixture-{idx}* (new 'static 'array int {len(data)} " + ' '.join(map(str, data)) + '))')
        lines.append(f'''(defun chess-fixture-test-{idx} ()
  (let ((data *chess-fixture-{idx}*))
    (dotimes (i 69) (set! (-> *hero-chess-board* i) (-> data i)))
    (chess-test-equal (hero-chess-generate *hero-chess-board* *hero-chess-moves*) (-> data 69) "legal count {idx}")
    (chess-test-equal (if (hero-chess-check? *hero-chess-board* (-> *hero-chess-board* 64)) 1 0) (-> data 70) "check {idx}")
    (chess-test-equal (if (hero-chess-insufficient? *hero-chess-board*) 1 0) (-> data 71) "material {idx}")
    (dotimes (j (-> data 69))
      (let* ((base (+ 72 (* j 70))) (move (-> data base)) (found 0))
        (dotimes (i (-> data 69)) (when (= (-> *hero-chess-moves* i) move) (+! found 1)))
        (chess-test-equal found 1 "legal move {idx}")
        (hero-chess-copy! *chess-test-position* *hero-chess-board*)
        (hero-chess-make! *chess-test-position* move)
        (dotimes (i 69)
          (chess-test-equal (-> *chess-test-position* i) (-> data (+ base 1 i)) "move state {idx}"))))
    (dotimes (i 69) (chess-test-equal (-> *hero-chess-board* i) (-> data i) "unchanged board {idx}")))
  (none))''')
        Path(f'out/chess-goal-fixture-{idx}.gc').write_text('\n'.join(lines[common_count:]) + '\n')
        del lines[common_count:]
    Path('out/chess-goal-test-common.gc').write_text('\n'.join(lines) + '\n')
    lines = []
    lines.append('(defun chess-run-tests ()')
    for idx in range(len(fens)):
        lines.append(f'  (chess-fixture-test-{idx})')
    lines += [
        '  (hero-chess-new!)',
        '  (chess-test-equal (chess-test-perft *hero-chess-board* 3) 8902 "start perft depth 3")',
        '  (chess-fixture-test-1)',
        '  (chess-test-equal (chess-test-perft *hero-chess-board* 2) 2039 "kiwipete perft depth 2")',
        # Repetition cycle, auto-draw and real AI / command integration.
        '  (hero-chess-new!)',
        '  (dotimes (i 2)',
        '    (hero-chess-commit! (+ 6 (* 21 64)))',
        '    (hero-chess-commit! (+ 62 (* 45 64)))',
        '    (hero-chess-commit! (+ 21 (* 6 64)))',
        '    (hero-chess-commit! (+ 45 (* 62 64))))',
        '  (chess-test-equal *hero-chess-status* 4 "threefold draw")',
        '  (hero-chess-new!)',
        '  (set! (-> *hero-chess-board* 67) 99)',
        '  (hero-chess-commit! (+ 6 (* 21 64)))',
        '  (chess-test-equal *hero-chess-status* 4 "50-move draw")',
        '  (dotimes (game 8)',
        '    (hero-chess-new!)',
        '    (chess-test-equal (if (and (>= *hero-chess-elo* 100) (<= *hero-chess-elo* 200)) 1 0) 1 "Elo range")',
        '    (let ((rating *hero-chess-elo*))',
        '      (hero-chess-command 1 0 63 5)',
        '      (chess-test-equal *hero-chess-invalid* 1 "reject illegal input")',
        '      (chess-test-equal *hero-chess-status* 1 "illegal move preserves player turn")',
        '      (hero-chess-command 1 12 28 5)',
        '      (chess-test-equal *hero-chess-status* 0 "AI turn")',
        '      (let ((steps 0))',
        '        (while (and (= *hero-chess-status* 0) (< steps 260)) (hero-chess-ai-step!) (+! steps 1)))',
        '      (chess-test-equal *hero-chess-status* 1 "AI legal reply completes")',
        '      (chess-test-equal *hero-chess-elo* rating "rating fixed within game")',
        '      (chess-test-equal (if (hero-chess-check? *hero-chess-board* -1) 1 0) 0 "AI never leaves own king in check")))',
        f'  (format #t "[chess-test] COMPLETE: {len(fens)} reference positions, perft, draws, AI; failures=~D~%" *chess-test-failures*)',
        '  (hero-chess-new!)', '  (none))', '(chess-run-tests)'
    ]
    Path('out/chess-goal-tests.gc').write_text('\n'.join(lines) + '\n')
    commands = ['(mi)', '(lt 8114)', '(ml "goal_src/jak3/engine/math/math.gc")',
                '(ml "out/chess-goal-engine-test.gc")', '(ml "out/chess-goal-test-common.gc")']
    commands += [f'(ml "out/chess-goal-fixture-{i}.gc")' for i in range(len(fens))]
    commands += ['(ml "out/chess-goal-tests.gc")', '(shutdown-target)']
    Path('out/chess-goal-test-commands.gs').write_text('(begin ' + ' '.join(commands) + ')')
    print(f'Generated {len(fens)} reference positions; start perft={perft(Board(), 3)}')


if __name__ == '__main__':
    main()
