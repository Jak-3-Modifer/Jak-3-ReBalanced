# Garage V2 revised presets

The definitive selectable lineup is OFF-ROAD, SPORT, TOUGE, TOP SPEED, CUSTOM.
Touge and Top Speed replace the old third and fourth built-ins; Drift and Race
are not retained as extra options. No physics hook, torque constant, tuning
range, manual/clutch behavior or speed limit is changed by this revision.

## Representable values

The preset definitions use the current menu's nominal step grid, anchored at
each parameter's lower bound. Targets within bounds are rounded to the nearest
step; exact half-step ties choose the higher step. Out-of-range targets use the
nearest supported endpoint. No live tuning ranges are expanded. In particular,
engine inertia uses 512-unit steps, powerband width 250 RPM, engine drag 0.02,
and spring/compression coefficients 0.05. Stock defaults and saved Custom
remain exactly as before; they are not quantized by this update.

All differences from the requested values are listed below. All other explicit
targets are unchanged.

| Preset | Parameter | Requested | Implemented |
| --- | --- | ---: | ---: |
| OFF-ROAD | suspension.front-spring | 0.54 | 0.55 |
| OFF-ROAD | suspension.rear-spring | 0.63 | 0.65 |
| OFF-ROAD | suspension.front-compression-damping | 0.32 | 0.30 |
| OFF-ROAD | engine.powerband-width | 4400.0 | 4500 |
| OFF-ROAD | engine.inertia | 8500.0 | 8704 |
| SPORT | suspension.front-spring | 0.69 | 0.70 |
| SPORT | suspension.rear-spring | 0.77 | 0.75 |
| SPORT | suspension.front-compression-damping | 0.43 | 0.45 |
| SPORT | suspension.rear-compression-damping | 0.42 | 0.40 |
| SPORT | engine.powerband-width | 3800.0 | 3750 |
| SPORT | engine.inertia | 7400.0 | 7168 |
| SPORT | engine.drag | 0.19 | 0.20 |
| TOUGE | suspension.front-spring | 0.72 | 0.70 |
| TOUGE | suspension.rear-spring | 0.79 | 0.80 |
| TOUGE | suspension.front-compression-damping | 0.46 | 0.45 |
| TOUGE | suspension.rear-compression-damping | 0.44 | 0.45 |
| TOUGE | engine.powerband-width | 3800.0 | 3750 |
| TOUGE | engine.inertia | 7200.0 | 7168 |
| TOUGE | engine.drag | 0.19 | 0.20 |
| TOUGE | automatic.downshift-rpm | 3400.0 | 3250 |
| TOP SPEED | suspension.rear-spring | 0.77 | 0.75 |
| TOP SPEED | suspension.rear-compression-damping | 0.44 | 0.45 |
| TOP SPEED | engine.powerband-width | 4200.0 | 4250 |
| TOP SPEED | engine.inertia | 7000.0 | 7168 |
| TOP SPEED | engine.drag | 0.17 | 0.18 |
| TOP SPEED | automatic.upshift-rpm | 6400.0 | 5800 |
| TOP SPEED | automatic.downshift-rpm | 3700.0 | 3250 |

Unspecified settings retain verified stock values: rebound damping 0.0, ride
preload 0.0 m, throttle response 8.0/s, pedal curve 1 (Linear), and automatic
shift response 100%. Maximum engine torque remains the existing 83886080.0
in `*v-turtle-constants*`; it is not multiplied by any preset. ABS levels are
Low=1, Medium=2, High=3. Front/rear brake torque and handbrake values are the
existing percentages of stock, not absolute torque units. No LSD values are
stored or exposed because that simulation is still unimplemented.

Alignment uses degrees: negative camber leans inward, positive toe is toe-in,
and toe values are per wheel (not the total axle angle). Existing tire force
approximations and visual alignment continue to read only applied profiles.

## Speed-limit investigation

The V-Turtle retains `max-xz-speed (meters 30)` and `speed-limiting-drag 1.0`.
In the current source, the former is used by `vehicle-method-94` to normalize
camera speed/FOV. The active V-Turtle physics uses `wvehicle.apply-gravity!`
and `vehicle-method-97`; it does not apply the `max-xz-speed`/speed-limiting-drag
force found in `hvehicle-physics.gc`. Hvehicle is the separate factory-car
physics path. The configured 30 m/s value therefore does not establish an
active hard speed ceiling in the inspected V-Turtle path.

The live V-Turtle still has quadratic body drag (`drag-force-factor 0.35`),
pressure-dependent rolling resistance (stock factor 0.08), its existing engine
power/drag curve and rev limiter, clutch loading, and a driven-wheel angular
speed clamp of +/-125.6637 radians/s. Taller gearing lowers engine RPM at a
specified speed; it does not guarantee the engine can overcome drag and reach
its theoretical redline speed. No speed-limit bypass, hidden thrust multiplier
or automatic steering-response change is introduced.

A measured speed ceiling would require an in-game comparison of road speed,
engine RPM, wheel speed, gear and drag under identical conditions. If a limiter
is confirmed there, a separate reviewed change should add a player-V-Turtle-only
limit/drag accessor at that actual enforcement site, with a stock default and
explicit enablement. No such change is part of these presets.

## Custom, identities and activation

Custom remains independent session storage. Choosing a built-in copies only
into Draft. Apply uses the existing six-system copy/application path. Cancel
restores Draft from Applied. Save Custom copies only Applied values and asks
for confirmation before replacing an existing slot. Previewing built-ins never
writes the Custom slot; manual edits are marked MODIFIED.

No preset IDs or Custom data are currently serialized to disk, so no disk-save
migration is needed. IDs 0/1/2/3/4 now identify Off-road/Sport/Touge/Top Speed/Custom.
On garage entry the existing full-profile comparison checks the active ID
against its definition. An older applied setup that differs from a revised
preset is marked MODIFIED; it is not silently relabeled or reapplied. Saved
Custom data is never passed through preset quantization or replacement.

## Verification

Source/data checks and the GOAL build are separate from driving validation.
Test preset preview/Cancel, Apply, Custom overwrite confirmation, Custom return
after each built-in, Modified status, respawn retention, both aspect ratios,
Normal/automatic and Hero/manual behavior. Compare driving feel and actual
Top Speed performance in-game; these are not established by compilation.
