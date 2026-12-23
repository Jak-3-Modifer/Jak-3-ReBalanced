# Gun Red 1: semi-auto penetration

- One blast per trigger press through native semi-auto gun control (1), replacing the queued two-blast control (6).
- Target rate 78 RPM. The existing integer 300 Hz gun clock uses 231 ticks (0.7700 s, approximately 77.9 RPM) for normal and melee-combo cooldowns.
- Existing nine probes, 30-degree horizontal / 10-degree vertical spread, 25 m range, 3.5 close / 4.5 distant damage, upgrades, and 2-ammo cost per blast are preserved.
- Swept-sphere collision queries continue past enemy actors at full damage. Background, shields, and other solid objects stop each probe. A safety bound limits each probe to 32 trace segments and each blast to 64 distinct recipients.
- Full process handles deduplicate recipients across all nine probes. Each new blast has a fresh attack ID and recipient set.
- Melee combo status is captured from the native punch/running-punch/air-attack gun combo state when firing. Only these Red 1 shots use the private control marker -1.125: the larger native speed component becomes doubled horizontal speed, and the smaller becomes doubled upward speed. The outward direction is preserved. For Grunts this swaps the configured combo ranges to 36-56 m/s horizontal and 20-24 m/s upward (distance/randomness still apply). Ordinary shots retain full original Red 1 knockback; the obsolete first-burst flinch marker is no longer emitted.
- Enemy physics, hit/death handlers, and the shared collision implementation remain intact. The new knockback scale is guarded by the Red 1 penetration flag and its private combo marker.

Modified gameplay code: target-gun.gc (gun setup, native control selection), gun-red-shot.gc (shot initialization, collision, deduplication and attack), enemy.gc (Red 1 combo reaction routing and knockback scale).

Verification: full GOAL build (1175 targets) and scoped git diff --check passed. Isolated runtime checks (scripts/test_red1_semiauto.gc) passed with zero errors: two collinear enemy spheres were hit, a third behind a solid blocker was not, repeated probes caused no duplicate damage, close damage remained 3.5, and combo shots retained penetration and their private marker. Real enemies, boss armor, lethal hits, controller cadence, holding the trigger, and actual melee-combo feel still require gameplay testing.

Common-enemy coverage: the combo adjustment now runs after virtual knocked-handler calls in the shared knocked/ragdoll paths and the Manta override, so Gekkos, Rats, Saberfish, Dark Bipedals and other species cannot bypass it by replacing the base vector. Species that inherit the shared handler retain support. Native immunity and non-knockable enemies are unchanged.
