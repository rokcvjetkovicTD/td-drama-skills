"""Camera setups of one location: distance, lens, angle and light wording, plus a crop and subtitle prediction
(standing step 4, reference/craft.md section 3). Method from the team's Shot Builder tool (frame height at the person
= distance x 36 / focal length in a 9:16 full-frame-equivalent frame), adapted to our template and rules.

Run from the ad folder:
    python3 shot_spec.py blocking/<Lxx>_setups.json [--sb]
Input (JSON):
{
 "location": "L01", "interior": true, "room_depth_m": 4.5, "time": "night",
 "light": {"source": "the floor lamp", "side": "left", "angle": 45, "kelvin": 2700, "ratio": 4},
 "people": {"Maria": "sitting", "Thomas": "standing"},
 "setups": {
   "A": {"size": "WS", "frames": ["Maria", "Thomas"], "arrangement": "depth", "sides": {"Maria": "left", "Thomas": "right"}},
   "B": {"size": "MCU", "frames": ["Maria"], "over": "Thomas", "screen": "left", "look": "right"},
   "C": {"size": "MCU", "frames": ["Thomas"], "over": "Maria", "screen": "right", "look": "left", "angle": "slightly_low"},
   "D": {"size": "INSERT", "subject": "the coffee bag on the table"}
 }
}
Optional: "arc": problem | turn | result (colour arc, craft.md section 4); light.pattern: butterfly | loop |
rembrandt | split | rim | under (replaces the angle wording; butterfly for the after reveal).
light.mood: the level in plain words, in place of the three steps the ratio gives (bright and soft, high key | contrasty and dramatic |
low key with deep shadows): for a place whose light is given by existing footage, measured on a frame of it.
"say": {"MariaUp": "Maria"} on a setup: the name the SETUP line writes for a person the set knows under another name (the same woman standing,
at another seat): the prompt names every character one way only.
"lights": {"room": {...}} with "light": "room" on a setup: a second light for the setups that look at the other side of the place (a window
side in the cold dusk, a room side in warm lamp light), each measured on its own frame; light.scope names what it covers ("this side of
the room") in the line's last words. The setups without "light" keep the file's "light". preflight.py asks each clip for the line of its setups.
people: "standing" or "sitting". time: morning | day | noon | evening | night. light.side: left | right (from the
camera); light.angle: degrees between the camera axis and the key light (0 near the lens, 45 Rembrandt, 90 side).
Per setup: size (WS | MWS | MS | MCU | CU | INSERT), frames (people in frame), optional speaker (default: the first
in frames), lens (mm; default from the size), angle (eye | slightly_high | slightly_low), move (static | alongside | lead | follow | push_in | push_in_fast | pull_back | slide_left | slide_right | tilt_up |
tilt_down | pan_left | pan_right | arc_left | arc_right | whip_pan_left | whip_pan_right | orbit_left | orbit_right | rack_focus; craft.md section 3 maps each to its emotion and holds the
rules of the sideways ones), ends_on (for an arc or a whip pan: the end framing and on whom it ends, without a full stop: "ending on a medium close-up of Charlotte with Sarah as a soft edge of the frame"),
speaks (false for a silent reaction setup), focus_from and focus_to (for
rack_focus, each without commas: "the silver cup on the counter 0.8 m from the camera", "Maria's face 1.6 m behind it"),
arrangement (single | ots | side | face | depth), over (the person whose shoulder is in the near foreground),
screen and look (left | right) for a single, sides ({"Name": "left"|"right"}) for several people.
"line_ok": "<reason>" on a setup where a person changes the screen side on purpose (another partner, in place in the set),
"eyeline_ok": "<reason>" for the file when two people look the same way on purpose (both at the street): no WARN then.
With "cam" placed by hand and "positions" (blender_set.py) the width check measures the people from that camera.
Prints the setup table for blocking/<Lxx>.md section 4, the SETUP lines for FRAMING, the LIGHT line for LOOK and
WARN lines; writes blocking/<Lxx>_setups.out.json, which preflight.py compares with every clip prompt.
--sb also prints, per setup, the window.__sb.set({...}) object for a picture in assets/shot_builder.html."""
import json, math, os, re, sys
# Camera movement (R44; Maša and the editor 2026-12-21, L489): steady and intentional; a setup holds (static) unless a
# move or a focus pull adds meaning to its beat; never shake. Every wording ends on a steady frame, so the model
# does not read a move as handheld. {who} is the setup's speaker or subject.
MOVES = {"static": "one held shot, the camera locked off and perfectly still from the first to the last frame",   # L263
         "alongside": "the camera glides alongside at walking pace, smooth and steady as on a dolly",
         "lead": "the camera glides backward ahead of {who} as {who} walks towards the camera, keeping the same framing, smooth and steady as on a dolly",
         "follow": "the camera follows {who} at walking pace, {who}'s back to the camera, smooth and steady as on a dolly",
         "push_in_fast": "the camera pushes in on a dolly, one decisive smooth push-in in under a second to a tighter framing, then it holds, the frame perfectly steady",
         "push_in": "the camera glides slowly forward on a dolly, one smooth push-in from the start framing to a tighter one, the frame perfectly steady",
         "pull_back": "the camera glides slowly backward on a dolly, one smooth pull-back that opens the room, the frame perfectly steady",
         "slide_left": "the camera glides slowly sideways on a dolly to screen-left, one smooth move, the frame perfectly steady",
         "slide_right": "the camera glides slowly sideways on a dolly to screen-right, one smooth move, the frame perfectly steady",
         "tilt_up": "the camera tilts slowly up, one smooth move, the frame perfectly steady",
         "tilt_down": "the camera tilts slowly down, one smooth move, the frame perfectly steady",
         "pan_left": "the camera pans slowly to screen-left, one smooth move, the frame perfectly steady",
         "pan_right": "the camera pans slowly to screen-right, one smooth move, the frame perfectly steady",
         # sideways moves (editor 2026-12-30, craft.md section 3): {ends} is the setup's "ends_on", the end framing and on whom it ends
         "arc_left": "the camera travels slowly to screen-left in one smooth arc round {who}, {ends}at one even speed for the whole shot, smooth and steady as on a dolly track",
         "arc_right": "the camera travels slowly to screen-right in one smooth arc round {who}, {ends}at one even speed for the whole shot, smooth and steady as on a dolly track",
         "whip_pan_left": "the camera pans fast to screen-left along the faces, one decisive pan in under a second, {ends}then it holds, the frame perfectly steady",
         "whip_pan_right": "the camera pans fast to screen-right along the faces, one decisive pan in under a second, {ends}then it holds, the frame perfectly steady",
         "orbit_left": "the camera travels to screen-left in one smooth arc round {who} as they turn, at one even speed for the whole shot, the room sweeping past behind them, smooth and steady as on a dolly track",
         "orbit_right": "the camera travels to screen-right in one smooth arc round {who} as they turn, at one even speed for the whole shot, the room sweeping past behind them, smooth and steady as on a dolly track",
         "rack_focus": "one held shot, the camera locked off and perfectly still for the whole shot; the focus starts on {focus_from}, sharp, while {focus_to} is softly out of focus; at the cue the focus pulls smoothly over about one second to {focus_to}, which stays sharp to the end of the shot"}

