"""Run a ROM headless in Mesen 2.1.1 (--testrunner) with scripted input.

Usage: python tools/run.py ROM OUTDIR --frames N --input "0-10:start;200-260:a,right" --shots 100,200
          [--ram 0x91,0x9a]   (dump these RAM bytes every frame to ram.tsv)
Writes PNG screenshots f<frame>.png, done.txt, and ram.tsv into OUTDIR.
"""
import argparse, subprocess, sys, pathlib, shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
MESEN = ROOT / ".tools" / "mesen211" / "Mesen.exe"

LUA = r'''
local OUT = [[%(out)s]]
local FRAMES = %(frames)d
local INPUTS = {%(inputs)s}
local SHOTS = {%(shots)s}
local RAM = {%(ram)s}
local f = 0
local BOT = %(bot)s
local BOT2 = %(bot2)s
local KICK = %(kick)d
local POKES = {%(pokes)s}
local ramlog = io.open(OUT .. "/ram.tsv", "w")
local LAGADDR = %(lagaddr)d
local hits, lastline = 0, -1
local laglog = nil
if LAGADDR > 0 then
  laglog = io.open(OUT .. "/lag.tsv", "w")
  emu.addMemoryCallback(function()
    hits = hits + 1
    lastline = emu.getState()["ppu.scanline"]
  end, emu.callbackType.exec, LAGADDR, LAGADDR)
end
local function botpad(me, pad)
  local function rd(a) return emu.read(a, emu.memType.nesMemory) end
  local py, px = rd(0x9A+me), rd(0x91+me)
  local tx, ty = nil, nil
  for i = 2, 7 do if rd(0x88+i) == 2 then tx, ty = rd(0x91+i), rd(0x9A+i) break end end
  if ty then
    if py > ty + 2 and f %% 6 < 2 then pad.a = true end
    local wantRight = tx > px
    local facing = rd(0x448+me)
    if math.abs(py - ty) < 12 then
      if (facing == 1) ~= wantRight then
        if wantRight then pad.right = true else pad.left = true end
      elseif f %% 16 < 2 then pad.b = true end
    end
  elseif f %% 10 < 2 then pad.a = true end
end
-- Mesen's test runner has no second controller: feed pad 2 straight into $4017 reads
local P2 = {}
local P2ORDER = {"a", "b", "select", "start", "up", "down", "left", "right"}
local p2idx = 1
emu.addMemoryCallback(function(addr, value)
  if value %% 2 == 1 then p2idx = 1 end
end, emu.callbackType.write, 0x4016, 0x4016)
emu.addMemoryCallback(function(addr, value)
  local b = P2ORDER[p2idx]
  p2idx = p2idx + 1
  if b and P2[b] then return 0x41 end
  return 0x40
end, emu.callbackType.read, 0x4017, 0x4017)
emu.addEventCallback(function()
  local pad, pad2 = {}, {}
  for _, r in ipairs(INPUTS) do
    if f >= r[1] and f <= r[2] then
      for _, b in ipairs(r[3]) do
        if string.sub(b, 1, 2) == "p2" then pad2[string.sub(b, 3)] = true else pad[b] = true end
      end
    end
  end
  if BOT and f > 250 then botpad(0, pad) end
  if BOT2 and f > 250 then botpad(1, pad2) end
  emu.setInput(pad, 0)
  P2 = pad2
end, emu.eventType.inputPolled)
emu.addEventCallback(function()
  f = f + 1
  if KICK > 0 and f >= KICK and f %% 40 == 0 then
    -- test helper: put P1 just above a 1-balloon enemy (parachuting or pumping) so the game's own kick lands
    local function rd(a) return emu.read(a, emu.memType.nesMemory) end
    if rd(0x88) >= 1 and rd(0x88) < 0x80 then
      for i = 2, 7 do
        if rd(0x88+i) == 1 then
          emu.write(0x91, rd(0x91+i), emu.memType.nesMemory)
          emu.write(0x9A, math.max(rd(0x9A+i) - 20, 8), emu.memType.nesMemory)
          emu.write(0x042D, 0, emu.memType.nesMemory)
          emu.write(0x0412, 0, emu.memType.nesMemory)
          break
        end
      end
    end
  end
  for _, pk in ipairs(POKES) do
    if pk[1] == f then emu.write(pk[2], pk[3], emu.memType.nesMemory) end
  end
  if #RAM > 0 then
    local row = {tostring(f)}
    for _, a in ipairs(RAM) do row[#row+1] = string.format("%%02X", emu.read(a, emu.memType.nesMemory)) end
    ramlog:write(table.concat(row, "\t") .. "\n")
  end
  if laglog then laglog:write(f .. "\t" .. hits .. "\t" .. lastline .. "\n"); hits, lastline = 0, -1 end
  if SHOTS[f] then
    local h = io.open(OUT .. "/f" .. f .. ".png", "wb"); h:write(emu.takeScreenshot()); h:close()
  end
  if f >= FRAMES then
    ramlog:close()
    if laglog then laglog:close() end
    local h = io.open(OUT .. "/done.txt", "w"); h:write(tostring(f)); h:close()
    emu.stop(0)
  end
end, emu.eventType.endFrame)
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rom"); ap.add_argument("out")
    ap.add_argument("--frames", type=int, default=300)
    ap.add_argument("--input", default="")
    ap.add_argument("--shots", default="")
    ap.add_argument("--ram", default="")
    ap.add_argument("--bot", action="store_true")
    ap.add_argument("--kick", type=int, default=0, help="test helper from this frame on: move P1 above a 1-balloon enemy every 40 frames so it gets kicked")
    ap.add_argument("--bot2", action="store_true", help="bot also plays P2; input buttons prefixed p2 go to pad 2")
    ap.add_argument("--poke", default="", help="frame:addr=val;... (hex addr/val)")
    ap.add_argument("--lagaddr", default="0", help="hex address; log hits per frame and scanline to lag.tsv")
    ap.add_argument("--timeout", type=int, default=120)
    a = ap.parse_args()
    out = pathlib.Path(a.out).resolve()
    if out.exists():
        for p in out.iterdir():
            if p.is_file(): p.unlink()
    out.mkdir(parents=True, exist_ok=True)
    inputs = []
    for seg in filter(None, a.input.split(";")):
        rng, btns = seg.split(":")
        s, e = rng.split("-")
        inputs.append("{%d,%d,{%s}}" % (int(s), int(e), ",".join('"%s"' % b for b in btns.split(","))))
    shots = ",".join("[%d]=true" % int(n) for n in filter(None, a.shots.split(",")))
    ram = ",".join(str(int(x, 0)) for x in filter(None, a.ram.split(",")))
    pokes = []
    for seg in filter(None, a.poke.split(';')):
        fr, rest = seg.split(':')
        ad, v = rest.split('=')
        pokes.append('{%d,%d,%d}' % (int(fr), int(ad, 16), int(v, 16)))
    pokes = ','.join(pokes)
    lua = LUA % dict(out=str(out).replace("\\", "/"), frames=a.frames, inputs=",".join(inputs), shots=shots, ram=ram, bot='true' if a.bot else 'false', bot2='true' if a.bot2 else 'false', kick=a.kick, pokes=pokes, lagaddr=int(a.lagaddr, 16))
    script = out / "run.lua"
    script.write_text(lua)
    r = subprocess.run([str(MESEN), "--testrunner", str(pathlib.Path(a.rom).resolve()), str(script)],
                       timeout=a.timeout, capture_output=True, text=True)
    ok = (out / "done.txt").exists()
    print("exit", r.returncode, "done" if ok else "NOT DONE", r.stdout[-500:], r.stderr[-500:])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
