"""Make src/BalloonFight.asm from the einstein95 disassembly plus the Balloon Fight Darts hooks.

The disassembly itself is not in this repo. Get it first:
  git clone https://github.com/einstein95/BalloonFightNES ref/einstein95
  git -C ref/einstein95 checkout b944d6573efad3afcf297e7ac1d991913deabc92

Then: python tools/apply_hooks.py   (build.sh runs it for you)
Every hook keeps the same byte count, so no original code moves.
"""
import pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "ref" / "einstein95" / "BalloonFight.asm"
CFG = ROOT / "ref" / "einstein95" / "nrom.cfg"
OUT = ROOT / "src" / "BalloonFight.asm"

HOOKS = [
    # header: 2 x 16 KB PRG when building with -D darts=1
    ('.segment "HEADER"\n\n.byte "NES", $1a\n.ifdef animal_crossing\n',
     '.segment "HEADER"\n\n.byte "NES", $1a\n.if .defined(animal_crossing) .or .defined(darts)\n'),
    # new code bank at $8000
    ('.segment "CODE"\n',
     '.ifdef darts\n.segment "DARTS"\n.include "darts.asm"\n.endif\n\n.segment "CODE"\n'),
    # player input: B no longer flaps in Balloon Fight mode
    ("""  jsr _func_e76a                 ; $E6FC  20 6A E7
  lda a:_var_061c_indexed,X      ; $E6FF  BD 1C 06
  sta z:_var_0031_indexed,X      ; $E702  95 31
""", """.ifdef darts
  jsr dart_input                 ; $E6FC  darts: poll pad, B throws a dart
  nop
  nop
  nop
  nop
  nop
.else
  jsr _func_e76a                 ; $E6FC  20 6A E7
  lda a:_var_061c_indexed,X      ; $E6FF  BD 1C 06
  sta z:_var_0031_indexed,X      ; $E702  95 31
.endif
"""),
    # phase start: clear the dart
    ("  jsr _func_c716                 ; $F2A2  20 16 C7\n",
     ".ifdef darts\n  jsr dart_phase_start           ; $F2A2  darts: clear dart, then _func_c716\n.else\n"
     "  jsr _func_c716                 ; $F2A2  20 16 C7\n.endif\n"),
    # main loop: move and draw the dart every frame
    ("  jsr _func_cb74                 ; $F2DD  20 74 CB\n",
     ".ifdef darts\n  jsr dart_frame                 ; $F2DD  darts: _func_cb74, then move/draw dart\n.else\n"
     "  jsr _func_cb74                 ; $F2DD  20 74 CB\n.endif\n"),
    # title screen: use our pointer list (original title data + one extra line)
    (".ifndef japan\n  lda #$2C                       ; $D91B  A9 2C\n",
     ".ifdef darts\n  lda #<title_list               ; $D91B  darts: title pointer list (lo)\n"
     ".elseif .not .defined(japan)\n  lda #$2C                       ; $D91B  A9 2C\n"),
    ("  lda #$D9                       ; $D91F  A9 D9\n",
     ".ifdef darts\n  lda #>title_list               ; $D91F  darts: title pointer list (hi)\n"
     ".else\n  lda #$D9                       ; $D91F  A9 D9\n.endif\n"),
]


def main():
    if not SRC.exists():
        raise SystemExit(__doc__)
    s = SRC.read_text(encoding="utf-8")
    for old, new in HOOKS:
        if s.count(old) != 1:
            raise SystemExit("hook target not found exactly once (wrong disassembly version?):\n" + old)
        s = s.replace(old, new)
    OUT.write_text(s, encoding="utf-8", newline="\n")
    shutil.copyfile(CFG, ROOT / "src" / "nrom.cfg")
    print("wrote", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
