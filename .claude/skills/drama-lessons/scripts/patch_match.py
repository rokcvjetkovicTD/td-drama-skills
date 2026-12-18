"""Word swaps that cannot be heard: match the ElevenLabs word to the voice Seedance gave the speaker in this clip,
then patch it in with wordpatch_at.py (Seedance background under the patch, length and loudness matched, crossfaded).
Why: ElevenLabs audio is brighter than Seedance's rendering of the same voice (about 7 dB more above 3 kHz on
C20_FUENFZIG S09) and the word often sits at another pitch, so a plain swap is audible (editor, 2026-12-07).
What it does per patch: 1. voice EQ: the average spectrum of the speaker in the clip against the same lines in the
reference audio, smoothed over a third of an octave, applied to the reference word; 2. pitch: the word is shifted to
the pitch of the word it replaces (only when both pitches are measured clearly, at most 2 semitones; a larger shift bent a vowel: 'Eigenfett' became 'Eigenfit'); 3. the matched
word is written to tmp/ and patched in with wordpatch_at.py.
Run from the ad folder:
    python3 patch_match.py raw.mp4 out.mp4 \
        --voice "B|1.6-10.7,14.0-21.3|scenes/S09.mp3|0.35-11.6,14.9-21.2" \
        "B,2.70,3.30,tmp/fast.mp3,1.50,2.12,Facelift" "B,4.16,5.40,scenes/S09.mp3,3.60,4.84,Halsstraffung"
--voice "<tag>|<clip ranges of this speaker>|<reference file>|<ranges of the same lines in it>" (one per speaker).
A patch: "<tag>,<t0>,<t1>,<reference file>,<r0>,<r1>,<label>[,notilt][,nopitch]": t0-t1 the wrong word in the clip, r0-r1 the
right word in the reference (word edges in seconds; transcribe both with word timestamps first). After the voice EQ
the word's brightness is pulled 70 percent of the way to the word it replaces; add ",notilt" when the wrong word has
other sounds than the right one (zur for der).
Prints per patch the pitch and brightness before and after matching. Check the result with qa_gate.py and a tight
transcription of each patched phrase.

R27 (editor 2026-12-16): only for speech whose mouth is not on screen (voice-over with closed lips, a speaker with
the back to the camera, a line under a listening shot); never over a generated mouth."""
import os, subprocess, sys
import numpy as np

SR = 48000
import glob
for _f in glob.glob('tmp/pm_step_*.mp4'): os.remove(_f)      # step files of an earlier run must never be reused
HERE = os.path.dirname(os.path.abspath(__file__))


def load(f, t0=None, t1=None, sr=SR):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(t0), '-to', str(t1)] if t0 is not None else []) + \
          ['-i', f, '-vn', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).astype(np.float64)


def ranges(s): return [tuple(float(x) for x in r.split('-')) for r in s.split(',')]


def welch_db(x, n=4096):
    w = np.hanning(n); acc = []
    for i in range(0, len(x) - n, n // 2):
        seg = x[i:i + n]
        if np.sqrt(np.mean(seg ** 2)) < 0.004: continue       # skip silence
        acc.append(np.abs(np.fft.rfft(seg * w)) ** 2)
    return 10 * np.log10(np.mean(acc, axis=0) + 1e-12)


def smooth_log(freq, db, frac=1 / 3):
    out = np.empty_like(db)
    for i, f in enumerate(freq):
        if f <= 0: out[i] = db[1]; continue
        lo, hi = f * 2 ** (-frac / 2), f * 2 ** (frac / 2)
        m = (freq >= lo) & (freq <= hi); out[i] = db[m].mean()
    return out


def f0(x, sr=16000):
    fr, hop, out = int(0.04 * sr), int(0.01 * sr), []
    for i in range(0, len(x) - fr, hop):
        s = x[i:i + fr]
        if np.sqrt(np.mean(s ** 2)) < 0.01: continue
        s = s - s.mean(); ac = np.correlate(s, s, 'full')[fr - 1:]; lo, hi = int(sr / 320), int(sr / 70)
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] / ac[0] > 0.5: out.append(sr / k)
    return (float(np.median(out)), len(out)) if out else (0.0, 0)


def tilt(x, sr=SR):
    X = np.abs(np.fft.rfft(x * np.hanning(len(x)))); fr = np.fft.rfftfreq(len(x), 1 / sr)
    return 20 * np.log10(X[fr > 3000].sum() / (X[fr <= 3000].sum() + 1e-9) + 1e-9)


