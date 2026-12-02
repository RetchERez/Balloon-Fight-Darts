# Balloon Fight Darts (NES) [WIP]

Balloon Fight (USA) where you can throw darts. A dart pops an enemy's balloon from the side, but the enemy still parachutes down and you still have to kick it, so the original height game stays. Later versions add enemies that throw darts back and new phases built around them.

**Status:** v0.1 demo, work in progress. The patch is not public yet; this repo holds the source, tools and design notes.

<p>
<img src="screenshots/1_throw.png" width="360"> <img src="screenshots/2_pop.png" width="360">
<img src="screenshots/3_second_dart.png" width="360"> <img src="screenshots/4_two_parachutes.png" width="360">
</p>

## v0.1 demo

- **B throws a dart** in 1-player Balloon Fight; A still flaps
- **Straight sideways flight** in the direction you face, sinking slowly
- **One dart on screen** at a time
- **Pops flying enemies** using the game's own balloon-pop code, with the normal 500 points
- **Parachute and kick kept** so a dart starts a kill but never finishes it
- **Stops at platforms, the water and the screen edge**
- **Everything else unchanged** with the attract demo and Balloon Trip checked frame for frame against the original

Not in v0.1: Player 2 darts, darts in Balloon Trip and bonus stages, enemies that throw darts, new phases, a throw sound

## Plans

- Enemies that telegraph and throw darts, an enemy with a spiked cap that has to be darted, a high darter for late phases
- New phases with cover, lanes and flippers that bounce darts
- A level tool that turns one text layout into background tiles and collision data

The design and the reasoning behind it are in [CONCEPT.md](CONCEPT.md).

## Building

The game code is not in this repo. The build uses einstein95's disassembly, which rebuilds the USA ROM byte for byte, and applies three small hooks to it.

1. Clone the disassembly into `ref/einstein95` at commit `b944d65`:
   `git clone https://github.com/einstein95/BalloonFightNES ref/einstein95`
   `git -C ref/einstein95 checkout b944d6573efad3afcf297e7ac1d991913deabc92`
2. Install [cc65](https://cc65.github.io/) (ca65 and ld65 on PATH, or in `.tools/cc65/bin`) and Python 3
3. Run `sh build.sh`; it must print `original: exact match`, then writes `build/bf_darts.nes`

| File | What it is |
|---|---|
| `src/darts.asm` | All new code, placed in the added 16 KB at $8000 |
| `src/nrom256.cfg` | Linker config for the 32 KB (NROM-256) build |
| `tools/apply_hooks.py` | Adds the three hooks to the disassembly; each keeps its byte count so no original code moves |
| `tools/chr_dart.py` | Draws the dart into a blank sprite tile |
| `tools/bps.py` | BPS patch maker and applier that copies the original code from the source ROM |
| `tools/run.py` | Headless Mesen 2 test runner with scripted input, RAM logging, pokes and a dart bot |
| `NOTES.md` | Technical notes: RAM map, phase data format, free space, how the dart hooks in |
| `SOURCES.md` | Disassemblies, wiki pages and tools used |

Base ROM: Balloon Fight (USA), No-Intro, SHA-1 `49dd51d3dcdc7624b69798f472d4edc3874f3502`. No ROMs or game code are included here.

## Credits

- einstein95 for the buildable disassembly ([BalloonFightNES](https://github.com/einstein95/BalloonFightNES))
- LuigiBlood for the commented disassembly and RAM map ([balloonfight_dis](https://github.com/LuigiBlood/balloonfight_dis))
- Data Crystal contributors for the ROM and RAM maps
- Made by Retch with Claude (AI-assisted hacking and tools)

Balloon Fight is © Nintendo. This is an unofficial fan project.
