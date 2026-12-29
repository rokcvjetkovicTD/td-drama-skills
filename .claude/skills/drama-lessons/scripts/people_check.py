#!/usr/bin/env python3
"""people_check.py: is there a person in a shot who should not be there? Counts the people in every shot and compares them with the people of its SETUP.
    python3 people_check.py <clip> [<video>]            (from the ad folder) a generated clip; by default plan.json "take", or else the take marked best in progress.json
    python3 people_check.py --edl <edl.json>            every shot of a cut made with intercut.py
    python3 people_check.py --over <edl.json> [<film.mp4> [<second of the film where the list starts>]]    whose words run over whose shoulder (WARN cheek); intercut.py runs it on every render
    python3 people_check.py --moves <film.mp4>          every cut that falls into the middle of a person's getting up or sitting down (WARN move, L530; about 30 s for 9 min)
Run it on every new clip and on every cut before the editor sees it. The model draws a person whose sheet is attached, or whom LAYOUT places "behind her", into shots whose row keeps him
out of frame (L485): C20_GIFTTAG_EN L06d (2026-12-24) had the husband standing behind the wife while she looked at him beside the lens; the editor saw a second man.
How: the people of a shot are "frames" of its SETUP in blocking/<place>*_setups.json (the file whose SETUP line stands in the prompt word for word); the people seen are counted by an open
detector (YOLOX, 35 MB, fetched once from Hugging Face into ~/.cache/td_people) on five frames of the shot. WARN when more people than that are seen in two frames or more, with
tmp/<name>_people.png: those frames with every box. The partner's soft shoulder in the foreground (over the shoulder; her hair and her shoulder are one person) and a mirror are counted too, and are fine when the shot is meant so: look at the sheet, then decide.
Fewer people than planned is a note, not a fault (a person half out of frame). About 25 s for a cut of 28 shots."""
import sys, os, re, json, glob, cv2, numpy as np
K = os.path.expanduser("~/.cache/td_people"); F = "object_detection_yolox_2022nov.onnx"; S = 640
def net():
    if not os.path.exists(f"{K}/{F}"):
        from huggingface_hub import hf_hub_download; hf_hub_download("opencv/object_detection_yolox", F, local_dir=K, revision="78c368f74ce73ee28fc7a1be418a598c71b58b52")  # fixed commit, never main
    try:
        import onnxruntime as ort; s = ort.InferenceSession(f"{K}/{F}", providers=["CPUExecutionProvider"]); n = s.get_inputs()[0].name; return lambda b: s.run(None, {n: b})[0][0]
    except ImportError:
        d = cv2.dnn.readNet(f"{K}/{F}")
        def f(b): d.setInput(b); return d.forward(d.getUnconnectedOutLayersNames())[0][0]
        return f
