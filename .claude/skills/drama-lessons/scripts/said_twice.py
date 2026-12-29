#!/usr/bin/env python3
"""Does a voice say a word twice? HappyWan sometimes does ('belong-belongs', 'Leiter-leiter', 'Du ... Du bist'), and no word check
sees it: the recognizer writes one word, with a low probability and too much time, or gives the time to the word before.

    python3 said_twice.py <clip.mp4 | voice.wav | film voice layer> [more files] [--all]        about 10 s for a clip, 40 s for 9 minutes

Best on a voice without music (raw clip, tmp/iso/<clip>_voice.wav, the voice layer assemble_sync.py writes with ASM_STEMS). It compares
every stretch of 0.12 to 0.9 s with the stretch right behind it (15 mel cepstra, 10 ms steps): a repeat is alike at its own distance
only, a held vowel or a hum at every distance. WARN = under 0.45 at 0.2 s or more; --all shows the weaker ones too, to be looked at.
On the 94 raw clips of C20_NEIGHBOUR_EN (30 s for all) it names that one word and nothing else; long vowels ('You', 'What?', 'Really?')
stay at 0.44 to 0.50 with 0.15 to 0.22 s. What it cannot know: a word that belongs there twice ('Whoa, whoa'), a laugh. What it cannot
hear: a quiet repeat after a pause ('Du ... Du bist'), there the level curve against the take helps (L516). Read the words, look at the
spectrogram (speech_look.py), then repair.
Known answer: C20_NEIGHBOUR_EN raw/S32_v1.mp4 'belong-belongs' (7:11 in the film, heard by the editor on 2026-12-29 after 17 cuts and
two word checks): 0.37 at a distance of 0.27 s, the first of 519 s of film; after the repair nothing is left there."""
import os, subprocess, sys
import numpy as np
SR = 16000
def feats(y, hop=.01, win=.025, nm=40):
    n, h = int(win * SR), int(hop * SR); F = np.lib.stride_tricks.sliding_window_view(np.append(y, np.zeros(n)), n)[::h] * np.hanning(n); P = np.abs(np.fft.rfft(F, 512)) ** 2
    mel = lambda f: 2595 * np.log10(1 + f / 700); e = 700 * (10 ** (np.linspace(mel(80), mel(7600), nm + 2) / 2595) - 1); f = np.fft.rfftfreq(512, 1 / SR)
    B = np.maximum(0, np.minimum((f - e[:-2, None]) / (e[1:-1] - e[:-2])[:, None], (e[2:, None] - f) / (e[2:] - e[1:-1])[:, None]))
    k = np.arange(nm); D = np.cos(np.pi / nm * np.outer(np.arange(1, 16), k + .5)) * np.sqrt(2 / nm)
    return np.log(P @ B.T + 1e-7) @ D.T, 10 * np.log10(P.sum(1) + 1e-9)
def scan(y):
    C, lev = feats(y); on = lev > np.percentile(lev, 99) - 38
    if on.sum() < 50: return []
    C = (C - C[on].mean(0)) / C[on].std(0); T = len(C); LG = np.arange(12, 91); X = np.full((len(LG), T), np.nan, np.float32); v = np.cumsum(np.insert(on.astype(float), 0, 0))
    for i, L in enumerate(LG):
        k = T - 2 * L
        if k < 1: continue
        c = np.cumsum(np.insert(np.sqrt(((C[:-L] - C[L:]) ** 2).mean(1)), 0, 0)); m = (c[L:L + k] - c[:k]) / L; m[(v[2 * L:2 * L + k] - v[:k]) / (2 * L) < .75] = np.nan; X[i, :k] = m
    R = []
    with np.errstate(all="ignore"):
        import warnings; warnings.simplefilter("ignore")
        for i, L in enumerate(LG):                                      # the dip at its own distance against the distances around it
            far = [j for j, l in enumerate(LG) if .25 * L <= abs(l - L) <= .6 * L]; R.append(X[i] / np.nanmedian(X[far], 0))
    Z = np.where(np.isnan(R), 9, R); out = []
    while len(out) < 40:
        i, t = np.unravel_index(np.argmin(Z), Z.shape)
        if Z[i, t] > .75: break
        out.append((float(Z[i, t]), t / 100, LG[i] / 100)); Z[:, max(0, t - 60):t + 60] = 9
    return out
def words(y, a, b):
    try:
        from faster_whisper import WhisperModel
        global M
        if "M" not in globals(): M = WhisperModel("small.en" if os.environ.get("SAID_LANG", "en") == "en" else "small", device="cpu", compute_type="int8", cpu_threads=2)
        i = max(0, int((a - 1.5) * SR)); s, _ = M.transcribe(y[i:int((b + 1.5) * SR)], beam_size=5, word_timestamps=True, condition_on_previous_text=False)
        return " ".join(f"{w.word.strip()}({w.probability:.2f})" for x in s for w in x.words if i / SR + w.end > a - .3 and i / SR + w.start < b + .3)
    except Exception as e: return f"(no words: {type(e).__name__})"
if __name__ == "__main__":
    full = "--all" in sys.argv; files = [f for f in sys.argv[1:] if not f.startswith("--")]
    if not files: sys.exit(__doc__)
    for f in files:
        y = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(np.float64)
        R = scan(y); hit = [r for r in R if r[0] < .45 and r[2] >= .2]; n = 0
        for r, t, L in (R if full else hit):
            n += 1; print(f"{'WARN twice' if (r, t, L) in hit else '     maybe'} {f} {int(t // 60)}:{t % 60:05.2f} the {L:.2f} s there come again right behind ({r:.2f}): {words(y.astype(np.float32), t, t + 2 * L)}")
        if not n: print(f"{f}: no word said twice ({len(y) / SR:.1f} s)")
