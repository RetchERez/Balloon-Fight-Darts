"""Find screenshot-worthy frames: run phases with the bot, score frames by on-screen dart action.

python tools/shots.py   ->  test/out/shots/<run>/f<frame>.png and sheet.png (8 best frames) per run
"""
import subprocess, sys, pathlib, concurrent.futures as cf
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
ROM = "build/bf_darts.nes"
FR = 3600
RAM = "0x3b,0x0640,0x0641,0x0642,0x0643,0x0662,0x0663,0x0664,0x0665,0x0666,0x0667,0x02f0,0x02f8,0x88,0x89"


def kill_to(h):
    if not h:
        return []
    return [f"299:3B={h - 1:02X}"] + [f"300:{x:02X}=FF" for x in range(0x8A, 0x90)]


RUNS = {
    "phase03": (kill_to(2), "60-63:start"),
    "phase06": (kill_to(5), "60-63:start"),
    "phase10": (kill_to(9), "60-63:start"),
    "phase15": (kill_to(14), "60-63:start"),
    "two_p06": (kill_to(5), "60-61:select;90-93:start"),
    "two_p11": (kill_to(10), "60-61:select;90-93:start"),
}


def run(name):
    pokes, inp = RUNS[name]
    pokes = pokes + [f"{f}:41=05" for f in range(600, FR, 300)] + [f"{f}:42=05" for f in range(600, FR, 300)]
    out = ROOT / "test" / "out" / "shots" / name
    subprocess.run([sys.executable, str(ROOT / "tools" / "run.py"), ROM, str(out), "--bot"] + (["--bot2"] if name.startswith("two") else []) + ["--frames", str(FR),
                    "--input", inp, "--poke", ";".join(pokes), "--ram", RAM,
                    "--shots", ",".join(str(f) for f in range(700, FR, 2)), "--timeout", "400"],
                   capture_output=True)
    rows = {int(l.split("\t")[0]): [int(v, 16) for v in l.split("\t")[1:]] for l in open(out / "ram.tsv")}
    scored = []
    for f in range(700, FR, 2):
        r = rows[f]
        p1, p2, e1, e2 = r[1], r[2], r[3], r[4]
        wind = any(r[5:11])
        popup = r[11] < 0xF0 or r[12] < 0xF0
        sc = (p1 > 0) + (p2 > 0) + 2 * ((e1 > 0) + (e2 > 0)) + 2 * popup + wind
        scored.append((sc, f))
    scored.sort(reverse=True)
    picks = []
    for sc, f in scored:
        if all(abs(f - p) > 90 for p in picks):
            picks.append(f)
        if len(picks) == 8:
            break
    ims = [Image.open(out / f"f{f}.png") for f in sorted(picks)]
    w, h = ims[0].size
    sheet = Image.new("RGB", (w * 4, h * 2))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % 4) * w, (i // 4) * h))
    sheet.save(out / "sheet.png")
    return name, sorted(picks)


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(4) as ex:
        for name, picks in ex.map(run, RUNS):
            print(name, picks)