G = np.concatenate([np.stack(np.meshgrid(np.arange(S // s), np.arange(S // s)), -1).reshape(-1, 2) for s in (8, 16, 32)]); T = np.concatenate([np.full((S // s) ** 2, s) for s in (8, 16, 32)])[:, None]
def people(run, img, conf=.45):
    """[(x0, y0, x1, y1, score)] of the people in a frame, parts of the frame 0..1"""
    H, W = img.shape[:2]; r = min(S / H, S / W); c = np.full((S, S, 3), 114, np.float32); z = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (int(W * r), int(H * r))); c[:z.shape[0], :z.shape[1]] = z
    o = run(c.transpose(2, 0, 1)[None]).copy(); xy = (o[:, :2] + G) * T; wh = np.exp(o[:, 2:4]) * T; p = o[:, 4] * o[:, 5]; k = p > conf; b = np.c_[xy - wh / 2, wh][k] / r; p = p[k]
    if not len(p): return []
    i = np.array(cv2.dnn.NMSBoxes(b.tolist(), p.tolist(), conf, .5)).reshape(-1); return [(b[j][0] / W, b[j][1] / H, (b[j][0] + b[j][2]) / W, (b[j][1] + b[j][3]) / H, float(p[j])) for j in i if b[j][2] / W > .05 and b[j][3] / H > .05]
def heads(b):
    """how many people the boxes are. The partner of an over-the-shoulder shot stands at the edge as hair and a shoulder, two or three boxes: the parts at one edge that lie one above the
    other, or one inside the other, are one person (C20_GIFTTAG_EN L07v, 2026-12-24: 2 women, 4 boxes); two figures side by side at an edge overlap in height and stay two."""
    n = len(b)
    for side in (lambda z: z[0] < .02 and z[2] < .42, lambda z: z[2] > .98 and z[0] > .58):
        e = sorted((z for z in b if side(z)), key=lambda z: -(z[2] - z[0]) * (z[3] - z[1])); own = []
        for z in e:
            for o in own:
                y = max(0, min(z[3], o[3]) - max(z[1], o[1])) / (z[3] - z[1]); x = max(0, min(z[2], o[2]) - max(z[0], o[0])) / (z[2] - z[0])
                if x > .6 and (y < .15 or y > .9): n -= 1; break
            else: own.append(z)
    return n
P = json.load(open("plan.json")); C = {c["id"]: dict(c, loc=c.get("loc") or l["id"]) for l in P["locations"] for c in l.get("clips", [])}
def raw_of(cid):
    """the raw video of the take in use: plan.json "take", or progress.json "best" (t1, v1 ...; its skip_smooth.py copy when there is one), or the newest raw/<clip>_t* or _v*"""
    if C.get(cid, {}).get("take"): return C[cid]["take"]
    try: best = json.load(open("progress.json"))["clips"][cid]["best"]
    except (OSError, KeyError, ValueError): best = ""
    for f in ([f"raw/{cid}_{best}_smooth.mp4", f"raw/{cid}_{best}.mp4"] if best else []) + sorted((g for g in glob.glob(f"raw/{cid}_*.mp4") if re.search(r"_[tv]\d+\w?\.mp4$", g)), key=os.path.getmtime, reverse=True):
        if os.path.exists(f): return f
    return f"raw/{cid}_t1.mp4"
def rows(cid):
    """[(from, to, SETUP letter, its people or None)] of a clip's storyboard"""
    f = f"prompts/{cid}.txt"
    if not os.path.exists(f): return []
    t = open(f, encoding="utf-8").read(); W = {}
    for o in glob.glob("blocking/*_setups.out.json"):
        try: q, src = json.load(open(o))["setups"], json.load(open(o.replace(".out.json", ".json")))["setups"]
        except (OSError, KeyError, ValueError): continue
        for k, line in q.items():
            if isinstance(line, str) and line in t: W[k] = src.get(k, {}).get("frames")
    return [(float(a), float(b), k, W.get(k)) for a, b, k in re.findall(r"^(\d+\.\d+)-(\d+\.\d+) \| (?:SETUP )?(\w+)[:,.]", t, re.M)]   # "SETUP C: ..." and "SETUP C, @image2 behind her: ..."
def over(S, laid, video, name, t0=0):
    """WARN cheek: another shot's words run for 0.3 s or more over a shot at whose edge somebody stands with the head in the frame. In a shot over the shoulder that is the speaker herself: her cheek, soft and
    large in the foreground, does not move with her words, and the editor sees it at once (C20_GIFTTAG_EN 0:51, 2026-12-29: 3 real faults and one shot with only her hair in 50 such shots).
    S: [(from s, to s, name, clip or None for a picture, second of the cut at which the clip's 0 lies)]; laid: [(clip, in, out, second of the cut)]; t0: where the cut starts in the video"""
    q = cv2.VideoCapture(video); run = None; sheet = []; bad = 0
    for k, (a, b, nm, clip, off) in enumerate(S, 1):
        W = [(max(a, at), min(b, at + y - x), c) for c, x, y, at in laid if min(b, at + y - x) - max(a, at) >= .3 and not (c == clip and abs(at - x - off) < .06)]
        if not W: continue
        x, y = min(w[0] for w in W), max(w[1] for w in W); hit = []; run = run or net()
        for t in (x + .05, (x + y) / 2, y - .08):
            q.set(cv2.CAP_PROP_POS_FRAMES, round((t0 + t) * 24)); ok, f = q.read(); e = [z for z in people(run, f, .28) if z[1] < .4 and (z[0] < .03 and z[2] < .45 or z[2] > .97 and z[0] > .55)] if ok else []
            if e: hit.append((t, f, min(e, key=lambda z: z[2] - z[0])))
        if len(hit) < 2: continue
        t, f, z = hit[0]; left = z[0] < .03; bad += 1; h, w = f.shape[:2]
        print(f"WARN cheek  {x:.2f}-{y:.2f} s, shot {k} ({nm}): words of {', '.join(sorted({c for *_, c in W}))} run over it while somebody stands at its {'left' if left else 'right'} edge, {(z[2] if left else 1 - z[0]) * 100:.0f} % of the width. If that is the speaker, her cheek stays still under her own words: let her own shot run on, crop her out (at most 115 %) or show the listener alone; only hair and a shoulder from behind may stay. Look: tmp/{name}_over.png")
        for t, f, z in (hit[0], hit[-1]):
            g = f.copy(); cv2.rectangle(g, (int(z[0] * w), int(z[1] * h)), (int(z[2] * w), int(z[3] * h)), (0, 0, 255), 2); cv2.putText(g, f"shot {k}  {t:.2f}", (int(w * .3), 28), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 2)
            c = f[:, :w // 4] if left else f[:, -(w // 4):]; c = cv2.convertScaleAbs(c, alpha=1.4, beta=8)[int(h * .08):int(h * .58)]; sheet.append(np.hstack([cv2.resize(g, (h * 9 // 16 * 480 // h, 480)), cv2.resize(c, (int(c.shape[1] * 480 / c.shape[0]), 480), interpolation=cv2.INTER_CUBIC)]))
    if sheet:
        w = max(s.shape[1] for s in sheet); sheet = [np.hstack([s, np.zeros((480, w - s.shape[1], 3), np.uint8)]) for s in sheet]; sheet += [np.zeros_like(sheet[0])] * (-len(sheet) % 4); cv2.imwrite(f"tmp/{name}_over.png", np.vstack([np.hstack(sheet[i:i + 4]) for i in range(0, len(sheet), 4)]))
    return bad
def over_list(edl, video=None, t0=0):
    """over() for a list that is already cut: the same stretches as intercut.py lays"""
    e = json.load(open(edl)); name = os.path.splitext(os.path.basename(edl))[0]; name = name[4:] if name.startswith("edl_") else name; S, L, t = [], [], 0
    for s in e["shots"]:
        n = round(s["out"] * 24) - round(s["in"] * 24); off = (t - round(s["in"] * 24)) / 24; c = None if s.get("pic") else s.get("clip"); S.append((t / 24, (t + n) / 24, c or os.path.basename(s["pic"]), c, off)); t += n
        r = (s["voice"] if "voice" in s else [s["in"], s["out"]]) if c else None
        for q in [] if not r else r if isinstance(r[0], list) else [r]: L.append((c, q[0], q[1], off + q[0] + (q[2] if len(q) > 2 else 0)))
    L += [(v["clip"], v["in"], v["out"], v["at"]) for v in e.get("voices") or []]; video = video or f"tmp/{name}_pic.mp4"
    if not os.path.exists(video): sys.exit(f"{video} is not there: give the finished cut, python3 people_check.py --over {edl} <film.mp4> [<second where the list starts>]")
    bad = over(S, [q for q in L if q[0] not in e.get("takes", {})], video, name, t0)      # a take is a voice-over: nobody in the picture speaks it (L447 is its rule)
    print(f"{name}: " + (f"{bad} shot(s) with another shot's words over somebody at the edge, tmp/{name}_over.png" if bad else "no speaker's shoulder under another shot's picture")); return bad
def moves(video, lim=14):
    """Every hard cut before which the largest face climbs or sinks through the frame faster than <lim> percent of its height a second, and by more than 1.6 of its own heights
    (a head that only bows moves about 1.3), still at the cut: the rise or the sitting down is broken off. The editor on C20_GIFTTAG_EN 3:57 (a husband pushes his chair back, a cut, he stands and speaks): 'mozev dvig je prekinjen z rezom ... vstane in izgovori repliko v enem
    neprekinjenem kadru'. A cut into another angle in which the same movement goes on is fine: look at tmp/<name>_moves.png (four frames before the cut, two after it), then decide."""
    import subprocess, logging; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "drama-ad", "scripts")); a, sys.argv = sys.argv, ["x", "y"]
    import mediapipe as mp
    from common import FACE_MODEL
    from mediapipe.tasks.python import vision, BaseOptions
    sys.argv = a; ff = lambda vf, w, h, c: np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", video, "-an", "-vf", vf + f",scale={w}:{h}:in_color_matrix=bt709:in_range=tv,format={'gray' if c == 1 else 'bgr24'}", "-fps_mode", "passthrough", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape((-1, h, w) if c == 1 else (-1, h, w, c))
    g = ff("null", 48, 86, 1).astype(np.int16); d = np.abs(np.diff(g, axis=0)).mean((1, 2)); lo = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))]); cut = [i + 1 for i in range(len(d)) if d[i] > 9 and d[i] > 3 * lo[i] and i > 12]
    want = sorted({c + k for c in cut for k in (-10, -7, -4, -1, 0, 6) if 0 <= c + k < len(g)}); V = dict(zip(want, ff("select='" + "+".join(f"eq(n\\,{i})" for i in want) + "'", 360, 640, 3)))
    L = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=FACE_MODEL), num_faces=2, min_face_detection_confidence=.35)); o, R = [], []
    def face(i):
        q = L.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(cv2.cvtColor(V[i], cv2.COLOR_BGR2RGB)))).face_landmarks
        if not q: return None
        f = max(q, key=lambda f: f[152].y - f[10].y); return 100 * np.mean([f[k].y for k in (159, 386)]), 100 * (f[152].y - f[10].y), 100 * np.mean([p.x for p in f])
    for c in cut:
        F = [face(c + k) for k in (-10, -7, -4, -1)]
        if any(f is None or f[1] < 7 for f in F[1:]) or max(abs(F[k][2] - F[k + 1][2]) for k in (1, 2)) > 12: continue      # no face, a far one, or two different people
        v = [(F[k + 1][0] - F[k][0]) * 8 for k in (1, 2)]                                                                                  # percent of the frame height a second
        if v[0] * v[1] > 0 and min(abs(x) for x in v) > max(lim, 1.6 * F[2][1]): o.append((c, v)); R.append(np.hstack([V[c + k] for k in (-10, -7, -4, -1, 0, 6) if c + k in V]))
    for c, v in o: print(f"WARN move  {int(c / 24 // 60)}:{c / 24 % 60:05.2f} (frame {c}): the cut breaks off a person's {'getting up' if v[1] < 0 else 'sitting down'} (the face moves {abs(v[1]):.0f} percent of the height a second): let the movement end inside its shot, or go on in the next one (L530)")
    if R: w = min(x.shape[1] for x in R); f = f"tmp/{os.path.splitext(os.path.basename(video))[0]}_moves.png"; os.makedirs("tmp", exist_ok=True); cv2.imwrite(f, np.vstack([x[:, :w] for x in R])); print("look at", f)
    print(f"{video}: {len(cut)} cuts, {len(o)} inside a person's getting up or sitting down"); return o
