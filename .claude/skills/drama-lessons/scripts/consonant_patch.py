"""Fix a word Seedance said almost right by replacing only its unvoiced consonants, keeping the speaker's own vowels.
Why: a whole ElevenLabs word inside a Seedance phrase stays audible even after EQ and pitch matching (another voice,
another delivery; editor, C20_FUENFZIG S09 'Facelift', 2026-12-08). The voice lives in the vowels; f, s, t, k, p, sch
carry almost none of it. When the clip says 'Face-li(p)' for 'Facelift', keep 'Face-li' and add only 'ft'.
Run from the ad folder:
    python3 consonant_patch.py raw.mp4 out.mp4 --voice "B|<clip ranges>|<ref file>|<ref ranges>" \
        "B,<c0>,<c1>,<ref file>,<r0>,<r1>,<cv0>,<cv1>,<rv0>,<rv1>,<label>" [...]
c0 = where the reference takes over in the clip (the end of the speaker's own vowel), c1 = the end of the wrong sounds
(removed down to the Seedance background); r0-r1 = the consonants in the reference, starting 10 to 20 ms inside the
end of its vowel; cv0-cv1 and rv0-rv1 = the vowel before the consonants in the clip and in the reference (the level
anchor, so the consonants keep their natural loudness against the vowel). Find the times from 10 ms band energies
(low band = vowel, high band = s, f, t). --voice gives the same voice EQ as patch_match.py. --trim <dB> lowers the new
consonants (Seedance consonants are softer than ElevenLabs ones; -3 was right on S09). Run it BEFORE patch_match.py
swaps in the same clip, and check with a tight transcription that the word is now recognised.

R27 (editor 2026-12-16): only for speech whose mouth is not on screen (voice-over with closed lips, a speaker with
the back to the camera, a line under a listening shot); never over a generated mouth."""
import os, subprocess, sys, tempfile
import numpy as np

SR = 48000


def load(f, t0=None, t1=None):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(t0), '-to', str(t1)] if t0 is not None else []) + \
          ['-i', f, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)


def ranges(s): return [tuple(float(x) for x in r.split('-')) for r in s.split(',')]


def welch_db(x, n=4096):
    w = np.hanning(n); acc = []
    for i in range(0, len(x) - n, n // 2):
        seg = x[i:i + n]
        if np.sqrt(np.mean(seg ** 2)) < 0.004: continue
        acc.append(np.abs(np.fft.rfft(seg * w)) ** 2)
    return 10 * np.log10(np.mean(acc, axis=0) + 1e-12)


def smooth_log(freq, db, frac=1 / 3):
    out = np.empty_like(db)
    for i, f in enumerate(freq):
        if f <= 0: out[i] = db[1]; continue
        m = (freq >= f * 2 ** (-frac / 2)) & (freq <= f * 2 ** (frac / 2)); out[i] = db[m].mean()
    return out


def eq(seg, freq, d):
    pad = np.concatenate([np.zeros(2048), seg, np.zeros(2048)]); X = np.fft.rfft(pad)
    g = 10 ** (np.interp(np.fft.rfftfreq(len(pad), 1 / SR), freq, d) / 20)
    return np.fft.irfft(X * g, len(pad))[2048:2048 + len(seg)]


rms = lambda v: np.sqrt(np.mean(v ** 2)) + 1e-9
args = sys.argv[1:]
if len(args) < 3: sys.exit(__doc__)
src, out = args[0], args[1]; voices, patches, trim = {}, [], 0.0
i = 2
while i < len(args):
    if args[i] == '--trim':
        trim = float(args[i + 1]); i += 2
    elif args[i] == '--voice':
        tag, cr, rf, rr = args[i + 1].split('|'); i += 2
        clip = np.concatenate([load(src, a, b) for a, b in ranges(cr)])
        ref = np.concatenate([load(rf, a, b) for a, b in ranges(rr)])
        freq = np.fft.rfftfreq(4096, 1 / SR)
        d = smooth_log(freq, welch_db(clip) - welch_db(ref)); d -= d[(freq >= 200) & (freq <= 2000)].mean()
        d = np.clip(d, -14, 8); d[freq < 80] = d[freq >= 80][0]; d[freq > 12000] = d[freq <= 12000][-1]
        voices[tag] = (freq, d)
    else:
        patches.append(args[i]); i += 1

tmp = tempfile.mkdtemp(prefix='cpat_')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '2', '-ar', '44100', f'{tmp}/s.wav'], check=True)
subprocess.run([sys.executable, '-m', 'demucs', '--two-stems=vocals', '-n', 'htdemucs', '-o', tmp, f'{tmp}/s.wav'], capture_output=True, check=True)
orig = load(src); bed = load(f'{tmp}/htdemucs/s/no_vocals.wav'); voc = load(f'{tmp}/htdemucs/s/vocals.wav')
n = min(len(orig), len(bed), len(voc)); orig, bed, voc = orig[:n], bed[:n], voc[:n]; res = orig.copy()
for p in patches:
    f = p.split(','); tag = f[0]; c0, c1 = float(f[1]), float(f[2]); rf = f[3]
    r0, r1, cv0, cv1, rv0, rv1 = [float(x) for x in f[4:10]]; label = ','.join(f[10:])
    freq, d = voices[tag]
    refa = eq(load(rf), freq, d)                                   # the whole reference, voice-matched
    gain = rms(voc[int(cv0 * SR):int(cv1 * SR)]) / rms(refa[int(rv0 * SR):int(rv1 * SR)]) * 10 ** (trim / 20)
    seg = refa[int(r0 * SR):int(r1 * SR)] * gain
    i0 = int(c0 * SR); L = max(len(seg), int((c1 - c0) * SR)); L = min(L, n - i0)
    patch = bed[i0:i0 + L].copy(); m = min(len(seg), L)
    tail = np.ones(m); k = min(int(0.02 * SR), m // 4); tail[-k:] = np.linspace(1, 0, k)
    patch[:m] += seg[:m] * tail
    fade = np.ones(L); a = int(0.012 * SR); b = int(0.04 * SR)
    fade[:a] = np.linspace(0, 1, a); fade[-b:] = np.linspace(1, 0, b)
    res[i0:i0 + L] = res[i0:i0 + L] * (1 - fade) + patch * fade
    print(f"  {label}: consonants from {rf} {r0:.2f}-{r1:.2f}s placed at {c0:.3f}-{c0 + m / SR:.3f}s, wrong sounds removed to {c0 + L / SR:.2f}s, gain {20 * np.log10(gain):+.1f} dB")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-i', src, '-map', '1:v', '-map', '0:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], input=res.tobytes(), check=True)
print("written", out)
