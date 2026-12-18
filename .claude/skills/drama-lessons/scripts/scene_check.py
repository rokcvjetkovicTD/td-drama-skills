#!/usr/bin/env python3
"""The scene check (standing steps 6, 7 and 8): the same three looks at every scene, before and after it is paid.

usage (from the ad folder):
    python3 scene_check.py pre  <clip_id>                       before the price, after preflight
    python3 scene_check.py clip <clip_id> <raw.mp4> [<final.mp4>]  after finish_wan.sh (it calls this itself)
    python3 scene_check.py seq  <clip_id> <clip_id> ...            the scene's clips in story order, before the editor

Why (C20_NEIGHBOUR_EN, S01-S05 rejected 2026-12-18 as robotic and broken): every single-clip check passed, and the
faults were all between clips or in what the clip was cut and mixed into: James's gloves gone in one clip, the phone
gone after the hand-over, James across the road with no walk, the same setup on both sides of a join, the end beats
(the hit reactions) cut by the tail, a setup still taken from another place than its camera, and 41 percent of the
sequence in digital silence.

pre   reads plan.json "states" (written at stage 5 with the clip times, one entry per clip):
        "states": {"S04": {"start": {"James": "screen-right by the van, faces Sarah, the box in both arms, tan leather
                   gloves", "Sarah": "...", "set": "gate open, ladder against the tree"}, "end": {...}}}
      - the cut: the previous clip of the same place (plan.json "clips" order) ends as this one starts, item by item;
        a change at the cut is a WARN (show it on screen, or say it is a jump in time);
      - inside the clip: every change from start to end is named in the storyboard;
      - every state item (gloves, a phone, a tray) is written in the prompt;
      - the join: the first row's SETUP is not the previous clip's last SETUP (a jump), unless the clip opens exactly
        on its last frame;
      - each SETUP's still is made from its own Blender view at its own lens, and the view has the set built behind
        the person (an empty grey void means the model will invent that background): a sheet view | still is written;
      - the out point: a last row without a line is an end beat; finish with tail "full" so it stays;
      - the sound plan: plan.json "sound" {"<loc>": {"bed": "sfx/<file>", "under": 22, "foley": [...]}} has a bed.
clip  the final against the raw: length (the end beat kept), first and last shot at least 1 s, speech naturalness
      (speech_natural.py), and dead air in the review copy with the bed (out/<id>_review.mp4).
seq   joins the review copies (or the clips, flagged dry) into out/seq_<first>-<last>.mp4 and writes a sheet with the
      first and last frame of every shot, clip and time on each (tmp/seq_<first>-<last>_sheet.png); flags shots under
      12 frames, the same setup on both sides of a join, dead air over 5 percent, and clip loudness more than 2 LU
      apart. Then look at the sheet (sides, hands, props, wardrobe, what stands behind each person) and listen to the
      sequence twice on headphones: without picture (a street or a dub?) and with it (are the reactions and hits
      long enough?). Only then does the editor get it.
Prints WARN lines and "<clip>: SCENE CHECK n WARNING(S)" or "SCENE CHECK OK".
"""
import glob, json, os, re, subprocess, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
warn = []
W = lambda kind, msg: warn.append(f"WARN {kind:8s} {msg}")
STOP = set("with from that this they them their into onto over under than then very only both each just like".split())


def plan():
    return json.load(open("plan.json", encoding="utf-8"))


def clip_rows(cid):
    """storyboard rows of prompts/<cid>.txt: [(start, end, setup, text)]"""
    p = f"prompts/{cid}.txt"
    if not os.path.exists(p):
        return [], ""
    t = open(p, encoding="utf-8").read()
    rows = [(float(a), float(b), s, x) for a, b, s, x in
            re.findall(r"^(\d+\.\d\d)-(\d+\.\d\d) \| SETUP (\w+)[^:]*:?(.*)$", t, re.M)]
    return rows, t


