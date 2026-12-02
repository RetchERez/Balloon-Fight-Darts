#!/bin/sh
# Balloon Fight Darts build (Git Bash or any POSIX shell)
# Needs: ref/einstein95 (see tools/apply_hooks.py), ca65/ld65 (cc65) in .tools/cc65/bin or on PATH, Python 3
# Builds build/bf_original.nes (must match the original ROM) and build/bf_darts.nes
set -e
cd "$(dirname "$0")"
mkdir -p build
python tools/apply_hooks.py
if [ -x .tools/cc65/bin/ca65.exe ]; then CA=../.tools/cc65/bin/ca65.exe; LD=../.tools/cc65/bin/ld65.exe; else CA=ca65; LD=ld65; fi
cd src
$CA BalloonFight.asm -o ../build/orig.o
$LD ../build/orig.o --config nrom.cfg -o ../build/bf_original.nes
$CA BalloonFight.asm -D darts=1 -o ../build/darts.o --listing ../build/darts.lst
$LD ../build/darts.o --config nrom256.cfg -o ../build/bf_darts.nes --mapfile ../build/darts.map --dbgfile ../build/bf_darts.dbg
cd ..
python tools/chr_dart.py build/bf_darts.nes
python -c "import hashlib,sys; h=hashlib.sha1(open('build/bf_original.nes','rb').read()).hexdigest(); print('original: exact match' if h=='49dd51d3dcdc7624b69798f472d4edc3874f3502' else 'original: MISMATCH'); sys.exit(h!='49dd51d3dcdc7624b69798f472d4edc3874f3502')"
python -c "import zlib; d=open('build/bf_darts.nes','rb').read(); print('bf_darts.nes', len(d), 'bytes, CRC32 %08X' % zlib.crc32(d))"
