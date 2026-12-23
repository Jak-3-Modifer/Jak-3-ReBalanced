# Active Radar (Hero Mode)

Equip Active Radar in the Abilities page for Turtle, Snake, Scorpion, Toad, Fox, Mirage or X-Ride. Rhino has an Abilities prompt (Square) while stopped in the Wasdoors garage. Snake retains its existing two-upgrade capacity.

The ability operates automatically while driving the equipped car. It uses the existing purchased/enabled compass, including its normal mission, menu and area visibility rules. Contacts within 45 horizontal meters use full-circle camera-relative bearings. Contacts ahead in the camera view are centered; right is positive, left is negative, and behind is at the edges. The orange indicator retains Jak's facing direction, now relative to the camera. North follows the same camera-relative scale. Moving contacts update from their current world positions, without depending on the map's cached draw positions.

- Green squares: live green map markers, respecting native task visibility.
- Red squares: live Marauder cars and Corral Leapers (desert-lizard map contacts).
- Blue/purple/gold/mint squares: uncollected artifact A/B/C/D pickups, including native race/chase artifacts and custom world drops. These do not need map markers.
- Freeze tokens and miniature vehicle pickups are not artifacts.

Only spawned world actors can be detected. Full process handles protect the registry against level unloading and process recycling. Ability selection follows the existing loadout persistence behavior; this change adds no save-layout fields.

Validation: full GOAL build (1175 targets) and scoped diff whitespace check passed. Isolated graphical-runtime checks passed with zero errors for all eight vehicle selections, NPC exclusion, unequipping, Normal Mode gating, the 25 m boundary, and contact deduplication (scripts/test_active_radar.gc). Actual driving, compass marker placement/colors, pickup disappearance and streaming transitions still require gameplay validation.

Live-bearing update: full build passed (1175 targets); extended isolated runtime tests passed with zero errors for North/East/West bearings, heading independence, live vector and actor position resolution, stale-cache avoidance, and missing-actor rejection. Corral Leapers visibility during the actual mission still needs gameplay testing.

Camera conversion: displacement is contact world position minus player world position. World yaw is atan(dx,dz). Camera yaw uses the rendered math-camera inverse rotation's positive fvec, matching cam-interface.position-in-front-of-camera!. Relative yaw is unwrap-angle(world-yaw - camera-yaw), with 65536 units per full turn. No artificial 180-degree correction is applied. Colors, marker sizes, detection filters and ability gating are unchanged.

Camera-relative validation: full build passed (1175 targets); isolated runtime regression completed with zero errors. It checks ahead/behind/left/right at four camera headings without moving Jak, both crossings of +/-180 degrees, the vertical-camera yaw fallback, live marker resolution, missing-actor rejection, and the 45 m boundary. The first expanded fixture exceeded its saved process stack; its matrix checks now run in a non-suspending helper. Manual driving and visual camera-orbit checks remain.
