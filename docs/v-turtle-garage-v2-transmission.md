# Garage V2 transmission tuning

The fifth Garage V2 category is TRANSMISSION. It uses the existing table,
controller glyphs, navigation, Apply, Cancel and Restore Defaults actions.
Square retains Information behavior for the previously supported suspension
parameters; no transmission information pages or new shortcuts are added.

| Setting | Stock | Range | Step |
| --- | ---: | ---: | ---: |
| Final Drive | 9.000 | 7.000–11.000 | 0.025 |
| 1st Gear | 3.375 | 2.750–4.000 | 0.025 |
| 2nd Gear | 2.250 | 1.750–2.750 | 0.025 |
| 3rd Gear | 1.500 | 1.200–1.800 | 0.025 |
| 4th Gear | 1.000 | 0.800–1.200 | 0.025 |
| Upshift RPM | 4500 | 3500–5800 RPM | 100 RPM |
| Downshift RPM | 2500 | 1750–3250 RPM | 50 RPM |
| Shift Response | 100% | 50–200% | 10% |

Stock values were verified in `*v-turtle-constants*` in `wcar.gc`. Edits affect
only the selected value and are constrained to leave at least 0.025 between
adjacent forward gears, preventing equal or inverted ratios where the ranges
overlap. Ratios are displayed to three decimals; RPM and response use whole
numbers with units. Defaults update the current page's draft and still require
Apply. The Transmission table uses 20-pixel rows to fit all eight settings above
the existing action area; other categories keep their previous row spacing.

## Automatic shift behavior

The current stock source specifies upshift 4500 RPM and downshift 2500 RPM.
The new applied profile feeds the real automatic selection conditions in
`wvehicle-method-162`, its automatic top-gear turbo clutch safeguard, and the
automatic downshift HUD marker. All helpers return stock values whenever any
existing manual-gears mode is active. Hero manual controls and clutch timing
therefore remain unchanged.

The gearbox has a mechanical shift sequence: state 1 opens the clutch, state 2
holds a clocked dwell while selecting the next gear, and state 3 re-engages
the clutch. Shift Response changes the automatic state-2 dwell to
`max(1, integer(stock-delay * 100 / response))` native clock ticks. At 100% it
preserves the original delay and its existing clutch-level/mismatch logic.
Higher percentages shorten this dwell; they do not change the clutch bite
curve, manual shift delay, engine power or torque. Timing is tick-quantized,
so the percentage is not an exact multiplier of the entire shift duration.

Draft thresholds retain at least a 500-RPM gap. Because tuning individual
ratios can create wide gear gaps, an automatic downshift also predicts the
lower gear's road RPM and waits until it is below 95% of the upshift threshold.
This prevents immediately reversing that downshift. At stock ratios and
thresholds this guard does not change the stock downshift decisions.
Choose upshift RPM below the configured engine rev limiter if automatic
upshifts are desired; engine tuning and limiter settings are not overwritten.

## Differential investigation: LSD controls deferred

The V-Turtle has two driven rear wheels (`vwf0` on rear wheel-info). The
existing drivetrain assigns equal engine torque and uses one common
`wheel-rev`/`wheel-inertia` state. In `vehicle-method-97`, driven contact torques
are summed, that common speed is integrated, and each driven wheel's `rev`
is overwritten as `wheel-rev * drive-diff`. Only non-driven wheels integrate
their angular speeds independently. `drive-diff` is recalculated from steering
geometry in `vehicle-method-93`; it is a kinematic turning correction, not
a clutch-pack or torque-sensitive differential. The V-Toad's existing locked
4WD path merely forces these factors to one and is not a reusable LSD model.

There is no independent left/right driven-wheel momentum or torque-conserving
locking constraint to which acceleration lock, deceleration lock and preload
can safely be attached. Adding a grip multiplier or adjusting `drive-diff`
would not meet the requested LSD behavior. No LSD controls or force changes
were added.

A proper implementation needs, in an isolated V-Turtle drivetrain path:

