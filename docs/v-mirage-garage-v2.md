# V-Mirage Garage V2

The Mirage's existing Hero Mode garage bay now has a **Tuning** item below
Weapons, Abilities and Defense. Use its existing on-foot X interaction at
2220.53, 32.52, 204.41, then select Tuning. The trigger and equipment behavior
remain unchanged.

The copy provides Suspension, Engine, Brakes, Tires, Transmission and Custom.
It retains the working V2 table, numeric formatting, controller glyphs,
Apply/Cancel/defaults, and the three existing suspension Information panels.
It does not include the Turtle's Off-road, Sport, Touge or Top Speed presets.
The Mirage PRESETS page appends RALLY, ASSISTED DRIVING, STABILITY and PLAYFUL
after its four existing Custom actions. No previously implemented Mirage Sport/Race entries
were present to preserve or replace.

## Mirage driving presets

Rally targets high-speed desert performance using the Mirage's own suspension,
engine, tires, brakes and gearing. Assisted Driving uses a broader/lower-RPM
torque curve, higher engine inertia, smoother throttle, taller gearing, rear
toe-in and High ABS for more predictable handling. Both keep the original
10.0 mass, 218103800.0 maximum engine torque and 7500 RPM limit. No speed,
engine-power or traction multiplier is added. Actual handling remains subject
to in-game testing, including the existing simplified tire physics.

The following targets were mapped to the nearest current nominal menu step
or supported endpoint; half-step ties choose the higher step. All other
requested supported values are stored unchanged. No ranges were expanded.

| Preset | Parameter | Requested | Implemented |
| --- | --- | ---: | ---: |
| Rally | Front spring | 0.570 | 0.550 |
| Rally | Rear spring | 0.475 | 0.500 |
| Rally | Front compression | 0.270 | 0.250 |
| Rally | Rear compression | 0.270 | 0.250 |
| Rally | Powerband width | 4300 RPM | 4250 RPM |
| Rally | Engine inertia | 15500 | 15360 |
| Rally | Downshift | 3300 RPM | 3250 RPM |
| Assisted Driving | Rear compression | 0.330 | 0.350 |
| Assisted Driving | Engine inertia | 17500 | 17408 |
| Assisted Driving | Throttle response | 6.4/s (80% of active stock 8/s) | 6.5/s (81.25%) |

Unspecified rebound, ride preload, pedal curve and shift response stay at
0.0, 0.0 m, Linear and 100%. Brake torque and handbrake figures remain percent
of stock. Camber entries use the existing **offset** degrees, preserving the
stock wheel orientation plus the configured offset. Toe is per wheel;
positive means toe-in. Mirage Final Drive remains within 10.000–15.000.

Genuine configurable ABS is available: Rally uses Low (1), Assisted Driving
uses High (3). Native speed-sensitive steering/Ackermann geometry exists and
is preserved, but it is not a separately configurable electronic assistance
mode. TCS, ESC and genuine LSD locking/preload are not implemented; their
requested entries are omitted rather than emulated with a grip multiplier.
They require separate simulation work.

IDs append as Rally=5, Assisted Driving=6, Stability=7 and Playful=8; Custom remains 4,
Stock=-2 and Modified=-1. There are no disk-serialized preset IDs to migrate. Selecting a
new preset copies only to Draft. Existing Apply, Cancel, Custom overwrite
confirmation and the single explicit Custom writer are retained. Navigating
or loading these presets never overwrites Custom or changes the vehicle.

## Independent storage and stock handling

The Mirage has independent Applied, Draft, Stock and saved Custom objects in
GAME. All six component types are reused from V2; no tuning values are shared
with the Turtle. All four banks start with the same Mirage-specific defaults:

