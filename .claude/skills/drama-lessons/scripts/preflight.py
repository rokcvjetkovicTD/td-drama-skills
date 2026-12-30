"""Preflight: find the problems that caused regenerations BEFORE a clip is generated (standing step 6, rule R17).
Run from the ad folder after writing prompts/<clip>.txt and tmp/<clip>_t<k>.json:
    python3 preflight.py <clip_id> [tmp/<clip>_t<k>.json]
Checks, each from a failure we already paid for:
  timing   every spoken row ends >= 0.5 s after the line's last word (speaker left the frame early: S01)
           a silent row inside a line is a reaction cut: it must sit in a pause and last <= 0.7 s (S03_t2)
  words    words Seedance swapped or merged before: pronoun pairs (mir/mich, dir/dich ...), words with a
           close common neighbour (Pullover/Pulver), long or compound words, loanwords, adjacent repeats
           (Raus aus), numbers; every risky word should be named in the DIALOGUE block
  outfit   an outfit that differs from the one on the character's sheet leaks back (S05: jumper instead of
           cardigan); either use the sheet outfit or make an outfit variant of the sheet first
  motion   every movement verb needs a direction relative to the camera (stairs read as going down: S01)
  ending   the last clip of a location needs a finished end beat and >= 2 s after the last word (S01)
  refs     same-day later clip of a location must use locations/<Lxx>_frame.png; another day must not (S05)
  VO       a voice-over line needs the 'does NOT move her mouth' sentence
  rules    template sections present; no square / safe-zone words; toolbox lines present; no leftover of the building script ({...}, None, nan)
  policy   team onboarding rules (reference/product_and_policy.md), outside the quoted dialogue: Meta-risky
           scene words (body focus, bed, mirror, medicine, creams), generator filter words, negated accessories
           ('no earrings'), 'no @ELEMENT', the retired black tumbler, handles or foreign cups next to the silver cup, frother switched on,
           milk, laptop and phone wording
  cut      a jump cut: two singles of the same person in a row from the same side at nearly the same size
  camera   craft.md section 3: no zoom, crane, handheld, dutch or extreme angles, no extreme close-up, no body-part
           framing, no camera or film brands
  intent   R44 (L489): more than a third of a clip's rows move or pull focus (most rows hold); a hit line whose row
           and reaction carry neither a named hold nor a move; two moves in one row
  emotion  face-muting words (stoic, blank face, no reaction); every hit line in plan.json "hits" is followed by a
           reaction row with at least two visible actions, long enough to land; tears written outside plan.json
           "tear_peaks", or on a man (R21, L490); PERFORMANCE asks for real emotion readable on the faces; every hit line and its answer say in the prompt how they are said (R15)
  camera+  'cinematic' in a prompt (the target is a TV series scene, craft.md 9, overrides.md O23)
  hook     the opening clip: no wide first shot, the main character in the first two shots, an opening sentence of
           15 words or fewer (plan.json "hook": {"clip", "line", "sentence"}; default the first clip)
  refs+    at most 10 reference images per job; every @imageN in the prompt exists in the body
  rhythm   a clip of 20 s or more with only two setups (ping-pong); the same SETUP in two rows in a row (jump cut), rows over 7 s (stall), top-down outside an insert, slow motion
  setup    with blocking/<Lxx>_setups.out.json (shot_spec.py): every storyboard row names a SETUP, every SETUP used is
           in FRAMING word for word as shot_spec wrote it, and the LIGHT line is in LOOK word for word
  positive our own negated actions ("nobody drinks", "no other coffee", "never touches"): write the positive state
  sealed   nothing points at another clip ("previous clip", "as above", scene or clip numbers) unless an attached @image
  product  a frother without its reference image, a held product without the five-digit hand line, "reads the label"
  contin.  plan.json "continuity" states (glasses off, a bag handed over) restated in every clip of their range
  look     the first clip of the ad (the pilot): plan.json "look" with a thesis, three to five rules and one break (R46)
  tone     the speaker's guide takes against the other voices' (voice_tone.py): a dark take gives a muffled clip
  level    Audio 1 quieter than -17.5 LUFS: the quieter the guide, the poorer the voice HappyWan gives back
  headroom a single of a person (medium shot, medium close-up, close-up) without a HEADROOM block that names its setup, or
           with 'a third of the way down' / 'the top fifth': the eyes come back on the top line of the 1:1 crop (L592)
  voice    a guide line whose voice breaks twice within 0.35 s (take_breaks.py): the model copies the skip; single places
           are printed as LISTEN, for the message in which the editor gets the guide audio
  brief    plan.json "job_brief" with the editor's answer: what is under way is said before anything is generated (R51)
Prints WARN lines with the fix; 'PREFLIGHT OK' when nothing is found. Fix every WARN or say why it stays."""
import glob, json, os, re, sys

cid = sys.argv[1]; body = sys.argv[2] if len(sys.argv) > 2 else None
P = open(f"prompts/{cid}.txt", encoding="utf-8").read()
plan = json.load(open("plan.json")); L = json.load(open("lines.json"))
loc = next(l for l in plan["locations"] if any(c["id"] == cid for c in l.get("clips", [])))
clip = next(c for c in loc["clips"] if c["id"] == cid)
if "first" not in clip or "last" not in clip:   # a silent montage or cutaway without a script line (C20_GIFTTAG_EN S06)
    clip = dict(clip, first=1, last=0)
warn = []
W = lambda kind, msg: warn.append(f"WARN {kind:7s} {msg}")
# a coverage clip (plan.json clips[].coverage: one camera, one speaker, cut together in the edit, L574): its people are those of its states, its lines those of line_times,
# and its neighbours in the list are not its neighbours in the film (C20_NEIGHBOUR_EN L04: 60 false WARNs on 14 clips hid the real ones, 2026-12-24)
COV = bool(clip.get("coverage") or next((c.get("coverage") for c in plan.get("clips", []) if c.get("id") == cid), None))   # the flag stands in the location's clip or in the plan's own list
_st = plan.get("states", {}).get(cid, {}); HERE = {n for part in ("start", "end") for n in _st.get(part, {})} if COV and _st else None
LINES = sorted(int(k) for k in clip.get("line_times", {})) if COV and clip.get("line_times") else list(range(clip["first"], clip["last"] + 1))
if COV and not clip.get("line_times"): LINES = []

# ---- timing ------------------------------------------------------------------------------------
rows = [(float(a), float(b), t) for a, b, t in re.findall(r"^(\d\d\.\d\d)-(\d\d\.\d\d) \|(.*)$", P, re.M)]
# ---- template leftovers: a prompt built from a template must not carry {...} (C20_GIFTTAG_EN S05: a note sent as "{c.get('note','')}")
for m in re.findall(r"\{[^{}\n]{0,60}\}", P): W("rules", f"a template leftover is still in the prompt: {m}")
# a value the building script did not have is printed as a word ("None, at 03.60 and 10.80": three cuts where the script knew only one and two; C20_GIFTTAG_EN L07m, found before it was paid for)
for m in re.findall(r"[^\n]{0,25}\b(?:None|nan|NaN|undefined|null)\b[^\n]{0,25}", P): W("rules", f"an empty value of the building script is in the prompt: '...{m.strip()}...'")
lt = {int(k): v for k, v in clip.get("line_times", {}).items()}
for a, b, t in rows:
    m = re.search(r"At (\d\d\.\d\d) (?:\w+ )?(?:says|continues)", t)
    if m:
        st = float(m.group(1))
        n = min(lt, key=lambda k: abs(lt[k][0] - st)) if lt else None
        if n is not None and abs(lt[n][0] - st) < 0.3:
            end = lt[n][1]
            if b < end:   # the line runs past this row: only allowed if the next row continues the same speaker
                pass
            elif b - end < 0.5: W("timing", f"row {a:05.2f}-{b:05.2f}: ends {b-end:.2f} s after line {n} ends; make it >= 0.5 s")
    else:
        inside = [n for n, (s, e) in lt.items() if (s < a < e or s < b < e) and "VO" not in L[str(n)]["label"]]
        if inside and (b - a) > 0.75: W("timing", f"silent row {a:05.2f}-{b:05.2f} sits inside line {inside[0]} and lasts {b-a:.2f} s; keep a reaction cut <= 0.7 s, inside a pause, and add 'cut back before his next word'")
