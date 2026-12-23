# Hero jetboard trick tokens — first objective

The Hero Mode introductory course contains the starter plus eleven ordered trick objectives. Remaining native tokens return afterward; Hero Mode finishes training only after both sections are collected. Normal Mode retains its original actor-group completion count.

- Starter: native tpl-token-1, entity ID 58146. Physical touch starts the sequence.
- First objective: native tpl-token-10, entity ID 58193, 4 meters above its original position, at (3928.48999, 49.86610, 4462.64014) meters. No new token actor or model asset is introduced.
- Collection requires Jak to be on the board and to be airborne and performing the native board-only spin animation, or to have been spinning within the preceding 1 second (300 game-clock ticks). Both native touch events and jetboard attack-contact events are accepted only when sent by Jak with the actual player/token touching-shapes pair. Weapon and remote attacks cannot collect the token; failed trick checks leave it available.
- Prompt: Air Shuvit: Cross, L1 + analog right. All controller graphics pass through pc-encode-utf8-string; the stick graphic uses the native horizontal-direction composite.
- Native L1 + right selects Air Shuvit; L1 + left selects Kickflip. The timestamp is recorded when the real animation starts and refreshed while it runs, not merely on button input or trick-list insertion. Landing clears eligibility. Ordinary body spins do not count.
- One token has an active effect/map icon at a time. The stage resumes from native token entity dead flags on manager initialization. Recent-trick state resets on sequence transitions and death, and the resident board bridge expires without a live token refresh. No GOAL type layout or save-format fields were changed.
- Native pickup sound, collection/death flags, and door behavior are retained. Normal Mode is unchanged.

Files: hover-training.gc (roles, sequence, pickup gate, prompt); board-h.gc and target-board.gc (resident timing bridge); board-states.gc (scoped animation selection and active-spin notification).

Validation: full GOAL build passed (1175 targets); scoped diff whitespace check passed. Isolated Temple runtime tests passed with zero errors (scripts/test_hero_board_token.gc): entity identity, order, original location, timing boundaries, expired activity and Normal Mode gating. Actual animation/contact timing, rendered glyphs, native door flight, death/restart and save/reload still need gameplay testing.

Earlier adjustment: prompt now includes both stick directions, the first token is placed 10 m above its source entity on each birth, and the recent-spin window is 1 second. The regression script's boundary cases were updated; these adjustments still need in-game timing/placement verification.

Mid-air collection update: first token lowered another 5 m (net +5 m over source). Active animation frames now qualify immediately; the 1-second grace applies only while airborne and landing clears it. Previous runtime tests predate this revision; updated script includes airborne/landing cases.

Mid-air revision build: all 1175 targets compiled; diff whitespace check passed. The attempted updated runtime check did not produce a completion result after a listener/kernel reset, so airborne/contact behavior is not yet verified in gameplay.

Contact routing correction: target-board-handler routes ordinary physical touches through an attack event (mode board), and spinning contact can use board-spin. The earlier touch-only filter incorrectly rejected these. hero-hover-training-player-contact? now verifies the sender and the actual touching-shapes pair for either event, without changing token radius, height, trick detection or collision physics. The regression fixture includes both pair orderings and rejects projectile senders, unrelated shape pairs and missing contact records.

Contact correction validation: all 1175 GOAL targets built successfully, and the expanded regression fixture compiled without type errors. The fixture was not executed: the user's running game owns the debugger port. Scoped diff whitespace check passed; the full repository check reports pre-existing trailing whitespace in .vscode/launch.json. Restart with the rebuilt code for gameplay verification of board contact and collection.

Second objective: native tpl-token-11 (entity 58194), relocated in Hero Mode to (3957.06, 50.11, 4507.76) meters. Only active after the Air Shuvit token. Prompt: Tre Flip: Cross, L1 + analog left. Its own animation timestamp is refreshed throughout the three native kickflip animation segments; actual airborne contact during or within 1 second of the kickflip is required. Spin and kickflip timestamps clear on collection, landing/death and initialization. Stage resumes from native entity dead flags. Single-direction stick glyphs use native stick/arrow parts through pc-encode-utf8-string. No new actor, save fields or collision radius changes.

Kickflip expansion verification: all 1175 GOAL targets built successfully, the updated regression fixture compiled successfully, and scoped git diff --check passed. Fixture execution, glyph appearance, trick direction and contact collection still require in-game testing; no connection was made to the running user game.

Third objective: native tpl-token-12 (entity 58195), relocated only in Hero Mode to (3911.40, 50.05, 4584.80) meters. Activates after the Kickflip token. Prompt: Backfoot Heelflip Underflip: Cross, L1 + analog down, using native controller parts through pc-encode-utf8-string. Collection requires the native board-kickspin animation (all three segments refresh a dedicated timestamp), actual Jak/token contact, and airborne eligibility within the existing one-second window. Other trick timestamps cannot qualify this objective. Landing, death, collection, and manager initialization reset its timestamp. Its native saved dead flag restores the next stage on reload. No control remapping or new actors/type-layout fields.

