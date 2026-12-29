#!/usr/bin/env python3
"""The scene check (standing steps 6, 7 and 8): the same three looks at every scene, before and after it is paid.

usage (from the ad folder):
    python3 scene_check.py pre  <clip_id>                       before the price, after preflight
    python3 scene_check.py clip <clip_id> <raw.mp4> [<final.mp4>]  after finish_wan.sh (it calls this itself)
    python3 scene_check.py seq  <clip_id>[=<part.mp4>] ...         the scene's clips in story order, before the editor

Why (C20_NEIGHBOUR_EN, S01-S05 rejected 2026-12-18 as robotic and broken): every single-clip check passed, and the
faults were all between clips or in what the clip was cut and mixed into: James's gloves gone in one clip, the phone
gone after the hand-over, James across the road with no walk, the same setup on both sides of a join, the end beats
(the hit reactions) cut by the tail, a setup still taken from another place than its camera, and 41 percent of the
sequence in digital silence.

pre   reads plan.json "states" and "props" (written at stage 5 with the clip times, one entry per clip; props: L467):
        "states": {"S04": {"start": {"James": "screen-right by the van, faces Sarah, the box in both arms, tan leather
                   gloves", "Sarah": "...", "set": "gate open, ladder against the tree"}, "end": {...}}}
      - the cut: the previous clip of the same place (plan.json "clips" order) ends as this one starts, item by item;
        a change at the cut is a WARN (show it on screen, or say it is a jump in time);
        a cut that jumps in time on purpose is written into the states: "S31": {"jump": "four weeks later", "start": ...}: noted, not warned;
      - the change of place: a person in both clips who stands somewhere else at the new place must be seen leaving or arriving;
      - who comes and who goes at one place, over all its clips so far: a person named for the first time, or somewhere else than
        when he was last seen there, appears before the viewer's eyes, also a small figure behind a window (WARN comes), and one who
        is never named again vanishes (WARN goes); C20_NEIGHBOUR_EN 6:23, James on a ladder that had stood empty; L664;
      - inside the clip: every change from start to end is named in the storyboard;
      - every state item (gloves, a phone, a tray) is written in the prompt;
      - the join: the first row's SETUP is not the previous clip's last SETUP (a jump), unless the clip opens exactly
        on its last frame;
      - a jump cut under two letters, at the join and between two rows: the same single person at the same size from
        directions under 30 degrees apart (blocking/<loc>_setups.json frames, size, cam, aim; C20 S26 -> S27, E -> C);
      - each SETUP's still is made from its own Blender view at its own lens, and the view has the set built behind
        the person (an empty grey void means the model will invent that background): a sheet view | still is written;
      - the out point: a last row without a line is an end beat; finish with tail "full" so it stays;
      - the sound plan: plan.json "sound" {"<loc>": {"bed": "sfx/<file>", "under": 22, "foley": [...]}} has a bed.
clip  the final against the raw: length (the end beat kept), first and last shot at least 1 s, speech naturalness
      (speech_natural.py), the people in every shot against its SETUP (people_check.py), the camera floating in a shot
      written as held (float_check.py), dead air in the review copy with the bed (out/<id>_review.mp4), and every caption
      against the words the clip says and against its length; the sheet for the eye: what stands behind the people in
      every shot, beside the earlier shots of its SETUP (same_setup.py, L675).
seq   joins the review copies (or the clips, flagged dry; or the part named after '=', such as a trimmed edit part
      S05c=tmp/S05c_edit.mp4) into out/seq_<first>-<last>.mp4, frame-exact and with one sound format (48 kHz: the
      concat demuxer shifts every clip after a part of another sample rate, L457), and writes a sheet with the
      first and last frame of every shot, clip and time on each (tmp/seq_<first>-<last>_sheet.png); flags a clip whose
      sound or picture sits apart in the joined file (sound more than 40 ms, picture by a frame), shots under
      12 frames, the same setup on both sides of a join, dead air over 5 percent, and clip loudness more than 2 LU
      apart. At a join whose clip opens exactly on the last frame and continues that shot (no "cuts at once to"),
      it measures the framing: the new clip's 4th frame
      at the same scale (within 5 percent) and place (within 4 percent of the width) as the last frame before the cut,
      else WARN frame and join_match.py makes it one shot, free (L488). Then look at the sheet (sides, hands, props,
      wardrobe, what stands behind each person) and listen to the sequence twice on headphones: without picture (a
      street or a dub?) and with it (are the reactions and hits long enough?). Only then does the editor get it.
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


def clip_list(P):
    """the clips in story order, each with its place: plan.json "clips" [{"id", "loc"}], or else the clips under each
    location (locations[].clips[], the format preflight.py and speech_natural.py read; loc = the location's id)"""
    if P.get("clips"):
        return list(P["clips"])
    return [dict(c, loc=c.get("loc") or L.get("id")) for L in P.get("locations", []) for c in L.get("clips", [])]


def clip_rows(cid):
    """storyboard rows of prompts/<cid>.txt: [(start, end, setup, text)]"""
    p = f"prompts/{cid}.txt"
    if not os.path.exists(p):
        return [], ""
    t = open(p, encoding="utf-8").read()
    rows = [(float(a), float(b), s, x) for a, b, s, x in
            re.findall(r"^(\d+\.\d\d)-(\d+\.\d\d) \| SETUP (\w+)[.:]?[ \t]*(.*)$", t, re.M)]  # the whole row (a colon-free row ran on into RULES, C20_LEITER_DE 2026-12-21)
    return rows, t


SIZES = ["ECU", "CU", "MCU", "MS", "MWS", "WS", "EWS"]


def jump_cut(loc, s1, s2):
    """Two setups that show the same single person at the same size from directions under 30 degrees apart: a cut from
    one to the other is a jump cut even under two letters (C20_NEIGHBOUR_EN S26 -> S27: Emma's E push ended on an MCU
    and Emma's C MCU followed, 3 degrees apart; editor 2026-12-22: 'prehod med kadroma preoster, preskok zmoti ogled').
    Reads blocking/<loc>_setups.json (frames, size, cam, aim). Returns a description or None."""
    p = f"blocking/{loc}_setups.json"
    if s1 == s2 or not loc or not os.path.exists(p):
        return None
    d = json.load(open(p)); d = d.get("setups", d)
    a, b = d.get(s1), d.get(s2)
    if not isinstance(a, dict) or not isinstance(b, dict):
        return None
    fa, fb = a.get("frames"), b.get("frames")
    if not isinstance(fa, list) or fa != fb or len(fa) != 1 or a.get("size") != b.get("size") or a.get("size") not in SIZES:
        return None
    try:
        va = np.subtract(a["aim"][:2], a["cam"][:2]); vb = np.subtract(b["aim"][:2], b["cam"][:2])
    except (KeyError, TypeError):
        return None
    ang = float(np.degrees(np.arccos(np.clip(np.dot(va, vb) / (np.linalg.norm(va) * np.linalg.norm(vb)), -1, 1))))
    return f"both {a['size']} of {fa[0]}, {ang:.0f} degrees apart" if ang < 30 else None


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


AWAY = r"\b(gone|left the|leaves|out of (?:the )?(?:frame|view|picture|room)|not (?:seen|visible|in the picture)|walk(?:s|ing)? (?:off|out|away))\b"


GROUND = r"\bon the (?:[a-z-]+ )?(?:snow|ground|floor|grass|lawn|path|pavement|street|road|sand)\b"
RAISED = r"\bon (?:the|a|his|her|their) (?:[a-z-]+ )?(?:ladder|step-?ladder|stepladder|roof|balcony|scaffold)\b"


def heights(cid, loc, P, me, rows):
    """The set and the states must agree on what a person stands on. James stood on the snow in every state while the set still had him
    1.1 m up on the ladder, and his two close shots kept that place through a repair of four other shots (C20_NEIGHBOUR_EN 6:26, L671)."""
    clip = next((c for l in P.get("locations", []) for c in l.get("clips", []) if c.get("id") == cid), {})
    f = next((f for f in (f"blocking/{cid}_setups.json", f"blocking/{clip.get('staging')}_setups.json", f"blocking/{loc}_setups.json") if os.path.exists(f)), None)
    if not f: return []
    L = json.load(open(f, encoding="utf-8")); used = {r[2] for r in rows}; out = []
    for who in {**me.get("start", {}), **me.get("end", {})}:
        spots = {part: me[part][who].split(",")[0] for part in ("start", "end") if who in me.get(part, {})}
        base = (L.get("positions") or {}).get(who)
        zs = {float(q.get("z") or 0) for q in [((v.get("positions") or {}).get(who, base)) for k, v in (L.get("setups") or {}).items() if not used or k in used] or [base] if isinstance(q, dict)}
        if not zs: continue
        low = [s for s in spots.values() if re.search(GROUND, s, re.I)]
        if min(zs) >= 0.3 and low and not any(re.search(RAISED, s, re.I) for s in spots.values()):
            out.append(f"{who}: the state says '{low[0]}' but {f} has {who} {max(zs):g} m above the floor: correct \"positions\" there and look at the stills and shots framed on that place, the close ones too")
        elif max(zs) < 0.3 and all(re.search(RAISED, s, re.I) and not re.search(r"\bhands?\b", s, re.I) for s in spots.values()):
            out.append(f"{who}: the state says '{next(iter(spots.values()))}' but {f} has {who} on the floor (no \"z\"): the set's view shows another height than the shot")
    return out


def comes_goes(cid, order, loc_of, st):
    """Who comes and who goes at one place, over all its clips so far, not only the neighbours: [(kind, message)]. A person behind
    a window counts: James was written only into the two clips in which he speaks, so the cut put him on a ladder that had stood
    empty for a minute (C20_NEIGHBOUR_EN 6:23); a change across two clips of other people counts too (L664)."""
    i = order.index(cid); at = lambda c: st.get(c, {}); names = lambda c, part: {w: s for w, s in at(c).get(part, {}).items() if w[:1].isupper()}
    if at(cid).get("jump") or not at(cid).get("start"): return []
    before, k = [], i - 1
    while k >= 0 and loc_of.get(order[k]) == loc_of.get(cid):
        before.insert(0, order[k])
        if at(order[k]).get("jump"): break
        k -= 1
    if not before: return []
    after = [c for c in order[i:] if loc_of.get(c) == loc_of.get(cid)]; prev = before[-1]; spot = lambda s: s.split(",")[0]; out = []
    for who, now in names(cid, "start").items():
        if who in names(prev, "end") or re.search(AWAY, now, re.I): continue               # the neighbours are compared above
        last = next(((c, {**names(c, "start"), **names(c, "end")}[who]) for c in reversed(before) if who in {**names(c, "start"), **names(c, "end")}), None)
        if not last:
            out.append(("comes", f"{cid}, {who}: '{spot(now)}' and named in no clip of this place before: appears on the cut. Show the arrival on screen, or write the "
                                 f"person's place into the clips from {before[0]} on (also behind a window, or 'out of the frame')"))
        elif not covered(spot(last[1]), spot(now), 0.34):
            out.append(("comes", f"{cid}, {who}: last seen '{spot(last[1])}' ({last[0]}), now '{spot(now)}': show the change on screen, also when other people stand between the two shots"))
    for who, end in names(prev, "end").items():
        if not re.search(AWAY, end, re.I) and not any(who in names(c, part) for c in after for part in ("start", "end")):
            out.append(("goes", f"{cid}, {who}: last named '{spot(end)}' at the end of {prev}, then in no clip of this place: show the person leave, or write their place into every clip whose picture shows that spot"))
    return out


def pre(cid):
    P = plan(); cl = clip_list(P); order = [c["id"] for c in cl]
    loc_of = {c["id"]: c.get("loc") for c in cl}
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
                if me.get("jump"):              # plan.json states.<clip>.jump: "a minute later, after the photograph": a cut in time, on purpose
                    if who == next(iter(me["start"])): print(f"note cut {prev} -> {cid}: a jump in time on purpose ({me['jump']})")
                    continue
                if who in pe and not covered(pe[who], now, 0.75):
                    W("cut", f"{prev} -> {cid}, {who}: ends '{pe[who]}' / starts '{now}': show the change on screen or call it a time jump")
        elif same_place:
            W("states", f"plan.json states.{prev} is missing: the cut {prev} -> {cid} cannot be checked")
        elif prev in st:                # a change of place: whoever is at the new place must have been seen leaving the old one (C20 S05 -> S06:
            if me.get("jump"):          # a new day behind a time card: states.<clip>.jump names it (C20_OMA_DE S40 -> S41, 'HOCHZEITSTAG')
                print(f"note place {prev} -> {cid}: a jump in time on purpose ({me['jump']})")
            for who, now in ({} if me.get("jump") else me.get("start", {})).items():       # Sarah stood at the van on the road, then in her doorway; editor 2026-12-22: 'prehod je preveč sunkovit')
                old = st[prev].get("end", {}).get(who)
                if who != "set" and old and not re.search(r"\b(gone|left the|leaves|out of (the )?frame|walks? (off|out))\b", old, re.I) and not covered(old.split(",")[0], now.split(",")[0], 0.34):
                    W("place", f"{prev} -> {cid}, {who}: ends '{old.split(',')[0]}' / starts '{now.split(',')[0]}': show the way there (an exit in the last shot of the old place, an entrance in the first of the new), or call it a time jump")
        for kind, msg in (comes_goes(cid, order, loc_of, st) if cid in order else []):
            W(kind, msg)
        for msg in heights(cid, loc_of.get(cid), P, me, rows):
            W("height", msg)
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
        elif prow and jump_cut(loc_of.get(cid) or "", prow[-1][2], rows[0][2]):
            W("join", f"{prev} ends on SETUP {prow[-1][2]} and {cid} opens on SETUP {rows[0][2]}: {jump_cut(loc_of.get(cid) or '', prow[-1][2], rows[0][2])}: "
                      "a jump cut (R41); end the clip before on the other person, or change the size by a step")
    for r0, r1 in zip(rows, rows[1:]):
        j = jump_cut(loc_of.get(cid) or "", r0[2], r1[2])
        if j:
            W("cut", f"{r1[0]:05.2f} SETUP {r0[2]} -> SETUP {r1[2]}: {j}: a jump cut (R41); put the other person between them, or change the size by a step")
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
        import head_plan
        D, C = head_plan.load(loc); tiles = []
        for x in (head_plan.edges(D, C, [q[0] for q in pairs]) if D else []): W("setup", re.sub(r"^WARN SETUP", "SETUP", x))
        for s, v, st_ in pairs:
            for f, lab in ((v, f"{s} view"), (st_, f"{s} still, the planned head on it")):
                im = Image.open(f).convert("RGB").resize((270, 480)) if f else Image.new("RGB", (270, 480))
                if f and f == st_ and D: head_plan.draw(im, head_plan.boxes(D, s, C))
                ImageDraw.Draw(im).text((4, 4), lab, fill=(255, 255, 0)); tiles.append(im)
        sheet = Image.new("RGB", (270 * len(tiles), 480))
        for i, im in enumerate(tiles):
            sheet.paste(im, (270 * i, 0))
        os.makedirs("tmp", exist_ok=True); sheet.save(f"tmp/{cid}_setups.png")
        print(f"tmp/{cid}_setups.png: each setup's Blender view beside its still: same framing, same lens, same things behind the person? Nothing bright or pointed right above a head (L588)?")
    if rows and not re.search(r'says|calls out|continues|"', rows[-1][3]):
        print(f"end beat: the last row ({rows[-1][0]:.2f}-{rows[-1][1]:.2f}, SETUP {rows[-1][2]}) has no line: finish with tail 'full' so it stays")
    # props (L467, R38): plan.json "props" {"<name>": {"what": ..., "timeline": [{"clip", "start", "end", "action"}]}}.
    # A prop starts where it ended in the previous clip of the place, a change inside the clip has its action in the
    # storyboard, and the prompt names where the prop is or who holds it.
    for name, pr in (P.get("props") or {}).items():
        tl = {e.get("clip"): e for e in pr.get("timeline", []) if isinstance(e, dict)}
        e = tl.get(cid)
        if not e:
            continue
        if same_place and prev in tl and not covered(tl[prev].get("end", ""), e.get("start", ""), 0.75):
            W("props", f"{name}: ends {prev} '{tl[prev].get('end')}' but starts {cid} '{e.get('start')}': it may only move by an action on screen")
        if not covered(e.get("start", ""), e.get("end", ""), 0.75) and not covered(e.get("action", ""), text, 0.6):
            W("props", f"{name}: moves from '{e.get('start')}' to '{e.get('end')}' but the storyboard does not show '{e.get('action', 'the action')}'")
        for part in ("start", "end"):
            if e.get(part) and not covered(e[part], text, 0.6):
                W("props", f"{name} ({part}): '{e[part]}' is not written in the prompt")
    if P.get("props"):
        print("props: " + "; ".join(f"{n} {tl_.get('start', '?')} -> {tl_.get('end', '?')}" for n, pr in P["props"].items()
                                    for tl_ in pr.get("timeline", []) if isinstance(tl_, dict) and tl_.get("clip") == cid))
    snd = P.get("sound", {}).get(loc, {}) if loc else {}
    snd = snd if isinstance(snd, dict) else {}
    if not snd.get("bed") or not os.path.exists(snd["bed"]):
        W("sound", f"plan.json sound.{loc}.bed is missing: no clip of {loc} is reviewed without its bed (R45)")
    for r in rows:
        if re.search(r"calls out|shouts", r[3], re.I) and re.search(r'says|calls out|"', r[3]):
            print(f"distance: {r[0]:.2f} SETUP {r[2]} has a voice from a distance: give it level and air in the mix, not the close sound")


def captions_vs_words(cid, final):
    """The clip's captions against the words it really says and against its length. A clip that holds only some sentences
    of a long line got the whole line's captions from the team's subtitle tool, the rest squeezed at its start or end,
    with end times before their starts (C20_OMA_DE S21 to S27, 2026-12-24: two review files went out like that; the
    position check passed them)."""
    ass, wj = f"tmp/{cid}_tv.ass", f"tmp/words/{cid}.json"
    if not (os.path.exists(ass) and os.path.exists(wj)): return
    try: heard = {str(w[2]).lower() for w in json.load(open(wj))}
    except Exception: return
    D = dur(final); bad = []
    for l in open(ass, encoding="utf-8", errors="ignore"):
        m = re.match(r"Dialogue: \d+,(\d+):(\d+):([\d.]+),(\d+):(\d+):([\d.]+),(?:[^,]*,){6}(.*)", l)
        if not m: continue
        a = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]); b = int(m[4]) * 3600 + int(m[5]) * 60 + float(m[6])
        text = re.sub(r"\{[^}]*\}", "", m[7]).replace("\\N", " ").strip()
        ws = [w.strip(".,!?;:\"'„“”…").lower() for w in text.replace("-", " ").split()]; ws = [w for w in ws if w]
        said = sum(1 for w in ws if w in heard) / max(len(ws), 1)
        if b < a + 0.25 or a > D - 0.1 or (len(ws) >= 3 and said < 0.5): bad.append(f"{a:.2f}-{b:.2f} '{text[:36]}'")
    if bad:
        W("caption", f"{cid}: {len(bad)} caption(s) without their words or their time in the clip ({'; '.join(bad[:3])}): a line spread over "
                     f"several clips? set lines.json to this clip's sentences for the finish, then put it back (tools.md, finish_wan.sh notes)")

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
    captions_vs_words(cid, final)
    # a prompt may keep the quoted lines in its DIALOGUE block and out of the rows (the house dialogue block): such a clip
    # is spoken when plan.json gives it lines (C20_OMA_DE S07 was called silent, 2026-12-24)
    spoken = any(c.get("id") == cid and (c.get("line_times") or c.get("first")) for l in plan().get("locations", []) for c in l.get("clips", []))
    silent = any(c.get("id") == cid and c.get("lines") == [] for c in clip_list(plan())) or bool(rows) and not spoken and not re.search(r"[\"“]", " ".join(x[3] for x in rows))
    r = None if silent else subprocess.run([sys.executable, os.path.join(HERE, "speech_natural.py"), cid, raw, final], capture_output=True, text=True)
    out = [x for x in r.stdout.splitlines() if x.strip()] if r else [f"{cid}: silent clip, no speech to check"]
    print("\n".join(out[-12:]))
    if r and (r.returncode != 0 or not out):   # a crash or no output is not a pass (C20 L07: no first/last in plan.json, 2026-12-22)
        err = (r.stderr.strip().splitlines() or ["no output"])[-1][:160]
        W("speech", f"{cid}: speech_natural.py did not run through ({err}): naturalness NOT checked")
    if any(x.endswith(": LISTEN") for x in out):
        W("speech", f"{cid}: speech_natural.py says LISTEN: play the flagged lines to the editor beside their takes")
    # a person in a shot who should not be there (L485; C20_GIFTTAG_EN L06d: the husband behind the wife while she looks at him beside the lens)
    r = subprocess.run([sys.executable, os.path.join(HERE, "people_check.py"), cid, raw], capture_output=True, text=True)
    fh = subprocess.run([sys.executable, os.path.join(HERE, "face_height.py"), raw], capture_output=True, text=True)
    for x in fh.stdout.splitlines():
        if x.startswith("WARN side"): W("side", re.sub(r"^WARN side\s+", "", x))
    pp = [x for x in r.stdout.splitlines() if x.startswith("WARN people")]
    for x in pp: W("people", re.sub(r"^WARN people\s+", "", x))
    if not pp: print((r.stdout.strip().splitlines() or [""])[-1] if r.returncode == 0 and r.stdout.strip() else f"{cid}: people_check.py did not run through ({(r.stderr.strip().splitlines() or ['no output'])[-1][:120]}): count the people in every shot by eye")
    # the camera floating in a shot written as held: HappyWan lets the frame travel 7 to 17 px in 5 to 7 s although the prompt says
    # locked off, and the editor reads it as camera moves (L631; C20_DANCE_EN 2026-12-28: five of nine clips, nobody had measured them)
    fl = subprocess.run([sys.executable, os.path.join(HERE, "float_check.py"), raw, cid], capture_output=True, text=True)
    for x in fl.stdout.splitlines():
        m = re.match(r"^WARN (float|shake)\s+(.*)$", x)
        if m: W(m.group(1), m.group(2))
        elif x.startswith("note") or "close shot" in x: print(x.strip())
    if fl.returncode != 0 or "FLOAT CHECK" not in fl.stdout:
        print(f"{cid}: float_check.py did not run through ({(fl.stderr.strip().splitlines() or ['no output'])[-1][:120]}): measure the camera of every shot by hand (shake_check.py)")
    # the place behind the people, for the eye: this clip's shots beside the earlier shots of their SETUP (L675; C20_NEIGHBOUR_EN S12r)
    bg = subprocess.run([sys.executable, os.path.join(HERE, "same_setup.py"), f"{cid}={raw}"], capture_output=True, text=True).stdout.strip()
    print(bg.splitlines()[-1] if bg else f"LOOK {cid}: same_setup.py did not run through: look at the background of every shot by eye, beside the earlier shots of its SETUP")
    rev = f"out/{cid}_review.mp4"
    if os.path.exists(rev):
        d = dead_air(rev)
        print(f"{rev}: dead air {d:.0f} percent")
        if d > 5: W("air", f"{rev}: {d:.0f} percent below -60 dBFS even with the bed: the bed is too low or missing in places")
    else:
        W("air", f"no review copy with the bed ({rev}): give finish_wan.sh the scene's bed (plan.json sound)")


