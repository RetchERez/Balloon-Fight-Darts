"""Minimal BPS patch maker/applier (beat format) for Balloon Fight Darts.

make:  python tools/bps.py make SOURCE TARGET OUT.bps
apply: python tools/bps.py apply SOURCE PATCH.bps OUT

The maker copies from the source ROM wherever possible (same offset, or shifted by the
16 KiB the hack inserts before the original code), so the patch holds only the new bytes.
"""
import sys, zlib

SHIFT = 16384


def enc(n):
    out = bytearray()
    while True:
        x = n & 0x7F
        n >>= 7
        if n == 0:
            out.append(0x80 | x)
            return out
        out.append(x)
        n -= 1


def dec(buf, pos):
    data, shift = 0, 1
    while True:
        x = buf[pos]; pos += 1
        data += (x & 0x7F) * shift
        if x & 0x80:
            return data, pos
        shift <<= 7
        data += shift


def make(src, tgt):
    out = bytearray(b"BPS1")
    out += enc(len(src)) + enc(len(tgt)) + enc(0)
    i, src_rel = 0, 0

    def run_len(off):
        n = 0
        while i + n < len(tgt) and 0 <= off + n < len(src) and src[off + n] == tgt[i + n]:
            n += 1
        return n

    while i < len(tgt):
        same = run_len(i) if i < len(src) else 0
        shifted = run_len(i - SHIFT) if i >= SHIFT else 0
        if same >= 4 and same >= shifted:
            out += enc(((same - 1) << 2) | 0)          # SourceRead
            i += same
        elif shifted >= 4:
            off = i - SHIFT
            out += enc(((shifted - 1) << 2) | 2)       # SourceCopy
            d = off - src_rel
            out += enc((abs(d) << 1) | (1 if d < 0 else 0))
            src_rel = off + shifted
            i += shifted
        else:
            j = i
            while j < len(tgt):
                s2 = 0
                while j + s2 < len(tgt) and j + s2 < len(src) and src[j + s2] == tgt[j + s2] and s2 < 4:
                    s2 += 1
                s3 = 0
                while j >= SHIFT and j + s3 < len(tgt) and src[j - SHIFT + s3] == tgt[j + s3] and s3 < 4:
                    s3 += 1
                if s2 >= 4 or s3 >= 4:
                    break
                j += 1
            out += enc(((j - i - 1) << 2) | 1)        # TargetRead
            out += tgt[i:j]
            i = j
    out += zlib.crc32(src).to_bytes(4, "little")
    out += zlib.crc32(tgt).to_bytes(4, "little")
    out += zlib.crc32(out).to_bytes(4, "little")
    return bytes(out)


def apply(src, patch):
    assert patch[:4] == b"BPS1"
    assert zlib.crc32(patch[:-4]) == int.from_bytes(patch[-4:], "little"), "patch CRC"
    assert zlib.crc32(src) == int.from_bytes(patch[-12:-8], "little"), "wrong source ROM"
    pos = 4
    ssize, pos = dec(patch, pos)
    tsize, pos = dec(patch, pos)
    msize, pos = dec(patch, pos)
    pos += msize
    tgt = bytearray()
    src_rel = tgt_rel = 0
    end = len(patch) - 12
    while pos < end:
        data, pos = dec(patch, pos)
        cmd, length = data & 3, (data >> 2) + 1
        if cmd == 0:
            tgt += src[len(tgt):len(tgt) + length]
        elif cmd == 1:
            tgt += patch[pos:pos + length]; pos += length
        elif cmd == 2:
            d, pos = dec(patch, pos)
            src_rel += -(d >> 1) if d & 1 else (d >> 1)
            tgt += src[src_rel:src_rel + length]; src_rel += length
        else:
            d, pos = dec(patch, pos)
            tgt_rel += -(d >> 1) if d & 1 else (d >> 1)
            for _ in range(length):
                tgt.append(tgt[tgt_rel]); tgt_rel += 1
    assert len(tgt) == tsize
    assert zlib.crc32(tgt) == int.from_bytes(patch[-8:-4], "little"), "target CRC"
    return bytes(tgt)


if __name__ == "__main__":
    mode = sys.argv[1]
    a = open(sys.argv[2], "rb").read()
    b = open(sys.argv[3], "rb").read()
    res = make(a, b) if mode == "make" else apply(a, b)
    open(sys.argv[4], "wb").write(res)
    print(mode, "ok", len(res), "bytes")