| System | Verified defaults |
| --- | --- |
| Springs | Front 0.6, rear 0.5 |
| Compression damping | Front/rear 0.3 |
| Rebound / ride preload | 0.0 / 0.0 m added, preserving native behavior |
| Engine | 7500 max RPM, 900 idle, 3800 peak torque RPM, 4100 RPM powerband |
| Engine inertia / drag | 16384 / 0.2 |
| Throttle response | 8/s, matching the active control code's stock fallback |
| Brakes | Approximately 57.692307% front force bias; 100% torque per axle |
| Pedal / ABS / handbrake | Linear / Off / 100% |
| Tires | 32 PSI reference pressure, zero camber/toe offsets |
| Transmission | 12.5 final drive; 3.375 / 2.25 / 1.5 / 1.0 forward gears |
| Automatic | 5500 upshift RPM, 3200 downshift RPM, 100% response |

The pressure reference is neutral rather than a recovered stock PSI value.
Camber values are offsets: the Mirage's original wheel-info camber and
suspension-arm rotation are retained at zero tuning offset. Its actual engine
torque, driven axle, grip coefficients, abilities, weapons, camera and speed
settings are not overwritten. `wcar.gc` is unchanged.

Mirage V2 physics starts disabled. Opening the menu and changing Draft do not
enable it. Apply compares the resulting profile against Mirage Stock and
enables tuning only if values differ. Engine idle compensation and V2 brake/ABS
processing are separately gated by changes in those groups. Applying complete
stock defaults disables the overrides; native idle compensation is restored.

The existing V2 physics functions select the applied bank from the receiver's
vehicle type. The Turtle keeps its original activation condition and profile.
Mirage overrides additionally require its enabled flag and player-driving flag.
NPCs and other cars take their original paths. The Turtle-only legacy steering
and forward-grip helpers retain their original gate; they are not applied to
the Mirage. Brake-controller scratch channels are owner-handle reset when the
active tuned car changes, so ABS pressure does not carry over between cars.

## Tuning and Custom

The copied controls and ranges are retained, except Mirage Final Drive uses
10.000–15.000 to include its unchanged 12.500 stock ratio. Existing Hero Mode
extra gears retain their ratios at stock and their spacing relative to fourth
when fourth is tuned. Reverse gearing and gear counts are unchanged. Automatic
settings do not override manual shifting or clutch logic. No LSD is added.

Custom supports Activate, Save, Edit and Reload. Save copies Applied values
and requests confirmation before overwriting an existing slot. Loading and
editing change only Draft until Apply. Custom is independent of the Turtle
and persists through car respawns and level changes within the session.
It is not serialized to disk. No save fields or save version are changed.

## Verification

The full GOAL build passed 1,175 targets. Source/data checks confirmed all four
Mirage banks contain the same 33 stock values, and engine, spring/damping,
final drive, shift thresholds and derived brake bias match current source.
The stock vehicle constants file is unchanged. These checks do not establish
in-game handling or menu stability.

Remaining runtime checks:

1. Drive the unchanged Mirage before entering the menu. Open and Cancel with
   stock values; compare behavior and wheel pose.
2. Apply unchanged stock and verify overrides stay disabled. Edit one group
   at a time and compare that subsystem's actual response.
3. Apply complete defaults through Custom and confirm native behavior returns.
4. Save/overwrite/reload Custom, respawn, switch between Mirage and Turtle,
   and confirm both retain their independent settings and Custom slots.
5. Exercise automatic/manual shifting, clutch and stall handling, all Hero
   gears, alignment visuals, equipment pages and level/menu cleanup.
6. Check text layout and selection on every page in 4:3 and 16:9.
7. Preview/Cancel each new preset; Apply and compare sand traction, bumps,
   braking/ABS, turn-in, high-speed stability and throttle response. Switch
   back to saved Custom and verify all 33 values return. Native steering and
   power remain unchanged except for the explicitly configured mechanical values.

## STABILITY: candidate and source diagnosis

STABILITY is appended after Rally and Assisted Driving. Its description is
"Reduced Skidding & Improved Control"; this is a design objective, not a
measured performance claim. Existing preset records and Custom data are unchanged.
The following targets require rounding to the same nominal menu step grid used
by the earlier presets; no tuning ranges are expanded:

