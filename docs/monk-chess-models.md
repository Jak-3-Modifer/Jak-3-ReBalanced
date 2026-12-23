# Monk chess model display

The existing Hero Mode monk chess game renders display-only skeletal pieces in
the native HUD foreground view. An angled, foreshortened board and fixed model
orientation provide the overhead view without moving the gameplay camera.
Models have `trsqv` roots, no collision/entity, rigid body, navigation, weapons,
or gameplay AI. Chess rules, novice GOAL AI and controller input remain shared
with the existing board.

## Cast and residency

| Role | Allies | Enemies |
| --- | --- | --- |
| Pawn | Wastelander | Spydroid |
| Knight | Daxter | Neo Wasp |
| Bishop | Monk when resident, otherwise Wastelander | Bandit (Wastelander mesh) |
| Rook | Wastelander | Dark Bipedal |
| Queen | Seem when resident, otherwise Wastelander | Bandit Captain (Wastelander mesh) |
| King | Jak | Larger Dark Bipedal |

Team-colored square bases and role letters distinguish shared meshes. Monk and
Seem use only art already resident in the monk's level; no dynamic actor/art
load is issued. Jak and Daxter use GAME meshes without requiring a streamed
animation; compatible resident body poses are sampled when available.

WWD packages three compact enemy art groups. Its texture-page count must remain
within the level record's 16-page capacity. Texture pages precede geometry,
geometry follows descending object size to respect shrinking DGO load buffers,
and the visibility object remains last. Keep Wascity borrowing headroom rather
than increasing shared heap limits. The three enemy groups also belong in
`common_art_groups` in the Jak 3 decompiler configuration: raw GOAL art alone
does not populate the PC renderer's mesh table. Run the project's normal asset
extraction after changing this list, then rebuild the GOAL ISO.

## Developer checks

Run from the repository root:

```powershell
python -m unittest scripts.chess_prototype.test_chess scripts.chess_prototype.test_model_package
```

`scripts/chess_prototype/model_runtime_test.gc` is an opt-in listener fixture,
not a game dependency. Load only in an isolated debug runtime after Wascity and
Waswide are loaded. It opens a temporary board, validates model state and lack
of gameplay collision, simulates capture/promotion/restart, then closes it and
checks cleanup and return to gameplay. Wait for its COMPLETE message before
shutting down the runtime. Do not load it during a player's active chess match.

Headless tests establish allocation, HUD setup and lifecycle behavior. They do
not establish GPU appearance. In-game checks still need to confirm textures,
pose, model scale, facing, depth ordering, and readability at 4:3 and 16:9, plus
entry and exit through the real monk after save/load.