if rows and abs(rows[-1][1] - clip.get("duration", rows[-1][1])) > 0.01: W("timing", f"storyboard ends at {rows[-1][1]} but the clip is {clip.get('duration')} s")

# ---- words -------------------------------------------------------------------------------------
LEARNED = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reference", "risky_words.json")))
pairs = {"mir": "mich", "mich": "mir", "dir": "dich", "dich": "dir"}
dlg = P.split("DIALOGUE AND LIP-SYNC")[1].split("PERFORMANCE:")[0].lower() if "DIALOGUE AND LIP-SYNC" in P else ""
cands = []   # (priority, line, word, why); 1 = seen failing before, 2 = pronoun pair, 3 = merge risk, 4 = long word
for n in LINES:
    text = L[str(n)]["text"]; low = text.lower()
    for k, v in LEARNED.items():
        if k.startswith("_"): continue
        if re.search(rf"\b{re.escape(k)}\b", low): cands.append((1, n, k, f"failed before: {v}"))
    words = re.findall(r"[A-Za-zÄÖÜäöüß]+|\d+", text)
    for i, w in enumerate(words):
        lw = w.lower()
        if lw in pairs: cands.append((2, n, lw, f"pronoun pair {lw}/{pairs[lw]}"))
        if i + 1 < len(words) and len(lw) >= 3 and words[i + 1].lower().startswith(lw[-3:]): cands.append((3, n, f"{lw} {words[i+1].lower()}", "next word starts with the same sound: merge risk"))
        if len(lw) >= 11: cands.append((4, n, lw, "long or compound word"))
        if w.isdigit() and any(re.search(rf"\b{w}\b", q) for q in re.findall(r'"([^"\n]*)"', P.split("STORYBOARD")[1] if "STORYBOARD" in P else "")):   # only inside quoted dialogue (a time like 09.10 between two quotes is not a number in a line)
            W("words", f"line {n}: the number {w} is written as digits in the storyboard; write it out as spoken")
seen = set(); top = []
for c in sorted(cands):
    if c[2] in seen: continue
    seen.add(c[2]); top.append(c)
top = top[:4]   # name at most 4 words per clip: a long list dilutes the instruction
for pr, n, w, why in top:
    if w not in dlg: W("words", f"line {n} '{w}': {why}; name it in DIALOGUE (at most 4 words per clip)")

# ---- outfit ------------------------------------------------------------------------------------
sheet_outfits = json.load(open("sheets/outfits.json")) if os.path.exists("sheets/outfits.json") else {}
for name, cast in loc.get("cast", {}).items():
    look = cast.get("look"); key = f"{name}_{look}" if look and f"{name}_{look}" in sheet_outfits else name
    so = sheet_outfits.get(key)
    if not so or not cast.get("outfit"): continue
    syn = {"sweater": "jumper", "tee": "t-shirt", "chinos": "trousers", "pants": "trousers", "pyjama": "pyjamas"}
    kw = lambda s: {syn.get(w, w) for w in re.findall(r"cardigan|jumper|sweater|t-shirt|tee|shirt|blouse|dress|coat|jeans|trousers|chinos|pants|skirt|pyjamas|pyjama|robe|apron|vest|tunic", s.lower())}
    if kw(cast["outfit"]) - kw(so) and "same" not in cast["outfit"].lower():
        W("outfit", f"{name}: plan outfit '{cast['outfit'][:60]}' differs from the sheet ({so[:60]}); the sheet outfit tends to win. Use the sheet outfit, or make an outfit variant of the sheet (Seedream edit) and pass that")

# ---- motion ------------------------------------------------------------------------------------
sb = P.split("STORYBOARD")[1].split("RULES:")[0] if "STORYBOARD" in P else ""
for sent in re.split(r"(?<=[.;])\s|\n", re.sub(r'"[^"]*"', '""', sb)):
    if re.search(r"\b(walk|walks|climb|climbs|goes|go|carries|carry|enters|leaves|comes in|steps|runs|turns away|moves)\b", sent, re.I) and not re.search(r"\bnever\b", sent, re.I):
        if not re.search(r"towards the camera|away from the camera|back to the camera|from behind|facing the camera|screen-left|screen-right|out of frame|through the|to the stairs|down the stairs|up the|UP|into|out through|away from her body|down the drain", sent, re.I):
            W("motion", f"movement without a direction relative to the camera: '{sent.strip()[:90]}'")

# ---- a mouth that talks in a silent clip -------------------------------------------------------
# C20_NEIGHBOUR_EN S28, S29: James talked into his phone through a window in clips made without sound, his line was laid in the edit; at a medium wide
# (a face of about 70 px at 480p) the lips read, and the editor saw it at once (2026-12-24: 'moti me zgrešen lipsync na možu').
def _speech(b):
    """a body that carries speech: "audio_url" (our own body) or the house kit's "audio" list, whose first file is Audio 1 (a silent clip gets a file of silence there)"""
    if '"audio_url"' in b: return True
    if re.search(r'"generate_audio":\s*true', b) and re.search(r'\bsays\b[^\n"]*"', P): return True   # a first appearance: sound on, the lines in the rows, no voice sample yet (R14, L640)
    try: a = (json.loads(b).get("audio") or [None])[0]
    except (ValueError, AttributeError): return False
    if not a: return False
    f = next((q for q in (a, re.sub(r"^\.\./", "", a)) if os.path.exists(q)), None)
    if not f: return True
    import subprocess
    m = re.search(r"max_volume: (-?[0-9.]+) dB", subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True).stderr)
    return bool(m) and float(m[1]) > -60
try: _silent = len(sys.argv) > 2 and os.path.exists(sys.argv[2]) and not _speech(open(sys.argv[2], encoding="utf-8").read())
except OSError: _silent = False
if _silent:
    for a, b, t in rows:
        m = re.search(r"\b(talk(?:s|ing)?|speak(?:s|ing)?|says|shout(?:s|ing)?|whisper(?:s|ing)?)\b", re.sub(r"nobody speaks", "", t, flags=re.I), re.I)
        if m: W("lips", f"row {a:05.2f}-{b:05.2f}: someone '{m.group(1)}' on screen, but this clip has no Audio 1: the mouth will match no line. Generate the shot with its line, or keep the mouth closed or out of sight (R27)")

# ---- ending ------------------------------------------------------------------------------------
last_of_loc = loc["clips"][-1]["id"] == cid
if last_of_loc:
    last_word = max(e for s, e in lt.values()) if lt else 0
    if clip.get("duration", 0) - last_word < 2.0: W("ending", f"last clip of {loc['id']}: only {clip.get('duration',0)-last_word:.1f} s after the last word; give the end beat 3 to 6 s")
    if rows and not re.search(r"only after|From \d\d\.\d\d to \d\d\.\d\d|alone|by \d\d\.\d\d|held|Nobody speaks", rows[-1][2], re.I): W("ending", "the last row does not say how the action ends ('by 24.00 she is gone; from 24.00 Maria alone, still')")