Heel Underflip validation: all 1175 GOAL targets and the updated regression fixture compiled successfully; scoped git diff --check passed. Runtime fixture was not executed. In-game placement, native stick-down glyph, trick/contact timing, and save/reload progression remain to be tested.

Fourth objective: native tpl-token-13 (entity 58196), relocated in Hero Mode to (3940.74, 52.03, 4722.06) meters. It activates after Heel Underflip. Prompt: Nollie Impossible: Cross, L1 + analog up, using native encoded controller glyph parts. Requires actual Noseflip animation activity and airborne contact within the existing one-second window; other tricks and Nosegrab do not qualify. Because the native up trick selects Nosegrab above 10 meters of ground clearance, the active fourth objective bypasses that Nosegrab selection only while its resident two-frame activity lease is valid. Normal Mode and other objectives retain native trick selection. Noseflip timing clears with the other trick timestamps on collection, landing/death, and initialization. Sequence restoration uses tpl-token-13's native entity dead flag; no save-layout or actor additions.

Nollie Impossible validation: all 1175 GOAL targets and the expanded regression fixture compiled successfully; scoped git diff --check passed. The fixture was not executed. Token placement, collection, stick-up glyph appearance, high-altitude Noseflip selection, and save/reload still need gameplay testing.

Fifth objective: native tpl-token-14 (entity 58197), relocated only in Hero Mode to (3968.25, 49.66, 4668.92) meters. Appears after Nollie Impossible. Prompt: Board Off: Cross, L1 + analog up, with native encoded glyph parts. Actual Nosegrab intro/hold animation refreshes a dedicated timestamp; airborne physical contact during or within one second of the grab qualifies. Other tricks do not. The fifth objective permits native Nosegrab selection below the usual 10-meter ground-clearance requirement; the fourth objective still selects Noseflip, and other objectives/Normal Mode retain original height selection. The resident objective selection is effective only with the existing two-frame active-token lease. All trick timestamps reset on collection, landing/death, and manager initialization. Native tpl-token-14 entity dead state restores progression after reload. No new actors, save fields, collision-size or trick-physics changes.

Board Off validation: all 1175 GOAL targets and updated regression fixture compiled successfully; scoped git diff --check passed. The fixture was not executed. Gameplay testing is still required for Nosegrab selection at low altitude, native glyph rendering, physical collection, and save/reload progression.

Sixth objective: native tpl-token-15 (entity 58198), relocated in Hero Mode to (3957.06, 50.29, 4593.02) meters. Activates after Board Off. Prompt: 720 Laser Flip: Cross, L1 + R1, analog left, using native encoded controller glyphs. The native Kickflip animation reports combo activity only while objective six is active, Jak is airborne, both L1 and R1 are held and the stick is left. Contact additionally requires at least 360 degrees of native accumulated body yaw (fabs board roty-cum), plus the existing one-second recent-animation window. A plain kickflip or body spin alone does not qualify. Native R1 spin handling and trick physics are unchanged. Combo timing resets on collection, landing/death and initialization; native token entity dead flags restore progression on reload. No new actors or type/save-layout fields.

360 Body Varial Kickflip validation: all 1175 GOAL targets and the expanded regression fixture compiled successfully; scoped git diff --check passed. Fixture execution and gameplay testing remain pending, including simultaneous shoulder inputs, full body rotation while kickflipping, physical collection, prompt wrapping/glyphs and save/reload progression.

Seventh objective: native tpl-token-16 (entity 58199), relocated only in Hero Mode to (3931.34, 48.46, 4516.15) meters. Appears after 360 Body Varial Kickflip. Renamed to 180 Air + Late Tre Flip. Prompt: 180 Air + Late Tre Flip: Cross, R1 + analog left, Release R1, L1, with native glyphs. While airborne, native R1 spin motion with stick left arms the sequence. A subsequent L1 PRESS while holding stick left must start the real Kickflip animation on a later game-clock tick. A held L1, simultaneous inputs or reversed ordering cannot start the qualified combo. Collection requires at least 180 degrees of native accumulated body yaw plus airborne physical contact during/within one second of that kickflip. R1 need not remain held for the kickflip. Landing/death, collection and manager initialization clear the sequence. Native saved entity dead flags preserve progression; no new actors or type/save-layout changes.

Ordered-combo validation: all 1175 GOAL targets and the updated regression fixture compiled successfully; scoped git diff --check passed. Runtime fixture execution and gameplay testing remain pending: both spin directions, sequential shoulder inputs, insufficient rotation, physical collection, prompt layout, and save/reload.

180 Air + Late Kickflip validation: all 1175 GOAL targets and the updated regression fixture compiled successfully. Scoped git diff --check passed. Runtime fixture was not executed; the ordered L1 press, 180-degree threshold, physical collection and glyph layout need in-game testing. The separate 360 Body Varial Kickflip token retains its 360-degree requirement.