def nframes(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                        "stream=nb_read_packets", "-of", "csv=p=0", p], capture_output=True, text=True).stdout
    return int(r.strip().strip(",") or 0)


def has_audio(p):
    return bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip())


def gray(p, w=48, h=85):
    b = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", p, "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                       capture_output=True).stdout
    return np.frombuffer(b, np.uint8).reshape(-1, h, w).astype(np.float32)


def join(files, out, fps=24):
    """Frame-exact join with ONE sound format: every part's picture is cut to its whole frames, its sound resampled to
    48 kHz stereo and cut or padded to exactly those frames (a part without sound gets silence). Never the concat
    demuxer (-f concat): it reads every part's sound in the first part's format, so a 44.1 kHz part among 48 kHz ones
    shrinks by 8 percent and every clip after it speaks early (C20_GIFTTAG_EN kitchen v2: 1.46 s; L457).
    Returns each part's length in seconds."""
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", files[0]], capture_output=True, text=True).stdout.strip().split(",")[:2])
    args, fc, ns, k = [], [], [], 0
    for i, f in enumerate(files):
        n = nframes(f); ns.append(n); d = n / fps
        args += ["-i", f]; vi = k; k += 1
        if has_audio(f):
            ai = vi
        else:
            args += ["-f", "lavfi", "-t", f"{d:.6f}", "-i", "anullsrc=r=48000:cl=stereo"]; ai = k; k += 1
        fc.append(f"[{vi}:v]trim=end_frame={n},setpts=PTS-STARTPTS,scale={w}:{h},setsar=1,format=yuv420p[v{i}]")
        fc.append(f"[{ai}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,apad,atrim=0:{d:.6f},asetpts=PTS-STARTPTS[a{i}]")
    fc.append("".join(f"[v{i}][a{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=1:a=1[v][a]")
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y"] + args + ["-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
                    "-r", str(fps), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "256k",
                    "-ar", "48000", out], check=True)
    return [n / fps for n in ns]