# ---- references --------------------------------------------------------------------------------
if body and os.path.exists(body):
    b = json.load(open(body))
    # a job of the house comfy.py (HappyWan) names its pictures in "refs" and its length in "seconds"; a team body in "content" and "duration"
    house = "content" not in b
    urls = list(b.get("refs", [])) if house else [x.get("image_url", {}).get("url", "") for x in b["content"] if x["type"] == "image_url"]
    if house:
        b["duration"] = b.get("seconds")
        for u in urls:                     # the kit runs in comfy-<task>/, so its paths start with ../
            if not os.path.exists(re.sub(r"^\.\./", "", u)): W("refs", f"{u} does not exist")
        if not b.get("sound") or not b.get("audio"): W("refs", "a HappyWan job needs sound on and Audio 1 (a silent clip: its length of silence)")
    ids_here = [c["id"] for c in loc["clips"]]
    prev = ids_here[ids_here.index(cid) - 1] if cid in ids_here and ids_here.index(cid) > 0 else None
    if prev and not COV and not any(prev in u or "lastframe" in u.lower() for u in urls):
        W("refs", f"{cid} follows {prev} at {loc['id']}: pass the end of {prev} (its last frame, each person's latest angle), not an older frame or the still alone (R23)")
    for name in loc.get("cast", {}):
        if house and not any(re.search(rf"\b{re.escape(name)}\b", r[2]) for r in rows): continue      # not in this clip's rows
        if HERE is not None and name not in HERE: continue                                              # not in this coverage clip
        if not any(name in u for u in urls): W("refs", f"{name} is in the cast of {loc['id']} but no sheet of {name} is passed")
    if b.get("duration") != clip.get("duration"): W("refs", f"body duration {b.get('duration')} != clip duration {clip.get('duration')}")
    if len(urls) > 10: W("refs", f"{len(urls)} reference images; at most 10 per job (router_generation.md): drop the least needed crop or prop")
    used_img = [int(x) for x in re.findall(r"@image(\d+)", P)]
    if used_img and max(used_img) > len(urls): W("refs", f"the prompt names @image{max(used_img)} but the body passes only {len(urls)} image(s)")

# ---- VO ----------------------------------------------------------------------------------------
if any("VO" in L[str(n)]["label"] for n in LINES) and "does NOT move" not in P:
    W("VO", "this clip has a voice-over line but no 'is on screen but does NOT move her mouth' sentence")

# ---- rules -------------------------------------------------------------------------------------
for sec in ["DURATION:", "FORMAT:", "REFERENCES:", "CHARACTERS AND FIXED POSITIONS:", "LOOK:", "FRAMING:"] + (["DIALOGUE AND LIP-SYNC (STRICT):"] if LINES or not COV else []) + [ "PERFORMANCE:", "STORYBOARD", "RULES:", "FINAL INSTRUCTION:"]:
    if sec not in P: W("rules", f"template section missing: {sec}")
for bad in ["safe zone", "square", "1:1", "centre square"]:
    if bad in P.lower(): W("rules", f"forbidden framing word in the prompt: '{bad}'")
for need, label in [("camera never cuts" if "one continuous take" in P.lower() and "camera never cuts" in P.lower() else "camera does not cut on its own", "no-extra-cuts rule"), ("Objects have weight", "physics line"), ("frame holds only", "frame-only line"), ("one light source", "single light source")]:
    if need.lower() not in P.lower(): W("rules", f"toolbox line missing: {label}")

# ---- policy (team onboarding, reference/product_and_policy.md) ------------------------------------
Q = re.sub(r'"[^"\n]*"', '""', P)   # script words in quotes are never changed, so they are not checked here
q = Q.lower()
q_nodlg = re.sub(r"dialogue and lip-sync.*?(?=\nperformance:)", "", q, flags=re.S)   # the phone-voice sentence lives there
# Meta: publishing risk, whatever the generator accepts (section 4)
META = {r"\bbelly\b|\bstomach\b|\btummy\b": "belly", r"\bthighs?\b|\blegs\b(?! of)": "legs / thighs",
        r"\bwaist\b(?! apron)": "waist", r"\bbody shape\b|\bfigure-hugging\b|\btight(-fitting)? (dress|top|clothes)\b": "body shape / tight clothes",
        r"\bscales?\b(?! model)|\bmeasuring tape\b|\btape measure\b": "scales / measuring tape",
        r"\bgym\b|\bleggings\b|\bsports bra\b|\bworkout\b": "fitness", r"\bbed\b|\bbedroom\b|\blying down\b|\blies down\b": "bed / lying",
        r"\bmirror\b": "mirror", r"\bpills?\b|\bcapsules?\b|\binjections?\b|\bsyringes?\b|\bblood\b": "medicine",
        r"\bdoctor\b|\bsurgeon\b|\blaboratory\b|\blab coat\b": "doctor / lab", r"\bcream\b|\blotion\b": "cream"}
for pat, word in META.items():
    if re.search(pat, q):
        W("policy", f"Meta-risky '{word}': use the 'show instead' option (product_and_policy.md section 4), or the editor confirmed the script needs it")
# generator filter words: refused even when negated (section 5)
FILTER = {r"\bchest\b(?! height| level|-high| of drawers)": "chest", r"\bbare (neck|wrists?)\b": "bare neck / wrists",
          r"\bbodies\b": "bodies", r"\bflesh\b": "flesh (use 'pulp')", r"\bsee-through\b|\bx-ray\b|\bskin layers?\b|\banatomy\b|\borgans?\b": "anatomy words (leave out)",
          r"\bestrogen\b": "estrogen (use 'pink molecules')", r"\bsplit open\b": "split open (use 'opened')",
          r"(?<!over-the-shoulder )\bfrom behind\b": "from behind (use 'her back to the camera' or 'seen from a distance')",
          r"\btripod\b|\bphone stand\b|\bcamera stand\b": "tripod / stand (use 'locked-off shot, static camera')",
          r"\brubbing\b|\bthrows (her|his) head back\b|\bsturdy\b|\blight bounce\b|\brosy flush\b|\bsparkling\b": "loaded wording (use a plain neutral description)"}
for pat, word in FILTER.items():
    if re.search(pat, q):
        W("policy", f"filter word: {word}")
for m in re.findall(r"\bno (earrings?|jewell?ery|necklaces?|rings?|bracelets?|watch|glasses|tattoos?|piercings?|makeup)\b", q):
    W("policy", f"negated accessory 'no {m}' tends to be generated; describe it positively ('plain earlobes without jewellery', 'plain bare hands')")
if re.search(r"\bbare (?:left |right )?ring fingers?\b|\bring fingers? (?:is|are|stays?) (?:bare|empty|naked)\b|\b(?:without|not wearing) (?:(?:a|her|his|any|the) )?(?:wedding |engagement )?(?:rings?|bands?)\b|\b(?:ring|band) is gone\b|\bringless\b", q):
    W("policy", "the word 'ring' puts a ring on the hand, also when it is denied (L292): write 'plain bare hands' (craft.md 2)")
if re.search(r"\bno @\w+", Q):
    W("policy", "'no @ELEMENT' attaches the element; write 'no coffee products of any kind'")
if "tumbler" in q:
    W("policy", "the black tumbler is no longer used (editor 2026-12-08): show the silver egg-shaped cup with its lock line (product_and_policy.md 3)")
if re.search(r"silver (?:steel )?cup|steel cup|egg-shaped|@cup\b|tasty dose cup", q):
    if not re.search(r"handle-free|no handle|without (a )?handle|handleless", q):
        W("policy", "the silver cup in the shot: paste its lock line (brushed silver, egg-shaped, handle-free, engraved grey 'Tasty Dose' logo, 100% matches the reference)")
    for w in sorted(set(re.findall(r"\b(mugs?|kettles?|teapots?|thermos(?:es)?|bottles?|cups? with a handle)\b", q))):
        W("policy", f"'{w}' next to the silver cup: nothing has a handle, no foreign cups or bottles (plain coffee = white paper cup, water from a glass jug without a handle)")
