#!/usr/bin/env python3
"""What Command Center wants beside the final (td_task: package.how, sendWith; read them again that day): final/shots.json (every shot from 0 to the end; the first shot of each generation
with its prompt, model, references and settings) and final/package.zip with package.json, clips/ exactly as they were generated, overlays/, sfx/ and music/ (stored, not compressed).
Model from C20_GIFTTAG_EN (228 shots, 68 generations, 415 MB, 2026-12-29). Needs shotlist.py: S = every shot {f: film frame, n: frames, clip: raw clip, a, b: its frames in the raw clip,
part, s: the entry of the edit list, src}, J = every generation {prompt, model, refs, seconds, res, audio}; rawcuts.json = the cuts inside each raw clip; all_caps.json from
finish_master_example.py; w*.json = Whisper word times of the final.   python3 pack.py [zip]"""
import sys, json, re, os, glob, difflib, shutil, subprocess
import numpy as np, cv2
sys.path.insert(0, "tmp/final"); sys.path.insert(0, "tmp"); from shotlist import S, J
FPS = 24; HOOK_END = next(s["f"] for s in S if s["clip"] == "S03a_t1")                      # intro 1 is the living room; the body starts in the hallway
RC = json.load(open("tmp/final/rawcuts.json")); LINES = json.load(open("lines.json")); CAPS = json.load(open("tmp/final/all_caps.json"))
# ---- the words of every shot: the captions' own text, at the times whisper heard them
num = {"26": "twenty six", "8": "eight", "500,000": "five hundred thousand", "500": "five hundred", "000": "thousand", "40": "forty", "90": "ninety", "2.0": "two o", "2": "two", "0": "o", "11": "eleven", "6": "six"}
def norm(t):
    o = []
    for w in re.sub(r"[^a-z0-9.,' ]", " ", t.lower().replace("’", "'").replace("-", " ").replace("okay", "ok")).split(): w = w.strip(".,'"); o += num.get(w, w).split()
    return o
W = sorted(sum((json.load(open(f)) for f in sorted(glob.glob("tmp/final/w[1-4].json"))), [])); hw = [(w, k) for k, x in enumerate(W) for w in norm(x[2])]
T = [[w, i, None] for i, c in enumerate(CAPS) for w in c[2].split()]; cw = [(w, k) for k, t in enumerate(T) for w in norm(t[0])]
for op, a, b, c, d in difflib.SequenceMatcher(None, [w for w, _ in cw], [w for w, _ in hw], autojunk=False).get_opcodes():
    if op == "equal":
        for x, y in zip(range(a, b), range(c, d)):
            t = T[cw[x][1]]; s, e = CAPS[t[1]][0] / FPS, CAPS[t[1]][1] / FPS; m = (W[hw[y][1]][0] * .35 + W[hw[y][1]][1] * .65)
            if t[2] is None: t[2] = min(max(m, s), e)
for i, c in enumerate(CAPS):                                                                  # words whisper wrote differently: evenly between their neighbours
    q = [t for t in T if t[1] == i]
    for k, t in enumerate(q):
        if t[2] is None: t[2] = (c[0] + (c[1] - c[0]) * (k + .5) / len(q)) / FPS
sw = [(w, n) for n in sorted(LINES, key=int) for w in norm(LINES[n]["text"])]; who = {}
for op, a, b, c, d in difflib.SequenceMatcher(None, [w for w, _ in cw], [w for w, _ in sw], autojunk=False).get_opcodes():
    if op == "equal":
        for x, y in zip(range(a, b), range(c, d)): who.setdefault(T[cw[x][1]][1], []).append(LINES[sw[y][1]]["name"])
WHO = [max(set(who[i]), key=who[i].count) if i in who else None for i in range(len(CAPS))]
for i in range(len(WHO)): WHO[i] = WHO[i] or WHO[i - 1]
def says(f, n):
    o = []; a, b = f / FPS, (f + n) / FPS
    for w, i, t in T:
        if a <= t < b:
            if not o or o[-1][0] != WHO[i]: o.append([WHO[i], []])
            o[-1][1].append(w)
    return " / ".join(f"{'Voice-over' if w in ('VO', 'Narrator') else w}: {' '.join(x)}" for w, x in o)
