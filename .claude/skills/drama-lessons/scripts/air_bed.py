#!/usr/bin/env python3
"""A street, garden or room bed without its hiss band, its swells evened and its ends joined into a loop.

An ambience recording (ElevenLabs or a real one) has energy at 1 to 4 kHz, and between the lines that reads as static, "as if badly
recorded" (editor 2026-12-24, C20_NEIGHBOUR_EN): in its rough cut v4 the street lay 29 dB under the speech there, in every pause of
283 s. Turning the bed down takes the place away with it. Quiet air loses 6 to 12 dB an octave: each pole here takes 6.

    python3 air_bed.py <in: mp3, wav, mp4> <out.wav> [<pole Hz> ...]     poles 620 and 2600; a bright recording needs a third (1000)
    python3 air_bed.py <file>                                            only reads the file
    python3 air_bed.py --check <review copy> <the clip with its voice alone, or - for a silent clip> [<bed file> <under>]
                                                                         what lies under the voice of a review copy, against the speech
    python3 air_bed.py --swap <mix.wav> <old bed> <new bed> <from s> <to s> <out.wav>
                                                                         takes a looped bed out of a finished mix and lays another at the same loudness
Prints the bands against the whole and how loud the bed may lie before 1 to 4 kHz comes within 52 dB of the speech (R45).

--check (finish_wan.sh runs it on every review copy since 2026-12-29): the review copy minus the clip's voice is the bed as it was laid;
its 1 to 4 kHz in the pauses is read against the speech as intercut.py reads a cut, and over -52 dB it prints WARN hiss bed with the
way out. Why: the level table allows a bed 22 to 25 dB under "while its hiss band allows it", but nothing read that band in a review
copy, and finish_wan.sh takes the rumble off a bed before it levels it, which lifts what is left. C20_OMA_DE (2026-12-29, editor on the
wedding scenes: 'glas je nesprejemljiv spet ... ni dovolj čist, realističen, posnet od daleč'): a murmur of party guests 25 dB under
lay 35 dB under the speech at 1 to 4 kHz in every review copy of three scenes, a kitchen bed that reads "free of hiss at 20 dB under"
as a file lay at -42. The voices themselves measured dry and clean: a murmur in the speech band under a voice is heard as a voice
recorded from far away in a noisy room."""
import subprocess, sys
import numpy as np
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, lfilter, sosfiltfilt
SR = 48000; BANDS = ((60, 250), (250, 1000), (1000, 4000), (4000, 12000))

