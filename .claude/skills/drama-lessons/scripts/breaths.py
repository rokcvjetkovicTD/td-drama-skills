#!/usr/bin/env python3
"""The sounds a person makes beside the words: a gasp, a sob, a sigh, a laugh, the breath before a line. HappyWan makes them together
with the face, so they are the clip's own and in sync to the frame; a cut that takes only the words from the voice track loses them.

    python3 breaths.py <edl.json> [<edl.json> ...]                               every such sound inside a shot that nothing lays, and every line that
                                                                                 the list cuts inside a word (about 10 s a list)
    python3 breaths.py <clip>[=<voice file>] ...                                 the same for a finished clip that is in no list (a pilot that went
                                                                                 into the film whole): what its restored voice lost
    python3 breaths.py <edl.json> --into <mix.wav> <voice.wav> <new mix.wav>      lays the list's "breath" ranges into a finished mix (and
                                                                                 <new mix>_voice.wav): nothing else in the mix changes
    python3 breaths.py --film <edl.json> <starts.json> <voice layer.wav>          a whole film's list (roughcut.py: "clips" with "file"): what isolation or
                                                                                 restoration took out of the people's sounds (about 20 s for 7 min)

Why (editor 2026-12-28, C20_GIFTTAG_EN, the wife hears of the affair: 'njen uzdih se ne slisi, moral bi biti originalen od wana ze
generiran s posnetkom?'): her double sob, as loud as her words in the clip, was in no version of the scene. Her shot had no words, so it
stood in the list with "voice": null; the own-sound layer is the stem WITHOUT the voice, so the sob fell between the two layers, in six
places of the opening and six more in scenes that were already approved. A viewer sees a mouth open wide and hears nothing.

In the list (intercut.py): a shot gets "breath": [[from, to], [from, to, LU], ...] in seconds of its clip. The sound comes from HappyWan's own
voice stem (tmp/stems/htdemucs/<clip>_src/vocals.wav), not from the restored voice (the restoration pushes breaths 4 to 10 LU down and dulls
them), at its clip's own time. LU = its loudest 200 ms beside the words of the scene; without it the relation it has in the clip, at most -4.
A range may run on past the end of its shot (a sigh that dies over the next picture). Usual: a sob or gasp that carries the shot -3 to -6, an
audible breath -7 to -12, the breath before a line as HappyWan made it (about -14). A sound that
would lie under another person's words is no reason to drop it: move that shot by some frames, the scene keeps its length, until the sound falls into the pause (the editor, 3:32 of
C20_GIFTTAG_EN: 'njen zvok, ko se nasmehne, je utisan'; her little laugh 13 frames later stands alone after 'Look at you!'). Stays out: the
end of a word whose start was cut away, a far figure in a wide shot, a planned silence.
WARN word cut (editor 2026-12-28, 'pri 6:22 ne izgovori "8 weeks" do konca'): a laid range that ends inside a consonant. The end had been set at the
end of the word as the transcript gave it, 15.20; the s of 'weeks' ran to 15.31, and the words check had passed the line five times, because the
recogniser writes 'weeks' from 'week-'. The end of a range is where the SOUND ends plus 40 ms, never the end of the word in a transcript.
WARN pressed (editor 2026-12-29, 'tam okrog 3:20 je glas in efekti od wana original?'): a sound inside a line that the restoration pushed at least
8 dB under what HappyWan made: the breath after 'That is not fair' (-11 dB beside the words, -23 in the film), the end of 'fair', the p of 'cup',
and the zip of the dress in the only shot where it closes, loud in the pilot the editor had approved and silent in nine versions of the film.
voice_restore.py had printed LOST for two of the four in a log nobody read, and the pilot stood in no list, so no check here looked at it.
Look at the spectrum and the picture: a word's end or a breath comes back with voice_restore.py --raw a-b, an object (a zip, a knock) with
--keep a-b@dB; a rattle of the microphone stays out.
A sound is taken for the person's when both the stem and the finished voice hold it (paper, steps and cups stay in the stem but not in the voice)."""
import json, os, subprocess, sys
import numpy as np
SR, FPS = 48000, 24
C = {}
def pcm(f):
    if f not in C: C[f] = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
    return C[f]
