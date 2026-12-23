# Kleiver's shop (Hero Mode)

Location: **2229.40, 39.27, 117.04**, spherical trigger radius **4 m**, on foot.
Triangle opens the shop; L1/R1 changes category, D-pad Up/Down selects,
Cross buys/sells one unit, Triangle/Circle/Start exits. Uses the existing
Wasdoors manager, native controller glyphs and 512x416 safe-area HUD layout.

Food uses the shared saved Food Items inventory. Each item independently rolls
25-50 orbs and 1-5 stock; purchases consume stock without consuming the food.
Offers refresh on save load or Wascity B unload. The shop's food stock is
independent of the city markets. Currency is the existing `game-info.skill`
orb balance, matching the trading outpost and food markets.

| Artifact | Buy | Sell |
| --- | ---: | ---: |
| Tier 1 | 15 | 5 |
| Tier 2 | 25 | 12 |
| Tier 3 | 100 | 20 |

## Forward gear limits

Vanilla counts verified against upstream OpenGOAL commit
`4172dfe7ab66cefb22218cc0da92b23c0342fa98`, `wcar.gc`. Existing mod caps
were read from `wvehicle-effective-gear-count`; counts below exclude reverse.

| Car | Initial gears | Purchase cap |
| --- | ---: | ---: |
| V-Turtle | 4 | 6 |
| V-Snake | 4 | 10 |
| V-Scorpion | 3 | 7 |
| V-Toad | 4 | 8 |
| V-Fox | 4 | 5 |
| V-Rhino | 4 | 8 |
| V-Mirage | 4 | 9 |
| V-X-Ride | 4 | 4 |
| V-Marauder | 4 | 4 |
| V-FacCar | 4 | 4 |
| V-Catapult | 4 | 4 |

Each purchase unlocks the next forward gear for **25 orbs**. Cars with no
preexisting extra gears show Max reached. No new ratios or gear counts are
invented. Existing gear-ratio, tuning, clutch and shift calculations are reused.
Only the Hero Mode player-driving flag enables the purchased count; NPCs and
Normal Mode retain their prior behavior. Shared vehicle constants are unchanged.
A stale gear selection is clamped before the engine reads its ratio.

Gear ownership lives in a resident eleven-entry array, serialized in one
16-byte extension tag: `hero-artifact-pending-tier-3`, reserved marker **108**,
four bits per vehicle in the inline uint64 payload. No game-info/type layout
changes. The loader clears previous ownership before reading and clamps stored
values to each cap. Old saves without this marker start at vanilla gear counts;
new-game initialization clears purchases too. Existing food/artifact serializers
retain ownership independently of the shop's transient offers.

## Developer regression

Implementation files:
- `engine/game/game-info-h.gc`: resident data/helper declarations.
- `engine/game/game-info.gc`: `hero-kleiver-*` transactions, counts and food offers.
- `engine/game/game-save.gc`: marker 108 serialization, safe defaults and restore.
- `levels/desert/wvehicle/wvehicle.gc`: effective player gear count and selection clamp.
- `levels/wascity/doors/wasdoors-init.gc`: menu, trigger, input and manager cleanup.

Paths above are relative to `goal_src/jak3`. Full GOAL ISO build `(mi)` passed
all 1,175 targets. The isolated graphical regression completed with zero errors.
Scoped `git diff --check` passed. No commits or pushes were made.

`scripts/test_kleiver_shop.gc` is opt-in and requires an isolated **graphical**
debug runtime. It changes test game-info and teleports the player; never run it
against an active user save. The save round trip is in memory, without disk
save writes. It checks transactions, caps, generated forward ratios, NPC/Normal
Mode count isolation, legacy-save defaults, shared food ownership, menu pages,
single-press purchasing and exit cleanup. Wait for COMPLETE before shutdown.

Real driving, controller feel and visual readability at both 4:3 and 16:9 still
need gameplay testing; data-only ratio checks are not driving measurements.