if "frother" in q and re.search(r"switched on|turned on|\bused\b|lies still|whirr|spinning|in use", q):
    W("policy", "the frother only lies on the table; never switched on / used / turned on / lies still")
if re.search(r"\bmilk\b", q) and not re.search(r"\bno milk\b|without milk", q):
    W("policy", "milk: only if the script asks for it (one level spoon, warm water, stirring)")
if "laptop" in q and "blank lid" not in q: W("policy", "laptop: write 'grey laptop with a blank lid (NO BRAND)'")
if re.search(r"\b(smart)?phone\b", q_nodlg) and not re.search(r"screen facing away|screen turned away|screen away from the camera", q):
    W("policy", "phone in the shot: write 'thick black case, screen facing away from the camera'")

# ---- camera (reference/craft.md section 3) ---------------------------------------------------------
qc = re.sub(r"\bno (zooms?|extreme close-ups?)\b", "", q)
CAM = {r"\bzoom(s|ing)?\b|\bdolly zoom\b|\bvertigo\b": "zoom (write a slow dolly push-in: shot_spec move push_in)", r"\bcrane\b": "crane",
       r"\bhand-?held\b|\bshaky\b|\bcamera shake\b": "handheld camera",        # an arc is a planned move since 2026-12-30 (craft.md section 3, Sideways moves)
       r"\bdutch\b": "dutch angle", r"\bworm'?s-eye\b|\bbird'?s-eye\b": "extreme angle",
       r"\bslow[- ]motion\b|\bslo-?mo\b": "slow motion (floats; write 'real-time speed, natural pace')",
       r"\bextreme close-up\b|\bextreme wide\b": "extreme shot size",
       r"\bmid-thigh\b|\bcowboy shot\b|\bknees? up\b|\bwaist up\b|\bhead to toe\b": "body-part framing (use the craft.md section 3 size words)",
       r"\barri\b|\balexa\b|\bimax\b|\bsuper ?16\b|\banamorphic\b|\bred camera\b|\bkodak\b|\bportra\b": "camera or film brand",
       r"\bcreamy bokeh\b|\bbackground melted\b": "melted background (the room must stay recognisable)"}
for pat, word in CAM.items():
    if re.search(pat, qc): W("camera", f"{word}: not for our clip prompts (craft.md section 3)")
if re.search(r"\bcinematic\b", qc):
    W("camera", "'cinematic' pulls a blockbuster look: write the look of a TV series scene filmed on location (craft.md section 9, overrides.md O23)")
prev = None
for i, (a, b, t) in enumerate(rows):
    tl = t.lower()
    if "top-down" in tl and "insert" not in tl: W("camera", f"row {a:05.2f}: top-down only for an insert of the preparation (craft.md section 3)")
    m = re.search(r"\bSETUP ([A-Z])\b", t); cur = m.group(1) if m else None
    if cur and cur == prev: W("rhythm", f"row {a:05.2f}: SETUP {cur} twice in a row reads as a jump cut; change size or angle on every cut (craft.md section 7)")
    prev = cur
    if b - a > 7.0 and i < len(rows) - 1: W("rhythm", f"row {a:05.2f}-{b:05.2f} holds {b-a:.1f} s; vary it with a size change of the same speaker at a pause, unless the hold is the point")

# ---- setups (shot_spec.py, standing step 4) -------------------------------------------------------
# one setups file per location visit (blocking_template.md): a place seen in two states (a grey morning, a lamp-lit
# evening) has blocking/<Lxx>a_setups.out.json and blocking/<Lxx>b_setups.out.json; use the one that defines every SETUP
# of this clip (the clip's own id first), else blocking/<Lxx>_setups.out.json (C20_GIFTTAG_EN L04a and L04b)
_used = set(re.findall(r"\bSETUP ([A-Z])\b", sb))
# the clip's own file, then the file of the staging its plan entry names (plan.json locations[].clips[].staging: C20_OMA_DE S40, the hall
# 'L07m' listed under L07, took L07's SETUP A, a two-shot on the street, and its LIGHT line), then the location's
_cands = [f"blocking/{cid}_setups.out.json"] + ([f"blocking/{clip['staging']}_setups.out.json"] if clip.get("staging") else []) + [f"blocking/{loc['id']}_setups.out.json"] + sorted(glob.glob(f"blocking/{loc['id']}*_setups.out.json"))
_have = [c for c in dict.fromkeys(_cands) if os.path.exists(c)]
spath = next((c for c in _have if _used <= set(json.load(open(c, encoding="utf-8")).get("setups", {}))), _have[0] if _have else _cands[0])
if os.path.exists(spath):
    so = json.load(open(spath, encoding="utf-8"))
    for a, b, t in rows:
        if not re.search(r"\bSETUP [A-Z]\b", t): W("setup", f"row {a:05.2f}-{b:05.2f} names no SETUP")
    for s in sorted(set(re.findall(r"\bSETUP ([A-Z])\b", sb))):
        line = so["setups"].get(s)
        if not line: W("setup", f"SETUP {s} is used but not defined in {spath}")
        elif line not in P: W("setup", f"SETUP {s}: the FRAMING line differs from shot_spec's; copy it word for word")
    # the LIGHT line of each setup the clip uses: the file's own, or the named light of a setup on the place's other side (shot_spec "lights")
    _lof, _named = so.get("light_of", {}), so.get("lights", {})
    for _n in sorted({_lof.get(s_) or "" for s_ in _used} or {""}):
        _line = _named.get(_n) if _n else so.get("light")
        if _line and _line not in P:
            W("setup", (f"the LIGHT line '{_n}' from shot_spec (SETUP {', '.join(sorted(s_ for s_ in _used if _lof.get(s_) == _n))}) is missing in LOOK; copy it word for word"
                        if _n else "the LIGHT line from shot_spec is missing in LOOK; copy it word for word"))
elif os.path.isdir("blocking"):
    W("setup", f"no {spath}: write blocking/{loc['id']}_setups.json and run shot_spec.py (standing step 4)")

# ---- jump cuts: two singles of the same person in a row, from the same side (craft.md 7; C20_GIFTTAG_EN S04b) -------
# A cut between two shots of one person from the same angle needs a clear change of size (two steps) or of angle; a
# push-in that ends at the next shot's size turns the cut into a skip of the camera. Fix it in the plan: put the other
# person's shot (a silent listening shot) between them, change the angle, or keep one shot with its push-in.
SIZES = {"wide shot": 0, "medium wide shot": 1, "medium shot": 2, "medium close-up": 3, "close-up": 4}
def setup_info(letter):
    m = re.search(rf"^SETUP {letter}: (.*)$", P, re.M)
    if not m: return None
    t = m.group(1); head = t.split(",")[0]
    size = next((v for k, v in sorted(SIZES.items(), key=lambda kv: -len(kv[0])) if t.startswith(k)), None)
    who = re.search(r" of ([A-Z][a-z]+)$", head) or re.search(r" of ([A-Z][a-z]+)(?:,| over)", t)
    side = re.search(r"screen-(left|right), looking screen-(left|right)", t)
    return dict(size=size, who=who.group(1) if who else None, single=" and " not in head, side=side.groups() if side else None,
                push=bool(re.search(r"push(?:es)?[- ]in|glides (?:slowly )?forward", t)), over=" over " in t)
