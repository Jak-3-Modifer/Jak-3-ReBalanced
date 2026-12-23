# Garage V2: tires and alignment prototype

The fourth Garage V2 category is Tires. L1/R1 changes category, the D-pad
changes the selected draft value, and the existing Apply, Cancel and Restore
Defaults actions manage the profile. Defaults only change the current page's
draft; Apply is still required. Existing parameter information is unchanged.

| Setting | Range | Step | Default |
| --- | --- | --- | --- |
| Front / rear pressure | 20–45 PSI | 1 PSI | 32 PSI |
| Front / rear camber offset | -3 to +1 degrees | 0.1 degrees | 0 |
| Front / rear toe, per wheel | -0.30 to +0.30 degrees | 0.05 degrees | 0 |

Negative camber means inward lean. Positive toe means toe-in. Camber is an
offset added to the existing wheel setup, preserving the stock visual pose at zero.
The stock V-Turtle wheel records have zero camber. Left/right identity comes
from the runtime wheel's `x-scale`; mirrored wheels share axle wheel-info.

## Existing engine model

`wvehicle-physics.gc` probes contact using lines/spheres and calculates normal
load from suspension compression and damping. Contact velocity is resolved
into each wheel's forward and sideways directions. Combined sideways and
longitudinal slip interpolates static/dynamic friction, multiplied by the
surface coefficient. Lateral and forward forces share a friction ellipse.
Rolling resistance opposes wheel rotation. Camber in `vehicle-wheel-info`
is used by wheel pose construction; there is no tire-pressure state, carcass
deformation model or independent tire contact-patch simulation.

## Bounded approximation

- **Compliance:** effective spring support is multiplied by
  `1.08 / (1 + 0.08 * 32 / PSI)`, approximating suspension and pressure-dependent
  tire compliance in series. At 32 PSI the multiplier is exactly one. Lower
  pressure makes the combined tire/suspension support more compliant. There
  is no additional tire mass or deformation degree of freedom; this also
  affects static support and is not a physically calibrated tire model.
- **Traction:** a bounded pressure response scales existing surface/slip
  friction. Firm surfaces favor the 32 PSI reference; sand and dirt receive
  a modest lower-pressure benefit. The multiplier is bounded to 0.80–1.10.
- **Rolling resistance:** the existing resistance torque is multiplied by
  `clamp(32 / PSI, 0.80, 1.50)`. The V-Turtle's stock resistance is 0.08.
- **Toe:** the probed wheel axis is rotated about the vehicle's up axis,
  with mirrored toe-in signs. This changes the contact directions used for
  slip, tire forces and wheel torque. It does not accumulate between frames
  or edit steering input, shared wheel records or Ackermann constants.
- **Camber:** the offset and chassis roll relative to the contact normal
  affect lateral grip, bounded to 0.80–1.08. A small mirrored camber thrust
  is added before the existing combined traction limit. This approximates
  contact-patch and camber-thrust effects; it does not simulate carcass flex,
  tire temperature, wear, punctures or pressure loss.

## Visual alignment

`wvehicle-method-164` rebuilds the wheel orientation from root rotation,
steering yaw, camber, optional suspension-arm tilt and wheel spin. Its result
is copied into the wheel drawable's root by `wvehicle-method-165`. The wheel
callback is assigned during vehicle setup in `wvehicle-util.gc`.

For the player-driven V-Turtle only, the method now reads the same applied,
axle-specific profile as the tire-force helpers. It adds alignment to local
angle values without writing static wheel-info or runtime steering state:

- Camber: `half-angle = stock-camber - degrees * 65536 / 720`, followed by the
  original mirrored Z-axis quaternion construction. On the positive-X wheel,
  negative tuning produces positive Z rotation, moving the wheel's top toward
  negative X; the negative-X wheel mirrors this toward positive X.
- Toe: `yaw = stock-steer-angle - x-scale * toe-degrees * 65536 / 360`. This
  matches the physical contact-axis rotation. Positive toe points each wheel's
  forward direction toward the centerline. It adds to existing front steering
  and Ackermann yaw; rear wheels receive only their existing yaw plus static toe.

The original quaternion multiplication order and wheel translations remain
intact. Offsets are reconstructed every update rather than accumulated, so
zero settings restore the original pose and respawned wheels use the applied
profile. Draft edits remain invisible until Apply. NPCs and other vehicles
take the unmodified stock-angle path.

Toe visually matches the contact-axis yaw. Camber's visual lean matches its
sign convention, but the force model remains an approximation of grip and
camber thrust rather than deriving contact forces from the drawable quaternion.
No tire-force code was changed for the visual integration.

32 PSI is a prototype reference chosen to preserve existing handling, not a
pressure recovered from stock game data. Defaults produce unit multipliers,
zero toe rotation and zero added camber force. All helpers return stock
behavior unless the vehicle is a player-driven V-Turtle. Shared handling
records, NPC V-Turtles, other vehicles and save layouts are unchanged.

## Lifetime and verification

Applied/draft tire profiles live in GAME alongside the other Garage V2
profiles. Physics reads the applied values on each wheel update. This provides
immediate application and session persistence through vehicle respawning and
level reloads. It does not add disk-save persistence.

The full GOAL `(mi)` build passed all 1,175 targets. In-game handling and menu
validation remain required; compilation does not establish the driving feel.

Suggested driving checks:

1. Apply 32 PSI and zero alignment; compare against the prior stock setup.
2. Change only front pressure, then only rear pressure, over the same bumps;
   compare compression/body response and grip on firm ground versus sand.
3. Compare coast-down at 20, 32 and 45 PSI without throttle or braking.
4. Compare positive/negative front toe during turn-in and rear toe during
   cornering. Compare axle-specific camber on uneven ground and in turns.
5. Edit and Cancel; verify applied settings and handling stay unchanged.
6. Restore Defaults, Apply and verify stock response returns.
7. Respawn the V-Turtle and revisit the menu to verify session values remain.
8. Check other vehicles and NPC racers, all three older tuning pages, and
   the existing information panels for regressions. Check both aspect ratios.
9. With the car stationary, compare front and rear camber at -3, 0 and +1
   degrees, then toe at -0.30, 0 and +0.30 degrees. Check both sides, full front
   steering, wheel spin, suspension movement, draft/Cancel, defaults and respawn.
   Numerical sign checks and compilation do not replace this visual test.
