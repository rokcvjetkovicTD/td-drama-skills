#!/usr/bin/env python3
"""A place's steady bed built from its clips' own sound, free: the way every bed is made since 2026-12-30 (editor: HappyWan makes
the whole scene, its sound included; nothing of a scene is ordered from another tool by default. R42, R45, overrides.md O26).

    python3 bed_from_clips.py <out.wav> <clip_id or sound file> [<clip_id or sound file> ...] [--len 30] [--seed 1]
                              [--poles 620 1000 2600] [--plain]
        from the ad folder; then plan.json "sound": {"<loc>": {"bed": "<out.wav>", "under": <the number it prints>}} and
        finish_wan.sh lays it

A clip id reads the Demucs no_vocals stem of tmp/iso/<clip>_src.wav (the raw sound finish_wan.sh kept; the stems are made once in
tmp/stems, the same ones own_sound.py uses). A file is read as it is: a silent clip's raw sound, a clip of the place without speech.

How (tools.md, Room tone and footsteps; L526): the sound is high-passed at 60 Hz and cut into quarter seconds. A piece is kept when
its level lies between the 10th and the 50th percentile of its clip, both neighbours are no louder than the 60th (so no step, wheel
or door leaks in from the side) and the clip's voice is silent there (the vocals stem at least 14 dB under its loudest piece, one
piece of margin). The kept pieces are set to one level and joined in a shuffled order with 60 ms crossfades to --len seconds.
The events of a clip (steps, a suitcase, a cup set down) are not in the bed: own_sound.py lays them on their own frames.

The steady sound of a HappyWan clip is the air of the place and the model's hiss together (dehiss.py), so the loop then goes through
air_bed.py's low-pass (--poles, here three by default; its end joined to its start, -30 dBFS rms) and the untreated loop stays as
tmp/<name>_steady.wav. --plain skips that pass and writes the loop at -54 dBFS rms.

It prints how many pieces each clip gave, the bed's bands and the "under" to start with. Fewer than 8 pieces repeat audibly in a
loop: add another clip of the place as soon as one exists and build the bed again. The first review copy decides the level:
finish_wan.sh reads the bed's 1 to 4 kHz against the speech (WARN hiss bed, clean is under -52 dB) and a bed that fails is laid lower
by what that line misses plus 1 (C20_JACKET_EN, an airport hall: started at 22, clean at 30; finish_wan.sh levels a bed by its
loudness, and a bed that is mostly low air then lies about 8 dB higher against the words than its "under" says)."""
import os, subprocess, sys
import numpy as np
SR = 48000; Q = SR // 4; X = int(0.06 * SR)