def loud(x, step=.02):
    """K-weighted loudness of the 200 ms windows of a stereo sound, one every 20 ms"""
    from scipy.signal import lfilter
    if len(x) < int(.2 * SR): x = np.vstack([x, np.zeros((int(.2 * SR) - len(x), 2))])
    y = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0), axis=0)
    c = np.concatenate([[0], np.cumsum((y ** 2).sum(1))]); w = int(.2 * SR); i = np.arange(0, len(y) - w + 1, int(step * SR)); return -.691 + 10 * np.log10((c[i + w] - c[i]) / w + 1e-12)
def words(x): q = loud(x); q = q[q > -40]; return float(np.percentile(q, 65)) if len(q) else None      # the level of the words in a voice track
stem = lambda c: f"tmp/stems/htdemucs/{c}_src/vocals.wav"
def lay(S, voice, laid=None):
    """adds the "breath" ranges of the shots (each with "at" and "fa" in frames) to the voice track; returns [(clip, from, to, scene second, LU)]"""
    ref, out = words(voice), []
    for s in S:
        for q in s.get("breath", []):
            w = pcm(stem(s["clip"])); x = w[int(q[0] * SR):int(q[1] * SR)].copy(); top = loud(x).max(); own = words(w)
            rel = q[2] if len(q) > 2 else min(-4.0, top - own) if own is not None else -8.0; x *= 10 ** (((ref if ref is not None else -14.4) + rel - top) / 20)
            a, b = int(.015 * SR), int(min(.06, (q[1] - q[0]) / 3) * SR); x[:a] *= np.sin(np.linspace(0, np.pi / 2, a))[:, None] ** 2; x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b))[:, None] ** 2
            t = s["at"] / FPS + q[0] - s["fa"] / FPS; i = int(round(t * SR)); x = x[max(0, -i):]; i = max(0, i); x = x[:len(voice) - i]; voice[i:i + len(x)] += x; out.append((s["clip"], q[0], q[1], t, rel))
    if laid is not None: laid += [o[:4] for o in out]
    return out
def left_out(S, laid, skip=(), files={}):
    """[(scene from, to, clip, clip from, to, dB beside the words)] of the sounds of a person inside a shot that no laid range covers"""
    h, out = .05, []; db = lambda y: 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-9) if len(y) else -180
    for s in S:
        c = s.get("clip"); f = files.get(c) or f"clips/{c}.mp4"
        if not c or c in skip or not os.path.exists(stem(c)) or not os.path.exists(f): continue
        v, w = pcm(f), pcm(stem(c)); n = int(h * SR)
        if ("lev", c) not in C:
            m = min(len(v), len(w)) // n; e = 20 * np.log10(np.sqrt((w[:m * n].reshape(m, n, 2) ** 2).mean((1, 2))) + 1e-9); r = 20 * np.log10(np.sqrt((v[:m * n].reshape(m, n, 2) ** 2).mean((1, 2))) + 1e-9); k = e[e > -40]; C["lev", c] = (e, r, np.percentile(k, 80) if len(k) else 0)
        e, r, ref = C["lev", c]; a, b, t0 = s["fa"] / FPS, s["fb"] / FPS, s["at"] / FPS; on = (e > ref - 27) & (r > -48); cur = None; ev = []
        cov = lambda x: any(q[0] == c and q[1] - .03 <= x <= q[2] + .03 and abs(q[3] + x - q[1] - (t0 + x - a)) < .12 for q in laid)
        for i in range(int(a / h), min(len(on), int(np.ceil(b / h)))):
            x = i * h
            if not on[i] or cov(x + h / 2): continue
            if cur and x - cur[1] < .13: cur[1] = x + h; cur[2] = max(cur[2], e[i] - ref)
            else: cur = [x, x + h, e[i] - ref]; ev.append(cur)
        for x, y, l in ev:
            i, j = int(round(x / h)), int(round(y / h))
            if y - x < .1 or (x < a + h and i > 1 and on[i - 1] and on[i - 2]): continue                 # too short, or the end of a sound that began before the shot
            while j < len(on) and on[j] and not cov((j + .5) * h): j += 1                                  # where it really ends, also past the cut
            out.append((t0 + x - a, t0 + j * h - a, c, x, j * h, l))
    return out
