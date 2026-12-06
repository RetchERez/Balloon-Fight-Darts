"""Full-game check: play through every phase into loop 2 with the bot, clearing enemies by poke.

python tools/fullrun.py [ROM]  ->  test/out/full1p, test/out/full2p
Every 450 frames the enemies are cleared ($8A-$8F = FF) and lives topped up, so the run walks
through all 16 phases, the bonus stages and into the second loop. Prints the phase order seen,
dart activity per phase and any stretch where the game stopped advancing.
"""
import subprocess, sys, pathlib, itertools, concurrent.futures as cf

ROOT = pathlib.Path(__file__).resolve().parent.parent
ROM = sys.argv[1] if len(sys.argv) > 1 else "build/bf_darts.nes"
FR = 42000
RAM = "0x3b,0x16,0xc8,0x41,0x42,0x0640,0x0641,0x0642,0x0643,0x19"


def run(name, inp):
    pokes = []
    for f in range(900, FR, 450):
        pokes += [f"{f}:{x:02X}=FF" for x in range(0x8A, 0x90)] + [f"{f}:41=05", f"{f}:42=05"]
    out = ROOT / "test" / "out" / name
    subprocess.run([sys.executable, str(ROOT / "tools" / "run.py"), ROM, str(out), "--bot", "--frames", str(FR),
                    "--input", inp, "--poke", ";".join(pokes), "--ram", RAM,
                    "--shots", ",".join(str(f) for f in range(300, FR, 150)), "--timeout", "2400"],
                   capture_output=True)
    rows = [[int(v, 16) if i else int(v) for i, v in enumerate(l.split("\t"))] for l in open(out / "ram.tsv")]
    order = [k for k, _ in itertools.groupby(r[1] for r in rows)]
    act = {}
    for a, b in zip(rows, rows[1:]):
        for s in range(6, 10):
            if not a[s] and b[s]:
                act.setdefault(b[1], [0, 0, 0, 0])[s - 6] += 1
    still = max(sum(1 for _ in g) for _, g in itertools.groupby(r[10] for r in rows))
    return name, order, act, still, rows[-1]


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(2) as ex:
        res = list(ex.map(lambda a: run(*a), [("full1p", "60-63:start"), ("full2p", "60-61:select;90-93:start")]))
    for name, order, act, still, last in res:
        print(name)
        print("  phase headers in order:", " ".join(f"{h:X}" for h in order))
        print("  darts thrown per header (P1, P2, enemy, enemy):")
        for h in sorted(act):
            print(f"    {h:2X}: {act[h]}")
        print("  longest stretch with frame counter $19 unchanged:", still)
        print("  last row:", last)
