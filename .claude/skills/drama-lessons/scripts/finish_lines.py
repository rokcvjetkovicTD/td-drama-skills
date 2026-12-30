#!/usr/bin/env python3
"""Finish a HappyWan clip that holds only some lines of its range, or parts of a long line (a one-speaker "coverage" clip).

    python3 finish_lines.py <clip_id> <raw.mp4> [<dialogue plan.json>]                          (run from the ad folder)

Why: finish_wan.sh takes a first and a last line and checks every line between them. A clip with one speaker holds 23, 25 and
27 (24 and 26 are the other speaker's, in another clip), or half of a long line: every line in between came out as "not
found", got a caption nobody speaks, and a line with a planned pause in the middle read as DRAGGED against its take.
What it does: reads the clip's dialogue plan (tmp/dlg/<clip_id>_plan.json, the one Audio 1 was built from: "lines" with
speaker, start, end, file, text), adds those parts to lines.json as lines of their own (a block of numbers from 901 up),
with their own takes (a part's "caption" key, when it has one, is what the captions show: 26, not Twenty-six), gives the clip's plan.json entry that block as first, last and line_times, runs finish_wan.sh <clip_id>
<raw> <first> <last> full, and takes the block out again, also after an error. Nothing else in plan.json or lines.json is
touched (each change is one read, change and write under a lock), so two clips can be finished at the same time.
Makes scenes/<clip_id>.mp3 from the clip's Audio 1 when it is missing. The checks and outputs are finish_wan.sh's."""
import fcntl, json, os, re, shutil, signal, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FIN = os.path.join(HERE, "finish_wan.sh")

def change(path, fn):
    """one read-change-write of a json file under a lock"""
    os.makedirs("tmp", exist_ok=True)
    with open(f"tmp/.{os.path.basename(path)}.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); d = json.load(open(path)); r = fn(d)
        json.dump(d, open(path + ".new", "w"), indent=1, ensure_ascii=False); os.replace(path + ".new", path); return r

def entry(p, cid):
    for c in p.get("clips") or [c for l in p.get("locations", []) for c in l.get("clips", [])]:
        if c.get("id") == cid: return c
    sys.exit(f"{cid} is not in plan.json's " + ("list \"clips\": a new clip goes into both lists, its place's (locations) and that one" if p.get("clips") else "locations"))

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    cid, raw = sys.argv[1], sys.argv[2]; dp = sys.argv[3] if len(sys.argv) > 3 else f"tmp/dlg/{cid}_plan.json"
    D = json.load(open(dp))["lines"]; base = os.path.dirname(dp); L = json.load(open("lines.json"))
    label = {v["name"]: v.get("label", "") for v in L.values()}
    if not os.path.exists(f"scenes/{cid}.mp3"):
        a1 = next((f for f in (f"tmp/dlg/{cid}_audio1.wav", f"tmp/dlg/{cid}_audio.wav") if os.path.exists(f)), None)
        # an ad whose speech comes from the prompt has no Audio 1 and no takes (R14, R16 since 2026-12-28): the plan's parts need no "file" then
        if a1: subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", a1, "-c:a", "libmp3lame", "-b:a", "192k", f"scenes/{cid}.mp3"], check=True)
        elif any(x.get("file") for x in D): sys.exit(f"no Audio 1 for {cid}")
    def add(d):
        n = 901
        while any(str(k) in d for k in range(n, n + len(D))): n += 10
        for i, x in enumerate(D):
            d[str(n + i)] = {"n": n + i, "label": label.get(x["speaker"], ""), "name": x["speaker"], "text": x.get("caption", x["text"]), "direction": "", "spoken": x["text"]}
        return n
    # a run that is stopped from outside (timeout, TaskStop) also puts the two files back: without a handler SIGTERM ends
    # Python without its finally, and the 901 block stayed in lines.json and plan.json (C20_GIFTTAG_EN, 2026-12-24)
    for sig in (signal.SIGTERM, signal.SIGHUP): signal.signal(sig, lambda n, _: sys.exit(128 + n))
    n0 = change("lines.json", add); nums = list(range(n0, n0 + len(D))); takes = []; old = {}; run = None
    try:
        for n, x in zip(nums, D):
            if not x.get("file"): continue
            f = next((q for q in (x["file"], os.path.join("tmp", x["file"]), os.path.join(base, os.path.basename(x["file"]))) if os.path.exists(q)), None)
            if not f: sys.exit(f"take not found: {x['file']}")
            t = f"takes/lines/{n:03d}_{x['speaker']}.wav"; shutil.copy(f, t); takes.append(t)
        def block(p):
            c = entry(p, cid); old.update({k: c.get(k) for k in ("first", "last", "line_times")})
            c.update(first=nums[0], last=nums[-1], line_times={str(n): [x["start"], x["end"]] for n, x in zip(nums, D)})
        change("plan.json", block)
        print(f"{cid}: " + " | ".join(f"{n} {x['speaker']} {x['start']}-{x['end']} {x['text'][:40]}" for n, x in zip(nums, D)), flush=True)
        run = subprocess.Popen(["bash", FIN, cid, raw, str(nums[0]), str(nums[-1]), "full"], start_new_session=True); r = run.wait()
    finally:
        if run and run.poll() is None:                    # stopped in the middle: the steps finish_wan.sh started end with it
            try: os.killpg(run.pid, signal.SIGTERM)
            except ProcessLookupError: pass
        def back(p):
            c = entry(p, cid)
            for k, v in old.items():
                if v is None: c.pop(k, None)
                else: c[k] = v
        if old: change("plan.json", back)
        change("lines.json", lambda d: [d.pop(str(n), None) for n in nums] and None)
        for t in takes: os.path.exists(t) and os.remove(t)
        print(f"{cid}: plan.json and lines.json as before", flush=True)
    sys.exit(r)

if __name__ == "__main__":
    main()