def cut_off(laid, files={}, soft=()):
    """[(scene second, clip, edge of the range, where the sound really ends or began, dB beside the words, "end" or "start")] of the laid ranges with an edge inside a word"""
    from scipy.signal import butter, sosfiltfilt
    out, h = [], SR // 100; hp = butter(4, 3000, "high", fs=SR, output="sos")
    for k, (c, a, b, t) in enumerate(laid):
        f = files.get(c) or f"clips/{c}.mp4"; cap = f"tmp/{c}_tv.ass"
        if not os.path.exists(f) or (os.path.exists(cap) and "Dialogue:" not in open(cap, encoding="utf-8").read()) or (c not in files and not os.path.exists(cap)): continue      # a clip without words: steps, a room
        if ("edge", f) not in C:
            x = pcm(f).mean(1); n = len(x) // h; lv = lambda y: 20 * np.log10(np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-9); e = lv(x); C["edge", f] = (e, lv(sosfiltfilt(hp, x)), np.percentile(e[e > -40], 80) if (e > -40).any() else -15)
        e, g, ref = C["edge", f]; on = (e > ref - 36) | (g > ref - 40)
        same = lambda x: any(i != k and q[0] == c and q[1] - .02 <= x <= q[2] + .02 and abs((q[3] - q[1]) - (t - a)) < .02 for i, q in enumerate(laid))      # the list goes on with the same words
        for edge, step in ((b, 1), (a, -1)):
            i = int(round(edge * 100)); near, far = (on[max(0, i - 2):i], on[i:i + 2]) if step > 0 else (on[i:i + 2], on[max(0, i - 2):i])
            if not near.any() or not far.any() or same(edge + .03 * step) or (step > 0 and (c, round(b, 3)) in soft): continue
            j = i
            while (j < len(on) and on[j:j + 3].any()) if step > 0 else (j > 0 and on[max(0, j - 3):j].any()): j += step
            u, w = sorted((i, j)); top, high = (e[u:w].max(), g[u:w].max()) if w > u else (-180, -180)
            if w - u >= 3 and (high > top - 4 or top > ref - 18): out.append((t + edge - a, c, edge, j / 100, top - ref, "end" if step > 0 else "start"))      # a consonant (its sound is in the highs) or something loud; a breath's tail is neither
    return out
def pressed(laid, files={}):
    """[(scene second, clip, from, to, dB beside the words in HappyWan's stem, dB lost)] of the sounds inside the laid ranges that the finished voice holds at least 8 dB lower (about 0.2 s a clip)"""
    from scipy.signal import butter, sosfiltfilt
    out, h, hp = [], SR // 100, butter(4, [150, 7000], "band", fs=SR, output="sos")      # above 7 kHz the chain softens every s on purpose
    for c, a, b, t in laid:
        f = files.get(c) or f"clips/{c}.mp4"
        if not os.path.exists(stem(c)) or not os.path.exists(f): continue
        if ("press", f) not in C:
            lv = lambda x: 10 * np.log10(np.convolve(sosfiltfilt(hp, x.mean(1)) ** 2, np.ones(h * 3) / h / 3, "same")[::h] + 1e-12); x, y = lv(pcm(stem(c))), lv(pcm(f)); n = min(len(x), len(y)); C["press", f] = (x[:n] - np.percentile(x[:n], 95), y[:n] - np.percentile(y[:n], 95))
        x, y = C["press", f]; i, e = int(a * 100), min(int(b * 100), len(x)); on = (x[i:e] > -24) & (x[i:e] - y[i:e] > 8); k = np.where(on)[0]
        for q in np.split(k, np.where(np.diff(k) > 3)[0] + 1) if len(k) else []:
            if q[-1] - q[0] >= 5: u = slice(i + q[0], i + q[-1] + 1); out.append((t + q[0] / 100, c, (i + q[0]) / 100, (i + q[-1] + 1) / 100, float(x[u].max()), float(np.median(x[u] - y[u]))))
    return sorted(set(out))
