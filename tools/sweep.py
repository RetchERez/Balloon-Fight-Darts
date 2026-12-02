"""Balance sweep: run each combat phase with the test bot and count dart events.

python tools/sweep.py [ROM]   ->  one line per phase header
Lives are topped up so the bot keeps playing; counts are per minute of play.
"""
import subprocess, sys, pathlib, concurrent.futures as cf

ROOT = pathlib.Path(__file__).resolve().parent.parent
ROM = sys.argv[1] if len(sys.argv) > 1 else "build/bf_darts.nes"
FRAMES = 3300
SKIP = 700                      # game start + phase intro
COMBAT = [0, 1, 2, 4, 5, 6, 8, 9, 10, 12, 13, 14]


def run(h):
    pokes = []
    if h:
        pokes = [f"299:3B={h - 1:02X}"] + [f"300:{x:02X}=FF" for x in range(0x8A, 0x90)]
    pokes += [f"{f}:41=05" for f in range(600, FRAMES, 300)]
    out = ROOT / "test" / "out" / f"sweep{h:02d}"
    subprocess.run([sys.executable, str(ROOT / "tools" / "run.py"), ROM, str(out), "--bot",
                    "--frames", str(FRAMES), "--input", "60-63:start", "--poke", ";".join(pokes),
                    "--ram", "0x3b,0x88,0x0640,0x0642,0x0643,0x8a,0x8b,0x8c,0x8d,0x8e,0x8f",
                    "--timeout", "300"], capture_output=True)
    rows = [[int(v, 16) if i else int(v) for i, v in enumerate(l.split("\t"))]
            for l in open(out / "ram.tsv")][SKIP:]
    thrown = hits = pthrown = pops = 0
    for a, b in zip(rows, rows[1:]):
        for s in (4, 5):
            if not a[s] and b[s]:
                thrown += 1
            if a[s] and not b[s] and a[2] < 0x80 and b[2] < a[2]:
                hits += 1
        if not a[3] and b[3]:
            pthrown += 1
        if a[3] and not b[3] and any(a[i] == 2 and b[i] == 1 for i in range(6, 12)):
            pops += 1
    mins = len(rows) / 3600
    return h, rows[-1][1], thrown / mins, hits / mins, pthrown / mins, pops / mins


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(4) as ex:          # at most 4 emulators at once
        res = list(ex.map(run, COMBAT))
    print("header  loaded  enemy-throws/min  hits-on-P1/min  P1-throws/min  dart-pops/min")
    for h, hl, t, hi, pt, po in res:
        print(f"{h:6d}  {hl:6d}  {t:16.1f}  {hi:14.1f}  {pt:13.1f}  {po:13.1f}")