def keywords(t):
    return [w for w in re.findall(r"[a-z]+", t.lower()) if len(w) > 3 and w not in STOP]


def covered(item, text, share=0.6):
    """share of the item's words that start a word of the text (a stem: 'gloves' matches 'gloved', never 'network')"""
    k = keywords(item)
    if not k:
        return True
    low = text.lower()
    return sum(bool(re.search(r"\b" + re.escape(w[:max(4, len(w) - 2)]), low)) for w in k) / len(k) >= share


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout or 0)


def pcm(p, sr=16000):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", str(sr),
                                         "-f", "f32le", "-"], capture_output=True).stdout, np.float32)


def dead_air(p):
    y = pcm(p); fr = y[: len(y) // 160 * 160].reshape(-1, 160)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    return float((db < -60).mean() * 100) if len(db) else 0.0


def shots(p):
    """cut frames by the mean colour difference of small frames (as flash_check.py); returns ([cut frames], frames, fps)"""
    import cv2
    cap = cv2.VideoCapture(p); fps = cap.get(cv2.CAP_PROP_FPS) or 24; prev = None; i = 0; cuts = []
    while True:
        ok, x = cap.read()
        if not ok:
            break
        g = cv2.resize(x, (96, 170)).astype(np.float32)
        if prev is not None and float(np.abs(g - prev).mean()) > 22:
            cuts.append(i)
        prev = g; i += 1
    return cuts, i, fps


def lufs(p):
    r = subprocess.run(["ffmpeg", "-nostdin", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", r, re.M)
    return float(m[-1]) if m else None


def void_share(png):
    """share of the frame in the blockout's flat background colour (nothing built there)"""
    from PIL import Image
    a = np.asarray(Image.open(png).convert("RGB").resize((90, 160))).astype(int)
    top = a[:20].reshape(-1, 3); vals, cnt = np.unique(top // 4, axis=0, return_counts=True); bg = vals[cnt.argmax()] * 4
    sat = a.max(2) - a.min(2); low = slice(48, 160)        # below the top 30 percent: the sky of an exterior is not a gap
    return float(((np.abs(a[low] - bg).max(2) <= 6) & (sat[low] < 12)).mean())


def pre(cid):
    P = plan(); order = [c["id"] for c in P.get("clips", [])]
    loc_of = {c["id"]: c.get("loc") for c in P.get("clips", [])}
    rows, text = clip_rows(cid)
    if not rows:
        W("prompt", f"prompts/{cid}.txt has no storyboard rows 'SS.SS-SS.SS | SETUP X'")
    st = P.get("states", {})
    me = st.get(cid)
    prev = order[order.index(cid) - 1] if cid in order and order.index(cid) > 0 else None
    same_place = prev and loc_of.get(prev) == loc_of.get(cid)
    if not me:
        W("states", f"plan.json states.{cid} is missing: write start and end (who stands where and faces whom, hands, wardrobe down to gloves and glasses, set pieces)")
    else:
        if same_place and prev in st:
            pe = st[prev].get("end", {})
            for who, now in me.get("start", {}).items():
                if who in pe and not covered(pe[who], now, 0.75):
                    W("cut", f"{prev} -> {cid}, {who}: ends '{pe[who]}' / starts '{now}': show the change on screen or call it a time jump")
        elif same_place:
            W("states", f"plan.json states.{prev} is missing: the cut {prev} -> {cid} cannot be checked")
        for who, end in me.get("end", {}).items():
            start = me.get("start", {}).get(who, "")
            if start and not covered(start, end, 0.75) and not covered(" ".join(set(keywords(end)) - set(keywords(start))), text, 0.5):
                W("inside", f"{who}: starts '{start}', ends '{end}': the storyboard does not show the change")
        for part in ("start", "end"):
            for who, s in me.get(part, {}).items():
                for item in [x.strip() for x in s.split(",") if x.strip()]:
                    if not covered(item, text):
                        W("prompt", f"{who} ({part}): '{item}' is in the states but not in the prompt")
    # small things on the hands and face are dropped by the model as soon as the hands act (C20_NEIGHBOUR_EN S04:
    # James's gloves were in his character line, gone in every shot where he handled the phone): restate them per row
    acc_re = r"\b(gloves?|glasses|spectacles|rings?|watch|earrings?|hat|cap|scarf|mittens)\b"
    act_re = r"\b(hands?|holds?|holding|pulls?|takes?|taps?|types?|gives?|reaches|points|sets?|lifts?|carries|cups)\b"
    for who, s_ in (me or {}).get("start", {}).items():
        for acc in sorted(set(m.group(1) for m in re.finditer(acc_re, s_.lower()))):
            for r in rows:
                if who in r[3] and re.search(act_re, r[3], re.I) and not re.search(r"\b" + acc[:4], r[3].lower()):
                    W("hands", f"{r[0]:05.2f} SETUP {r[2]}: {who}'s hands act but '{acc}' is not restated in the row: the model drops it")
    if rows and same_place:
        prow, _ = clip_rows(prev)
        if prow and prow[-1][2] == rows[0][2] and not re.search(r"opens exactly on", rows[0][3], re.I):
            W("join", f"{prev} ends on SETUP {prow[-1][2]} and {cid} opens on SETUP {rows[0][2]}: the same angle twice is a jump (R41); open on another setup or on the exact last frame")
    loc = loc_of.get(cid) or ""
    pairs = []
    for s in dict.fromkeys(r[2] for r in rows):
        views = sorted(glob.glob(f"blocking/{loc}*_view_{s}.png"), key=os.path.getmtime)
        stills = sorted(glob.glob(f"locations/{loc}*_set_{s}*.png") + glob.glob(f"locations/{loc}*_set_{s}*.jpg"), key=os.path.getmtime)
        if not views:
            W("setup", f"SETUP {s}: no Blender view blocking/{loc}*_view_{s}.png"); continue
        v = void_share(views[-1])
        if v > 0.35:
            W("setup", f"SETUP {s}: {v * 100:.0f} percent of its Blender view is empty background: build what stands behind the person (facades, fence, the van) before its still")
        if not stills:
            W("setup", f"SETUP {s}: no still made from its view (locations/{loc}*_set_{s}.png)")
        pairs.append((s, views[-1], stills[-1] if stills else None))
    if pairs:
        from PIL import Image, ImageDraw
        tiles = []
        for s, v, st_ in pairs:
            for f, lab in ((v, f"{s} view"), (st_, f"{s} still")):
                im = Image.open(f).convert("RGB").resize((180, 320)) if f else Image.new("RGB", (180, 320))
                ImageDraw.Draw(im).text((4, 4), lab, fill=(255, 255, 0)); tiles.append(im)
        sheet = Image.new("RGB", (180 * len(tiles), 320))
        for i, im in enumerate(tiles):
            sheet.paste(im, (180 * i, 0))
        os.makedirs("tmp", exist_ok=True); sheet.save(f"tmp/{cid}_setups.png")
        print(f"tmp/{cid}_setups.png: each setup's Blender view beside its still: same framing, same lens, same things behind the person?")
    if rows and not re.search(r'says|calls out|continues|"', rows[-1][3]):
        print(f"end beat: the last row ({rows[-1][0]:.2f}-{rows[-1][1]:.2f}, SETUP {rows[-1][2]}) has no line: finish with tail 'full' so it stays")
    snd = P.get("sound", {}).get(loc, {})
    if not snd.get("bed") or not os.path.exists(snd["bed"]):
        W("sound", f"plan.json sound.{loc}.bed is missing: no clip of {loc} is reviewed without its bed (R45)")
    for r in rows:
        if re.search(r"calls out|shouts", r[3], re.I) and re.search(r'says|calls out|"', r[3]):
            print(f"distance: {r[0]:.2f} SETUP {r[2]} has a voice from a distance: give it level and air in the mix, not the close sound")


def clip(cid, raw, final=None):
    final = final or f"clips/{cid}.mp4"
    if not os.path.exists(final):
        W("file", f"{final} does not exist"); return
    rows, _ = clip_rows(cid)
    dr, df = dur(raw), dur(final)
    print(f"{final}: {df:.2f} s of the raw {dr:.2f} s")
    if rows and df < min(dr, rows[-1][1]) - 0.6:
        W("end", f"{final} stops at {df:.2f} s but the storyboard runs to {rows[-1][1]:.2f} s: the end beat ({rows[-1][3].strip()[:60]}) is cut; finish with tail 'full'")
    cuts, n, fps = shots(final)
    if cuts:
        first, last = cuts[0] / fps, (n - cuts[-1]) / fps
        cont = bool(rows) and bool(re.search(r"opens exactly on", rows[0][3], re.I))
        if first < 1.0 and not cont: W("shot", f"{final}: the first shot runs {first:.2f} s (at least 1 s, or cut it off whole)")
        if last < 1.0: W("shot", f"{final}: the last shot runs {last:.2f} s from {cuts[-1] / fps:.2f} s (at least 1 s, or cut it off whole)")
    r = subprocess.run([sys.executable, os.path.join(HERE, "speech_natural.py"), cid, raw, final], capture_output=True, text=True)
    out = [x for x in r.stdout.splitlines() if x.strip()]
    print("\n".join(out[-12:]))
    if any(x.endswith(": LISTEN") for x in out):
        W("speech", f"{cid}: speech_natural.py says LISTEN: play the flagged lines to the editor beside their takes")
    rev = f"out/{cid}_review.mp4"
    if os.path.exists(rev):
        d = dead_air(rev)
        print(f"{rev}: dead air {d:.0f} percent")
        if d > 5: W("air", f"{rev}: {d:.0f} percent below -60 dBFS even with the bed: the bed is too low or missing in places")
    else:
        W("air", f"no review copy with the bed ({rev}): give finish_wan.sh the scene's bed (plan.json sound)")


def seq(ids):
    files = []
    for c in ids:
        f = f"out/{c}_review.mp4"
        if not os.path.exists(f):
            f = f"clips/{c}.mp4"; W("air", f"{c}: no review copy with the bed, the sequence plays it dry")
        files.append(f)
    os.makedirs("tmp", exist_ok=True); os.makedirs("out", exist_ok=True)
    name = f"seq_{ids[0]}-{ids[-1]}"
    lst = f"tmp/{name}.txt"
    open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
    out = f"out/{name}.mp4"
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264",
                    "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k", out], check=True)
    lens = [dur(f) for f in files]; bounds = np.cumsum([0] + lens)
    total = dur(out)
    print(f"{out}: {total:.1f} s ({' + '.join(f'{c} {d:.1f}' for c, d in zip(ids, lens))})")
    if abs(total - sum(lens)) > 0.3:
        W("file", f"{out} is {total:.1f} s, its clips add up to {sum(lens):.1f} s: a clip was cut short")
    for c, f, d in zip(ids, files, lens):
        rows, _ = clip_rows(c)
        if rows and d < rows[-1][1] - 0.6:
            W("end", f"{c}: {d:.2f} s but its storyboard runs to {rows[-1][1]:.2f} s: the end beat is cut")
    cuts, n, fps = shots(out)
    edges = [0] + cuts + [n]
    for a, b in zip(edges[:-1], edges[1:]):
        if b - a < 12:
            W("flash", f"{a / fps:.2f} s: a shot of {b - a} frames (at least 12, better 24)")
    cs = np.array(cuts) / fps
    for k, c in enumerate(ids):
        a_, b_ = bounds[k], bounds[k + 1]
        inner = [t for t in cs if a_ + 0.05 < t < b_ - 0.05]
        rws, _ = clip_rows(c)
        cont = bool(rws) and bool(re.search(r"opens exactly on", rws[0][3], re.I))
        if inner and inner[0] - a_ < 1.0 and not cont:
            W("shot", f"{a_:.1f} s {c}: its first shot runs {inner[0] - a_:.2f} s (R41: at least 1 s, or cut it off whole)")
        if inner and b_ - inner[-1] < 1.0:
            W("shot", f"{inner[-1]:.1f} s {c}: its last shot runs {b_ - inner[-1]:.2f} s (R41: at least 1 s, or cut it off whole)")
    for k in range(len(ids) - 1):
        ra, _ = clip_rows(ids[k]); rb, _ = clip_rows(ids[k + 1])
        if ra and rb and ra[-1][2] == rb[0][2] and not re.search(r"opens exactly on", rb[0][3], re.I):
            W("join", f"{bounds[k + 1]:.1f} s {ids[k]} -> {ids[k + 1]}: SETUP {ra[-1][2]} on both sides of the join (A to A)")
    d = dead_air(out)
    print(f"dead air: {d:.0f} percent of the sequence below -60 dBFS")
    if d > 5: W("air", f"{d:.0f} percent dead air: lay the scene's bed and foley under every clip before review (R45)")
    lv = {c: lufs(f) for c, f in zip(ids, files)}
    vals = [v for v in lv.values() if v is not None]
    print("loudness: " + ", ".join(f"{c} {v:.1f}" for c, v in lv.items() if v is not None) + " LUFS")
    if vals and max(vals) - min(vals) > 2:
        W("level", f"clip loudness spreads {max(vals) - min(vals):.1f} LU: match the clips within 2 LU")
    from PIL import Image, ImageDraw
    import cv2
    cap = cv2.VideoCapture(out); tiles = []
    for a, b in zip(edges[:-1], edges[1:]):
        for fr, tag in ((a + 2, "in"), (max(a, b - 3), "out")):
            cap.set(cv2.CAP_PROP_POS_FRAMES, fr); ok, x = cap.read()
            if not ok:
                continue
            t = fr / fps; c = ids[min(int(np.searchsorted(bounds, t, side="right")) - 1, len(ids) - 1)]
            im = Image.fromarray(cv2.cvtColor(cv2.resize(x, (180, 320)), cv2.COLOR_BGR2RGB))
            dr_ = ImageDraw.Draw(im); dr_.rectangle([0, 0, 180, 14], fill=(0, 0, 0)); dr_.text((3, 2), f"{c} {tag} {t:.1f}s", fill=(255, 255, 0))
            tiles.append(im)
    cols = 12; rws = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (180 * cols, 320 * max(rws, 1)))
    for i, im in enumerate(tiles):
        sheet.paste(im, (180 * (i % cols), 320 * (i // cols)))
    sheet.save(f"tmp/{name}_sheet.png")
    print(f"tmp/{name}_sheet.png: first and last frame of all {len(edges) - 1} shots. LOOK: sides, eyelines, hands, props,"
          f" wardrobe, what stands behind each person, every join. LISTEN twice on headphones: without picture, then with it.")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] not in ("pre", "clip", "seq"):
        print(__doc__); sys.exit(1)
    if not os.path.exists("plan.json"):
        sys.exit("run from the ad folder (plan.json)")
    if a[0] == "pre": pre(a[1])
    elif a[0] == "clip": clip(a[1], a[2] if len(a) > 2 else f"raw/{a[1]}_t1.mp4", a[3] if len(a) > 3 else None)
    else: seq(a[1:])
    tag = a[1] if a[0] != "seq" else f"{a[1]}-{a[-1]}"
    print("\n".join(warn))
    print(f"{tag}: SCENE CHECK {len(warn)} WARNING(S)" if warn else f"{tag}: SCENE CHECK OK")