for (a1, b1, t1), (a2, b2, t2) in zip(rows, rows[1:]):
    m1, m2 = re.search(r"\bSETUP ([A-Z])\b", t1), re.search(r"\bSETUP ([A-Z])\b", t2)
    if not (m1 and m2): continue
    i1, i2 = setup_info(m1.group(1)), setup_info(m2.group(1))
    if not (i1 and i2 and i1["who"] and i1["who"] == i2["who"] and i1["single"] and i2["single"]): continue
    if i1["over"] != i2["over"] or i1["side"] != i2["side"] or i1["size"] is None or i2["size"] is None: continue
    end1 = min(4, i1["size"] + (1 if i1["push"] else 0))
    if abs(i2["size"] - end1) <= 1:
        W("cut", f"{b1:05.2f}: SETUP {m1.group(1)} to SETUP {m2.group(1)} are two singles of {i1['who']} from the same side at nearly the same size"
                 f"{' (the push-in of the first ends at the second size)' if i1['push'] else ''}: the cut reads as a skip of the camera; put the other person's shot between them, change the angle, or keep one shot")

# ---- coverage: long clips need more than two setups (process.md section 6) --------------------
used_setups = [m.group(1) for m in (re.search(r"\bSETUP ([A-Z])\b", t) for a, b, t in rows) if m]
if clip.get("duration", 0) >= 20 and used_setups and len(set(used_setups)) <= 2:
    W("rhythm", f"a {clip.get('duration')} s clip with only {len(set(used_setups))} setup(s) ({', '.join(sorted(set(used_setups)))}) is ping-pong; add the master, a CU for the peak line or a reverse two-shot")

# ---- headroom: every single of a person carries the full HEADROOM block (L592) ---------------------------------------
# HappyWan frames a single about ten points higher than planned. C20_OMA_DE S33: a medium shot whose block said 'the eyes sit a
# third of the way down the frame' came back with the eyes at 22 percent, on the top line of the 1:1 crop (21.9), for the 7.6 s
# of a hit line. The words that work: 'the top quarter of the frame shows only the background', 'the eyes sit a little above
# the middle of the frame height' or 'two fifths of the way down the frame'. Measure the clip with face_height.py.
_hr = " ".join(m.group(0) for m in re.finditer(r"^HEADROOM:.*$", P, re.M))
def _single_of(x):   # the SETUP line may stand on its own line or inside the FRAMING paragraph
    m = re.search(rf"\bSETUP {x}: ((?:medium shot|medium close-up|close-up) of ([A-Z][a-z]+))\b(?! and )", P)
    return m.group(2) if m else None
_singles = [x for x in sorted(set(used_setups)) if _single_of(x)]
if _singles and not _hr:
    W("headroom", f"SETUP {', '.join(_singles)}: a single of a person and no HEADROOM block; write the full block for each (L592), or the head comes back about ten points high and the eyes sit on the 1:1 line")
elif _singles:
    _named = set(re.findall(r"\bSETUP ([A-Z])\b", _hr))
    for x in _singles:
        if _named and x not in _named:
            W("headroom", f"SETUP {x} is a single of {_single_of(x)} and the HEADROOM block does not name it; name every single there (L592)")
    for bad in re.findall(r"a third of the (?:way down|frame height)|the top fifth|upper third of the frame", _hr):
        W("headroom", f"HEADROOM says '{bad}': HappyWan then puts the eyes on the top line of the 1:1 crop (L592, C20_OMA_DE S33); "
                      "write 'the eyes sit a little above the middle of the frame height' or 'two fifths of the way down the frame'")

# ---- performance: heightened, real emotion at the hits (reference/craft.md section 5) -------------------
perf = (P.split("PERFORMANCE:")[1].split("STORYBOARD")[0] if "PERFORMANCE:" in P else "") + sb
perf_q = re.sub(r'"[^"\n]*"', '""', perf).lower()
for w in re.findall(r"stoic|barely moves|expressionless|blank face|unmoved|no reaction", perf_q):
    W("emotion", f"'{w}' mutes the face (craft.md section 5): show the feeling in the eyes, the mouth, the jaw or the breath")
# tears as in real life (R21, L490): only at plan.json "tear_peaks", a man almost never
TEAR = r"\btears?\b(?! (?:open|off|up|apart|into|through|at the|the))|\btearful\b|\bcries\b|\bcrying\b|\bsob(?:s|bing)?\b|\bweep\w*|eyes (?:fill|well)|wet eyes|red rims"
peaks_here = [p for p in plan.get("tear_peaks", []) if clip["first"] <= int(p) <= clip["last"]]
# craft.md section 5's own wording "no theatrical crying" is not a tear (C20_LEITER_DE, 2026-12-21)
tear_words = sorted(set(m.group(0) for m in re.finditer(TEAR, re.sub(r"no theatrical crying", "", perf_q))))
if tear_words and not peaks_here:
    W("emotion", f"tears written ({', '.join(tear_words[:3])}) but no line of this clip is in plan.json \"tear_peaks\": show the hurt on the face; tears only at the ad's one or two peaks (R21, craft.md section 5)")
MALE_LABEL = r"^(?:MAN|HUSBAND|EX-HUSBAND|FATHER|DAD|SON|BOYFRIEND|BROTHER|GRANDFATHER|GRANDPA|UNCLE|WAITER|BOSS)\b"
males = {v.get("name", "") for v in L.values() if re.match(MALE_LABEL, v.get("label", "").upper())}
males |= {n for n, c in (plan.get("characters") or {}).items() if isinstance(c, dict) and str(c.get("gender", "")).lower().startswith("m")}
for sent in re.split(r"(?<=[.;|])\s+|\n", perf_q):
    if re.search(TEAR, sent):
        for m_ in sorted(x for x in males if x and re.search(rf"\b{re.escape(x.lower())}\b", sent)):
            W("emotion", f"{m_} cries in this clip: a man almost never cries; his hurt shows in the jaw, the eyes and the voice (R21, L490), at a tear peak only with the editor's yes")
hits_here = [h for h in plan.get("hits", []) if int(h) in LINES]
# on HappyWan a row ends up to 2 s after its line's planned end (the line itself ends near the cut, L587): the reaction
# row then starts that much later than the written word
LATE = 2.2 if "happywan" in str(plan.get("video_model", "")).lower() else 1.0
CUES = r"tear|eyes fill|glisten|wet eyes|chin trembl|quiver|swallow|breath catch|gasp|flinch|face falls|crumple|mouth falls open|freezes|eyes widen|blinks? fast|looks away|hand (?:goes )?to her (?:mouth|chest)|voice (?:breaks|shakes)|jaw clench|nostrils flare|sob|shak|step back|grips|shoulders curl|smile breaks|eyes shine|laughs softly|stands taller|gaze softens|brows lift|corners slightly down|presses her lips|lips press"   # the last four: L514's moved listener, written as states
for h in hits_here:
    if str(h) not in {str(k) for k in lt}: continue
    end = lt[int(h)][1]
    react = [r for r in rows if r[0] >= end - 0.3 and r[0] <= end + LATE]
    txt = " ".join(r[2] for r in react).lower()
    n_cues = len(set(re.findall(CUES, txt)))
    if COV and n_cues < 2:   # the answer to the line is another clip's shot: see it in the storyboard and in the EDL, not here
        print(f"note hit line {h}: coverage clip, its reaction is another clip's shot; the EDL (intercut.py) must give it 1.5 to 3 s"); continue
    if not react:   # a reveal played as one take (R21, L505): the reaction is written inside the take, after the line
        take = next((r for r in rows if r[0] <= end < r[1] and r[1] - end >= 1.5 and re.search(r"\bone (?:continuous |single )?take\b", r[2], re.I)), None)
        if take is not None:
            k = take[2].find(f"{lt[int(h)][0]:05.2f}"); after = (take[2][k:] if k >= 0 else take[2]).lower()
            if len(set(re.findall(CUES, after))) >= 2: continue
    if not react or n_cues < 2:
        W("emotion", f"hit line {h} (ends {end:.2f} s): the next row shows {n_cues} visible emotion action(s); give the reaction its own CU row, 1.5 to 3 s, with 2 to 4 actions (craft.md section 5)")
    elif react[0][1] - react[0][0] < 1.2 and react[0] is not rows[-1]:
        W("emotion", f"hit line {h}: the reaction row lasts {react[0][1]-react[0][0]:.1f} s; let it land (1.5 to 3 s)")