Eighth objective: native tpl-token-17 (entity 58200), relocated only in Hero Mode to (3916.99, 54.50, 4432.99) meters. Activates after 180 Air + Late Kickflip. Prompt: Airwalk: Cross, L2 + analog up, using native encoded controller glyphs. The existing L2/up hold-state Airwalk intro and loop refresh a dedicated animation timestamp. Collection requires actual airborne physical contact during or within the existing one-second grace window of Airwalk; other holds and tricks cannot qualify. Native trick controls and movement are unchanged. Landing/death, collection and initialization clear Airwalk timing; the native token entity dead flag restores the next stage after reload. No additional actor or type/save-layout fields.

Airwalk validation: all 1175 GOAL targets and the updated regression fixture compiled successfully; scoped git diff --check passed. Fixture execution and in-game verification remain pending: native Airwalk intro/hold contact, glyph rendering, token placement, and save/reload progression.

Ninth objective: native tpl-token-18 (entity 58201), at (3941.15, 53.57, 4401.71) meters in Hero Mode, after Airwalk. Prompt: 720 No-foot Air: Cross, Hold L2 + R1, analog right, with native glyphs. Collection now counts only actual airborne Method Cross intro/hold animation with L2 and R1 held and the left stick tilted right. No rotation threshold, completed spin count, or subsequent button-press sequence is required. Qualifying animation refreshes its timestamp; actual airborne physical contact during or within the existing one-second window collects the token. Rotation by itself cannot qualify. Removed previous R1 spin-start/angle hooks and obsolete sequence state. Landing/death, collection and initialization clear the timestamp. Position and native saved progression remain unchanged. The 720 name is display text only; there is intentionally no angle check.

720 No-foot Air validation: all 1175 GOAL targets and the expanded regression fixture compiled successfully; scoped git diff --check passed. Fixture execution and gameplay testing remain pending: Method Cross-to-L1 transition, two-cycle board-spin playback, physical collection timing, glyph layout and save/reload.

360 No-foot Air revision validation: all 1175 GOAL targets and the revised regression fixture compiled successfully; scoped diff whitespace check passed. Fixture execution and actual one-cycle rotation/collection remain unverified in gameplay.

R1 correction validation: all 1175 GOAL targets and revised regression fixture compiled successfully; scoped git diff --check passed. Runtime fixture was not executed. Method Cross followed by R1, actual 360-degree spin/contact timing, glyph layout and save/reload still require gameplay testing.

Method-Cross-only revision validation: all 1175 GOAL targets and revised regression fixture compiled successfully; scoped git diff --check passed. No runtime fixture was executed. Actual Method Cross with held L2/R1/right, zero-rotation collection, prompt rendering and save/reload require in-game testing.

Tenth objective: reuse unassigned native tpl-token-9 (entity 58190; there is no native tpl-token-19), relocated only in Hero Mode to (3965.59, 57.34, 4457.47) meters. Appears after 720 No-foot Air. Prompt: Lazy Air + Late Frontflip: Cross, L2 + analog down, R1 + analog up, using native encoded controller glyphs. Actual airborne Backgrab intro/hold arms the sequence. A later native forward-flip start with R1 held and stick up qualifies the ordered transition. A valid sequence becomes eligible as soon as the native forward-flip animation starts; eligibility refreshes throughout its intro, loop and finishing segment. Airborne physical contact while flipping or within one second afterward collects it. Backflips and forward flips without prior Backgrab cannot qualify. Landing/death, collection and manager initialization clear sequence state. Native entity dead flags restore stage after reload. Native movement/trick physics, other objectives and Normal Mode remain unchanged; no new actors or type/save-layout fields.

Lazy Air + Late Frontflip validation: all 1175 GOAL targets and the expanded regression fixture compiled successfully; scoped git diff --check passed. Runtime fixture was not executed. Ordered Backgrab-to-frontflip playback, completion/contact timing, glyph layout, token position and save/reload require in-game testing.

Compiler import correction: hover-training.gc now explicitly declares every resident token-bridge variable and function it references, with signatures matching board-h.gc. This includes the Airwalk timer and newer token state. Definitions/initialization remain solely in resident target-board.gc; no gameplay state is reset by these declarations. This removes reliance on an older incremental compiler session having already loaded the updated board header.

Lazy Air timing correction: the former completion-only callback rejected contact during the actual frontflip. Forward-flip animation start/active frames now refresh eligibility after a valid Backgrab-to-frontflip sequence. No movement, input mapping, radius, height or other token requirements changed. This code path explains a possible missed pickup; the user's exact attempt was not captured at runtime.

Lazy Air active-animation correction verification: all 1175 GOAL targets and updated regression fixture compiled successfully; scoped git diff --check passed. The fixture was not executed and actual gameplay collection has not been verified. Restart with the rebuilt resident board code before testing contact during the frontflip.

