# Balloon Fight Darts (NES) - Notes

Working title. Balloon Fight (USA) with a sideways dart for the player and some enemies, plus new phases built around it.
Read this file first when resuming.

## Status

- 2026-12-01: research pass done (this file)
- 2026-12-02: **v0.1 Demo built and tested in Mesen** (`demo/`): P1 throws a dart with B; pops flying enemies via the game's own pop routine; parachute + kick kept. Attract demo and Balloon Trip verified frame-identical to the original. Not yet playtested by hand
- 2026-12-02: **v1.0 released** (GitHub release v1.0, BPS only). Both players throw; green and yellow enemies flash and throw back; pink never throws; enemy dart costs one balloon; title says WITH DARTS. Balloon Trip and bonus stages have no darts. Attract demo matches the original except the new title row; Balloon Trip frame-identical
- v1.0 result: 40,976 bytes, CRC32 E22C4523, SHA-1 1e6286908e98bb0541ce037b511cb585e605a191; BPS CRC32 2144DF1C
- 2026-12-06 full v1.0 check passed: `tools/fullrun.py` walked phases 1-16 and two more loops in 1P and 2P (headers 0-F then 4-F twice) with no hang; `run.py --lagaddr F2E0` shows 0 lag frames in a busy 2P phase 14 (darts and original), main loop past the hook by scanline 220 worst case (original 208, vblank 241); enemy flash leaves normal palettes on every frame except the throw frame itself; pause freezes and hides the dart like every sprite; phase clear with a dart in the air hides it; only hook bytes and 6 bytes of a blank CHR tile differ from the original
- 2026-12-06 second check pass: P2 throws, pops enemies and knocks P1's balloons off; enemy darts hit P2 (P1 out of play); enemies throw and hit on loop 2 (header 6 after F); release BPS applied with Rom Patcher JS 3.0 gives the same SHA-1. `run.py` pad 2: Mesen's test runner has no second controller, so the runner answers $4017 reads itself (buttons prefixed `p2`, `--bot2`)
- 2026-12-06 beatable check: dart bot plus `run.py --kick` (moves P1 above a 1-balloon enemy so the game's own kick lands; no enemy RAM edits) cleared phase 1 and phase 2 by play; 10 dart pops, 7 of those enemies then kicked out normally (popup, points, phase clear)
- Next (v1.1 ideas): hands-on feel check from the user, loop-2 difficulty (faster enemy throws after phase 16), new phases

## Build (2026-12-02)

- `sh build.sh` (Git Bash): builds `build/bf_original.nes` (must print "original: exact match") and `build/bf_darts.nes`, then draws the dart tile (`tools/chr_dart.py`)
- `src/BalloonFight.asm` = einstein95 source + three `.ifdef darts` hooks (same byte counts, nothing moves): `$E6FC` input (`dart_input`), `$F2A2` phase start (`dart_phase_start`), `$F2DD` main loop (`dart_frame`)
- `src/darts.asm` = all new code, at $8000 (NROM-256 lower half, `nrom256.cfg`)
- Tools (not in the repo): cc65 2.19 in `.tools/cc65/bin` (or ca65/ld65 on PATH), Mesen 2.1.1 at `.tools/mesen211/Mesen.exe` for `tools/run.py`
- Patch: `python tools/bps.py make "rom/Balloon Fight (USA).nes" build/bf_darts.nes out.bps` (BPS, copies original code from the source ROM, so no Nintendo code in the patch). An IPS would contain the whole original PRG because the code shifts by 16 KB
- Testing: `python tools/run.py ROM OUTDIR --frames N --input "60-63:start;..." --shots ... --ram ... [--bot] [--poke "frame:addr=val"]`. Mesen `--testrunner`, headless. `--bot` flaps to an enemy's height and throws (its flapping only gets going after ~1600 frames, same on the original ROM)

## What the demo code learned

- `$E6E9` player input only runs every 3rd frame or so (animation timer `$043F`), so presses can be missed there. `$061C` (P1 held) is fresh every frame because the pause check polls the pad; dart_frame detects new B presses from `$061C` itself (`DART_PREV`)
- Flying enemies have `$88,x` = 2; sitting/pumping = 1 with status >= 2; parachuting = 1 with status 0/1
- Pop routine `$EF37`: X = victim, Y = attacker; needs `$4B` = 1, `$0475,x` = 0 (hit cooldown) and the attacker above the victim. dart_hit_enemy moves P1's Y to victim Y - 8 for the call, then restores it. Score popup and points come for free
- Sprite slot 1 (`$0204`) is never visible in Balloon Fight play (only Balloon Trip's start platform uses it); bonus-stage load writes $F0 there
- Free RAM: $0638-$06F6 never written in title/demo/1P/Trip runs; darts use $0640-$064A
- Platform collision arrays are pixel coordinates; dart centre test against (left, right, top, bottom) works

## v1.0 rules and code (2026-12-02)

- B throws in Balloon Fight, 1P and 2P; B never flaps there (A flaps). One dart per player. Player darts pop enemies and the other player
- Enemy darts: green (type 1) and yellow (type 2) flying enemies throw; pink (type 0) never. Throw needs: lined up (|dy| < 12 px), 24+ px away, facing a live non-invincible player, free enemy slot (2 enemy darts max). Wind-up flash 30 frames (green) / 20 (yellow), then throw. Cooldown 150 / 90 frames + (frame & 63). Phase start staggers first throws to 120 + 16 per slot frames
- An enemy dart hits a player like an enemy bump from above: one balloon lost, using the same pop routine
- Throw sound: `$F1 |= $02` (the bump sound)
- Hooks added in v1.0: `$D91B` / `$D91F` title pointer list (`title_list` = original $D930 data + `WITH DARTS` row)
- RAM $0640-$0672: D_ACT/D_X/D_Y/D_DIR/D_T/D_OWN (4 slots: 0 P1, 1 P2, 2-3 enemies), E_COOL $0658[8], E_WIND $0660[8], P_PREV $0668[2], temps $066A+
- OAM: P1 dart $0204, P2 $0200, enemy darts $0208/$020C (fish sprites; they flicker while the fish is out)
- Bot sweep (`tools/sweep.py`, 12 combat phases): enemy throws 0 (phase 1) rising to 3-18 per minute, hits on P1 0-4 per minute

## Base ROM

- `rom/Balloon Fight (USA).nes` (No-Intro dump; not in the repo)
- 24,592 bytes, NES 2.0 header `4E 45 53 1A 01 01 00 08 00 00 00 00 00 00 00 01`
- Mapper 0 (NROM-128): 16 KB PRG at $C000, 8 KB CHR, horizontal mirroring, no SRAM
- SHA-1 (whole file, with header): `49dd51d3dcdc7624b69798f472d4edc3874f3502`
- CRC32 without header: `401349A8`
- Free PRG: one 59-byte run of $FF at $F4C5, nothing else. All new code needs the 32 KB expansion

## References (clone into `ref/`; not in the repo)

- `ref/einstein95/`: github.com/einstein95/BalloonFightNES @ b944d65 (ca65/ld65, updated 2026-02). Its `ntsc` target's SHA-1 equals our ROM, so it should rebuild the exact USA ROM. Labels are mostly auto-generated. **Build base**
- `ref/luigiblood/`: github.com/LuigiBlood/balloonfight_dis @ 3290ad3 (bass assembler, 2018). Fully commented USA disassembly with a full RAM map. **Use for understanding**; addresses carry over
- Data Crystal ROM/RAM maps: partial; RAM map is for the JP dump
- romhack.ing "Balloon Fight Level Hacking" guide (documents/698): page is JavaScript-only, could not be read by fetch. Open it in a browser if the format below needs checking
- tcrf.net Balloon Fight page: returned junk with embedded instructions when fetched. Treat as untrusted; nothing used from it

## Key RAM (USA, from LuigiBlood)

Object slots, one byte each, index 0-8: 0 = P1, 1 = P2, 2-7 = enemies (6 max), 8 = fish

| Address | Meaning |
|---|---|
| $7F-$87 | object status |
| $88-$90 | object balloons (enemies sit with 1; $FF/negative = dead) |
| $91-$99 / $9A-$A2 | X / Y integer position |
| $0400 / $0409 | X / Y fraction |
| $0412 / $041B | Y velocity frac / int |
| $0424 / $042D | X velocity frac / int |
| $0436 | animation frame |
| $0448-$0450 | direction (0 left, 1 right) |
| $0451-$0459 | object type (enemy types from phase data; fish swaps via table $C6B8: 0-3 -> 8-B) |
| $BD/$BF/$C1/$C3 | P1/P2 invincibility flag, time, freeze, respawn delay |
| $16 | mode (0 Balloon Fight, 1 Balloon Trip) |
| $3B / $3C | phase header ID / phase number shown |
| $C8 | phase type (0 normal, 1 bonus) |
| $CD | platform count |
| $A3 | cloud count (zero-based, $FF none) |
| $05D1-$0603 | flippers: count, X, Y, ..., type |
| $061C/$061E | pads pressed / held |

Lightning sparks are already a projectile system: 20 slots at $0490-$0557 (X/Y int, X/Y frac, X/Y velocity int and frac, frame). The v0.1 dart uses its own small state at $0640 instead

## Phase data format

- 16 phase headers, IDs $00-$0F; pointer table lo at $DB2A, hi at $DB3A (`ldb2a` / `ldb3a`). After $0F the game loops back to $04. Some headers share pointers (the bonus phases)
- `ld293_initgamemode` reads a header in this order:
  1. Background: list of pointers to tile chunks (each chunk: PPU addr hi|flag, lo, length, tiles), list ends with a $00 hi byte
  2. Clouds: `XX YY` pairs in 8 px tile units, ends at X = $FF
  3. Flippers: `XX YY TT`, ends at X = $FF
  4. Enemy pointer (lo hi) -> `count, then XX YY TYPE per enemy`. Count 0 makes it a bonus phase
  5. Platform count, then a pointer to collision data: four arrays (left, right, top, bottom), each count+1 bytes
- Platform graphics (background chunks) and platform collision are separate, so a new phase needs both. A small Python tool that turns one text layout into both is the plan

## Graphics

- PPUCTRL $90: background uses pattern table 1 ($1000), sprites use table 0
- Sprite table blank tiles: $E5-$F3 (15 tiles, $FC also blank but may be used as the empty sprite). Enough for dart frames and a few new enemy frames
- BG table: 48 blank tiles ($B2-$DB and others), room for new platform or cover art
- If CHR runs out later: CNROM (mapper 3) bank switch is the easy step

## Expansion plan (32 KB PRG)

- NROM-256: set header PRG count to 2, put the new code in $8000-$BFFF, keep the original at $C000-$FFFF so every address stays the same
- In the einstein95 build: add a ROM1 bank at $8000 (its nrom.cfg already has one for the Animal Crossing build), and hook in with JSRs from the original code
- Check after expansion: Mesen loads it as mapper 0 / 32 KB, attract demo plays the same, Balloon Trip unaffected

## Dart design (draft, to test before any new levels)

- Sideways only, in the facing direction. To shoot you have to be level with the enemy, which is also where it can bump you
- One player dart on screen at a time. Small drop over distance to match the floaty physics
- A dart only pops the balloon: the enemy parachutes as usual and still has to be kicked before it lands
- 2P: darts hit the other player
- Button: v0.1 uses B to throw (B was the hold-to-flap button; A still flaps)
- Enemy additions:
  - Darter: telegraphs (flash or pause), then throws one sideways dart
  - Helmet bird: spiked cap, cannot be stomped, needs a dart from the side
  - High darter: stays near the top and drops darts, late phases only
- Level ideas: pillars as cover, lanes, darts bounce off flippers, a dart sets off a cloud spark early, fish throws back a dart that falls in the water
- Balance risk: darts too strong = slow shooter. Test the one-dart limit and "a dart only pops" rule on the original 16 phases first

## Open questions

- Does Balloon Trip get darts at all
- Do the original phases stay (with darts) as a "Classic" set, or are all phases new
