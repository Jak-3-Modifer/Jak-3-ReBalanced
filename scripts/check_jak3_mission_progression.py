"""Check every task parent slot against pinned vanilla and pre-change Hero graphs.

This is a source-data regression check, not an in-game progression test.
Run from any directory with Python 3; requires the reference commits locally.
"""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
VANILLA = "4172dfe7ab66cefb22218cc0da92b23c0342fa98"
HERO_BASE = "159e0e67ca2983b6ff27eb7dcd0e674734e1145c"
TASKS = "goal_src/jak3/engine/game/task/game-task.gc"
CONTROL = "goal_src/jak3/engine/game/task/task-control.gc"


def source(path, commit=None):
    if commit:
        return subprocess.check_output(
            ["git", "show", f"{commit}:{path}"], cwd=ROOT, text=True
        )
    return (ROOT / path).read_text(encoding="utf-8")


def graph(text):
    result = {}
    for block in re.split(r"\(new 'static 'game-task-node-info\s", text)[1:]:
        name = re.search(r':name "([^"]+)"', block).group(1)
        parents = re.search(
            r":parent-node \(new 'static 'array game-task-node 4"
            r"((?:\s*\(game-task-node [\w-]+\)){4})\s*\)", block
        )
        assert parents or ":parent-node" not in block, f"Unparsed parent array: {name}"
        assert name not in result, f"Duplicate node: {name}"
        result[name] = re.findall(r"\(game-task-node ([\w-]+)\)", parents.group(1)) if parents else ["none"] * 4
    return result


def overrides(text, hero):
    config = text.split("(defun configure-hero-mode-desert-race-progression! ()", 1)[1]
    config = config.split("(defun ", 1)[0]
    aliases = dict(re.findall(
        r"\(([\w-]+)\s+\(-> \*game-info\* sub-task-list \(game-task-node ([\w-]+)\)\)\)",
        config,
    ))
    hero_part, normal_part = config.split(";; Restore the original story sequence", 1)
    assignments = re.findall(
        r"\(set! \(-> ([\w-]+) parent-node ([0-3])\) \(game-task-node ([\w-]+)\)\)",
        hero_part if hero else normal_part,
    )
    return [(aliases[alias], int(slot), parent) for alias, slot, parent in assignments]


def apply(table, assignments):
    for node, slot, parent in assignments:
        table[node][slot] = parent


def check(actual, expected, label):
    differences = [(n, p, actual.get(n)) for n, p in expected.items() if actual.get(n) != p]
    assert not differences, f"{label}: {differences}"
    print(f"PASS {label}: {len(expected)} nodes, {len(expected) * 4} parent slots")


vanilla = graph(source(TASKS, VANILLA))
old_hero = graph(source(TASKS, HERO_BASE))
apply(old_hero, overrides(source(CONTROL, HERO_BASE), True))
current = graph(source(TASKS))
normal_changes = overrides(source(CONTROL), False)
hero_changes = overrides(source(CONTROL), True)
assert len(vanilla) == 410 and len(old_hero) == 412

for mode in (False, True, False, True):
    apply(current, hero_changes if mode else normal_changes)
    check(current, old_hero if mode else vanilla, "Hero" if mode else "Normal")

print("Restored relationship differences (Hero -> Normal):")
for node, parents in vanilla.items():
    if old_hero[node] != parents:
        print(f"  {node}: {old_hero[node]} -> {parents}")

save = source("goal_src/jak3/engine/game/game-save.gc")
load = save.split("(defmethod load-game", 1)[1]
assert load.index("(game-save-elt secrets)") < load.index("(game-save-elt resetter-node)")
assert load.index("(configure-hero-mode-desert-race-progression!)") < load.index("(game-save-elt resetter-node)")
assert "(label cfg-257)" in load and "(set! *mission-progression-mode* 'unconfigured)" in load
print("PASS source checks for pre/post-restoration configuration")