def warn_pressed(o): return f"WARN pressed  {o[0]:.2f} s: {o[1]} {o[2]:.2f}-{o[3]:.2f}: HappyWan's own sound, {o[4]:+.0f} dB beside the words, is {o[5]:.0f} dB lower in the finished voice: a word's end or a breath -> voice_restore.py {o[1]} --raw {o[2] - .05:.2f}-{o[3] + .05:.2f}, an object in the picture -> --keep, or say why it stays out"
def warn_cut(o): return f"WARN word cut  {o[0]:.2f} s: {o[1]}'s range {'stops' if o[5] == 'end' else 'starts'} at {o[2]:.2f} inside a sound that {'runs on to' if o[5] == 'end' else 'began at'} {o[3]:.2f} ({o[4]:+.0f} dB beside the words): a word loses its {'last' if o[5] == 'end' else 'first'} sound; {'end it at' if o[5] == 'end' else 'start it at'} {o[3] + (.04 if o[5] == 'end' else -.02):.2f}"
def soft_ends(E): return {(s["clip"], round(q[1], 3)) for s in E["shots"] if s.get("clip") and s.get("voice") for q in (s["voice"] if isinstance(s["voice"][0], list) else [s["voice"]]) if len(q) > 4 and q[4] >= .1} | {(y["clip"], round(y["out"], 3)) for y in E.get("voices", []) if y.get("fade_out", 0) >= .1}
def prep(E):
    """the shots of a list with their frames, and what the list lays: [(clip, from, to, scene second)]"""
    S, laid, t = E["shots"], [], 0
    for s in S:
        s["fa"], s["fb"] = round(s["in"] * FPS), round(s["out"] * FPS); s["at"] = t; t += s["fb"] - s["fa"]
        if not s.get("clip"): continue
        r = s["voice"] if "voice" in s else [s["fa"] / FPS, s["fb"] / FPS]
        for q in ([] if not r else r if isinstance(r[0], list) else [r]): laid.append((s["clip"], q[0], q[1], s["at"] / FPS + q[0] - s["fa"] / FPS + (q[2] if len(q) > 2 else 0)))
        for q in s.get("breath", []): laid.append((s["clip"], q[0], q[1], s["at"] / FPS + q[0] - s["fa"] / FPS))
    laid += [(y["clip"], y["in"], y["out"], y["at"]) for y in E.get("voices", [])]; return S, laid