Final objective (eleventh): reuse native tpl-token-8 (entity 58153), relocated only in Hero Mode to (3902.23, 68.26, 4557.94) meters. Appears after Lazy Air + Late Frontflip. Prompt: Method + Late 720 Air: Cross, L2 + Hold analog left, Release L2, R1, using native encoded glyphs. Actual Method intro/hold (L2 + left) arms the sequence while airborne. After L2 is released, native R1 spin motion with stick left and nonzero accumulated yaw refreshes final eligibility. There is no full-turn angle threshold. Actual airborne contact during/within the one-second window of that qualified spin collects it. Landing/death, collection and initialization reset both timestamps. Native saved final-token dead flags restore completed stage twelve. The Hero manager's remaining counter uses custom sequence stages, preventing unused vanilla tokens from blocking completion. The existing done state/cutscene/task close is retained; Normal Mode keeps its original actor-group calculation. No new actors or save/type-layout fields.

Final-token verification: all 1175 GOAL targets and expanded regression fixture compiled successfully; scoped git diff --check passed. Fixture execution and in-game tests remain pending: Method then L2 release/R1 spin contact, final prompt/glyphs, final-token placement, complete-course native cutscene/task resolution, Normal Mode progression and save/reload completion.

Returning-token section: after the existing introductory sequence, unassigned native tokens become active together. Hero training stays open until the intro AND all returning native tokens are collected; Normal Mode keeps its original actor-group count. The native done cutscene/task-close is retained after both sections. This replaces the premature intro-only completion that could briefly reveal normal tokens after the task closed. Previously completed saves require legitimate training replay to test this section; no saved task flags are forcibly reopened.

Hero tpl-token-6 (entity 58151) stays at its native position and requires the actual jakb-board-ride-turn-left-ja rail animation, followed by the native X jump off that rail, followed by native Kickspin while airborne. Walking off a rail, an ordinary jump or a Kickspin alone cannot qualify. Qualifying Kickspin refreshes the existing one-second airborne collection window. New grind resets its jump/trick state; non-rail landing, death and manager init clear it. The bridge is resident and uses the short activity lease, with no pointers into streamed Temple code.

Token 6 prompt oval: X/Z long-axis endpoints (4003.72, 4477.16) and (3901.61, 4476.61), center (3952.665, 76.425, 4476.885), user-confirmed 8-meter half-width and a 12-meter vertical tolerance. Only token 6 in its active returning section draws the prompt. Initially: Grind + Heel Underflip Out. After four unsuccessful physical passes: Grind + Heel Underflip Out: Square, Cross, L1 + analog down, with native glyphs. Count is capped at four; repeated touch/attack events count once until Jak leaves a four-meter contact zone. Hint state resets on token birth, is not save-persistent, and the prompt stops immediately on successful collection. No new processes or type/save-layout fields.

Grind token 6 validation: all 1175 GOAL targets built successfully, the expanded regression fixture compiled, and scoped git diff --check passed. The fixture was not executed. Runtime tests still required: exact left-grind animation -> X rail jump -> Kickspin; reject ordinary jumps/walk-offs; count four separate failed physical passes without per-frame duplication; show oval prompt and native glyphs; remove prompt immediately on pickup; save/reload second section; finish all remaining tokens through native cutscene/task resolution; verify Normal Mode. Files changed: hover-training.gc, board-h.gc, target-board.gc, board-states.gc, scripts/test_hero_board_token.gc, and this document.

Ten-second prompt rule: each introductory token starts a game-clock timer when it becomes active. For ten seconds the existing named prompt is retained; at >=10 seconds, only its existing combo instructions are displayed. All native glyphs and Hold/Release wording are preserved. A new token starts a fresh interval; landing or retrying the same token does not reset it. Manager initialization/save reload resets this transient UI timer. For token 6's oval hint, timing starts when its prompt is first shown in the oval. The existing four-pass expansion remains during the first ten seconds; after ten seconds combo-only instructions take precedence regardless of miss count. The prompt still stops on collection. This is a rendering-only change; no trick, pickup, position, physics or mission conditions change.

Prompt-timeout validation: all 1175 GOAL targets and the expanded regression fixture compiled successfully; scoped git diff --check passed. A static comparison verified all eleven combo-only strings preserve the exact original controls/glyph tokens after removal of the trick-name prefix. The fixture includes before/at-ten-second and next-token reset cases, but was not executed. In-game timer transition, pause behavior, oval hint precedence and screen layout still require testing.

Grind hint wording update: initial title is FS Boardslide + Backfoot Heelflip Underflip Out. After four failed physical passes, show: Center the board 90° on the rail while having Jak's torso twisted. Cross, L1 + analog down. Degree symbol and controls go through the native encoder. This four-failure explanation overrides the ten-second combo-only display for token 6; before four failures, timeout shows Cross, L1 + analog down. The longer explanation receives a taller text area starting higher on screen. All collection, oval, timing and pass-count mechanics are unchanged.

Boardslide wording verification: all 1175 GOAL targets compiled after confirming the degree symbol is UTF-8 and supported by font_db_jak3.cpp. Scoped git diff --check passed. No gameplay or visual runtime test was performed; the expanded explanation's wrapping still needs a 4:3/16:9 in-game check.

