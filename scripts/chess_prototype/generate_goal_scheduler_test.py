"""Developer regression test for the chess UI's real GOAL process startup.

Run generate_goal_tests first. Uses the actual session function with a mock HUD
update, reproducing the captured monk/menu masks without loading a player save.
"""
from pathlib import Path


def main():
    source = Path('goal_src/jak3/levels/wascity/waswide-obs.gc').read_text()
    session = source[source.index('(defun hero-monk-chess-session ()'):
                     source.index('(defstate hero-monk-chess-idle')]
    Path('out/chess-scheduler-test.gc').write_text('''(in-package goal)
(define *hero-monk-chess-open?* #f)
(define *chess-scheduler-ticks* 0)
(define *chess-scheduler-done* #f)
(defun hero-monk-chess-update! ()
  (+! *chess-scheduler-ticks* 1)
  (format #t "[chess-scheduler] UPDATE ~D~%" *chess-scheduler-ticks*)
  (when (= *chess-scheduler-ticks* 2) (set! *hero-monk-chess-open?* #f))
  (none))
''' + session + '''
(defun chess-scheduler-parent ()
  (with-pp
    (set! (-> pp mask) (the-as process-mask #x800a00))
    (set! (-> *hero-chess-process-handles* 0) (process->handle pp))
    (set! *hero-monk-chess-open?* #t)
    (let ((job (process-spawn-function process hero-monk-chess-session :to pp :name "chess-scheduler-child" :stack-size 16384)))
      (set! (-> *hero-chess-process-handles* 1) (ppointer->handle job))
      (format #t "[chess-scheduler] published=~X owner-valid=~A~%"
              (-> *hero-chess-process-handles* 1)
              (= (handle->process (-> *hero-chess-process-handles* 0)) pp)))
    (let ((old-mask (-> *kernel-context* prevent-from-run)))
      (set! (-> *kernel-context* prevent-from-run) (the-as process-mask #x49))
      (dotimes (i 8) (suspend))
      (set! (-> *kernel-context* prevent-from-run) old-mask))
    (format #t "[chess-scheduler] COMPLETE ticks=~D child-stopped=~A~%"
            *chess-scheduler-ticks* (not (handle->process (-> *hero-chess-process-handles* 1))))
    (set! *chess-scheduler-done* #t))
  (none))
(process-spawn-function process chess-scheduler-parent :name "chess-scheduler-parent" :to *entity-pool*)
''')
    Path('out/chess-scheduler-check.gc').write_text('''(in-package goal)
(format #t "[chess-scheduler] PASS=~A~%"
        (and *chess-scheduler-done* (= *chess-scheduler-ticks* 2)
             (not *hero-monk-chess-open?*)
             (not (handle->process (-> *hero-chess-process-handles* 0)))
             (not (handle->process (-> *hero-chess-process-handles* 1)))))
''')
    commands = ['(mi)', '(lt 8114)', '(ml "goal_src/jak3/engine/math/math.gc")',
                '(ml "out/chess-goal-engine-test.gc")', '(ml "out/chess-scheduler-test.gc")']
    commands += ['(:status)'] * 20
    commands += ['(ml "out/chess-scheduler-check.gc")', '(shutdown-target)']
    Path('out/chess-scheduler-commands.gs').write_text('(begin ' + ' '.join(commands) + ')')


if __name__ == '__main__':
    main()