1. Independently integrated left/right driven-wheel angular speeds and inertias,
   retaining contact, brake and rolling-resistance reaction torques.
2. A carrier-speed/clutch interface that reflects both wheels' torque and
   inertia back into the existing engine and gearbox without double counting.
3. Equal-and-opposite coupling torques opposing wheel-speed difference, bounded
   by acceleration/deceleration ramp torque plus preload. Coupling must dissipate
   energy, conserve total drive torque and not reverse the speed difference in
   one step. Steering must allow natural inside/outside speed differences.
4. Explicit airborne-wheel, split-friction-surface, coast, reverse and time-step
   tests before exposing lock/preload settings.

## Gear indexing and Hero Mode

Stock array index 0 is reverse (-3.375); indices 1–4 are the four forward
gears. The stock gear count is 5, including reverse. No neutral entry or zero
ratio is introduced. Existing clutch disengagement and shift logic are unchanged.

Hero Mode's existing effective count remains 7 for the V-Turtle: reverse and
six forward gears. Fifth and sixth retain their original spacing relative to
fourth: `fifth = fourth * 0.800`, `sixth = fourth * 0.670`. At stock fourth
(1.000), they remain 0.800 and 0.670. This preserves a descending progression
when fourth is tuned. No extra gears or reverse-ratio setting are exposed.
Final drive applies to reverse too, as it does in the existing drivetrain.

## Drivetrain connections

- `v-turtle-garage-gear-ratio` wraps the existing effective-ratio selection.
  The original stock, Hero and other-vehicle ratio paths remain intact.
- `v-turtle-tuning-final-drive` now reads the named V2 applied profile for a
  player-driven V-Turtle. It does not consult the legacy indexed tuning menu.
- `wvehicle-method-162` already assigns gear ratio, final drive, total ratio
  and its reciprocal from these paths. Those runtime fields feed reflected
  engine/wheel inertia, clutch loading and engine-to-wheel torque in
  `wvehicle-method-163` and `vehicle-method-97`.
- `tough-puppy-road-rpm` now reads the same tuned final drive, keeping its
  road-speed RPM estimate consistent with the physical drivetrain for manual
  clutch/rev matching, stall protection and the RPM HUD.

No acceleration multiplier, maximum-speed multiplier, RPM limit, manual shift
rule, clutch bite rule or engine-stall rule is added or changed. Higher total
ratios multiply torque and road-speed RPM; speed at a given engine RPM is
inversely proportional to total ratio. Existing vehicle speed limits still apply.

Profiles are independent named GAME objects. Only the player-driving V-Turtle
uses them; shared static transmission records, NPCs and other vehicles remain
unchanged. Draft changes do not affect physics. Reopening after Cancel copies
applied settings back to draft. Applied values remain through session respawns
and level reloads; no disk-save extension is added.

## Verification and runtime checklist

The full GOAL build and source review must be distinguished from driving tests.
In-game validation remains required for:

1. Stock settings in Normal and Hero Mode, including reverse and all gears.
2. Final drive at 7 and 11: compare engine RPM at the same road speed, launch
   response, and road speed at the same RPM below the existing speed limit.
3. Each forward ratio separately: compare pull and RPM in that gear only.
4. Tune fourth at both limits; shift through Hero fifth and sixth and confirm
   progressively lower road RPM and no invalid ratio or extra gear.
5. Automatic shifts, manual up/down shifts, clutch disengagement, rev matching,
   handbrake clutch protection and engine stalling/restart.
6. Draft edits, Cancel, defaults plus Apply, and respawn/session retention.
7. Other vehicles/NPCs and existing suspension, engine, brake, tire, wheel
   alignment visuals, abilities, weapons and Information panels.
8. Automatic threshold changes at stock and extreme gear ratios; confirm no
   immediate upshift/downshift loop. Compare 50%, 100% and 200% Shift Response
   during the clutch-open dwell, and confirm manual shift timing is unchanged.