Returning-token update: token 6 no longer uses the ten-second combo-only rule. Its title remains while inside the oval before two distinct misses. On the second miss inside the oval, the existing board-positioning explanation appears for five seconds. After that, each exit/re-entry starts a fresh five-second explanation window; remaining inside does not continuously restart it. Hints stop on collection. Miss count is capped at two, preserving contact debouncing.

Hero returning tpl-token-4 (entity 58149) now requires actual airborne native Kickspin (display name Backfoot Heelflip Underflip). Returning tpl-token-5 (entity 58150) requires actual airborne native Airwalk. Both use physical Jak/token contact and the existing one-second grace window; remote attacks cannot collect them. Original positions are preserved. Each shows only its trick name within a 25-meter sphere around its token, never button instructions or a ten-second text switch. Other returning tokens and Normal Mode retain their event behavior. No new actors, type/save fields or shared physics changes.

Returning-hint revision verification: all 1175 GOAL targets compiled successfully; scoped git diff --check passed. Regression coverage includes contact debouncing, the two-miss threshold and the five-second boundary; obsolete ten-second grind-hint assertions were removed. No fixture or gameplay tests were executed. Runtime tests remain: re-entry timing, token 4 Kickspin collection, token 5 Airwalk collection, name-only prompt proximity/layout, save/reload and Normal Mode isolation.

Latest returning-token mechanics: tpl-token-4 (58149) now requires actual Airwalk followed by at least 270 degrees of native R1 spin in the same jump, with the name-only prompt Airwalk + Late 360 Air. Native spin initialization arms the combo only after Airwalk; rotation alone, Airwalk alone, or 269 degrees do not qualify. Reaching the threshold refreshes the one-second airborne pickup window. Both rotation directions count. Landing/death/init clear its transient armed/timing state.

tpl-token-5 (58150) now requires native Noseflip, displayed as Nollie Impossible with no buttons. Within its existing 25-meter name-prompt area only, a separate two-base-frame proximity lease enables the existing Noseflip selection override so high-altitude up input does not select Nosegrab. The override expires on leaving/collection, does not retain a streamed process pointer, and preserves normal selection elsewhere.

tpl-token-6 (58151) is now FS Boardslide + Lazy Air Out: left-facing rail grind, X rail jump, then actual Backgrab (L2 + down). Kickspin no longer qualifies. Its hint is: Center the board 90 degrees on the rail while having Jak's torso twisted. Cross, L2 + analog down (degree glyph is rendered natively). The two-failure threshold, five-second-per-entry window, oval dimensions, positions and Normal Mode behavior are unchanged.

Returning-trick revision verification: all 1175 GOAL targets and updated regression fixture compiled successfully; scoped git diff --check passed. No fixture was executed. Gameplay tests remain: Airwalk then 270-degree spin at token 4, nearby-only Noseflip selection and collection at token 5, rail-jump Backgrab at token 6, revised hint glyphs, two-miss/five-second behavior, save/reload and Normal Mode isolation.

Hero returning token 7 (tpl-token-7, entity 58152) moved to (3839.29, 79.30, 4556.19) meters. It requires actual native airborne Kickspin, named Backfoot Heelflip Underflip, with the existing one-second recent-animation/physical-contact gate. A nearby name-only prompt is used; Normal Mode position/collection are unchanged.

Hero returning token 2 (tpl-token-2, entity 58147) moved to (3954.48, 80.53, 4639.68) meters. Sequence stages: actual Method Cross -> native R1 spin reaching at least 180 degrees before rail entry -> jakb-board-ride-turn-front-ja rail grind (50/50) -> native X rail jump from that front-facing animation -> actual backward-flip animation. Forward flips, wrong grind orientation, walk-offs and skipping previous stages do not qualify. Non-rail ground contact, death and manager init reset the sequence; rail contact preserves it. Qualifying Backflip refreshes the one-second airborne physical-collection window. The resident bridge retains no streamed pointers and adds no processes/type/save fields. Native physics and Normal Mode are unchanged.

Token 2 name: No-Foot Air + Late 180 Air to 50/50 + Backflip Out. Within a 25-meter sphere of its new position, two distinct missed physical passes enable this per-entry hint cycle: seven seconds of Cross, L2 + analog right, Release L2, R1. Square, R1 + analog down; then three seconds of Board must be parallel to the rail; then hidden until exit/re-entry. The second failure inside the region starts a fresh cycle immediately. Contact debounce uses a four-meter exit zone; miss count caps at two and resets on token birth. Hints stop on collection. Token 5's overlapping name is suppressed while the player is in the uncollected token 2 hint region, without suppressing token 5 collection or its Noseflip-selection proximity lease.

Token 2/7 verification: all 1175 GOAL targets and expanded regression fixture compiled successfully; scoped git diff --check passed. Fixture execution and in-game testing remain pending: both relocated pickup/collision positions; token 7 Kickspin; ordered Method Cross/180/front-rail/backflip at token 2; wrong-orientation rejection; seven-second controls plus three-second advice and re-entry; prompt overlap; save/reload and Normal Mode isolation.