if "strong, fully felt" in P.lower():
    W("emotion", "PERFORMANCE uses the old 'strong, fully felt' wording, which pushes big reactions; use craft.md section 5's real-life wording")
elif hits_here and not re.search(r"readable|real life|as people react", P, re.I):
    W("emotion", "this clip has a hit but PERFORMANCE does not ask for real emotion readable on the faces (craft.md section 5)")
# ---- delivery: how each hit line and its answer are said (R15; since L640 no take carries it) ---------------------
EMO = (r"hurt|stun|shak|bitter|break|trembl|crack|chok|gasp|shock|desperat|plead|furious|angr|anger|cold|cutting|cruel|mock|"
       r"sneer|dismissive|contempt|smug|sharp|icy|harsh|proud|glow|beam|triumph|teas|playful|warm|tender|nervous|awkward|"
       r"defensive|guarded|tired|sad|resigned|hopeful|excited|disbelie|hesitant|asham|embarrass|venom|tears|crying|sob|relieved|joy")
def _delivery(n):
    q = L[str(n)].get("text", "").strip()[:24]
    ks = [m.start() for m in re.finditer(re.escape(q), P)] if q else []
    if not ks or ks[-1] <= 0: return None        # not quoted in this prompt (a coverage clip, a voice-over)
    said = []                                    # a spoken clip quotes the line twice: in the kit's cue line and in its storyboard row, where the delivery stands
    for k in reversed(ks):
        parts = P[max(0, k - 90):k].split('"'); said.append(parts[-2] if len(parts) >= 2 else parts[0])
    return next((d for d in said if re.search(EMO, d, re.I)), said[0])
for h in hits_here:
    who = L[str(h)].get("name", L[str(h)].get("label", ""))
    ans = next((n for n in LINES if n > int(h) and L[str(n)].get("name", L[str(n)].get("label", "")) != who), None)
    for n_, what in ((int(h), "the hit"), (ans, f"the answer to hit {h}")):
        if n_ is None: continue
        d_ = _delivery(n_)
        if d_ is not None and not re.search(EMO, d_, re.I):
            W("emotion", f"line {n_} ({what}): the prompt does not say how it is said; write the delivery before the quote ('says, cold and cutting:' / 'says, hurt and quiet:'), R15")

# ---- camera intention: moves, focus pulls and named holds (R44, craft.md section 3) ---------------------------
MOVE_KINDS = {"push": r"push(?:es)?[- ]in\b|pushes in|glides (?:slowly )?forward", "pull": r"pull(?:s)?[- ]back|pulls back|glides (?:slowly )?backward(?! ahead)",
              "slide": r"glides (?:slowly )?sideways", "lead": r"glides (?:slowly )?backward ahead|backs away ahead",
              "follow": r"follows \w+ at walking pace", "alongside": r"glides alongside", "tilt": r"tilts (?:slowly )?(?:up|down)",
              "pan": r"pans (?:slowly )?to", "arc": r"in one smooth arc", "whip": r"pans fast to", "focus": r"focus pulls|rack focus|pulls focus"}
HOLD = r"camera holds on|the camera stays on|holds on (?:her|his) face|locked off|perfectly still|held shot"
so_moves = {}
if os.path.exists(spath):
    for s_, line in json.load(open(spath, encoding="utf-8"))["setups"].items():
        kinds = [k for k, rx in MOVE_KINDS.items() if re.search(rx, line, re.I)]
        so_moves[s_] = kinds
def row_intent(t):
    kinds = {k for k, rx in MOVE_KINDS.items() if re.search(rx, t, re.I)}
    m = re.search(r"\bSETUP ([A-Z])\b", t)
    if m: kinds |= set(so_moves.get(m.group(1), []))
    return kinds
n_moves = 0
for a, b, t in rows:
    own = {k for k, rx in MOVE_KINDS.items() if re.search(rx, t, re.I)}
    if len(own) >= 2: W("intent", f"row {a:05.2f}: {' and '.join(sorted(own))} in one row; one move per row, split a compound move into two rows (craft.md section 3)")
    if row_intent(t): n_moves += 1
if rows and n_moves >= 2 and n_moves > len(rows) / 3:
    W("intent", f"{n_moves} of {len(rows)} rows move or pull focus; most rows hold, a move only where it adds meaning to the beat (R44, craft.md section 3)")
SIDE = {"arc", "whip"}                                                                  # sideways moves (editor 2026-12-30, craft.md section 3): never two in a row, no line spoken on screen in a whip pan or an orbit
for (a, b, t), (a2, b2, t2) in zip(rows, rows[1:]):
    if row_intent(t) & SIDE and row_intent(t2) & SIDE: W("intent", f"rows {a:05.2f} and {a2:05.2f}: two sideways moves in a row; a shot of another kind stands between them (craft.md section 3, Sideways moves)")
for a, b, t in rows:
    k_ = row_intent(t); line_ = " ".join([t] + [m.group(1) for m in [re.search(rf"^SETUP {x}: (.*)$", P, re.M) for x in re.findall(r"\bSETUP ([A-Z])\b", t)] if m])
    if ("whip" in k_ or ("arc" in k_ and "as they turn" in line_)) and re.search(r'"[^"\n]{4,}"', t) and not re.search(r"voice-?over|off screen|off-screen", t, re.I):
        W("intent", f"row {a:05.2f}: a line is spoken in a whip pan or an orbit; the words land on blur and the speaker leaves the frame (R20): give the line its own row before or after it (craft.md section 3, Sideways moves)")
    if "arc" in k_ and "as they turn" not in line_ and b - a < 3.0:
        W("intent", f"row {a:05.2f}: a slow arc in {b - a:.1f} s; it fills a row of 3.5 to 4.5 s, one line of about ten words (craft.md section 3, Sideways moves)")
for a, b, t in rows:                                                                    # an insert of things only, held: it comes back as a photo (C20_NEIGHBOUR_EN S25 5:42, S38d 8:30)
    m = re.search(r"\bSETUP ([A-Z])\b", t); line = re.search(rf"^SETUP {m.group(1)}: (.*)$", P, re.M) if m else None
    if line and re.match(r"(an? )?insert\b", line.group(1), re.I) and not row_intent(t) and not row_intent(line.group(1)) and b - a >= 1.2:
        q = re.sub(r"no (hands?|people|person)[^.;,]*", "", re.sub(r'"[^"]*"', "", t), flags=re.I)
        if not re.search(r"\bhands?\b|finger|\bheld\b|walk|pour|lift|stir|\beyes?\b|mouth|\bface\b|chin|\b(?:takes?|sets?|lays?|puts?|opens?|slides?|turns?|falls?|drops?|rises?)\b", q, re.I):
            W("intent", f"row {a:05.2f}: SETUP {m.group(1)} shows only things and the camera is locked off: it comes back as a photo ('a static picture instead of an insert'). Write a slow push-in or slide for it, or a hand that does something (craft.md section 3)")
for h in hits_here:
    if int(h) not in lt: continue
    st_, en_ = lt[int(h)]
    span = [r for r in rows if r[1] > st_ and r[0] <= en_ + LATE]
    if span and not any(row_intent(r[2]) or re.search(HOLD, r[2], re.I) for r in span):
        W("intent", f"hit line {h}: neither its row nor the reaction has a camera intention: write the hold ('the camera holds on her face'), or a move where it adds meaning (R44)")

