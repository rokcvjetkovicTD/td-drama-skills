"""Test bench: turn an untested technique into a lesson with a cheap A/B pair (process.md section 9).
The tests live in reference/test_bench.json. A = the short prompt as we write it today, B = A plus the test's wording
in its block. One change per test, 4 to 6 s per clip (about 0.5 USD each at 480p). Money rules unchanged: price both
with router.py estimate and ask before running.
Run from the ad folder:
  python3 test_bench.py list
  python3 test_bench.py make <test> prompts/TEST_<test>_A.txt tmp/TEST_<test>_A.json [--audio scenes/S01.mp3 --from 3.2] [--dur 5]
        writes prompts/TEST_<test>_B.txt and tmp/TEST_<test>_B.json (same references), sets both durations, and with
        --audio cuts the scene-audio window both clips use (at least 1.8 s, Seedance's minimum)
  python3 test_bench.py measure <test> <A.mp4> <B.mp4> [frame.png]
        side-by-side frames of A and B at 0, 1, 2, 3 and 4 s in tmp/TEST_<test>_AB.png, the test's question, and for
        opens_on_frame the similarity (SSIM) of the frame and each clip's first frame
  python3 test_bench.py record <test> <A|B|tie> "<evidence>" --ad <AD_CODE>
        stores the result; a B win adds the test's rule as a candidate lesson, an A win or a tie adds what did not help"""
import json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REG = os.path.join(HERE, "..", "reference", "test_bench.json")
D = json.load(open(REG, encoding="utf-8"))
T = {t["id"]: t for t in D["tests"]} | {t["name"]: t for t in D["tests"]}
args = sys.argv[1:]
opt = lambda k, d=None: args[args.index(k) + 1] if k in args else d
if not args: sys.exit(__doc__)
cmd = args[0]


def save():
    json.dump(D, open(REG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if cmd == "list":
    print("| Test | Name | Status | Needs |\n|---|---|---|---|")
    for t in D["tests"]:
        print(f"| {t['id']} | {t['name']} | {t['status']}{(': ' + t['result']) if t.get('result') else ''} | {t['needs']} |")
    n = sum(1 for t in D["tests"] if t["status"] == "open")
    print(f"\n{n} open test(s); about {2 * 5 * 0.105:.2f} USD per test (two 5 s clips at 480p, before the estimate)")
    sys.exit()

t = T.get(args[1]) if len(args) > 1 else None
if not t: sys.exit(f"unknown test '{args[1] if len(args) > 1 else ''}'; see: test_bench.py list")

if cmd == "make":
    a_txt, a_body = args[2], args[3]; dur = int(opt("--dur", 5))
    if t["status"] == "blocked": sys.exit(f"{t['id']} is blocked: {t['needs']}")
    if not t["wording_b"]: sys.exit(f"{t['id']} is an observation test: {t['measure']}")
    if not 4 <= dur <= 30: sys.exit("duration must be 4 to 30 s")
    P = open(a_txt, encoding="utf-8").read()
    blk = t["block"]
    m = re.search(rf"^{re.escape(blk.rstrip(':'))}[^\n]*$", P, re.M) if blk else None
    if m:   # append the wording at the end of that block's paragraph
        end = P.find("\n\n", m.end()); end = len(P) if end < 0 else end
        PB = P[:end].rstrip() + " " + t["wording_b"] + P[end:]
    else:
        PB = P.rstrip() + "\n" + t["wording_b"] + "\n"; print(f"block '{blk}' not found: the wording went to the end")
    b_txt = a_txt.replace("_A.txt", "_B.txt") if "_A.txt" in a_txt else a_txt + ".B.txt"
    open(b_txt, "w", encoding="utf-8").write(PB)
    body = json.load(open(a_body)); body["duration"] = dur
    if "--audio" in args:
        src, start = opt("--audio"), float(opt("--from", 0))
        cut = f"tmp/TEST_{t['id']}.mp3"; os.makedirs("tmp", exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(dur), "-i", src, cut], check=True)
        L = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", cut],
                                 capture_output=True, text=True).stdout or 0)
        if L < 1.8: sys.exit(f"the audio window is {L:.1f} s; Seedance needs at least 1.8 s")
        for x in body["content"]:
            if x.get("type") == "audio_url": x["audio_url"]["url"] = "@file:" + os.path.abspath(cut)
    for x in body["content"]:
        if x.get("type") == "text": x["text"] = P
    json.dump(body, open(a_body, "w"), ensure_ascii=False, indent=1)
    bb = json.loads(json.dumps(body))
    for x in bb["content"]:
        if x.get("type") == "text": x["text"] = PB
    b_body = a_body.replace("_A.json", "_B.json") if "_A.json" in a_body else a_body + ".B.json"
    json.dump(bb, open(b_body, "w"), ensure_ascii=False, indent=1)
    print(f"{t['id']} {t['name']}: A {a_txt} + {a_body}; B {b_txt} + {b_body}; {dur} s each")
    print(f"Next: preflight both, price both with router.py estimate (about {2 * dur * 0.105:.2f} USD), ask, run as one batch, then measure.")
    sys.exit()

if cmd == "measure":
    A, B = args[2], args[3]; frame = args[4] if len(args) > 4 else None
    os.makedirs("tmp", exist_ok=True); rows = []
    for i, v in enumerate((A, B)):
        out = f"tmp/_tb_{i}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-vf", "fps=1,scale=-2:400,tile=5x1", "-frames:v", "1", out], check=True)
        rows.append(out)
    sheet = f"tmp/TEST_{t['id']}_AB.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", rows[0], "-i", rows[1], "-filter_complex", "vstack=2", sheet], check=True)
    print(f"A (top) and B (bottom), 1 frame per second: {sheet}")
    if frame and t["name"] == "opens_on_frame":
        for lab, v in (("A", A), ("B", B)):
            r = subprocess.run(["ffmpeg", "-v", "info", "-i", frame, "-i", v, "-filter_complex",
                                "[0]scale=480:854,setsar=1[f];[1]trim=end_frame=1,scale=480:854,setsar=1[v];[f][v]ssim", "-f", "null", "-"],
                               capture_output=True, text=True).stderr
            m = re.search(r"All:([0-9.]+)", r); print(f"{lab}: first frame similarity to {frame}: {m.group(1) if m else '?'} (1.0 = identical)")
    print("Question: " + t["measure"])
    sys.exit()

if cmd == "record":
    win, ev = args[2].upper(), args[3]; ad = opt("--ad", "-")
    if win not in ("A", "B", "TIE"): sys.exit("winner must be A, B or tie")
    t["status"] = "done"; t["result"] = f"{win} ({ad}: {ev})"; save()
    rule = t["rule_if_b"] if win == "B" else f"Tested without effect ({t['name']}): '{t['wording_b'][:90]}' did not beat the prompt without it; do not add it."
    lp = os.path.join(HERE, "lesson.py")
    r = subprocess.run([sys.executable, lp, "add", "prompts", rule, f"A/B test {t['id']} ({t['name']}) on the test bench.",
                        f"{ad}: {ev}", "--ad", ad], capture_output=True, text=True)
    print(f"{t['id']} recorded: {win}. " + (r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr.strip()[-200:]))
    sys.exit()
sys.exit(__doc__)