def sync(ids, files, out, bounds, fps=24, sr=16000):
    """every clip's own sound and picture against the joined file at its start: the loudest 2 s of its sound are
    found by cross-correlation within 0.5 s (more than 40 ms apart is a WARN), a stretch of its picture within 3 frames"""
    J, JV = pcm(out, sr).astype(np.float64), gray(out)
    for c, f, b in zip(ids, files, bounds):
        y = pcm(f, sr).astype(np.float64); n = min(len(y), 2 * sr); txt = []
        if n >= sr // 2:
            i0 = max(range(0, len(y) - n + 1, sr // 4), key=lambda s: float((y[s:s + n] ** 2).mean()))
            x = y[i0:i0 + n]
            if np.sqrt((x ** 2).mean()) > 10 ** (-50 / 20):
                e = int(round(b * sr)) + i0; lo = max(e - sr // 2, 0); seg = J[lo:e + n + sr // 2]
                if len(seg) >= n:
                    N = 1 << int(np.ceil(np.log2(len(seg) + n)))
                    cc = np.fft.irfft(np.fft.rfft(seg, N) * np.conj(np.fft.rfft(x, N)), N)[:len(seg) - n + 1]
                    k = int(np.argmax(cc)); lag = (lo + k - e) / sr * 1000
                    r = cc[k] / (np.linalg.norm(x) * np.linalg.norm(seg[k:k + n]) + 1e-9)
                    txt.append(f"sound {lag:+.0f} ms (r {r:.2f})")
                    if abs(lag) > 40 and r > 0.5:
                        W("sync", f"{c}: its sound sits {lag:+.0f} ms from its picture in the joined file (more than 40 ms)")
        if not txt:
            txt.append("no sound to measure")
        V = gray(f); m = max(len(V) // 2 - 6, 0); jb = int(round(b * fps)) + m
        ds = [(L, float(np.abs(V[m:m + 12] - JV[jb + L:jb + L + 12]).mean())) for L in range(-3, 4)
              if jb + L >= 0 and jb + L + 12 <= len(JV) and m + 12 <= len(V)]
        if ds:
            L = min(ds, key=lambda z: z[1])[0]; txt.append(f"picture {L:+d} frames")
            if L: W("sync", f"{c}: its picture sits {L:+d} frames from its place in the joined file")
        print(f"sync {c}: " + ", ".join(txt))


def frame_join(a, b, fa, fb, t):
    """A clip told to open exactly on the last frame of the clip before it: does it, at the same framing? The 4th
    frame (after a 3-frame dissolve) against the last frame before the cut: scale within 1 percent, the picture centre
    within 0.8 percent of the width, and the background where it was, measured apart from the people (L488)."""
    sys.path.insert(0, HERE)
    import join_match as jm
    last = jm.last_frame(fa); head, _ = jm.first_frames(fb, 4)
    if last is None or len(head) < 4:
        return
    r = jm.fit(last, head[3]); h, w = last.shape[:2]
    if r is None:
        W("frame", f"{t:.1f} s {a} -> {b}: {b} is told to open exactly on {a}'s last frame but opens on another view: a jump (L488)")
        return
    s, tx, ty = r; dx, dy = (s - 1) * w / 2 + tx, (s - 1) * h / 2 + ty
    print(f"frame {a} -> {b}: {b} opens at scale {s:.3f} of {a}'s last frame, centre moved {dx:+.0f}, {dy:+.0f} px")
    far = jm.parallax(last, head[3])
    if far:                    # the people match, the place behind them does not: join_match.py cannot repair it
        W("frame", f"{t:.1f} s {a} -> {b}: the background of {b} sits {far[0]:.0f} px elsewhere than in {a}'s last frame while the people match:"
                   f" filmed from another camera position, the picture jumps. No re-framing repairs it: a silent first/last-frame bridge in the"
                   f" pause (L520), or a cut to another setup (L488)"); return
    # a near-match seam shows small shifts: 5 to 10 px at 480 wide read as the frame jumping (C20_LEITER_DE v18 2:55.4, editor)
    if abs(s - 1) > 0.01 or max(abs(dx), abs(dy)) > 0.008 * w:
        W("frame", f"{t:.1f} s {a} -> {b}: {b} opens at {s:.2f} times the framing of {a}'s last frame: two takes, not one shot."
                   f" join_match.py <{a}'s raw> <{b}'s raw> raw/{b}_jm.mp4, then finish_wan.sh on it (L488)")


def seq(ids):
    parts = [a.split("=", 1) if "=" in a else [a, None] for a in ids]
    ids = [p_[0] for p_ in parts]; files = []
    for c, f in parts:
        if f:
            files.append(f); continue
        f = f"out/{c}_review.mp4"
        if not os.path.exists(f):
            f = f"clips/{c}.mp4"; W("air", f"{c}: no review copy with the bed, the sequence plays it dry")
        files.append(f)
    os.makedirs("tmp", exist_ok=True); os.makedirs("out", exist_ok=True)
    name = f"seq_{ids[0]}-{ids[-1]}"
    out = f"out/{name}.mp4"
    lens = join(files, out); bounds = np.cumsum([0] + lens)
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
    sync(ids, files, out, bounds)
    for k in range(len(ids) - 1):
        ra, _ = clip_rows(ids[k]); rb, _ = clip_rows(ids[k + 1])
        if ra and rb and ra[-1][2] == rb[0][2] and not re.search(r"opens exactly on", rb[0][3], re.I):
            W("join", f"{bounds[k + 1]:.1f} s {ids[k]} -> {ids[k + 1]}: SETUP {ra[-1][2]} on both sides of the join (A to A)")
        # only a clip that CONTINUES the last shot; "opens exactly on @imageN and cuts at once to ..." is a cut
        if rb and re.search(r"opens exactly on", rb[0][3], re.I) and not re.search(r"\bcuts?\b[^.]{0,25}\bto\b", rb[0][3], re.I):
            frame_join(ids[k], ids[k + 1], files[k], files[k + 1], bounds[k + 1])
    d = dead_air(out)
    print(f"dead air: {d:.0f} percent of the sequence below -60 dBFS")
    if d > 5: W("air", f"{d:.0f} percent dead air: lay the scene's bed and foley under every clip before review (R45)")
    lv = {c: lufs(f) for c, f in zip(ids, files)}
    vals = [v for v in lv.values() if v is not None and v > -50]   # a picture-only part (silence) is left out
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
    elif a[0] == "clip":
        sys.path.insert(0, HERE); from people_check import raw_of   # the take in use
        clip(a[1], a[2] if len(a) > 2 else raw_of(a[1]), a[3] if len(a) > 3 else None)
    else: seq(a[1:])
    tag = a[1] if a[0] != "seq" else f"{a[1].split('=')[0]}-{a[-1].split('=')[0]}"
    print("\n".join(warn))
    print(f"{tag}: SCENE CHECK {len(warn)} WARNING(S)" if warn else f"{tag}: SCENE CHECK OK")