def read(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-af", "highpass=f=60:poles=2", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True)
    if not r.stdout: sys.exit(f"no sound in {f}: {r.stderr.decode()[:200]}")
    return np.frombuffer(r.stdout, np.float32).astype(np.float64)

def level(x):
    n = len(x) // Q
    return 10 * np.log10((x[:n * Q].reshape(n, Q) ** 2).mean(1) + 1e-14)

def stems(c):
    src, st = f"tmp/iso/{c}_src.wav", f"tmp/stems/htdemucs/{c}_src"
    if not os.path.exists(src): sys.exit(f"{c}: no {src} (finish_wan.sh or voice_restore.py --finish keeps it); give a sound file instead")
    if not (os.path.exists(f"{st}/no_vocals.wav") and os.path.getmtime(f"{st}/no_vocals.wav") >= os.path.getmtime(src)):
        subprocess.run([sys.executable, "-m", "demucs", "--two-stems", "vocals", "-n", "htdemucs", "-o", "tmp/stems", src], check=True, capture_output=True)
    return f"{st}/no_vocals.wav", f"{st}/vocals.wav"

def pieces(name):
    if os.path.exists(name): bg, vo = name, None
    else: bg, vo = stems(name)
    x = read(bg); e = level(x); n = len(e)
    if n < 8: return []
    lo, mid, top = np.percentile(e, 10), np.percentile(e, 50), np.percentile(e, 60)
    ok = (e >= lo) & (e <= mid)
    ok[1:] &= e[:-1] <= top; ok[:-1] &= e[1:] <= top; ok[0] = ok[-1] = False          # a clip's first and last piece carry its fades
    if vo:
        v = level(read(vo))[:n]; talk = v > v.max() - 14
        talk = talk | np.r_[talk[1:], False] | np.r_[False, talk[:-1]]
        ok[:len(talk)] &= ~talk
    return [x[i * Q:(i + 1) * Q] for i in np.where(ok)[0]]

def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0].startswith("-"): sys.exit(__doc__)
    opt = lambda k, d: float(a[a.index(k) + 1]) if k in a else d
    length, rms, seed, plain = opt("--len", 30.0), -54.0, int(opt("--seed", 1)), "--plain" in a
    rest = a[1:]; poles = (620.0, 1000.0, 2600.0)
    if "--poles" in rest:
        i = rest.index("--poles"); j = i + 1
        while j < len(rest) and rest[j].replace(".", "").isdigit(): j += 1
        poles = tuple(float(v) for v in rest[i + 1:j]) or poles; rest = rest[:i] + rest[j:]
    names = [v for i, v in enumerate(rest) if not v.startswith("--") and not (i and rest[i - 1] in ("--len", "--seed"))]
    pool = []
    for nm in names:
        p = pieces(nm); pool += p
        print(f"{nm}: {len(p)} quarter seconds of steady sound")
    if not pool: sys.exit("no steady piece found: give a clip of the place with a second or more without speech and without an event")
    if len(pool) < 8: print(f"WARN bed: only {len(pool)} pieces ({len(pool) / 4:.1f} s of material), the loop can be heard to repeat: add a clip of the place")
    g = 10 ** (rms / 20)
    pool = [p * (g / (np.sqrt((p ** 2).mean()) + 1e-9)) for p in pool]
    rng = np.random.default_rng(seed); win = np.sin(np.linspace(0, np.pi / 2, X))      # equal power: two unlike pieces keep their level through the join
    out = np.zeros(int(length * SR) + Q); at = 0; last = -1
    while at + Q <= len(out):
        k = int(rng.integers(len(pool)))
        if len(pool) > 1 and k == last: continue
        p = pool[k].copy(); p[:X] *= win; p[-X:] *= win[::-1]
        out[at:at + Q] += p; at += Q - X; last = k
    out = out[X:int(length * SR) + X]
    n = (len(out) - X); out[:X] = out[:X] * win + out[n:n + X] * win[::-1]; out = out[:n]      # its end runs into its start: a loop without a seam
    os.makedirs(os.path.dirname(a[0]) or ".", exist_ok=True)
    def write(f, y):
        subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-ac", "2", "-c:a", "pcm_s24le", f],
                       input=y.astype(np.float32).tobytes(), check=True)
    def bands(y):
        F = np.fft.rfftfreq(len(y), 1 / SR); P = np.abs(np.fft.rfft(y)) ** 2; tot = P.sum() + 1e-20
        return [10 * np.log10(P[(F >= lo) & (F < hi)].sum() / tot + 1e-12) for lo, hi in ((60, 250), (250, 1000), (1000, 4000), (4000, 12000))]
    if not plain:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from air_bed import air
        os.makedirs("tmp", exist_ok=True); steady = f"tmp/{os.path.splitext(os.path.basename(a[0]))[0]}_steady.wav"; write(steady, out)
        out = air(out, poles)
    write(a[0], out); b = bands(out)
    print(f"{a[0]}: {len(out) / SR:.1f} s from {len(pool)} pieces ({len(pool) / 4:.1f} s of material), {20 * np.log10(np.sqrt((out ** 2).mean()) + 1e-9):.1f} dBFS rms"
          + ("" if plain else f", low-passed at {', '.join(f'{v:.0f}' for v in poles)} Hz (untreated: {steady})")
          + f"; against the whole: 60-250 Hz {b[0]:.0f}, 250-1000 Hz {b[1]:.0f}, 1000-4000 Hz {b[2]:.0f}, 4000-12000 Hz {b[3]:.0f} dB")
    print(f'plan.json "sound": "bed": "{a[0]}", "under": {int(max(22, np.ceil(52 + b[2]) + 6))} to start; then finish_wan.sh, and lower it by what its hiss line misses')

if __name__ == "__main__":
    main()