def main(a):
    if a[0] == "--moves": return moves(a[1])
    if a[0] == "--over": return over_list(a[1], a[2] if len(a) > 2 else None, float(a[3]) if len(a) > 3 else 0)
    if a[0] == "--edl":
        e = json.load(open(a[1])); name = os.path.splitext(os.path.basename(a[1]))[0]; Q = []; t0 = 0
        for i, s in enumerate(e["shots"], 1):
            c = s.get("clip") or re.sub(r"_(t\d+\w*|clean|pic)$", "", os.path.splitext(os.path.basename(s["pic"]))[0]); m = (s["in"] + s["out"]) / 2; t1 = t0 + s["out"] - s["in"]
            if c not in C: t0 = t1; continue        # a placeholder still of a rhythm preview
            w = next((r for r in rows(c) if r[0] <= m < r[1]), None); v = s.get("pic") or e.get("pics", {}).get(c) or C[c]["take"]
            Q.append((f"shot {i} at {int(t0 // 60)}:{t0 % 60:04.1f} ({c})", v, s["in"], s["out"], w[2] if w else "?", w[3] if w else None)); t0 += s["out"] - s["in"]
    else: name = a[0]; v = a[1] if len(a) > 1 else C[name].get("take") or raw_of(name); Q = [(f"{name} {r[0]:.1f}-{r[1]:.1f} s", v, r[0] + .1, r[1] - .1, r[2], r[3]) for r in rows(name)]
    if not Q: print(f"WARN people  {name}: no storyboard rows read (prompts/{name}.txt, rows '00.00-02.60 | SETUP C: ...'): NOTHING was counted, count the people in every shot by eye"); return 1
    run = net(); bad = 0; sheet = []; cap = {}
    for lab, v, t, u, k, who in Q:
        q = cap.setdefault(v, cv2.VideoCapture(v)); n = []; im = []
        for x in np.linspace(t + .04, u - .08, 5):
            q.set(cv2.CAP_PROP_POS_FRAMES, round(x * 24)); ok, f = q.read()
            if ok: b = people(run, f); n.append(heads(b)); im.append((x, f, b))
        if who is None: print(f"note  {lab}: SETUP {k} has no people in blocking/, seen {n}"); continue
        over = [i for i, m in enumerate(n) if m > len(who)]
        if len(over) >= 2:
            bad += 1; print(f"WARN people  {lab}: SETUP {k} frames {', '.join(who) or 'nobody'}, but {max(n)} people are seen in {len(over)} of {len(n)} frames: a person who should not be there? Look at the sheet; keep only clean frames, or generate the shot without that person's sheet and without a word about where they stand (L485)")
            for i in over[:3]:
                x, f, b = im[i]; g = f.copy(); h, w = g.shape[:2]
                for z in b: cv2.rectangle(g, (int(z[0] * w), int(z[1] * h)), (int(z[2] * w), int(z[3] * h)), (0, 0, 255), 3)
                cv2.putText(g, f"{lab.split(' (')[0]}  {x:.2f}", (8, 28), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 2); sheet.append(cv2.resize(g, (270, int(270 * h / w))))
        elif n and max(n) < len(who): print(f"note  {lab}: SETUP {k} frames {len(who)}, seen {n}")
    if sheet:
        h = min(s.shape[0] for s in sheet); sheet = [s[:h] for s in sheet]; m = [np.hstack(sheet[i:i + 6] + [np.zeros_like(sheet[0])] * (6 - len(sheet[i:i + 6]))) for i in range(0, len(sheet), 6)]; cv2.imwrite(f"tmp/{name}_people.png", np.vstack(m))
    print(f"{name}: " + (f"PEOPLE CHECK {bad} WARNING(S), tmp/{name}_people.png" if bad else f"PEOPLE CHECK OK ({len(Q)} shots)")); return bad
if __name__ == "__main__": sys.exit(1 if main(sys.argv[1:]) else 0)