# ---- continuity: depth order of people at every cut (L108, editor 2026-12-07, C20_TAILLE S01_t1) -----
DEPTH = r"in front|behind|nearer|further back|foreground|background|one step behind|where (?:she|he) stood|exactly where"
lay = P.split("LAYOUT")[1].split("\n\n")[0] if "LAYOUT" in P else ""
if lay and len(set(re.findall(r"@image(\d+)", P.split("CHARACTERS")[1].split("LOOK:")[0] if "CHARACTERS" in P else ""))) >= 3:
    if not re.search(DEPTH, lay, re.I): W("contin", "LAYOUT gives no depth order (who stands in front, who behind); write it and say it never changes (L108)")
NAMES = [n.title() for n in re.findall(r"^- ([A-ZÄÖÜ]+) \(@image", P, re.M)]
# only the @images of the people count as people: a product insert names the pouch, the cup and the scoop (C20_GIFTTAG_EN S06)
PEOPLE_IMG = set(re.findall(r"^- [A-ZÄÖÜa-zäöü]+ \(@image(\d+)", P, re.M))
for a, b, t in rows:
    tq = re.sub(r'"[^"\n]*"', '""', t)
    seen = {n for n in NAMES if re.search(rf"\b{n}\b", tq, re.I)} | {f"@{x}" for x in re.findall(r"@image(\d+)", tq) if x in PEOPLE_IMG}
    people = max(len({n for n in seen if not n.startswith("@")}), len({n for n in seen if n.startswith("@")}))
    if people >= 2 and not re.search(DEPTH, tq, re.I):
        W("contin", f"row {a:05.2f}-{b:05.2f} shows {people} people but not who is in front and who behind; repeat the LAYOUT depth order in the row (L108)")

# ---- hands: the arm around a partner must be on the partner's side (C20_FUENFZIG S02a_t1, 2026-12-07) --------
# Two people side by side facing the camera: the one standing screen-RIGHT of the partner has the partner on his RIGHT
# side, so the arm around her is his RIGHT arm and the free hand his LEFT. A wrong hand makes Seedance keep the hands
# and swap the people's sides.
for sent in re.split(r"(?<=[.;])\s+", P):
    m1 = re.search(r"\b(right|left) of (?:her|him|\w+)\b", sent, re.I); m2 = re.search(r"\b(left|right) arm around\b", sent, re.I)
    if m1 and m2 and m1.group(1).lower() != m2.group(1).lower():
        W("hands", f"'{m1.group(0)}' with '{m2.group(0)}': a person standing screen-{m1.group(1).lower()} of the partner and facing the camera holds her with the {m1.group(1).upper()} arm (free hand: the other one); fix the hands or the sides: '{sent.strip()[:80]}'")

# ---- ground: people stand on visible, logical ground (L120, editor 2026-12-07, C20_TAILLE S06_t2) ----
# A person placed at a fixed element (stairs, banister, counter) with only a landscape location reference: Seedance
# cropped the staircase off the wide shot and left one stray step under her, while the close shots showed the banister.
ANCHOR = r"foot of the (?:stairs|staircase)|on the (?:stairs|staircase|step)|at the (?:banister|counter|bar)|leans? (?:on|against)|leaning (?:on|against)"
pos_txt = P.split("LAYOUT")[1].split("LOOK:")[0] if "LAYOUT" in P and "LOOK:" in P else ""
anchor = re.search(ANCHOR, pos_txt, re.I)
if anchor and any(re.search(r"\bwide\b", t, re.I) for a, b, t in rows):
    if not re.search(r"both feet|feet (?:flat )?on the", P, re.I):
        W("ground", f"'{anchor.group(0)}': say where the person's feet are ('both feet on the floor') and that the element is fully in frame in the wide shot (L120)")
    if body and os.path.exists(body):
        try:
            import subprocess
            land = []
            for c_ in json.load(open(body))["content"]:
                if c_.get("type") != "image_url": continue
                f_ = c_["image_url"]["url"].replace("@file:", "")
                wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", f_],
                                    capture_output=True, text=True).stdout.strip().split(",")
                if len(wh) >= 2 and re.search(r"master|L\d+b?c?_", os.path.basename(f_)) and int(wh[0]) > int(wh[1]) * 1.2: land.append(os.path.basename(f_))
            portrait_loc = any(re.search(r"L\d+b?c?_(?:A|wide)|_frame", os.path.basename(c_["image_url"]["url"])) for c_ in json.load(open(body))["content"] if c_.get("type") == "image_url")
            if land and not portrait_loc:
                W("ground", f"'{anchor.group(0)}' with only a landscape location reference ({land[0]}): pass a 9:16 reference of the wide setup that shows the whole element (L120)")
        except Exception as e_:
            W("ground", f"could not check the location reference shape: {e_}")

# ---- product locks (product_and_policy.md 3, a colleague's tested locks.md, 2026-12-08) -------------
_urls = globals().get("urls")
if "frother" in q and _urls is not None and not any("frother" in u.lower() for u in _urls):
    W("product", "a frother is named but no frother reference image is passed: in words only it turns into a black plunger; attach it or leave it out")
# the pouch named in words with no image of it (C20_GIFTTAG_EN L07c, L07f, L07h: close shots whose KEY PROP placed it
# 'behind them' got an orange bag, a beige bag and a two-line 'Coffee 2.0' label; the wides with its image were right)
_refs_line = next((l for l in P.splitlines() if l.startswith("REFERENCES")), "")
if re.search(r"\bpouch\b", q) and not re.search(r"@image\d+ is (?:exactly )?(?:the|our) (?:[^.@]|\.\d)*?\bpouch\b", _refs_line, re.I) \
        and not (_urls and any(re.search(r"coffee|pouch", u, re.I) for u in _urls)):
    W("product", "the pouch is named but no image of it is passed: in words only HappyWan paints a look-alike, even in a close shot that should not show it; attach its reference, or leave it out of this clip's KEY PROP and rows")
held = re.findall(r"\b(?:holds?|holding|hands? (?:round|around)|in (?:her|his) hands?|on (?:her|his) (?:open )?palm)\b[^.;|]{0,80}\b(tumbler|cup|pouch|bag|frother|scoop|spoon)\b", q)
if held and "five digits" not in q:
    W("product", f"someone holds the {held[0]} but no hand line: write 'one anatomically correct hand with exactly five digits' and where fingers and thumb are")
if re.search(r"reads? the label|reading distance", q):
    W("product", "'reads the label' / 'reading distance' turns a product into a leaflet; restate the hold, front to camera")

# ---- continuity states (process.md 6: plan.json "continuity") --------------------------------------------
order_ids = [c["id"] for l_ in plan["locations"] for c in l_.get("clips", [])]
if cid in order_ids:
    ci = order_ids.index(cid)
    for st_ in plan.get("continuity", []):
        a_ = order_ids.index(st_["from"]) if st_.get("from") in order_ids else 0
        b_ = order_ids.index(st_["until"]) if st_.get("until") in order_ids else len(order_ids) - 1
        who_ = st_.get("who", ""); chars_ = re.findall(r"^- ([A-ZÄÖÜ]+) \(@image", P, re.M)
        if a_ <= ci <= b_ and who_ in P and (not chars_ or who_.upper() in chars_ or " " in who_):   # named in a line or as someone outside the frame is not on screen
            key = [w for w in re.findall(r"[a-zäöüß]{4,}", st_["text"].lower()) if w not in ("their", "with", "from", "this", "that", "still")]
            if key and not all(k in P.lower() for k in key[:3]):
                W("contin.", f"{st_['who']}: '{st_['text']}' holds from {st_.get('from', 'the start')} to {st_.get('until', 'the end')} but this prompt does not say it")