# ---- framing and camera move, from the prompt's own shot row
def cam(d):
    if "sideways" in d: return "slow slide on a dolly to screen-" + re.search(r"screen-(\w+), one smooth", d)[1]
    if "decisive" in d: return "fast push-in on a dolly, then it holds"
    if "slowly forward" in d: return "slow push-in on a dolly"
    if "slowly backward" in d: return "slow pull-back that opens the room"
    if "glides backward ahead" in d: return "the camera leads her, moving backward"
    if "focus pulls" in d: return "still camera, the focus goes from the clock to her face"
    return "still camera"
FREE = {"rep_table": ("the full plate she left on the kitchen table", "slow camera move with depth on a still", "locations/F1_table.png", "F1_table_t1"), "rep_gym2": ("the empty gym: a rack of dumbbells and a kettlebell", "slow camera move with depth on a still", "locations/F1_gym.png", "F1_gym_t1"),
        "end_st_dress": ("clothes on the rail, the dress among them", "slow push-in with depth on a still", "locations/L09b_master.png", "L09b_N_t1"), "end_st_drawer": ("the chest of drawers, one drawer too full to close", "slow push-in with depth on a still", "locations/L09b_master_oak.png", "L09b_N_t1"),
        "end_st_clockbed": ("the made bed and the clock in the morning", "slow slide with depth on a still", "locations/L09b_master.png", "L09b_N_t1"), "end_st_street": ("a brick terrace before sunrise, one window is lit", "slow slide with depth on a still", "locations/L09d_set_W.png", "L09d_W_t1"),
        "end_st_window": ("the lit window", "slow push-in with depth on a still", "locations/L09d_set_W.png", "L09d_W_t1"), "end_st_gifts": ("the pouch, the cup, the spoon, the frother and the present on the table", "slow push-in with depth on a still", "locations/L09g_set_G.png", "L09g_G_t1"),
        "end_st_pouch": ("the Coffee 2.0 pouch in front of the present", "slow push-in with depth on a still", "locations/L09g_set_G.png", "L09g_G_t1"), "end_st_tag": ("the present with the tag 'Sarah' and the cup", "slow push-in with depth on a still", "locations/L09g_set_G.png", "L09g_G_t1"),
        "line_spike": ("the ringing alarm clock, a cold line of light jumps higher and higher", "still camera; our own drawing over clip L07x_t1 (3.04 to 4.42 s)", None, "L07x_t1"), "line_calm": ("the clock in warm light, a smooth golden line", "still camera; our own drawing over clip L07x_t1 (4.67 to 5.96 s)", None, "L07x_t1")}
LABEL = [(1899, 1952, "THAT EVENING"), (3811, 3850, "WEEK 1"), (4017, 4050, "WEEK 3"), (4218, 4269, "WEEK 5"), (4286, 4331, "SIX WEEKS LATER"), (10174, 10225, "EIGHT WEEKS LATER")]
def clean(t):
    """our own working notes out of the description: line numbers, clip ids, who decided what and when"""
    t = re.sub(r"^\d\d(/\d\d)?\s+(to his face: )?", "", t); t = re.sub(r"[:,]? one push-in, no cut", "", t); t = re.sub(r"\s*\((cropped|L0|camera move|clue|editor|card|her voice runs|the theme|its own rattle|heard on|S0)[^)]*\)", "", t); t = re.sub(r"\s*\(L\w+\)", "", t)
    return t.replace("over Sarah's shoulder: ", "").replace("over Charlotte's shoulder: ", "").strip()
def desc(s):
    c = s["clip"]; z = s["s"].get("zoom"); ed = []
    if z: ed.append(f"cropped to {round(z * 100)} %")
    if c in ("L03w_b_t1", "L04w_t1"): ed.append("held still in the edit" + (", cropped to 105 %" if c == "L03w_b_t1" else ""))      # the clip drifted: our locked copy is in the cut
    if "fade=t=out" in str(s["s"].get("grade")): ed.append("ends in the white flash")
    if "fade=t=in" in str(s["s"].get("grade")): ed.append("starts from the white flash")
    for a, b, l in LABEL:
        if a < s["f"] + s["n"] and b > s["f"] + 2: ed.append(f"label {l}")
    if c in FREE: what, move = FREE[c][:2]; size = ""
    else:
        t = open(f"prompts/{c.rsplit('_', 1)[0]}.txt", encoding="utf-8").read(); rows = re.findall(r"^\d\d\.\d\d-\d\d\.\d\d \| ([^\n]*)", t, re.M); row = rows[sum(x <= (s["a"] + s["b"]) / 2 for x in RC[c]["cuts"])]; m = re.match(r"SETUP (\w+)", row)[1]
        d = re.search(rf"^SETUP {m}: ([^\n]*)", t, re.M)[1]; size = d.split(",")[0]; move = cam(d); what = clean(s["s"].get("note") or "")
        if s["part"] == "mirror": what = {"Z": "her hand closes the zip of the dress", "M": "she sees herself in the mirror", "O": "her face, close", "N": "she looks down the dress", "C": "she laughs in disbelief"}[m]
    return size, move, what, ed