def swap(mix, old, new, a, b, out):
    """The bed under one part of a finished mix changed, all else to the sample as it was. intercut.py lays a bed as a loop from the part's first sample, so its gain is
    the least squares of the mix against that loop at 2 to 9 kHz in the quietest half seconds (C20_GIFTTAG_EN, 2026-12-29, the dinner: 12 of them agreed within 0.2 dB;
    its 1 to 4 kHz went from -42 to -52 dB beside the speech, the room's loudness stayed). Windows that disagree mean another file, another start or a bed that was treated."""
    import soundfile as sf
    rd = lambda f: sf.read(f, always_2d=True); A, sr = rd(mix); A = A.astype(float); i, j = int(round(float(a) * sr)), int(round(float(b) * sr)); n = j - i; D = A[i:j]; H = sr // 2; f = int(.02 * sr); w = [slice(k, k + H) for k in range(0, n - H, H)]
    def loop(p):
        x, r = rd(p)
        if r != sr: raise SystemExit(f"{p}: {r} Hz, the mix {sr} Hz: resample the bed first")
        x = x.astype(float); return np.vstack([np.broadcast_to(x, (len(x), A.shape[1])) if x.shape[1] == 1 else x] * (n // len(x) + 2))[:n]
    O, N = loop(old), loop(new); q = butter(4, [2000, 9000], "band", fs=sr, output="sos"); d, k = sosfiltfilt(q, D, axis=0), sosfiltfilt(q, O, axis=0)
    g = np.array([(d[s] * k[s]).sum() / (k[s] ** 2).sum() for s in w]); r = np.array([((d[s] - v * k[s]) ** 2).sum() / (d[s] ** 2).sum() for s, v in zip(w, g)]); best = np.argsort(r)[:12]; G = float(np.median(g[best])); sd = float(np.std(g[best]) / abs(G))
    if G <= 0 or sd > .05: raise SystemExit(f"{old} is not in this part of the mix as a loop from {a} s (gains differ by {sd * 100:.0f} %): nothing written")
    e = np.ones(n); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f); rms = lambda x: np.sqrt((x ** 2).mean()); K = G * rms(O) / rms(N); A[i:j] += (K * N - G * O) * e[:, None]; sf.write(out, A.astype(np.float32), sr)
    h = butter(4, [1000, 4000], "band", fs=sr, output="sos"); print(f"{out}: {old} was laid at {20 * np.log10(G):+.2f} dB (12 windows within {sd * 100:.1f} %), now {new} as loud; its 1 to 4 kHz {20 * np.log10(rms(sosfiltfilt(h, N, axis=0)) * K / (rms(sosfiltfilt(h, O, axis=0)) * G)):+.0f} dB")

def pcm(f):
    return np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(float)

def lev(x, h=480): n = len(x) // h; return 10 * np.log10((x[:n * h].reshape(n, h) ** 2).mean(1) + 1e-14)

def show(name, x):
    a = 10 * np.log10((x ** 2).mean() + 1e-14); e = lev(x, 4800); b = [np.median(lev(sosfiltfilt(butter(4, w, "band", fs=SR, output="sos"), x))) - a for w in BANDS]
    print(f"{name}: {len(x) / SR:.1f} s, swell {np.percentile(e, 95) - np.percentile(e, 5):.1f} dB, against the whole " + ", ".join(f"{p}-{q} Hz {v:.0f}" for (p, q), v in zip(BANDS, b)) + f" dB; free of hiss at {max(18, np.ceil(52 + b[2])):.0f} dB under the speech or lower")

def air(x, poles=(620, 2600)):
    for f in poles: k = 1 - np.exp(-2 * np.pi * f / SR); x = lfilter([k], [1, k - 1], x)
    x = sosfiltfilt(butter(2, 85, "high", fs=SR, output="sos"), x); e = np.sqrt(uniform_filter1d(x ** 2, int(.8 * SR)) + 1e-14)
    x = x * uniform_filter1d(np.clip(np.median(e) / e, 10 ** (-9 / 20), 10 ** (6 / 20)), int(.3 * SR)); x = x[int(.25 * SR):-int(.25 * SR)]
    n = min(int(1.2 * SR), len(x) // 3); w = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = x[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w)     # the end runs into the start
    return y / np.sqrt((y ** 2).mean()) * 10 ** (-30 / 20)

def check(review, clip, bed=None, under=None, limit=-52.):
    """the bed of a review copy against the speech at 1 to 4 kHz (dB), read in the pauses; None when the clip holds too little speech"""
    m = pcm(review); v = pcm(clip) if clip not in ("", "-") else np.zeros(0); n = min(len(v), len(m)); what = "under the voice"
    ev = lev(v[:n]) if n else np.zeros(0)
    if (ev > -45).sum() < 50:        # a silent clip: its sound is the bed, read against the voice-over the edit lays on it at -16 LUFS
        r = m; sp = -17.0; quiet = np.ones(len(lev(r)), bool); what = "a silent clip: against a voice-over at -16 LUFS,"
    else:
        v, m = v[:n], m[:n]; g = np.dot(v, m) / np.dot(v, v); r = m - g * v; ev = lev(g * v)        # the review copy holds the same voice, sample on sample
        sp = np.percentile(ev[ev > -45], 60); quiet = ~(uniform_filter1d((ev > sp - 24).astype(float), 41) > 0)
    if quiet.sum() < 12: return None
    b = lev(sosfiltfilt(butter(4, [1000, 4000], "band", fs=SR, output="sos"), r)); d = np.median(b[:len(quiet)][quiet]) - sp
    whole = np.median(lev(r)[:len(quiet)][quiet]) - sp
    line = f"{review}: {what} {whole:.0f} dB to the speech, at 1 to 4 kHz {d:.0f} dB (clean is under {limit:.0f})"
    if d > limit:
        fix = f': python3 air_bed.py {bed} sfx/<name>_air.wav [620 1000 2600], then plan.json "sound": that file as "bed", "under" two more than the number it prints, and this check again' if bed else ""
        line = f"WARN hiss bed  {line}: between the lines it reads as static and the voice as recorded from far away; low-pass the bed, do not only turn it down{fix}"
    print(line); return d

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    if sys.argv[1] == "--check":
        if len(sys.argv) < 4: sys.exit(__doc__)
        check(*sys.argv[2:6]); sys.exit(0)
    if sys.argv[1] == "--swap":
        if len(sys.argv) != 8: sys.exit(__doc__)
        swap(*sys.argv[2:8]); sys.exit(0)
    x = pcm(sys.argv[1]); show(sys.argv[1], x)
    if len(sys.argv) > 2:
        import soundfile as sf
        y = air(x, [float(v) for v in sys.argv[3:]] or (620, 2600)); sf.write(sys.argv[2], y.astype(np.float32), SR, subtype="PCM_24"); show(sys.argv[2], y)
