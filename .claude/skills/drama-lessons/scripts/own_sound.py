#!/usr/bin/env python3
"""The clip's own sound back under the finished voice in its review copy (L368: the clips' own HappyWan sounds first;
editor 2026-12-22, C20_GIFTTAG_EN dinner and corridor: 'kaj si zakril vse ostale glasove prostorov in pustil samo glas?').
voice_iso.py keeps only the words, so a review copy held the voice and one even house bed: no steps, no chair pushed
back, no one sitting down, no room.

usage (from the ad folder; finish_wan.sh runs it at its end):
    python3 own_sound.py <clip_id>                       a spoken clip
    python3 own_sound.py <clip_id> --raw <raw.mp4>       a silent clip: its raw sound as it is (it holds no speech)
    [--gain <dB>]                                        instead of the computed level
    [--fresh]                                            the review copy was just made new (finish_wan.sh passes it)

A spoken clip: the Demucs no_vocals stem of tmp/iso/<clip>_src.wav (the clip's own sound that voice_iso.py kept; stems in
tmp/stems, made once), high-passed at 60 Hz and levelled so it keeps the raw clip's balance to the voice (the finished
voice's loudness minus the raw vocals stem's; read in the words alone when that stem holds much that is no word and the two
figures lie more than 3 dB apart) + 2 dB (tools.md, Room tone and footsteps, L526); a silent clip +2 dB. The
video model's steady hiss is taken out of it first (dehiss.py), its events stay. A stem that still carries the voice with its
room (less than 40 dB under the words and rising 15 dB or more with them) is laid only between the words, with a WARN own.
It is mixed under out/<clip>_review.mp4, or under clips/<clip>.mp4 when there is no review copy yet. The copy without
it stays as out/<clip>_review_bedonly.mp4 and a run without --fresh starts from it. clips/<clip>.mp4 stays voice only for the edit.
The integrated loudness can fall by about 2 LU once steps and chairs are in (the gate lets the louder non-speech blocks
in): judge the seconds with speech, which do not change; the script prints both."""
import os, re, shutil, subprocess, sys

def lufs(f):
    r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-i", f, "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[0-9.]+) LUFS", r)
    return float(m[-1]) if m else None