SENSOR_H = 36.0                      # mm: the long side of a full-frame sensor is the height of a 9:16 frame
ASPECT = 9 / 16
SIZES = {   # frame height at the person (m), default lens (mm), prompt words
    "WS": (3.2, 28, "wide shot"), "MWS": (1.8, 35, "medium wide shot"), "MS": (1.0, 50, "medium shot"),
    "MCU": (0.65, 85, "medium close-up"), "CU": (0.40, 85, "close-up"),
    "INSERT": (0.25, 100, "insert close-up")}
TOP = {"standing": 1.70, "sitting": 1.30}                       # top of the head above the floor (m)
EYE, MOUTH, CHIN = 0.12, 0.18, 0.23                            # below the top of the head (m)
CROP = {"4:5": (0.149, 0.851), "1:1": (0.219, 0.781)}
SUB_GAP, SUB_LINE, SUB_PAD, SUB_MARGIN = 0.03, 66 / 1920, 10 / 1920, 0.01   # as in drama-ad subs.py and subs_11_check.py
KNAMES = [(2200, "candle light"), (2900, "warm table-lamp light"), (3700, "tungsten light"), (4900, "mixed indoor light"),
          (6000, "daylight"), (7200, "overcast daylight"), (99999, "open shade")]

warn = []
W = lambda msg: warn.append("WARN " + msg)
ARC = [None]   # the location's place in the colour arc: problem | turn | result (craft.md section 4)


def kname(k):
    return next(n for lim, n in KNAMES if k < lim)


