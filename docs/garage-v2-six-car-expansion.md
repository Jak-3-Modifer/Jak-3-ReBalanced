# Garage V2: six-car expansion

## Scope and access

Only V-Snake, V-Fox, V-X-Ride, V-Scorpion, V-Toad and V-Rhino have expansion banks. Marauder, FacCar and Catapult have no expansion menu registration, presets or Custom storage. Existing Turtle/Mirage menus and data remain separate and unchanged.

Drive an included car into Wasdoors and stop below 0.75 m/s, on the ground. Press L3 at the Tune prompt. Existing on-foot weapon/ability loadout menus remain available. This uses the existing Wasdoors manager, without another process; manager teardown closes this menu.

## Storage and controls

Each car owns separate Stock, Applied, Draft, Custom and four built-ins: OFF-ROAD, SPORT, STABILITY, PLAYFUL. Preview loads Draft only; Apply commits; Cancel discards Draft. Restore Defaults changes Draft until Apply. Save Custom copies Applied, with overwrite confirmation. Preset selection never overwrites Custom. Square remains Info for the three existing supported suspension explanations. Native controller glyphs and the established table/footer are reused.

Records live in resident GAME: retained across menu closure, level changes and respawns within the session. There is no tuning save-file serialization. Restarting the game loses profiles and Custom, matching the existing V2 session-storage architecture. No save slots or unrelated progression fields were repurposed.

## Physics

Named values feed existing wheel forces, engine torque/RPM/inertia/drag/throttle, tire contact, brake/ABS, drivetrain and turbo paths. Activation requires the specific bank and player-driving flag. Static constants and NPC handling are untouched. Stock profiles disable expansion overrides; engine and brakes have independent enable flags.

Pressure uses the existing bounded compliance/grip/rolling-drag approximation, not a thermodynamic tire model. Camber/toe are offsets from stock; positive toe means toe-in. Mirrored wheel geometry, steering and suspension travel are preserved. Toad's separate front-wheel renderer receives the same applied offsets.

Automatic thresholds and clocked clutch dwell are adjustable. Manual input, stalling and gear counts remain unchanged. Fox's native Normal Mode fifth is retained and scales with tuned fourth. Hero-generated overdrive retains its existing relative spacing. Scorpion's fourth-ratio control is explicitly Hero-only and does not add a Normal Mode gear. Reverse is untuned. Toad low range retains its existing ratio multiplier.

No LSD sliders were added. Driven-wheel revs derive from a shared wheel-rev and drive-diff factor, rather than independent integrated wheel speeds needed for a torque-conserving LSD. Existing Toad AWD/locked 4WD remains unchanged.

Boost strength/duration use the existing turbo activation hooks. Built-ins retain stock boost. Maximum torque and speed ceilings remain unchanged.

## Verified stock inputs

Read from current wcar.gc, not copied from Turtle/Mirage. Camber values in the menu are offsets.

| Vehicle | Spring F/R | Compression F/R | Max/idle/peak RPM | Inertia / drag | Final drive | Boost / seconds |
|---|---|---|---|---|---|---|
| V-SNAKE | 0.600/0.500 | 0.300/0.300 | 6500/900/3800 | 16384/0.20 | 16.000 | 0.750/2.000 |
| V-FOX | 0.600/0.500 | 0.300/0.300 | 7500/900/3800 | 16384/0.20 | 11.000 | 0.900/2.000 |
| V-X-RIDE | 0.600/0.500 | 0.300/0.300 | 6500/500/3600 | 32768/0.40 | 10.000 | 0.900/2.000 |
| V-SCORPION | 0.400/0.430 | 0.400/0.440 | 6500/500/3400 | 65536/0.40 | 30.000 | 0.500/2.000 |
| V-TOAD | 0.300/0.650 | 0.065/0.120 | 6500/500/3400 | 8192/0.40 | 20.000 | 0.800/2.000 |
| V-RHINO | 0.550/0.550 | 0.300/0.300 | 6500/500/3400 | 65536/0.40 | 28.000 | 4.000/0.250 |

## Adjustment bounds

- Springs: 50-150% of each axle's own stock; compression: 0-200% stock; rebound: 0-2; ride preload: +/-0.10 m.
- PSI: 20-45; camber offsets: -3 to +1 degrees; toe: +/-0.30 degrees.
- Rev limit: 70-120% stock; idle: 75-150%; torque peak: idle+200 through limit-300 RPM; powerband/inertia: 50-200% stock; drag: 0.02-0.80; throttle response: 0.5-16/s.
- Brake bias: 30-80%; axle brake torque: 70-130% stock; handbrake: 50-150%; supported pedal curves and ABS levels reuse existing mechanics.
- Final drive and ratios: 75-125% of each stock value; positive descending ratios enforced. Automatic thresholds: 70-120% stock with at least 500 RPM separation and lower-gear RPM prediction; response: 50-200%.
- Boost strength/duration: 50-150% stock, duration minimum 0.05 s.

Built-ins derive from each car's stock tune. Off-road softens suspension, lowers PSI and shortens gearing. Sport sharpens engine response with moderately firmer suspension. Stability uses rear toe-in, gentler torque delivery and conservative rear braking. Playful uses higher rear PSI, front toe-out and a stronger handbrake. They do not add engine power or tune unsupported differentials.

## Verification

Registered and compiled one car at a time in the requested order. All six stages passed a full `(mi)` build of 1,175 targets. Final Rhino-stage build completed in 36.929 seconds. Source checks compare existing Turtle/Mirage UI/data with the pre-task snapshot, validate the exact six-car allowlist, independent records, preset bounds and shift separation. Compilation is not runtime driving validation.

### Runtime checklist (all six cars, Normal and Hero)

1. Park in Wasdoors, open L3 menu; verify glyphs, alignment, Info and exit.
2. Edit/Cancel and preview every built-in: physics unchanged until Apply.
3. Compare front/rear spring/compression, rebound and preload on identical bumps.
4. Compare engine revving/deceleration, brakes/ABS, tire pressure and wheel alignment.
5. Compare gearing/RPM, manual clutch/stalling, automatic shifts, reverse and Hero overdrive; specifically Fox fifth and Scorpion native gear count.
6. Test tuned turbo strength/duration, then Restore Defaults and Apply.
7. Save Custom, switch built-ins, reload Custom including boost; test overwrite confirmation.
8. Respawn/change levels: retained Applied and Custom. Switch cars: no inherited tune.
9. Check excluded cars/NPCs and recheck existing Turtle/Mirage behavior.

No live controller, driving, respawn or handling comparison tests were performed by the coding agent. Those tests remain outstanding; preset driving quality has not been demonstrated in-game.

| Stage | Full GOAL build | Live driving/controller testing |
|---|---|---|
| V-Snake | Passed | Not performed |
| V-Fox | Passed | Not performed |
| V-X-Ride | Passed | Not performed |
| V-Scorpion | Passed | Not performed |
| V-Toad | Passed | Not performed |
| V-Rhino | Passed | Not performed |

Modified source files for this milestone: engine/game/game-info-h.gc, engine/game/game-info.gc, pc/progress/progress-pc.gc, levels/desert/wvehicle/wvehicle.gc, levels/desert/wvehicle/wcar-toad.gc and levels/wascity/doors/wasdoors-init.gc. Existing wvehicle-physics.gc hooks are reused without changing that file in this milestone.

Scoped `git diff --check` passed. The repository-wide check also reports pre-existing trailing whitespace in .vscode/launch.json (lines 7 and 20), which was left untouched.