def warn(o): return f"WARN person  {o[0]:.2f}-{o[1]:.2f} s: {o[2]} makes a sound here ({o[3]:.2f}-{o[4]:.2f} of the clip, {o[5]:+.0f} dB beside the words: a gasp, a sob, a sigh, a laugh, a breath) and nothing lays it: \"breath\": [[{max(0, o[3] - .03):.2f}, {o[4] + .05:.2f}]] on that shot, or say why it stays out"
def film(edl, starts, voice):
    """A film's list: every sound of the raw clips' voice stems that the film's own voice layer (assemble_sync.py, ASM_STEMS: <name>_dia.wav) does not hold. Compared in
    1.2 to 8 kHz, where breaths, sobs, sniffs and laughs lie: a box set down or a hum in the stem is no person. On C20_NEIGHBOUR_EN (2026-12-28) the comparison over
    all frequencies called a laugh cut in half; in this band both its bursts were whole and only the bump of the box between them was gone."""
    from scipy.signal import butter, sosfiltfilt
    E, S, h = json.load(open(edl))["clips"], json.load(open(starts)), int(.05 * SR); hp = butter(6, [1200, 8000], "band", fs=SR, output="sos"); out, none, lay = [], [], pcm(voice)
    lv = lambda y: 20 * np.log10(np.sqrt((y[:len(y) // h * h].reshape(-1, h * 2) ** 2).mean(1)) + 1e-9)
    band = lambda f: C.setdefault(("band", f), sosfiltfilt(hp, pcm(f), axis=0)); V = sosfiltfilt(hp, lay, axis=0); ref = lambda q: float(np.percentile(q[q > q.max() - 30], 65))
    for e, s in zip(E, S):
        c = os.path.splitext(os.path.basename(e["file"]))[0]; f = next((x for x in (stem(c), f"tmp/stems/htdemucs/{c}/vocals.wav") if os.path.exists(x)), None)
        if not f: none.append(c); continue
        w = band(f); x = w[int(e["in"] * SR):int(e["out"] * SR)]; y = V[int(s[1] * SR):][:len(x)]; x = x[:len(y)]
        if len(x) < h: continue
        X, Y, rx, W = lv(x), lv(y), ref(lv(w)), lv(V[max(0, int((s[1] - 20) * SR)):int((s[2] + 20) * SR)]); ry = ref(W); cur, ev = None, []
        for i in np.where((X > rx - 22) & (X > -52) & (X - rx - (Y - ry) > 9))[0]:
            if cur and i - cur[1] <= 2: cur[1] = i
            else: cur = [i, i]; ev.append(cur)
        out += [(s[1] + a * .05, c, e["in"] + a * .05, (b - a + 1) * .05, X[a:b + 1].max() - rx, Y[a:b + 1].max() - ry) for a, b in ev if b - a >= 2]
    return out, sorted(set(none))
if __name__ == "__main__":
    if "--film" in sys.argv:
        o, none = film(*sys.argv[sys.argv.index("--film") + 1:][:3]); print(f"{len(o)} sounds of people that the film's voice layer does not hold; no voice stem (a silent clip, or run demucs on its raw file): {', '.join(none) or 'none'}")
        for t, c, x, d, l, r in o: print(f"  WARN person  {int(t // 60)}:{t % 60:05.2f} {c} {x:.2f} for {d:.2f} s: {l:+.0f} dB beside the words in the clip, {r:+.0f} in the film; look at the face there and at both spectrograms")
    elif "--into" in sys.argv:
        import soundfile as sf
        i = sys.argv.index("--into"); mix, voice, new = sys.argv[i + 1:i + 4]; S, _ = prep(json.load(open(sys.argv[1]))); v = sf.read(voice, always_2d=True)[0]; m = sf.read(mix, always_2d=True)[0]; u = v.copy()
        for o in lay(S, u): print(f"laid  {o[3]:7.2f} s  {o[0]} {o[1]:.2f}-{o[2]:.2f}, {o[4]:+.0f} LU beside the words")
        n = min(len(m), len(u)); m[:n] += u[:n] - v[:n]; sf.write(new, m.astype(np.float32), SR); sf.write(new[:-4] + "_voice.wav", u.astype(np.float32), SR)
    else:
        P = json.load(open("plan.json")); silent = {c["id"] for l in P["locations"] for c in l.get("clips", []) if c.get("silent")}
        for f in sys.argv[1:]:
            if not f.endswith(".json"):                                                                     # a finished clip without a list
                c, _, v = f.partition("="); o = pressed([(c, 0, 1e6, 0)], {c: v} if v else {}); print(f"{f}: {len(o)} sounds that the finished voice lost" if os.path.exists(stem(c)) else f"{f}: NOT CHECKED, no {stem(c)}")
                for x in o: print("  " + warn_pressed(x))
                continue
            E = json.load(open(f)); S, laid = prep(E); L = left_out(S, laid, silent | set(E.get("takes", {})), E.get("voice_files", {})); print(f"{f}: {len(L)} sounds of people that the cut leaves out")
            for o in L: print("  " + warn(o))
            for o in cut_off(laid, {**{k: v["file"] for k, v in E.get("takes", {}).items()}, **E.get("voice_files", {})}, soft_ends(E)): print("  " + warn_cut(o))
            br = {(x["clip"], q[0], q[1]) for x in S for q in x.get("breath", [])}                              # laid from HappyWan's own stem: nothing lost there
            for o in pressed([q for q in laid if q[:3] not in br], {**{k: v["file"] for k, v in E.get("takes", {}).items()}, **E.get("voice_files", {})}): print("  " + warn_pressed(o))