def light_line(L, time, style=""):
    if not L:
        W("light: no light given; one source per location with side, angle, kelvin and ratio (craft.md section 4)")
        return ""
    src, side, ang, k, r = L.get("source", "one lamp"), L.get("side", "left"), L.get("angle", 45), L.get("kelvin"), L.get("ratio", 4)
    if not k: W("light: no kelvin"); k = 5600
    angw = "near the lens, soft and open on the faces" if ang <= 20 else "at about 45 degrees (Rembrandt light)" if ang <= 60 else "from the side, half of each face in shadow (split light)"
    pat = L.get("pattern")
    PATTERNS = {"butterfly": "butterfly lighting, the key light high and in front", "loop": "a soft key light about 45 degrees to the side and a little high (loop light)",
                "rembrandt": "Rembrandt lighting, a triangle of light on the far cheek", "split": "hard side light, half of each face in shadow",
                "rim": "a strong backlight with a glowing rim around the hair and soft fill on the faces", "under": "lit from below by the phone screen"}
    if pat:
        if pat in PATTERNS: angw = PATTERNS[pat]
        else: W(f"light: pattern '{pat}' unknown ({', '.join(PATTERNS)})")
    arc = ARC[0]
    if arc == "problem" and r <= 2.5: W("light: a problem scene in bright soft high key; the colour arc wants it cooler and harder (3:1 or more, or a hard practical), craft.md section 4")
    if arc == "result" and (r >= 5 or k >= 6000 or pat in ("split", "under")): W("light: a result scene in hard or cold light; the colour arc wants it warmer and softer (2 to 3:1, warm practicals or soft daylight, butterfly or loop on the after look)")
    mood = "bright and soft, high key" if r <= 2.5 else "contrasty and dramatic" if r <= 6 else "low key with deep shadows"
    # light.mood: the level in our own words where the three steps above do not fit, above all a place whose light is given by existing
    # footage (an intros-only iteration): measured on a frame of it, e.g. "soft, even and dim, the faces no brighter than the tabletop"
    if L.get("mood"): mood = str(L["mood"]).strip().rstrip(".;")
    elif time == "evening" and r <= 2.5 and any(w in style.lower() for w in ("dusk", "blue hour", "night", "candle")):
        W("light: bright high key in a room at dusk or by candle light reads as artificial (editor, C20_DUBAI_DE pilot 2); measure the level on a reference frame and give light.mood, or 3:1 or more")
    if time == "night" and r <= 2.5: W("light: high key at night reads as artificial; light the scene from visible practical lamps, 3:1 or more")
    if time == "night" and k >= 5000: W(f"light: {k} K at night; a night interior is lit by warm practical lamps (2700 to 3200 K)")
    where = "" if pat in ("butterfly", "under") else " behind them" if pat == "rim" else f" at camera {side}"
    return (f"LIGHT: one light source, {src}{where}, {angw}, {k}K {kname(k)}, key-to-fill about {r:g}:1, {mood}; "
            f"the same light in every shot of {str(L.get('scope') or 'this place').strip()}.")


def faces(st, P, speaker, size_h):
    """Fraction of the frame height (0 = top) for eyes, mouth and chin of every framed person."""
    tops = {n: TOP[P.get(n, "standing")] for n in st.get("frames", [])}
    if not tops: return {}
    cam_h = tops.get(speaker, max(tops.values())) - EYE
    cam_h += {"slightly_high": 0.25, "slightly_low": -0.25}.get(st.get("angle", "eye"), 0)
    if size_h >= 1.8:                       # level camera at eye height: the camera height is the frame centre
        frame_top = cam_h + size_h / 2
    else:                                   # TV headroom above the highest framed head
        frame_top = max(tops.values()) + 0.08 * size_h + 0.02
    return {n: tuple((frame_top - (t - d)) / size_h for d in (EYE, MOUTH, CHIN)) for n, t in tops.items()}


