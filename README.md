# Balloon Fight with Darts (NES)

Balloon Fight (USA) where you can throw darts, and some enemies throw them back. A dart pops a balloon from the side, but the enemy still parachutes down and you still have to kick it before it lands, so the original game of staying above your enemies still matters. Made to feel like something Nintendo could have shipped in 1985: same phases, same scoring, same sounds, nothing added that the game did not already have.

**Status:** v1.0 released. Download the BPS patch from the [Releases page](https://github.com/RetchERez/Balloon-Fight-Darts/releases).

<p><img src="screenshots/v1.0/balloon_fight_darts.gif" width="512"></p>

<p>
<img src="screenshots/v1.0/01_enemies_throw_back.png" width="360"> <img src="screenshots/v1.0/02_dart_pop_500.png" width="360">
<img src="screenshots/v1.0/03_lightning.png" width="360"> <img src="screenshots/v1.0/04_late_phase.png" width="360">
<img src="screenshots/v1.0/05_two_player.png" width="360"> <img src="screenshots/v1.0/06_two_player_crossfire.png" width="360">
<img src="screenshots/v1.0/07_player2_darts_player1.png" width="360">
</p>

## Features

- **B throws a dart** in Balloon Fight, 1-player and 2-player; A flaps as before
- **One dart per player** on screen at a time, so every throw counts
- **Darts fly straight** the way you face and sink slowly, stopping at platforms, the water and the screen edge
- **A dart pops the balloon, not the enemy** so it parachutes down and you still have to kick it for the points
- **Normal scoring** with the game's own pop, 500 points and score popup
- **Green and yellow enemies throw back** after a short flash, so you always get a warning
- **Yellow enemies throw faster** than green ones; pink enemies never throw
- **Enemy darts cost one balloon** just like being bumped from above
- **Enemies only throw when lined up** with you and facing you, so staying off their level keeps you safe
- **Phase 1 has no enemy darts** so new players learn the dart first; the throwing starts as greens appear
- **2-player darts hit the other player** for real Balloon Fight rivalry
- **Bonus stages and Balloon Trip are untouched** and play exactly like the original
- **Title screen reads WITH DARTS** under the logo
- **Throw sound** uses the game's own bump sound

## Controls

| Button | Balloon Fight | Balloon Trip |
|---|---|---|
| A | Flap | Flap |
| B | Throw a dart | Flap (unchanged) |
| D-pad | Move | Move |
| Start | Pause | Pause |

## Patching

1. Get a clean **Balloon Fight (USA)** ROM (No-Intro, CRC32 `87D538E4`, SHA-1 `49dd51d3dcdc7624b69798f472d4edc3874f3502`)
2. Apply `Balloon Fight Darts v1.0.bps` with [Floating IPS](https://www.romhacking.net/utilities/1040/), [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) or Beat
3. The result is 40,976 bytes, CRC32 `E22C4523`, SHA-1 `1e6286908e98bb0541ce037b511cb585e605a191`

The patched ROM is NROM-256 (mapper 0, 32 KB PRG), so it runs on every emulator and flash cart that runs the original.

## Building from source

The game code is not in this repo. The build uses einstein95's disassembly, which rebuilds the USA ROM byte for byte, and adds a few small hooks to it.

1. Clone the disassembly into `ref/einstein95` at commit `b944d65`:
   `git clone https://github.com/einstein95/BalloonFightNES ref/einstein95`
   `git -C ref/einstein95 checkout b944d6573efad3afcf297e7ac1d991913deabc92`
2. Install [cc65](https://cc65.github.io/) (ca65 and ld65 on PATH, or in `.tools/cc65/bin`) and Python 3
3. Run `sh build.sh`; it must print `original: exact match`, then writes `build/bf_darts.nes`

| File | What it is |
|---|---|
| `src/darts.asm` | All new code, placed in the added 16 KB at $8000 |
| `src/nrom256.cfg` | Linker config for the 32 KB (NROM-256) build |
| `tools/apply_hooks.py` | Adds the hooks to the disassembly; each keeps its byte count so no original code moves |
| `tools/chr_dart.py` | Draws the dart into a blank sprite tile |
| `tools/bps.py` | BPS patch maker and applier that copies the original code from the source ROM |
| `tools/run.py` | Headless Mesen 2 test runner with scripted input, RAM logging, pokes and a dart bot |
| `tools/sweep.py` | Balance sweep: runs every combat phase with the bot and counts throws and hits |
| `tools/shots.py` | Finds screenshot frames with the most dart action |
| `NOTES.md` | Technical notes: RAM map, hooks, dart and enemy rules, test results |
| `SOURCES.md` | Disassemblies, wiki pages and tools used |

No ROMs or game code are included here.

## Credits

- einstein95 for the buildable disassembly ([BalloonFightNES](https://github.com/einstein95/BalloonFightNES))
- LuigiBlood for the commented disassembly and RAM map ([balloonfight_dis](https://github.com/LuigiBlood/balloonfight_dis))
- Data Crystal contributors for the ROM and RAM maps
- Made by Retch with Claude (AI-assisted hacking and tools)

Balloon Fight is © Nintendo. This is an unofficial fan project.