Token 7 height increased three meters to (3839.29, 79.30, 4556.19). Token 2's post-two-failure controls/advice trigger now uses a 50-meter X/Z radius with the previous 25-meter maximum vertical offset retained. The initial name keeps its original 25-meter sphere. Hint timing and re-entry remain seven seconds of controls then three seconds of advice. Nearby token 5's label is suppressed only while token 2 actually has a visible prompt, allowing its name to return when the expanded hint times out. No pickup, sequence, other-token radius or Normal Mode changes.

Token 7 height/Token 2 range verification: all 1175 GOAL targets and expanded regression fixture compiled successfully; scoped git diff --check passed. No fixture was executed. In-game height, fifty-meter horizontal hint boundary and unchanged seven-plus-three-second timing remain to be verified.

Hero token 6 fall retry: entering the active boardslide oval arms this segment. A real downward airborne fall to at least ten meters below the live token-6 root height, outside a four-meter horizontal safe area around the retry destination, latches Press R3 to retry. It remains usable after landing below the cutoff, clears if Jak climbs above it, and does not activate during rail contact, pause, cutscenes, menus, death or teleporting. R3 uses pressed-edge input and native change-state/move-to-point calls to return Jak to (4005.11, 76.14, 4477.97), preserving board mode while clearing velocity and transient trick proof. Collected tokens and missed-pass tally are preserved. No extra processes, task resets or save/type fields. Retry disappears with token 6's collection, and Normal Mode/other segments do not call it. The local safe area also prevents immediate rearming at the retry destination. In-game teleport and input behavior still require testing.

Token 6 retry verification: all 1175 GOAL targets and updated regression fixture compiled successfully; scoped git diff --check passed. Fixture execution and in-game tests remain pending: exact ten-meter fall cutoff, prompt after landing, R3 pressed-edge warp, board/collision state and velocity reset, retry-location rearm protection, collection disabling retry, and Normal Mode isolation.

Token 6 missing-retry correction: retained the ten-meter threshold but removed additional descending-velocity, airborne and destination-distance requirements from activation. Once armed by the boardslide oval or actual rail grind, the height condition alone makes retry available, including after landing. Alive/gameplay/menu gates and Hero Mode/uncollected-token scope remain. Token 6's native Y is approximately 81.9785 m, so the cutoff is approximately 71.9785 m; retry destination Y76.14 is above that cutoff and needs no extra exclusion radius. One-shot [token6-retry] lines report first availability and each actual R3 retry, without logging physics frames. The user's reported below-cutoff position was confirmed, but no runtime capture established which guard rejected their exact attempt.

Retry-gate correction verification: all 1175 GOAL targets compiled successfully; scoped git diff --check passed. The user's exact failed runtime path was not reproduced. In-game confirmation is needed for availability after landing below the ten-meter cutoff and R3 teleport; diagnostic output is limited to transitions and actual retry presses.


## Camera preview rollback

The post-Method camera preview has been removed following a reported crash when entering the Temple mission. All preview globals, manager initialization/update/exit/deactivation hooks, and the Method pickup trigger were removed. The established token tutorial remains intact. The exact native failure site has not been captured; successful compilation alone does not establish runtime stability.


## Token 2 retry

Hero Mode returning Token 2 now reuses the Token 6 retry pattern with separate availability/arming state. Entering its prompt area or starting its trick sequence arms retry. Falling at least 10 meters below Token 2 (Y 70.53 or lower) displays the native R3 retry prompt. Pressing R3 returns Jak to (3855.38, 76.25, 4622.20), clears movement and incomplete trick proof, and preserves collected tokens and failed-pass counts. Death/teleport clears availability; token birth resets arming. Retry is only updated while the uncollected token is active, and ignores paused/movie/menu input. Runtime testing remains required.


## Native tutorial camera preview replacement

Final introductory Method token collection (role 11 / entity 58153) queues a Hero Mode-only preview. The existing training manager idle coroutine uses the native process-grab?/process-release? flow and owner-scoped camera settings, as the tutorial completion sequence already does. The native camera master selects cam-really-fixed; a bounded wait checks its state before applying the supplied native-unit transform: position (16184933.0, 250472.6093, 18167784.0), rotation columns (0.0043, 0, 0.9999), (-0.0159, 0.9998, 0), (-0.9998, -0.0159, 0.0043), FOV 63.9999 degrees. The view has a half-second transition followed by a two-second hold. Removing the manager-owned settings restores the normal camera, and the native release restores player control. Grabbed-state ground settling remains native behavior; world simulation is not globally paused.

No explicit camera process spawning, handle arrays, new process types/fields, or custom deactivation methods were added. Initialization resets three scalar flags without accessing the player or camera, so restoring completed-token save flags does not replay the preview. State exit removes owned preview settings and releases its player grab; native task completion waits until the preview finishes. Token 2 and Token 6 retries are preserved.

Verification: full GOAL build and scoped git diff --check. Runtime tests still required: mission entry, final Method pickup, requested framing, return to jetboard controls, pause/exit interruption, and loading a save after the token was collected. Compilation does not establish runtime stability.