full = lambda t: t if len(t) <= 3000 else t[:2950] + " ... [cut here: 3000 characters is the limit]"
shots, parts, seen = [], {"I1": [], "body": []}, set()
for s in S:
    c = s["clip"]; size, move, what, ed = desc(s); a, b = round(s["f"] / FPS, 3), round((s["f"] + s["n"]) / FPS, 3); w = f"{size}: {what}" if size and what else size or what; w += f" [edit: {'; '.join(ed)}]" if ed else ""
    if len(w) > 200: w = f"{size.split(' of ')[0]}: {what}" + (f" [edit: {'; '.join(ed)}]" if ed else "")
    assert len(w) <= 200, w
    q = {"from": a, "to": b, "what": w[:200]}; g = FREE[c][3] if c in FREE else c
    if g not in seen:
        seen.add(g)
        if g in J and c not in FREE or c.startswith("line_"):
            j = J[g]; q.update(prompt=full(j["prompt"]), model=j["model"], refs=[os.path.splitext(os.path.basename(r))[0] for r in j["refs"]][:10], settings=(f"9:16, {j['res']}, {j['seconds']} s, sound on; " + ("guide audio " + ", ".join(os.path.basename(x) for x in j["audio"]) if j.get("audio") else "no guide audio"))[:200])
        else:
            j = json.load(open(f"tmp/{g}.json")); q.update(prompt=full(j["prompt"]), model="byteplus/seedream-5-5-261028", refs=[os.path.splitext(os.path.basename(str(r)))[0] for r in (j.get("image") or [])][:10], settings=f"still {j['size']}, then a camera move with depth made in the edit (no generation)")
    shots.append(q); parts["I1" if s["f"] < HOOK_END else "body"].append({"clip": f"{c}.mp4", "in": round(s["a"] / FPS, 3), "out": round(s["b"] / FPS, 3), "from": a, "to": b, "says": says(s["f"], s["n"]), "motion": f"{size + ', ' if size else ''}{move}" + (f"; {'; '.join(x for x in ed if not x.startswith('label'))}" if any(not x.startswith("label") for x in ed) else "")})