| Parameter | Requested | Implemented |
| --- | ---: | ---: |
| Front spring | 0.570 | 0.550 |
| Rear spring | 0.480 | 0.500 |
| Front compression | 0.280 | 0.300 |
| Rear compression | 0.270 | 0.250 |
| Engine inertia | 17500 | 17408 |

All other supported targets are retained. Unspecified throttle response remains
the verified active stock rate of 8/s; it is not copied from Assisted Driving.
Rebound, ride preload, pedal curve and shift response retain their stock values.
Maximum engine torque remains 218103800.0 and maximum RPM remains 7500.
Stock speed settings, yaw forces and steering controls are unchanged. The first
gear's total ratio is 33.0 rather than stock 42.1875, reducing initial wheel torque
multiplication as explicitly requested by the gearing. This is not a power or
speed-cap multiplier.

Source findings identify several interacting skid mechanisms:

- `vehicle-method-92` seeks steering at 8 units/s: from center to full normalized
  input takes approximately 0.125 seconds. Native speed-sensitive wheel-angle
  scaling/Ackermann geometry is present in `vehicle-method-93`, but Garage V2
  has no Mirage steering-response or speed-sensitivity setting to tune. No new
  steering/yaw correction is added for STABILITY.
- Mirage static/dynamic tire friction is 1.3310001/0.86515, with the transition
  driven by combined lateral and longitudinal slip over 2–4 m/s. Both axles
  have side-grip 1.0. Once slip grows, available friction falls by about 35%.
- The driven rear axle has forward-grip 1.5 versus the front's 0.9. Rear engine
  torque and lateral cornering force share the existing friction ellipse, so
  acceleration or wheelspin can reduce remaining lateral force. The engine and
  short stock final drive can therefore interact with abrupt steering rather
  than a single low lateral-grip setting explaining every skid.
- Rear driven wheel speed is kinematically assigned from shared `wheel-rev`
  and steering `drive-diff`; there is no independent-wheel LSD coupling. The
  requested lock/preload fields remain unsupported and omitted.
- The pressure approximation at 30 PSI gives approximately 0.9976 firm-surface
  grip, 1.0161 dirt/sand grip and 1.0667 rolling resistance relative to 32 PSI.
  It also changes effective support compliance. It is not a universal grip
  increase. Camber affects lateral grip/thrust; toe rotates the real contact
  directions. Both also affect the visible wheel pose, using offset degrees
  and per-wheel positive toe-in.
- Existing High ABS acts through per-wheel brake-pressure release. Front bias
  68% and reduced rear brake/handbrake torque may help braking stability, but
  cannot correct power-on oversteer by themselves. ABS is not ESC or TCS.

These are confirmed code paths, not a confirmed dominant in-game cause.
Measured slip/yaw/input correlation is required before attributing the recurring
skid primarily to steering, power, grip, contact loss or braking. No measurable
improvement is claimed from the preset values or compilation alone.

### Opt-in comparison capture

While driving the Mirage with the runtime connected to the GOAL REPL, start a
capture using a short scenario label, then stop it after the maneuver:

```lisp
(v-mirage-stability-test-start! "stock medium-speed steering")
;; Perform the maneuver in-game.
(v-mirage-stability-test-stop!)
```

Apply STABILITY through the garage and repeat using a different label:

```lisp
(v-mirage-stability-test-start! "stability medium-speed steering")
;; Repeat the same maneuver.
(v-mirage-stability-test-stop!)
```

Use PRESETS -> Restore Defaults -> Apply for the stock control. Saved Custom
is preserved. IDs in summaries are Stock=-2 and Stability=7. Stop capture before
changing settings, vehicle or gearbox mode. Start rejects a non-player Mirage;
capture stops if the owner is lost or no longer player-driven.

