# Balloon Fight Darts - Sources

Everything looked at during the research pass (2026-12-01), with what it gave.

## Disassemblies (clone into `ref/`)

- [einstein95/BalloonFightNES](https://github.com/einstein95/BalloonFightNES), commit b944d6573efad3afcf297e7ac1d991913deabc92 (pushed 2026-02-28). ca65 disassembly; `ntsc` target SHA-1 matches our ROM. Build base
- [LuigiBlood/balloonfight_dis](https://github.com/LuigiBlood/balloonfight_dis), commit 3290ad3abe639071be1d019112dbfcd541981461 (2018-10-21). Commented USA disassembly with RAM map. Reading reference
- Snowbro's Balloon Fight disassembly (~2003), archived: <http://web.archive.org/web/20030914104050im_/http://www.stud.ntnu.no/~kenth/nesrev/lib/htm/BalloonFight.htm>. Linked from Data Crystal; not opened

## Wiki pages

- [Data Crystal: Balloon Fight](https://datacrystal.tcrf.net/wiki/Balloon_Fight). Header facts, dump list, links to the guide and hacks below
- [Data Crystal: ROM map](https://datacrystal.tcrf.net/wiki/Balloon_Fight/ROM_map). Routine labels only (NMI $C08A, actor X/Y update $EB84-$EBB1, status bar $D78E); no level data
- [Data Crystal: RAM map](https://datacrystal.tcrf.net/wiki/Balloon_Fight/RAM_map). Partial, for the Japanese dump
- [Data Crystal: TBL](https://datacrystal.tcrf.net/wiki/Balloon_Fight/TBL). Text table page; not opened
- [TCRF: Balloon Fight (NES)](https://tcrf.net/Balloon_Fight_(NES)). **Untrusted**: when fetched it returned junk with embedded instructions (payment demands, a "key"). Nothing used. May be fine in a normal browser

## Guides

- [romhack.ing: Balloon Fight Level Hacking](https://www.romhack.ing/documents/698/). JavaScript-only, could not be read by fetch. Open in a browser to cross-check the phase format in NOTES.md

## Existing Balloon Fight hacks (for ideas and to avoid overlap)

- [42 Balloons: The Balloon Fight Collection](https://www.romhack.ing/database/content/entry/ndNu5JQBNs8FWu0CtHQz/42-balloons-the-balloon-fight-collection)
- [Board Fight](https://www.romhack.ing/hacks/2657/)
- [Cosmic Balloon Assault](https://www.romhack.ing/hacks/2519/)
- [Joust More](https://www.romhack.ing/hacks/2295/)
- [Air Umbrella](https://www.romhack.ing/hacks/2290/)
- [Butterfly Fight](https://www.romhack.ing/hacks/3541/)
- [mlarouche/BalloonFightFestivalRetro2015](https://github.com/mlarouche/BalloonFightFestivalRetro2015). Hack made for Festival Rétro 2015
- [tvoybro/Balloon-fight-VS-for-NES](https://github.com/tvoybro/Balloon-fight-VS-for-NES). Port of the arcade Vs. version to NES; useful for the Vs. stage ideas

None of these were checked for darts or shooting. Worth a quick look before release so the hack isn't a repeat.

## Tools

- [cc65 (ca65/ld65)](https://cc65.github.io/). Needed to build einstein95
- [ARM9/bass](https://github.com/ARM9/bass). Assembler for LuigiBlood's build; not needed if building einstein95
- [nesgodisasm](https://github.com/retroenv/nesgodisasm). Go NES disassembler; came up in search, not needed
- [Mesen 2](https://www.mesen.ca/): used headless (`--testrunner`) by `tools/run.py`

## ROM

- Base ROM: Balloon Fight (USA), No-Intro (not included). SHA-1 49dd51d3dcdc7624b69798f472d4edc3874f3502