# ---- sealed prompt: each generation has no memory of other clips (craft.md 6, a colleague's prompt-writer) ---
SEAL = r"previous (?:clip|scene|generation)|last (?:clip|scene)|earlier (?:clip|scene)|\bas above\b|continu(?:es|ing) from (?:the )?(?:previous|last)|\bscene \d+\b|\bclip \d+\b|\b[Ss]\d\d[a-z]?\b"
for sent in re.split(r"(?<=[.;])\s+|\n", Q):
    if "@image" in sent: continue          # an attached, named frame of an approved clip is fine
    m_ = re.search(SEAL, sent)
    if m_: W("sealed", f"'{m_.group(0)}' points at another clip; the model has no memory of it: write this clip's positions, outfits and props in full")

# ---- positive phrasing: a negated action tends to be generated (craft.md 6, editor 2026-12-08) -----------
ACT = r"(?:touch(?:es)?|drinks?|eats?|holds?|picks? up|opens?|crosses|cross|staggers?|is drunk|sits? down|stands? up|walks?|enters?|leaves?|moves?|smiles?|laughs?|cries|looks? at|turns?|reaches?)"
q_pos = re.sub(r"never turns round|never walks down", "", q)   # tested wording (L30, C20_TAILLE S01_t6)
negs = sorted(set(m.group(0).strip() for m in re.finditer(rf"\b(?:nobody|no one|no-one)\s+{ACT}\b|\bno other (?:coffee|packages?|products?|people|person|bottles?|cups?|glasses|boxes|numbers)\b|\bnever {ACT}\b", q_pos)))
if negs:
    W("positive", f"negated action(s) {', '.join(repr(n) for n in negs[:3])}: a negated action tends to be generated; write the positive state instead (the full glasses stay untouched on the table; the only products in frame are ...)")

# ---- steady camera: the template's drift wording is replaced (editor L156, craft.md 3) -----------------
if "natural drift" in q:
    W("camera", "'natural drift' reads as a shaky camera: replace the template's 'Calm camera with slight natural drift' with 'Calm camera, the frame perfectly steady' (L156)")

# ---- hook: the opening clip (reference/craft.md section 1) ------------------------------------------
hk = plan.get("hook", {}) or {}
opening = hk.get("clip") or next((c["id"] for l_ in plan["locations"] for c in l_.get("clips", [])), None)
if cid == opening and rows:
    r0 = rows[0][2]; size0 = None
    if os.path.exists(spath):
        m0 = re.search(r"\bSETUP ([A-Z])\b", r0)
        size0 = json.load(open(spath, encoding="utf-8")).get("sizes", {}).get(m0.group(1)) if m0 else None
    elif re.search(r"\bwide\b|\bestablishing\b", r0.lower()) and "close" not in r0.lower():
        size0 = "WS"
    if size0 == "WS":
        W("hook", "the ad opens on a wide shot; open close and clear (MCU or CU of the conflict, a close insert of the story object, or a two-shot where both fill the frame), craft.md section 1")
    leads = [n for n, c in loc.get("cast", {}).items() if isinstance(c, dict) and c.get("look")] or ([plan["lead"]] if plan.get("lead") else [])
    first_two = " ".join(r[2] for r in rows[:2])
    if leads and not any(n in first_two for n in leads):
        W("hook", f"the main character ({leads[0]}) is not in the first two shots; show her from frame one (hold)")
    s0 = hk.get("sentence") or re.split(r"(?<=[.!?…])\s+", L[str(clip["first"])]["text"].strip())[0]
    nw = len(re.findall(r"[\w'’-]+", s0))
    if nw > 15:
        W("hook", f"the opening sentence has {nw} words{' (a reading task)' if nw > 20 else ''}: '{s0[:70]}'; open on a shorter complete script sentence with a person and a conflict (hook_pick.py)")

# ---- the ad's look (R46, craft.md 9): asked once, on the pilot, before the first clip fixes the picture ----
if cid == next((c["id"] for l_ in plan["locations"] for c in l_.get("clips", [])), None):
    lk = plan.get("look") or {}
    miss = [k for k in ("thesis", "rules", "break") if not lk.get(k)]
    if miss:
        W("look", f"plan.json \"look\" has no {', '.join(miss)}: write the thesis, three to five rules and the one break before the pilot (R46, craft.md 9)")
    elif not 3 <= len(lk["rules"]) <= 5:
        W("look", f"plan.json \"look\" has {len(lk['rules'])} rule(s); three to five, each from one lever of craft.md 9")

# ---- the job brief (R51): the editor knows what is under way before anything is generated ----
jb = plan.get("job_brief") or {}
if not (jb.get("job") and jb.get("answered")):
    W("brief", "plan.json \"job_brief\" " + ("has no answer yet" if jb.get("job") else "is missing") + ": before this generation brief the editor on what is under way (the job, what is new, what is reused, "
      "the references, the look stages, the clip recipe, every departure with its reason) and write the answer to \"answered\" (R51, process.md 10, The job brief)")

# ---- tone: the model keeps the tone of the guide take, so a dark take gives a muffled clip (C20_GIFTTAG_EN L05f) ----
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from voice_tone import voices, muffled
    says = {L[str(n)].get("name") or (L[str(n)].get("label") or "?").split()[0] for n in range(int(clip["first"]), int(clip["last"]) + 1) if str(n) in L}
    if os.path.exists(f"tmp/dlg/{cid}_plan.json"): says |= {x["speaker"] for x in json.load(open(f"tmp/dlg/{cid}_plan.json")).get("lines", [])}
    for n, d in muffled(voices(["--takes"])).items():
        if n in says: W("tone", f"{n}'s takes are {d:.0f} dB darker at 3.5 to 9 kHz than the other voices': the clip will sound muffled; record them clearer or brighten Audio 1 and the voice sample first (voice_tone.py --takes)")
except (ImportError, FileNotFoundError, IndexError, ValueError) as e: print(f"tone check skipped: {type(e).__name__}")

# ---- level: the clips with quiet guides came back with the worst voices (25 clips of C20_GIFTTAG_EN, r = 0.68 within one speaker) ----
try:
    import subprocess
    lu = lambda f: float((re.findall(r"I:\s+(-?[0-9.]+) LUFS", subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr) or ["nan"])[-1])
    g = next((f for f in (f"tmp/dlg/{cid}_audio1.wav", f"tmp/dlg/{cid}_audio.wav", f"scenes/{cid}.mp3") if os.path.exists(f)), None); v = lu(g) if g and not clip.get("silent") else None
    if v is not None and -60 < v < -17.5: W("level", f"{g} is at {v:.0f} LUFS: bring it and the voice samples to -16 before the clip is generated (guide_level.py {g} <samples>): quiet guides came back with the poorest voices")
except (FileNotFoundError, ValueError) as e: print(f"level check skipped: {type(e).__name__}")

# ---- voice: a skip in the guide line comes back in the clip (C20_GIFTTAG_EN L07j t1, 'You will think I'm crazy.') ----
listen = []
try:
    import take_breaks as tb
    for n, who, text, f, b in (tb.clip_lines(cid) if os.path.exists(f"tmp/dlg/{cid}_plan.json") else []):
        if tb.skip(b): W("voice", f"{who}, '{text[:50]}': the voice breaks at {tb.show(b)[5:]} in {f}; the model copies it: use another recording of the line (take_breaks.py --compare) or record it again")
        elif b: listen.append(f"LISTEN {who}, '{text[:50]}': {tb.show(b)[7:]} in {f}")
except (ImportError, KeyError, ValueError) as e: print(f"voice check skipped: {type(e).__name__}")

print("\n".join(warn + listen) if warn or listen else "", end="\n" if warn or listen else "")
print(f"{cid}: " + (f"PREFLIGHT {len(warn)} WARNING(S): fix them or say why they stay" if warn else "PREFLIGHT OK"))