def main():
    src = sys.argv[1]; sb = "--sb" in sys.argv
    D = json.load(open(src, encoding="utf-8"))
    loc, P, interior = D.get("location", "Lxx"), D.get("people", {}), D.get("interior", True)
    depth, time = D.get("room_depth_m"), D.get("time", "day")
    ARC[0] = D.get("arc")
    if ARC[0] not in (None, "problem", "turn", "result"): W(f"arc '{ARC[0]}' unknown (problem, turn, result)")
    out = {"location": loc, "setups": {}, "sizes": {}, "light": light_line(D.get("light"), time, str(D.get("style", ""))), "sides": {}}
    # a place lit differently on its two sides: named lights, and which setup takes which (C20_DUBAI_DE: window side and room side)
    named = {n: light_line(L2, time, str(D.get("style", ""))) for n, L2 in (D.get("lights") or {}).items()}
    light_of = {}
    for k_, st_ in D.get("setups", {}).items():
        if st_.get("light"):
            if st_["light"] in named: light_of[k_] = st_["light"]
            else: W(f"SETUP {k_}: light '{st_['light']}' is not in \"lights\" ({', '.join(named) or 'none given'}); the setup keeps the file's light")
    if named: out["lights"], out["light_of"] = named, light_of
    rows, sbs, sides = [], {}, {}
    for k, st in D.get("setups", {}).items():
        size = st.get("size", "MS").upper()
        if size not in SIZES:
            W(f"SETUP {k}: size '{size}' is not ours (WS, MWS, MS, MCU, CU, INSERT); no extreme close-up, no extreme wide, no body-part framing"); continue
        h, deflens, words = SIZES[size]
        f = st.get("lens", deflens); d = h * f / SENSOR_H; width = h * ASPECT
        vfov = 2 * math.degrees(math.atan(SENSOR_H / 2 / f)); hfov = 2 * math.degrees(math.atan(SENSOR_H * ASPECT / 2 / f))
        fr = st.get("frames", []); speaker = st.get("speaker", fr[0] if fr else None)
        ang, move, arr = st.get("angle", "eye"), st.get("move", "static"), st.get("arrangement", "single" if len(fr) <= 1 else "side")
        if ang not in ("eye", "slightly_high", "slightly_low"): W(f"SETUP {k}: angle '{ang}' is not ours (eye, slightly_high, slightly_low)"); ang = "eye"
        if move not in MOVES: W(f"SETUP {k}: move '{move}' is not ours ({', '.join(MOVES)}); smooth moves only, never handheld, zoom or crane"); move = "static"
        if move == "rack_focus":
            if not (st.get("focus_from") and st.get("focus_to")): W(f"SETUP {k}: rack_focus needs focus_from and focus_to (the two targets with their distances, craft.md section 3)"); move = "static"
            elif st.get("lens", deflens) < 65: W(f"SETUP {k}: a focus pull needs 65 to 100 mm; at {st.get('lens', deflens)} mm both targets stay sharp and the pull does not show")
            if size in ("WS", "MWS"): W(f"SETUP {k}: a focus pull in a {size} is hard to see on a phone; use MS or tighter")
            dd = h * st.get("lens", deflens) / SENSOR_H
            if fr and dd < 2.2: W(f"SETUP {k}: the person stands {dd:.1f} m from the camera, too close for a near target at least 1.5 m in front of her; use MS at 85 to 100 mm (2.4 to 2.8 m)")
        if size == "INSERT" and move == "static" and not fr and not st.get("action") and not re.search(r"\bhands?\b|finger|\bheld\b|walk|pour|\beyes?\b|mouth|face|chin", st.get("subject", ""), re.I):
            W(f"SETUP {k}: only things in the frame and a camera that stands still: it comes back as a photo (the editor: 'a static picture instead of an insert'). Give it 'move': 'push_in' or 'slide_left'/'slide_right', or write what moves in it, 'action': 'her hand lays the scoop down' (craft.md section 3)")
        if move.startswith(("arc_", "whip_pan_")) and not st.get("ends_on"): W(f"SETUP {k}: {move} needs \"ends_on\": the end framing and on whom it ends ('ending on a medium close-up of Charlotte'); a row that named no end came back held (craft.md section 3, Sideways moves)")
        if move.startswith("arc_") and size in ("MCU", "CU"): W(f"SETUP {k}: a slow arc starts on the two-shot or a medium single and ends tighter on the speaker; from a {size} there is no room left to travel (craft.md section 3, Sideways moves)")
        if move.startswith(("whip_pan_", "orbit_")) and speaker and st.get("speaks", True): W(f"SETUP {k}: nobody speaks on screen in a whip pan or an orbit: the words land on blur and the speaker leaves the frame (R20); set \"speaks\": false")
        if move == "push_in" and size == "CU": W(f"SETUP {k}: a push-in starts one size wider than it ends; never from a CU")
        if move == "push_in_fast" and size not in ("MS", "MCU"): W(f"SETUP {k}: a fast push-in starts at MS or MCU and lands one size tighter")
        if size == "CU" and fr and st.get("speaks", True): W(f"SETUP {k}: a CU of a speaker; a speaker's close shot is MCU (R25). Set \"speaks\": false for a silent reaction or the after look")
        if move in ("push_in", "push_in_fast") and size == "MCU" and speaker and st.get("speaks", True): W(f"SETUP {k}: a push-in from MCU ends in a CU; a speaker's close shot is MCU (R25): start at MS, or set \"speaks\": false for a silent reaction")
        # ---- lens and distance ----
        if f < 35 and h <= 1.0: W(f"SETUP {k}: {f} mm on a {size} bends faces (big nose, wide cheeks); use 50 to 85 mm")
        if interior and depth and size != "INSERT" and d > depth - 0.4:
            fmax = int(SENSOR_H * (depth - 0.4) / h)
            W(f"SETUP {k}: a {size} at {f} mm needs {d:.1f} m of distance but the room is {depth:g} m deep; use {fmax} mm or wider, never more distance")
        if not interior and time == "noon" and size in ("MCU", "CU"): W(f"SETUP {k}: midday sun on a {size} gives hard shadows in the eyes; move into shade or overcast")
        # ---- over-the-shoulder: the camera must stand behind the listener (needs "positions", as for blender_set.py) ----
        POSN = {**D.get("positions", {}), **st.get("positions", {})}   # the setup's own moment wins; null = not here
        if st.get("over") and POSN.get(speaker) and POSN.get(st["over"]):
            a_, b_ = POSN[speaker], POSN[st["over"]]
            dist_p = math.hypot(a_["x"] - b_["x"], a_["y"] - b_["y"])
            if d < dist_p + 0.5:
                need = dist_p + 0.8; f_need = round(SENSOR_H * need / h)
                W(f"SETUP {k}: over {st['over']}'s shoulder the camera must stand behind them, about {need:.1f} m from {speaker}; {f} mm at {d:.1f} m would stand in front of {st['over']}. Use about {f_need} mm for this {size}, or a looser size")
        # ---- width: do the framed people fit side by side in 9:16? ----
        need = {"side": 0.5 * len(fr) + 0.15 * (len(fr) - 1), "face": 1.6 if len(fr) >= 2 else 0.5}.get(arr, 0.5)
        ps = {**D.get("positions", {}), **st.get("positions", {})}; ps = [ps[n] for n in fr if ps.get(n)]
        if st.get("cam") and len(ps) == len(fr) >= 2:   # a camera placed by hand: the people as they stand, from where it stands
            cx, cy = st["cam"][:2]; ax, ay = st.get("aim", [0, 0])[0] - cx, st.get("aim", [0, 0])[1] - cy; al = math.hypot(ax, ay) or 1
            edge = max((abs((q["x"] - cx) * ay - (q["y"] - cy) * ax) / al + 0.22) / max(0.1, ((q["x"] - cx) * ax + (q["y"] - cy) * ay) / al) for q in ps)
            width, need = 2 * math.tan(math.radians(hfov / 2)), 2 * edge * 0.92   # both per metre of distance; a shoulder may touch the edge
        if len(fr) >= 2 and arr in ("side", "face") and need > width:
            fit = next((s for s in ("MWS", "WS") if SIZES[s][0] * ASPECT >= need), "WS")
            W(f"SETUP {k}: {len(fr)} people {('side by side' if arr == 'side' else 'face to face')} need {need:.2f} m of width; a 9:16 {size} is {width:.2f} m wide. Use over-the-shoulder, stagger them in depth, singles, or a {fit}")
        # ---- screen sides stay the same for the whole location ----
        sd = dict(st.get("sides", {}))
        if speaker and st.get("screen"): sd[speaker] = st["screen"]
        for n, s in sd.items():
            if n in sides and sides[n] != s and not st.get("line_ok"): W(f"SETUP {k}: {n} is screen-{s} here but screen-{sides[n]} in another setup: the camera crossed the line")
            sides.setdefault(n, s)
        if st.get("screen") and st.get("look") and st["screen"] == st["look"]:
            W(f"SETUP {k}: {speaker} is screen-{st['screen']} and looks screen-{st['look']}, into the near edge (short-sided, cornered); keep only if intended")
        # ---- faces, 4:5, 1:1 and subtitles ----
        fc = faces(st, P, speaker, h) if size != "INSERT" else {}
        notes = []
        for n, (e, m, c) in fc.items():
            if e < 0 or (e - EYE / h) < -0.02: W(f"SETUP {k}: {n}'s head leaves the top of the frame (mixed standing and sitting in a {size}?); use singles or a wider shot")
            if c > 1.0: W(f"SETUP {k}: {n}'s chin falls below the frame; use singles or a wider shot")
        if speaker in fc:
            e, m, c = fc[speaker]; lo, hi = CROP["4:5"]
            if e < lo or c > hi: W(f"SETUP {k}: speaker {speaker}'s {'eyes' if e < lo else 'chin'} likely outside 4:5 (eyes {e:.0%}, chin {c:.0%}); change size, angle or posture")
            lo1, hi1 = CROP["1:1"]
            if e < lo1 or c > hi1: W(f"SETUP {k}: speaker {speaker}'s {'eyes' if e < lo1 else 'chin'} outside 1:1 (eyes {e:.0%}, chin {c:.0%}), a visual fail (R25, L238); use MCU, more headroom or a wider shot")
        visible = [m for (e, m, c) in fc.values() if 0 <= m <= 1]
        if visible:
            low = max(visible); limit = CROP["1:1"][1] - SUB_MARGIN
            two, one = low + SUB_GAP + 2 * SUB_LINE + SUB_PAD, low + SUB_GAP + SUB_LINE + SUB_PAD
            if two > limit and one <= limit: notes.append("only one-line subtitles fit inside 1:1 (keep the lines short)")
            elif one > limit: W(f"SETUP {k}: the lowest mouth sits at {low:.0%}; subtitles under it fall outside 1:1. Put the camera at the lower person's eye height (make them the speaker), use a tighter size, or keep the low person out of this frame")
        # ---- wording ----
        say = st.get("say", {}); nm = lambda n_: say.get(n_, n_)          # the set's name for a person (HusbandUp) and the prompt's (Husband)
        frn = [nm(n_) for n_ in fr]
        who = (", ".join(frn[:-1]) + " and " + frn[-1] if len(frn) > 1 else frn[0]) if frn else st.get("subject", "the object")
        angw = {"eye": f"camera at {nm(speaker)}'s eye height", "slightly_high": f"camera slightly above {nm(speaker)}'s eye height, looking slightly down",
                "slightly_low": f"camera slightly below {nm(speaker)}'s eye height, looking slightly up"}[ang] if speaker else {"eye": "camera at table height", "slightly_high": "camera a little above it, looking down into it at about 35 degrees", "slightly_low": "camera low, just above the ground"}[ang]
        dof = "deep focus, the room readable" if f <= 35 else "background slightly soft" if f < 65 else "background softly out of focus"
        parts = []
        if size == "INSERT": parts.append(f"insert close-up of {st.get('subject', 'the object')}")
        elif size == "WS": parts.append(f"wide shot of the whole place with {who} in frame")
        else: parts.append(f"{words} of {who}" + {"MCU": ", head and shoulders", "CU": ", the face filling the frame"}.get(size, ""))
        if st.get("over"): parts.append(f"over {nm(st['over'])}'s shoulder in the near foreground")
        if arr == "depth" and len(fr) >= 2: parts.append(f"{frn[0]} nearer the camera, {frn[1]} further back")
        if arr == "face" and len(fr) >= 2: parts.append("facing each other in profile")
        if sd: parts.append(", ".join(f"{nm(n)} screen-{s}" for n, s in sd.items()) + (f", looking screen-{st['look']}" if st.get("look") else ""))
        mword = MOVES[move].format(who=who if move.startswith("orbit_") else (nm(speaker) if speaker else who),      # an orbit goes round everyone in the frame, an arc round the speaker
                                   focus_from=st.get("focus_from", ""), focus_to=st.get("focus_to", ""), ends=f"{st['ends_on']}, " if st.get("ends_on") else "")
        if move == "rack_focus": dof = "background softly out of focus"
        parts += [angw, f"{f} mm lens look", dof, mword]
        line = f"SETUP {k}: " + ", ".join(parts) + (f". Identical framing every time SETUP {k} returns." if move == "static" else f". The same focus pull every time SETUP {k} returns." if move == "rack_focus" else f". The same smooth move every time SETUP {k} returns.")
        out["setups"][k] = line; out["sizes"][k] = size
        pos = "; ".join(f"{n} eyes {e:.0%} mouth {m:.0%} chin {c:.0%}" for n, (e, m, c) in fc.items()) or "-"
        rows.append(f"| {k} | {size}, {who}{', over ' + st['over'] if st.get('over') else ''} | {f} mm, {d:.1f} m, {vfov:.0f} x {hfov:.0f} deg | {ang.replace('_', ' ') if size != 'INSERT' else '-'} | {move} | {pos}{'; ' + '; '.join(notes) if notes else ''} |")
        sbs[k] = {"fmt": 8, "f": f, "dist": round(d, 2), "ang": {"eye": 0, "slightly_high": 1, "slightly_low": 2}[ang],
                  "n": max(1, len(fr)), "arr": {"ots": "ots", "face": "face", "depth": "depth"}.get(arr, "side") if len(fr) > 1 else "side",
                  "off": {"left": -17, "right": 17}.get(st.get("screen"), 0), "look": {"left": -1, "right": 1}.get(st.get("look"), 0),
                  "move": "none", "scene": "home" if interior else "town",
                  "tod": {"night": "night", "evening": "golden", "morning": "morning", "noon": "noon"}.get(time, "morning")}
        if D.get("light"):
            L = D["light"]; r = L.get("ratio", 4); a = L.get("angle", 45)
            sbs[k].update({"lp": "Custom", "k": 90, "ka": a if L.get("side") == "right" else -a, "fill": round(90 / max(r - 1, 0.1)),
                           "soft": 60, "back": 30, "amb": 40, "kl": L.get("kelvin", 5600), "kw": L.get("kelvin", 5600), "grade": "Neutral", "g": {}})
    if os.path.exists("plan.json"):   # long conversations need more angles (process.md section 6)
        pl = json.load(open("plan.json", encoding="utf-8"))
        L0 = next((l for l in pl.get("locations", []) if l.get("id") == loc), None)
        if L0:
            total = sum(c.get("duration", 0) for c in L0.get("clips", []))
            n_set = sum(1 for st in D.get("setups", {}).values() if st.get("size", "").upper() != "INSERT")
            if total >= 40 and n_set < 4:
                W(f"{loc} has about {total:g} s of dialogue but only {n_set} setups besides inserts; add at least one more (a CU for the peak line, a reverse two-shot, a reaction insert) so the conversation is not ping-pong")
    looks = {}
    for k, st in D.get("setups", {}).items():
        fr = st.get("frames", [])
        if len(fr) == 1 and st.get("look"): looks.setdefault(fr[0], set()).add(st["look"])
    single = {n: next(iter(v)) for n, v in looks.items() if len(v) == 1}
    names = list(single)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if single[names[i]] == single[names[j]]:
                if not D.get("eyeline_ok"): W(f"eyeline: {names[i]} and {names[j]} both look screen-{single[names[i]]} in their singles, so they seem to look past each other; one looks screen-left, the other screen-right")
    out["sides"] = sides
    base = os.path.splitext(src)[0]
    json.dump(out, open(base + ".out.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"## {loc}: camera setups (blocking section 4)\n")
    print("| Setup | Size and who | Lens, distance, field of view (v x h) | Angle | Move | Faces in 9:16 (from the top) |")
    print("|---|---|---|---|---|---|")
    print("\n".join(rows))
    print("\nCopy into FRAMING (after the template sentence), word for word, in every clip of this location:")
    print("\n".join(out["setups"].values()))
    if out["light"]: print("\nCopy into LOOK" + (" (every setup without its own light)" if out.get("lights") else "") + ":\n" + out["light"])
    for n_, line_ in out.get("lights", {}).items():
        print(f"\nCopy into LOOK of the clips in SETUP {', '.join(k_ for k_, v_ in out['light_of'].items() if v_ == n_) or '(no setup names it)'} (light '{n_}'):\n" + line_)
    if sb:
        print("\nPicture in assets/shot_builder.html (picture only, never its prompt):")
        for k, o in sbs.items(): print(f"SETUP {k}: window.__sb.set({json.dumps(o)})")
    print()
    print("\n".join(warn) if warn else "", end="\n" if warn else "")
    print(f"{loc}: SHOT SPEC " + (f"{len(warn)} WARNING(S): fix the setups or say why they stay" if warn else "OK") + f" -> {base}.out.json")


if __name__ == "__main__":
    main()