The disabled-by-default logger samples fresh physics-step data without applying
forces, altering inputs or allocating another process. It prints only start/end
summaries: elapsed time, distance, initial/final/max-observed speed, peak/RMS
body lateral velocity and rear longitudinal slip, peak wheel lateral slip,
peak/RMS native yaw rate, yaw sign reversals, and steering/throttle/brake/speed
at peak rear slip. Wheel-slip metrics include only loaded/contacting wheels.
Reversals use a 0.05 native-unit deadband and 0.25-second debounce; intentional
direction changes count too. These are diagnostic proxies, not a complete
automated oversteer or stability classification. Yaw units are left native
rather than claiming an unverified degrees/s conversion.

Run each of the eight scenarios at least three times for stock and STABILITY,
using the same car condition, route, entry speed, direction, gearbox mode/gear,
surface and steering/throttle/brake sequence. Compare medians and variation:

| Scenario | Main comparisons |
| --- | --- |
| Straight acceleration | Elapsed time, distance, speed gain, rear slip |
| Full throttle from low speed | Rear slip peak/RMS, speed gain, lateral velocity |
| Sudden medium-speed steering | Yaw peak/RMS, lateral slip, reversal count |
| High-speed cornering | Lateral/rear slip, yaw consistency, maintained speed |
| Braking while turning | Speed loss, distance, slip, yaw and existing ABS summaries |
| Sand and dirt corners | Slip/RMS, speed retention, consistency across each surface |
| Recovery from a skid | Time to settle, RMS slip/yaw, unwanted reversals |
| Uneven terrain | Contact-dependent slip, yaw disturbance, speed consistency |

For maximum speed, additionally use a long flat section in both directions and
look for a sustained speed plateau. A single `max-observed` value is not proof
of achievable terminal speed. Record a fixed recovery window for skid tests;
the summary does not automatically detect when recovery ends. Human input and
route variation must be considered when interpreting small differences.

If measurements do not improve, correlate the logged inputs with grip saturation
and inspect steering rate/angle, the static-to-dynamic friction transition,
rear torque demand and contact load before choosing the next change. A genuine
steering tuning control, revised tire model or LSD needs separate review rather
than adding hidden stabilization to make this preset appear successful.


## PLAYFUL

PLAYFUL appends ID 8 and menu selection 7; no earlier preset or Custom entry is
replaced. The existing preview -> Draft -> Apply path and explicit-only Custom
save remain unchanged. The list uses eight 19-pixel rows, with Apply/Cancel/
Defaults still in their separate action area. Controller glyphs and Information
behavior are unchanged.

This candidate targets lively rotation and controlled slides, not maximum
stability or a dedicated drift mode. It uses only the Mirage's existing tuning
hooks. Maximum engine torque remains stock and maximum RPM remains 7500.
No new differential, traction multiplier, speed cap or steering/yaw correction
is introduced. The following values use the nearest supported nominal menu
step or legal endpoint, without expanding ranges:

| Parameter | Requested | Implemented |
| --- | ---: | ---: |
| Front spring | 0.620 | 0.600 |
| Rear spring | 0.560 | 0.550 |
| Front compression | 0.320 | 0.300 |
| Rear compression | 0.330 | 0.350 |
| Powerband width | 4200 RPM | 4250 RPM |
| Engine inertia | 15000 | 14848 |
| Upshift | 6000 RPM | 5800 RPM |
| Downshift | 3400 RPM | 3250 RPM |

All other supported targets are unchanged: 950 idle RPM, 3600 peak-torque RPM,
0.18 engine drag, 32/36 PSI, -1.5/-0.5 degree camber offsets, -0.10/+0.05 degree
toe per wheel, 63% front bias, 105/100% axle brake torque, Low ABS, 115%
handbrake, 13.000 final drive and 3.375/2.400/1.650/1.000 forward gears.
Unspecified rebound, ride preload, throttle response, pedal curve and shift
response retain stock values. LSD locking/preload remains unimplemented and
its requested values are omitted.

Driving character and controllability still require in-game testing. The
existing opt-in capture commands can compare stock or other presets against
PLAYFUL using labels such as "playful corner exit"; summaries identify it as
preset-id 8. Check preview/Cancel, Apply, Custom return, manual/automatic modes,
respawn retention and both aspect ratios as well as actual slide recovery.