The fixed-camera preview displays "Go near the wall icons to seek wisdom" using the existing encoded HUD text path. The message is enabled only once the requested view is ready, and cleared on preview cleanup or manager initialization. It uses a centered, shadowed 440-unit text area for 4:3-safe presentation. Runtime visual confirmation remains required.


## Returning Token 5: Air Shuvit

Hero Mode Token 5 (entity 58150) now requires the native airborne board spin / Air Shuvit, using the existing one-second recent-trick window and actual player-contact validation. Its nearby label is only "Air Shuvit", with no button instructions. This token no longer refreshes the former Noseflip input override. Introductory Nollie Impossible and all other token requirements are unchanged. Compilation and whitespace checks do not replace an in-game collection test.


## Retry prerequisite update

Token 6 retry now unlocks only after collecting native Token 5; Token 2 retry unlocks only after collecting native Token 7. The native entity dead/collected flags are checked each update, preserving unlocks after save/load without extra save fields. Entering a hint area or starting a trick no longer unlocks retry. The existing 10-meter-below-target-token height condition, R3 controls, destinations, and collection requirements remain unchanged. Runtime confirmation remains required.


## Airwalk wall instruction trigger

Hero Mode-only, centered at (3902.80, 42.63, 4517.56): a 10-by-10-meter axis-aligned X/Z square (5-meter half-width) with 3-meter vertical tolerance displays the existing native-glyph Airwalk controls: Cross, L2 + left stick up. It unlocks after the final Method camera preview completes, hides during the preview/pause/movie/menu/death/teleport/grab, and disappears on leaving the square. It uses the existing training manager update, including its post-training display-text state; no new actors or collision are added. Reloading a save with the Method token collected restores the guidance unlock without replaying the camera or adding save fields. Runtime location, glyph, and timing checks remain required.


## Token 6 retry: pass-before-drop requirement

All three conditions are now required both to display retry and to use it: Token 5 collected, Jak has passed Token 6, and Jak is at least 10 meters below Token 6. A pass is detected within 4 meters horizontally and 10 meters vertically of Token 6, on the far side of the plane perpendicular to the direction from the retry rail start toward the token. No successful trick or physical token contact is required. The pass flag resets after retry, death/teleport, loss of the prerequisite, or token birth; save/load requires a new pass. Token 2 retry and both return positions are unchanged. Runtime testing remains required.


## Retry camera teleport

Token 6 and Token 2 retries now match the native jetboard endless-fall recovery sequence: after moving Jak and clearing velocity, copy control trans into control camera-pos, then send the camera master its native teleport event. That event resets target tracking and forwards teleport to the active camera slave and combiner, allowing immediate follow recalculation at the destination. No camera processes, fixed views, handles, or custom collision bypasses are added. Unlocks, pass/drop checks, trick resets, destinations, and the Method preview remain unchanged. Runtime testing is still needed to verify recovery from the reported camera collision.


## Repeat Token 6 retry correction

R3 retry no longer clears the validated Token 6 pass flag. Once Jak has genuinely passed Token 6 after collecting Token 5, later failed attempts can show retry again whenever Jak is at least 10 meters below the token, even if the latest attempt fell short of the narrow pass area. Returning to the start still clears availability immediately; height keeps the prompt hidden until another fall. Death/teleport, loss of the prerequisite, and token birth still clear the pass flag. Token collection stops its retry update. Camera teleport and Token 2 behavior are preserved. Runtime verification of multiple consecutive retries is required.


## Seven additional Hero Temple orbs

Appended indices 64..70, preserving the previous 64 IDs: (3905.1372, 78.1620, 4600.0551), (3973.8671, 79.4713, 4602.0083), (3974.4016, 79.4434, 4559.7128), (3974.9853, 81.1489, 4517.4672), (3904.7456, 79.6608, 4517.8041), (3903.4611, 79.6997, 4559.8295), (3954.0161, 76.4691, 4477.9008). Total: 71 Hero Temple orbs. New indices 64..69 use mine-world-orbs-mask bits 58..63; index 70 uses newly named game-items bit 32 (hero-temple-orb-70), which is already stored by the existing uint64 items save tag. Index 63 retains Mine mask bit 57. No game-info field or save-tag layout changes. The Temple manager handle array grows to 71. Static verification confirms 71 spawns and unique in-range orb bit assignments across all regions. In-game collection and save/reload remain unverified.


## Lazy Air wall instruction box

Added a Hero Mode-only 20-by-20-meter X/Z box centered at (3911.21, 45.04, 4476.20), with 10-meter half-width and 3-meter vertical tolerance. It displays "Lazy Air: Cross, L2 + left stick down" with native encoded glyphs, using the same training-manager HUD path and post-Method-preview unlock as the Airwalk wall prompt. It hides outside the box or during pause/menu/movie/death/teleport/grab. No collision actors or new processes are used. In-game placement and text validation remain required.


## 50/50 wall instruction box