args = sys.argv[1:]
if len(args) < 3: sys.exit(__doc__)
src, out = args[0], args[1]; voices, patches = {}, []
i = 2
while i < len(args):
    if args[i] == '--voice':
        tag, cr, rf, rr = args[i + 1].split('|'); i += 2
        clip = np.concatenate([load(src, a, b) for a, b in ranges(cr)])
        ref = np.concatenate([load(rf, a, b) for a, b in ranges(rr)])
        freq = np.fft.rfftfreq(4096, 1 / SR)
        d = smooth_log(freq, welch_db(clip) - welch_db(ref))
        d -= d[(freq >= 200) & (freq <= 2000)].mean()            # level is matched later
        d = np.clip(d, -14, 8); d[freq < 80] = d[freq >= 80][0]; d[freq > 12000] = d[freq <= 12000][-1]
        voices[tag] = (freq, d)
        print(f"voice {tag}: EQ at 500 Hz {np.interp(500, freq, d):+.1f} dB, 2 kHz {np.interp(2000, freq, d):+.1f}, "
              f"4 kHz {np.interp(4000, freq, d):+.1f}, 8 kHz {np.interp(8000, freq, d):+.1f}")
    else:
        patches.append(args[i]); i += 1

os.makedirs('tmp', exist_ok=True); cur = src
for n, p in enumerate(patches):
    f = p.split(','); flags = set()
    while f[-1] in ('notilt', 'nopitch'): flags.add(f.pop())
    notilt = 'notilt' in flags
    tag, t0, t1, rf, r0, r1, label = f[0], *[float(x) for x in f[1:3]], f[3], *[float(x) for x in f[4:6]], ','.join(f[6:])
    seg = load(rf, r0 - 0.03, r1 + 0.03); before_tilt = tilt(seg)
    freq, d = voices[tag]
    pad = np.concatenate([np.zeros(2048), seg, np.zeros(2048)]); X = np.fft.rfft(pad)
    g = 10 ** (np.interp(np.fft.rfftfreq(len(pad), 1 / SR), freq, d) / 20)
    seg = np.fft.irfft(X * g, len(pad))[2048:2048 + len(seg)]
    # word tilt: when the wrong word is a near miss of the right one (same sounds), close 70 percent of what is left
    # of the brightness gap with a soft shelf above 2.5 kHz; 'notilt' as a last field skips it (zur for der)
    shelf = 0.0
    if not notilt:
        shelf = float(np.clip(0.7 * (tilt(load(src, t0, t1)) - tilt(seg)), -8, 4))
        pad = np.concatenate([np.zeros(2048), seg, np.zeros(2048)]); X = np.fft.rfft(pad); fq = np.fft.rfftfreq(len(pad), 1 / SR)
        gs = 10 ** (shelf / (1 + np.exp(-2.5 * np.log2(np.maximum(fq, 1) / 2500))) / 20)
        seg = np.fft.irfft(X * gs, len(pad))[2048:2048 + len(seg)]
    fc, nc = f0(load(src, t0, t1, 16000)); fp, np_ = f0(load(rf, r0, r1, 16000)); ratio = 1.0
    if nc >= 10 and np_ >= 10 and 0.89 <= fc / fp <= 1.13: ratio = fc / fp
    # a whole phrase or sentence of the speaker's own take keeps its pitch: over a long stretch the clip's pitch is easily
    # mismeasured (a rustling bag read 162 Hz against 148) and a 9 % shift of a sentence sounds distorted (editor, C20_TAILLE S21)
    if 'nopitch' in flags or (r1 - r0 > 1.5 and abs(ratio - 1) > 0.04): ratio = 1.0
    wav = f"tmp/pm_{n}.wav"
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af',
           (f"rubberband=pitch={ratio:.4f}," if abs(ratio - 1) > 0.01 else "") + "adelay=500:all=1,apad=pad_dur=0.5", wav]
    subprocess.run(cmd, input=seg.tobytes(), check=True)
    nxt = f"tmp/pm_step_{n}.mp4" if n < len(patches) - 1 else out
    r = subprocess.run([sys.executable, os.path.join(HERE, 'wordpatch_at.py'), cur, wav, nxt,
                        f"{t0},{t1},{0.5 + 0.03:.3f},{0.5 + 0.03 + (r1 - r0):.3f},{label}"], capture_output=True, text=True)
    done = [l for l in r.stdout.splitlines() if 'swapped' in l]
    if r.returncode != 0 or not done:      # never go on from a stale step file of an earlier run
        if os.path.exists(out): os.remove(out)
        sys.exit(f"{label}: NOT PATCHED, stopped, no output written: " + (r.stdout + r.stderr)[-400:])
    after = load(nxt, t0, t1)
    print(f"{label:16s} pitch clip {fc:5.0f} Hz, word {fp:5.0f} Hz, shift x{ratio:.2f}, shelf {shelf:+.1f} dB | brightness: clip {tilt(load(src, t0, t1)):+.1f} dB, "
          f"word {before_tilt:+.1f} dB, patched {tilt(after):+.1f} dB | {done[0].strip() if done else 'NOT PATCHED: ' + r.stdout[-200:] + r.stderr[-200:]}")
    cur = nxt
print("written", out)