def words_gain(fin, raw):
    """how much the voice was raised, read only where the finished voice speaks (dB); None with too little speech to read"""
    import numpy as np
    from dehiss import read
    x, y = read(fin), read(raw); x = x.mean(1) if x.ndim == 2 else x; y = y.mean(1) if y.ndim == 2 else y
    n = min(len(x), len(y)); h = 960
    if n < h * 20: return None
    lev = lambda z: 10 * np.log10((z[:(n // h) * h].astype(float).reshape(-1, h) ** 2).mean(1) + 1e-12)
    ex, ey = lev(x), lev(y); sp = ex > np.percentile(ex, 92) - 18
    if sp.sum() < 10: return None
    m = lambda e: 10 * np.log10((10 ** (e[sp] / 10)).mean())
    return float(m(ex) - m(ey))

def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                                capture_output=True, text=True).stdout)

def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"):
        print(__doc__); raise SystemExit(1)
    c = a[0]
    raw = a[a.index("--raw") + 1] if "--raw" in a else None
    gain = float(a[a.index("--gain") + 1]) if "--gain" in a else None
    if raw:                                             # a silent clip: its own sound holds no speech
        has_audio = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", raw],
                                   capture_output=True, text=True).stdout.strip()
        if not has_audio:                               # generated with sound off (C20 S28: James's phone voice is laid in the edit)
            print(f"{c}: {raw} has no sound of its own (made with sound off): the review copy keeps the bed only"); return
        bg = raw
        if gain is None: gain = 2.0
    else:
        src = f"tmp/iso/{c}_src.wav"
        if not os.path.exists(src):
            print(f"WARN {c}: no {src} (voice_iso.py keeps it): the review copy stays without the clip's own sound"); return
        st = f"tmp/stems/htdemucs/{c}_src"
        if not (os.path.exists(f"{st}/no_vocals.wav") and os.path.getmtime(f"{st}/no_vocals.wav") >= os.path.getmtime(src)):
            try:
                subprocess.run([sys.executable, "-m", "demucs", "--two-stems", "vocals", "-n", "htdemucs", "-o", "tmp/stems", src],
                               check=True, capture_output=True)
            except Exception as e:
                print(f"WARN {c}: Demucs failed ({type(e).__name__}): the review copy stays without the clip's own sound"); return
        bg = f"{st}/no_vocals.wav"
        if gain is None:
            v_fin, v_raw = lufs(f"clips/{c}.mp4"), lufs(f"{st}/vocals.wav")
            gain = (v_fin - v_raw + 2.0) if (v_fin is not None and v_raw is not None) else 2.0
            # A clip with one short line in a long silence: the raw voice stem also holds what is no word (the murmur of the place, breaths),
            # all of it passes the loudness gate and pulls the stem's figure down, and the own sound came out louder than the raw balance
            # (C20_JACKET_EN S01, 2026-12-30: 1.2 s of speech in 13 s, the stem -28.6 LUFS but -24.5 dBFS in the words; +13.1 dB instead of
            # +9.4, a suitcase rolling past 11 dB under her line instead of 15). Only then the words decide.
            w = words_gain(f"clips/{c}.mp4", f"{st}/vocals.wav")
            if w is not None and gain - (w + 2.0) > 3.0:
                print(f"{c}: the raw voice stem holds more than the words (a murmur, breaths): the own sound of the review copy is levelled "
                      f"on the words, {w + 2.0:+.1f} dB instead of {gain:+.1f}")
                gain = w + 2.0
    # the model's hiss stays out: the isolation takes it off the voice, this layer brought it back between the lines (dehiss.py)
    import soundfile as sf
    from dehiss import dehiss, read
    os.makedirs("tmp", exist_ok=True); own = dehiss(read(bg)).astype("float32")
    # A voice that the model put into a room (a far speaker in a wide or a two-shot) is split by Demucs into the dry words and
    # the room; the room stays in this stem, follows every word and comes back as an echo under the clean voice. C20_OMA_DE S41
    # (2026-12-28, editor: 'glas ... ne zveni naravno in odmeva'): the stem lay 29 dB under the words and rose 39 dB with them,
    # in the ad's 39 other clips 47 to 72 dB under. Such a stem is laid only between the words: steps and rustling stay.
    vf = f"tmp/{c}_close.wav" if os.path.exists(f"tmp/{c}_close.wav") else f"clips/{c}.mp4"
    if not raw and os.path.exists(vf):
        import numpy as np
        v = read(vf).mean(1); o1 = own.mean(1) if own.ndim == 2 else own; n = min(len(v), len(o1)); h = 960      # 20 ms at 48 kHz
        lev = lambda x: 10 * np.log10((x[:(n // h) * h].astype(float).reshape(-1, h) ** 2).mean(1) + 1e-12)
        ev, eo = lev(v[:n]), lev(o1[:n]); loud = np.percentile(ev, 92); sp, pa = ev > loud - 18, ev < loud - 40
        if sp.sum() >= 10 and pa.sum() >= 5:
            inw, rise = float(eo[sp].mean() - ev[sp].mean() + gain), float(eo[sp].mean() - eo[pa].mean())
            if inw > -40 and rise >= 15:
                talk = np.convolve((ev > loud - 30).astype(float), np.ones(7), "same") > 0      # the words, 60 ms wider on each side
                g = np.repeat(1.0 - talk.astype(float), h); g = np.convolve(g, np.ones(1920) / 1920, "same")   # 40 ms fades
                own[:len(g)] *= (g[:, None] if own.ndim == 2 else g).astype("float32")
                print(f"WARN own     {c}: the clip's own sound carried the voice with its room, {inw:.0f} dB under the words and rising {rise:.0f} dB "
                      f"with them: an echo under the clean voice. It is laid only between the words now (own_sound.py)")
    sf.write(f"tmp/{c}_own.wav", own, 48000); bg = f"tmp/{c}_own.wav"
    rev, keep = f"out/{c}_review.mp4", f"out/{c}_review_bedonly.mp4"
    os.makedirs("out", exist_ok=True)
    if "--fresh" in a or not os.path.exists(keep):     # --fresh: finish_wan.sh has just made a new copy without it
        shutil.copy(rev if os.path.exists(rev) else f"clips/{c}.mp4", keep)
    D = dur(keep)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", keep, "-i", bg, "-filter_complex",
                    f"[1:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=60:poles=2,volume={gain:.2f}dB,apad,atrim=0:{D:.6f}[b];"
                    f"[0:a]aresample=48000,aformat=channel_layouts=stereo[v];[v][b]amix=inputs=2:normalize=0:duration=first,asetpts=N/SR/TB[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", rev], check=True)
    print(f"{rev}: the clip's own sound under the voice ({gain:+.1f} dB), {lufs(rev):.1f} LUFS integrated "
          f"(without it {lufs(keep):.1f}; the gate, not the voice, moves this figure)")

if __name__ == "__main__":
    main()