Added a Hero Mode-only 20-by-20-meter X/Z box centered at (3908.75, 44.72, 4435.53), with 10-meter half-width and 3-meter vertical tolerance. The post-Method-preview guidance displays "50/50: [native Square glyph] with the board parallel to the rail" using the existing encoded HUD path. Pause/menu/movie/death/teleport/grab suppress the message. No collection rules, camera behavior, or rail physics change. In-game placement and glyph rendering remain unverified.


The rail-wall box at (3908.75, 44.72, 4435.53) now displays "FS Boardslide: [native Square glyph] with the board perpendicular to the rail & Jak's upper body twisted toward the direction of travel". Its text area height is increased to 120 for the longer explanation. Trigger dimensions, unlock, and rail physics are unchanged.


## Token 6 name-only prompt

The Token 6 oval prompt now always displays only "FS Boardslide + Lazy Air Out" while inside its area (unless the separate R3 retry prompt is showing). Failure counts no longer replace it with positioning advice/buttons or hide the name after a five-second failure-hint window. Collection, retry conditions, camera reset, and the separate FS Boardslide wall instruction box are unchanged. In-game text verification remains required.


## Wall instruction box sizes

All three wall instruction boxes (Airwalk, Lazy Air, FS Boardslide) are now 15-by-15 meters on X/Z, using 7.5-meter half-widths. Their original centers, 3-meter vertical tolerances, text, Hero Mode/post-preview unlock, and visibility rules are unchanged. Oval token hint areas and retry pass areas are unchanged. In-game boundary verification remains required.


FS Boardslide wall wording shortened to: "FS Boardslide: [native Square glyph] with the board perpendicular to the rail and Jak's torso twisted". The 15-by-15-meter trigger and all gameplay behavior are unchanged.


## Retry text priority in wall boxes

Token 6 and Token 2 R3 retry text is hidden while Jak is inside any unlocked Airwalk, Lazy Air, or FS Boardslide hint box. The occupancy test uses each box's current X/Z half-width and vertical tolerance. Only text rendering is suppressed: R3 input, retry availability, and teleport behavior are preserved. The retry text returns outside the boxes when its normal conditions hold. In-game overlap verification remains required.


## No-Foot Air wall instruction box

Added a Hero Mode-only 15-by-15-meter X/Z box at (3975.22, 44.07, 4600.45), with 7.5-meter half-width and 3-meter vertical tolerance. It shows "No-Foot Air: Cross, L2 + left stick right" using native encoded glyphs. It uses the same post-Method-preview unlock and visibility rules as the other boxes and is included in retry-text suppression (R3 remains functional). No trick conditions, collection rules, or physics changed. Runtime placement and glyph checks remain required.


## Air rotation wall instruction box

Added a Hero Mode-only 15-by-15-meter X/Z box at (3907.86, 44.54, 4598.77), with 7.5-meter half-width and 3-meter vertical tolerance. Text: "Air: Cross, R1 + analog stick right or left. Match degrees with the board and Jak's rotation", using native Cross/R1/directional stick glyphs. It shares the post-Method-preview unlock and visibility guards, suppresses retry text while inside, and uses a 120-unit text height for wrapping. No trick or gameplay rules change. Runtime placement and glyph/layout validation remain required.


## Separate 50/50 wall instruction box

Added a Hero Mode-only 15-by-15-meter X/Z box at (3975.09, 44.61, 4681.88), with 7.5-meter half-width and 3-meter vertical tolerance. It shows "50/50: [native Square glyph] with the board parallel to the rail". The separate FS Boardslide box remains unchanged. It shares the post-Method-preview unlock, visibility guards, and retry-text hiding rules. Runtime placement and glyph checks remain required.


## Backflip wall instruction box

Added a Hero Mode-only 15-by-15-meter X/Z box centered at (3907.79, 44.42, 4679.32), with 7.5-meter half-width and 3-meter vertical tolerance. It displays "Backflip: Cross, R1 + analog stick down" using native glyphs. It shares the other wall boxes' post-Method-preview unlock and visibility rules and suppresses retry text while inside. Trick and collection rules are unchanged. Runtime placement and glyph checks remain required.


The Air wall prompt now uses the built-in <PAD_ANALOG_LEFT_RIGHT> composite glyph, verified in font_db_jak3.cpp, replacing the separate right/left stick icons and literal "or". Remaining wording, trigger, and gameplay are unchanged. In-game glyph/layout confirmation remains required.


## Trick terminology wall box

Added a Hero Mode-only 15-by-15-meter X/Z box at (3976.45, 44.30, 4477.62), with 7.5-meter half-width and 3-meter vertical tolerance. It displays the requested wording: Late Presuffix: A delayed midair trick after a previous trick. Out Suffix: A trick "out" of a grind. It uses the established encoded HUD text path with a 140-unit wrapping area, post-Method-preview unlock, visibility guards, and retry-text suppression. No trick or collection behavior changes. Runtime placement and text layout remain unverified.


Terminology box corrected to "Late Prefix". "Late Prefix" and "Out Suffix" now use native inline yellow (~5L), followed by white (~1L) for each explanation. Trigger geometry and behavior are unchanged. Runtime color/layout verification remains required.
