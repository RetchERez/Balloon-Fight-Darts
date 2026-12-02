"""Draw the dart into blank sprite tile $E5 of a built Balloon Fight Darts ROM (in place)."""
import sys
ART = [  # 0 = clear, 1 = shaft (red), 2 = fletching (blue), 3 = tip (tan); points right
    "........",
    "........",
    "22....3.",
    ".2111133",
    "22....3.",
    "........",
    "........",
    "........",
]
TILE = 0xE5
path = sys.argv[1]
rom = bytearray(open(path, "rb").read())
prg = rom[4] * 16384
base = 16 + prg + TILE * 16
assert rom[base:base + 16] == bytes(16), "tile $E5 is not blank"
lo, hi = [], []
for row in ART:
    l = h = 0
    for c in row:
        v = 0 if c == "." else int(c)
        l = (l << 1) | (v & 1)
        h = (h << 1) | (v >> 1)
    lo.append(l); hi.append(h)
rom[base:base + 16] = bytes(lo + hi)
open(path, "wb").write(rom)
print("dart tile written at file offset 0x%X" % base)