for x, y in zip(shots, shots[1:]): assert abs(x["to"] - y["from"]) < .0015, (x, y)
os.makedirs("final", exist_ok=True); json.dump({"kind": "final", "intro": "I1", "shots": shots}, open("final/shots.json", "w"), ensure_ascii=False, indent=1)
print(len(shots), "shots,", sum("prompt" in q for q in shots), "generations with their prompt; end", shots[-1]["to"], "; intro 1 ends at", HOOK_END / FPS, "; without words:", sum(not p["says"] for v in parts.values() for p in v)); print(os.path.getsize("final/shots.json") // 1024, "KB")
json.dump(parts, open("tmp/final/parts.json", "w"), ensure_ascii=False, indent=1)
# ---- the package
SPOT = {"L01_room.mp3": "the room of the living room", "fam_loop.wav": "the family behind the door, muffled", "L02_morning_room.mp3": "the quiet house in the evening", "K2M_whoosh.mp3": "the white flash", "impact_low_phone.wav": "the white flash", "K2M_sip.mp3": "her first sip",
        "S05a_cupboards2.wav": "she searches the cupboards", "K2M_weights.mp3": "the gym", "K2M_plate.mp3": "the plate", "K2M_scoop.mp3": "the scoop", "K2M_birds.mp3": "birds outside", "rest_cutlery.mp3": "the table of the dinner", "rest_glass.mp3": "a glass at the table",
        "rest_laugh.mp3": "the family laughs", "ring.wav": "the alarm clock (from the clip's own ringing)", "clock_tick.wav": "three ticks of the clock", "lib_bed_room_air.wav": "room tone under the voices", "L03_roomtone_hp80.wav": "room tone under the voices"}
LISTS = [("edl_opening_v5.json", 0, 4278), ("edl_dinner_hallway_v12.json", 4855, 1640), ("edl_kitchen_v8.json", 6495, 3677), ("edl_call_v1.json", 10172, 1121), ("edl_ending_v1.json", 11293, 1653)]
def sounds():
    sfx, own = [], []; H = HOOK_END / FPS
    def put(o, **k):
        if k["from"] < H < k["to"]: o += [{**k, "part": "I1", "to": round(H, 3)}, {**k, "part": "body", "from": round(H, 3), **({"in": round(k["in"] + H - k["from"], 3)} if "in" in k else {})}]
        else: o.append({**k, "part": "I1" if k["from"] < H else "body"})
    for n, at, L in LISTS:
        d = json.load(open(n)); put(sfx, file=os.path.basename(d["bed"]), **{"from": round(at / FPS, 3), "to": round((at + L) / FPS, 3)}, what=f"{SPOT[os.path.basename(d['bed'])]}, {d['bed_under']} dB under them", loop=True)
        for l in d["layers"]:
            f = os.path.basename(l["file"])
            if f.startswith(("ACT1", "K2M_v3")): continue
            a = l.get("in", 0); b = l.get("out") or float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", l["file"]], capture_output=True, text=True).stdout); t = at / FPS + l["at"]; e = min(t + l.get("loop", b - a), (at + L) / FPS)
            if l["file"].startswith("raw/"): put(own, clip=re.sub(r"_smooth", "", f), **{"in": round(a, 3), "from": round(t, 3), "to": round(e, 3)}, what="the clip's own sound, laid by itself"); continue
            put(sfx, file=f, **{"in": round(a, 3), "from": round(t, 3), "to": round(e, 3)}, what=SPOT[f]); SRC[f] = l["file"]
        SRC[os.path.basename(d["bed"])] = d["bed"]
    put(sfx, file="L03_roomtone_hp80.wav", **{"from": 178.25, "to": round(4855 / FPS, 3)}, what=SPOT["L03_roomtone_hp80.wav"] + ", 25 dB under them", loop=True); SRC["L03_roomtone_hp80.wav"] = "sfx/L03_roomtone_hp80.wav"
    return sorted(sfx, key=lambda x: x["from"]), sorted(own, key=lambda x: x["from"])
SRC = {}
MUSIC = [("ACT1_v1_short.wav", "ACT1_v1 (piano over warm strings, shortened by whole bars)", 0.0, 0.0, 100.125), ("K2M_v3A.mp3", "K2M_v3A (the ad's theme)", 99.875, 8.75, 177.75 + .5), ("K2M_v3A.mp3", "K2M_v3A (the ad's theme)", 178.25, 87.125, 4855 / 24), ("K2M_v3A.mp3", "K2M_v3A (the ad's theme)", 4855 / 24 + .6, 56.2, 4855 / 24 + 37.82),
         ("ACT1_v1.mp3", "ACT1_v1 (piano over warm strings)", 4855 / 24 + 51, 111.35, 6495 / 24), ("K2M_v3A.mp3", "K2M_v3A (the ad's theme)", 6495 / 24, 0.0, 6495 / 24 + 43.69), ("K2M_v3A.mp3", "K2M_v3A (the ad's theme)", 6495 / 24 + 76.83, 36.61, 10172 / 24), ("K2M_v3B_end.wav", "K2M_v3B (the same theme for the last act, one bar longer)", 10172 / 24, 0.0, 12946 / 24)]
def captions():
    s = open("tmp/final/all.ass", encoding="utf-8").read(); hd = s[:s.index("Dialogue:")]; info = dict(x.split(": ", 1) for x in hd.split("[V4+ Styles]")[0].strip().split("\n")[1:]); H = HOOK_END / FPS; o = {}
    for part in ("I1", "body"):
        pos = {}
        for m in re.finditer(r"^Dialogue: 0,([^,]+),[^,]+,TV,,(\d+),(\d+),(\d+),,\{([^}]*)\}", s, re.M):
            t = sum(float(p) * k for p, k in zip(m[1].split(":"), (3600, 60, 1)))
            if (t < H) == (part == "I1"): pos[m[5]] = pos.get(m[5], 0) + 1
        o[part] = {"script_info": info, "style_format": re.search(r"^Format: Name.*$", hd, re.M)[0], "styles": re.findall(r"^Style: .*$", hd, re.M), "event_format": re.search(r"^Format: Layer.*$", hd, re.M)[0], "dialogue_margins": {"MarginL": 0, "MarginR": 0, "MarginV": 0, "note": "0 = the style's own"},
                   "override_tags": {k: f"{v} lines" for k, v in sorted(pos.items(), key=lambda x: -x[1])}, "override_note": r"every line stands alone, bottom centre at \pos(540,y); y is chosen per shot so that the words never cover a mouth, eyes or the product and stay inside 1:1", "line_break": r"\N, two lines at most",
                   "fonts": ["Inter-Medium.otf"], "animation": "none: a line appears and goes on a frame, no fade, no word highlight", "background": "none: white letters with a thin black outline (2.6) and a soft shadow (1.2)"}
    return o
def package():
    sys.path.insert(0, "tmp"); import energy_line as E; P = "tmp/pack"; shutil.rmtree(P, ignore_errors=True); [os.makedirs(f"{P}/{d}") for d in ("clips", "overlays", "sfx", "music")]
    ln = lambda a, b: os.link(os.path.realpath(a), b); clips = sorted({s["clip"] for s in S} | {"L07x_t1"}); src = {s["clip"]: s["src"] for s in S}
    sfx, own = sounds(); clips = sorted(set(clips) | {o["clip"][:-4] for o in own})
    for c in clips: ln(f"raw/{c}.mp4" if c in J else src[c], f"{P}/clips/{c}.mp4")                    # a generated clip exactly as it came, never our smoothed or repaired copy
    for f, a in SRC.items(): ln(a, f"{P}/sfx/{f}")
    for f in sorted({m[0] for m in MUSIC}): ln(f"music/{f}", f"{P}/music/{f}")
    ov = []
    for (png, z, up, full, dn), n in zip(__import__("finish").LABELS, ("label_that_evening", "label_week_1", "label_week_3", "label_week_5", "label_six_weeks_later", "label_eight_weeks_later")):
        shutil.copy(png, f"{P}/overlays/{n}.png"); ov.append({"file": f"{n}.png", "part": "body", "from": round(z / FPS, 3), "to": round((full + dn) / FPS, 3), "at": "full frame, 480x854", "animation": f"fades in over {up} frames and out over {dn}"})
    for n, C, w, col, k in (("line_spike", E.jag(E.SPIKE), 7, E.COLD, .95), ("line_calm", E.curve(E.CALM), 9, (.30, .66, 1.0), 1.0)):      # the whole line as light on black: its brightness is its alpha
        x = E.light(np.zeros((E.H, E.W, 3), np.uint8), E.layer(C, 0, 1, w), col, k).astype(np.float32); al = x.max(2); rgb = np.where(al[..., None] > 0, x / np.maximum(al, 1)[..., None] * 255, 255); cv2.imwrite(f"{P}/overlays/{n}.png", np.dstack([rgb, al]).round().astype(np.uint8))
        s = next(s for s in S if s["clip"] == n); ov.append({"file": f"{n}.png", "part": "body", "from": round(s["f"] / FPS, 3), "to": round((s["f"] + s["n"]) / FPS, 3), "at": "full frame, 1080x1920, over clip L07x_t1 (screen)", "animation": "drawn from the left with the words; already in clips/" + n + ".mp4"})
    mus = [{"file": f, "track": t, "part": p, "from": round(max(a, lo), 3), "to": round(min(b, hi), 3), "in": round(i + max(0, lo - a), 3)} for f, t, a, i, b in MUSIC for p, lo, hi in (("I1", 0, HOOK_END / FPS), ("body", HOOK_END / FPS, 1e9)) if min(b, hi) > max(a, lo)]
    q = {"size": "480x854", "fps": 24, "parts": parts, "captions": captions(), "overlays": sorted(ov, key=lambda x: x["from"]), "sfx": sfx, "clip_sound": own, "music": mus}
    json.dump(q, open(f"{P}/package.json", "w"), ensure_ascii=False, indent=1); shutil.copy(f"{P}/package.json", "final/package.json"); z = os.path.abspath("final/package.zip")
    if os.path.exists(z): os.remove(z)
    subprocess.run(["zip", "-0", "-q", "-r", z, "package.json", "clips", "overlays", "sfx", "music"], cwd=P, check=True)
    print(len(clips), "clips,", len(ov), "overlays,", len(SRC), "sound files,", len({m[0] for m in MUSIC}), "tracks;", round(os.path.getsize(z) / 1048576, 1), "MB")
if __name__ == "__main__" and "zip" in sys.argv: package()
