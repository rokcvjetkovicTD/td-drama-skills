#!/usr/bin/env python3
"""EXAMPLE (C20_DANCE_EN, 2026-12-28; copy it into the ad folder and set the measured values): the sound of a new intro
that must sit in front of an unchanged body, made without ElevenLabs from the finished ad's own music. Run from the ad folder.
  sfx/music_xmas_dance.wav     the body's Christmas dance tune (the loud, speech-free 6 s of its music stem), a 12-beat loop
  sfx/music_first_dance.wav    the old intro's band, evened out without clipping (gain per 0.6 s window, capped by the local
                               peak), in four pieces placed so that the wordless gaps of the cut play the stretches the
                               finished ad itself plays loud, and the lifted stretches fall under speech
  sfx/hall_laugh_group.wav     'Everybody laughs' (the brief): the team library's rest_laugh.mp3 four times, staggered; the
                               tagger still reads it as a snicker of a few people (sound_tags.py): say so to the editor
  edit/intro3_v3m.json         the edit list with these layers: music 18 dB under the voice under the words, as measured in
                               the finished ad's own hall scenes, up in the wordless gaps; no swell under the laugh
Before it: the stems (python3 -I -m demucs), the evened stem and its beats (tools.md, Measuring a reference's sound)."""
import json, subprocess
import numpy as np, soundfile as sf, librosa
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)
SR = 48000; AT = 19.9; END = 52.6
E, _ = sf.read("tmp/music/old_even_full.wav"); beats = np.load("tmp/music/old_even_beats.npy"); nb = lambda t: float(beats[np.argmin(np.abs(beats - t))])
# piece = (cut second it starts, old-intro second = cut second + offset); the splices lie under spoken words
want = [(AT, -3.2), (27.0, -6.0), (38.8, +0.2), (49.2, -15.3)]
pieces = []; t = AT
for k, (t0, off) in enumerate(want):
    if k:                                                      # the splice on a beat of the piece before, the new piece on its own nearest beat
        ta = nb(t0 + pieces[-1][1]) - pieces[-1][1]; off = nb(ta + off) - ta; t0 = ta
    pieces.append((t0, off))
out = np.zeros((int((END - AT) * SR), 2)); X = int(.06 * SR)
for k, (t0, off) in enumerate(pieces):
    t1 = pieces[k + 1][0] if k + 1 < len(pieces) else END
    a = int((t0 + off) * SR) - (X if k else 0); b = int((t1 + off) * SR); seg = E[a:b].copy(); at = int((t0 - AT) * SR) - (X if k else 0)
    if k: seg[:X] *= np.sin(np.linspace(0, np.pi / 2, X))[:, None]; out[at:at + X] *= np.cos(np.linspace(0, np.pi / 2, X))[:, None]
    seg = seg[:len(out) - at]; out[at:at + len(seg)] += seg
    print(f"  piece {k + 1}: cut {t0:6.2f}-{t1:6.2f} s plays the old intro {t0 + off:6.2f}-{t1 + off:6.2f} s")
out *= 10 ** ((-20 - db(out.mean(axis=1))) / 20); sf.write("sfx/music_first_dance.wav", out.astype(np.float32), SR)
print(f"sfx/music_first_dance.wav: {len(out) / SR:.2f} s at {db(out.mean(axis=1)):.1f} dB, peak {np.abs(out).max():.2f}")

# the hall's laugh: three staggered copies of the library laugh, each a little higher or lower, spread left and right
x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", "sfx/hall_laugh.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32).astype(np.float64)
L = np.zeros((int(4.6 * SR), 2))
for rate, delay, g, pan in ((1.0, 0.0, 0, .5), (1.04, .11, -2, .2), (.95, .27, -3, .8), (1.08, .43, -5, .65)):
    y = librosa.resample(x, orig_sr=SR, target_sr=int(SR / rate)) * 10 ** (g / 20); a = int(delay * SR); y = y[:len(L) - a]
    L[a:a + len(y), 0] += y * np.cos(pan * np.pi / 2); L[a:a + len(y), 1] += y * np.sin(pan * np.pi / 2)
m = L.mean(axis=1); body = max(db(m[k:k + SR]) for k in range(0, len(m) - SR, SR // 4)); L *= 10 ** ((-20 - body) / 20)
sf.write("sfx/hall_laugh_group.wav", L.astype(np.float32), SR); print(f"sfx/hall_laugh_group.wav: {len(L) / SR:.1f} s, its loudest second at -20 dB (the library file lifted by {-20 - body:+.0f} dB), peak {np.abs(L).max():.2f}")

D = json.load(open("edit/intro3_v2m.json"))
D["_note"] = ("intro 3 of C20_DANCE_EN, cut 1 with music, sound version 3 (2026-12-28): the pictures of edit/intro3_v1.json. The brief orders the music ('The Christmas music stops, the band "
              "from the first dance starts') and the laugh ('Everybody laughs'). Music from the finished ad's own music (no ElevenLabs in this ad), 18 dB under the voice under the words as in "
              "the finished ad's own hall scenes, up in the wordless gaps, where only stretches play that the finished ad itself plays loud. The laugh is the team library's, three times staggered. "
              "Made by edit/build_intro3_sound.py; captions in the body's style by edit/finish_intro.py.")
for s in D["shots"]:
    if s.get("clip") == "S06b": s["own_db"] = 10; s["note"] = "Charlotte, the only one who does not laugh; the clip's own snicker 10 dB up under the laid laugh"
D["layers"] = [
 {"file": "sfx/music_xmas_dance.wav", "at": 0.0, "out": 20.4, "music": True, "env": [[0.0, -7], [0.4, -15], [16.8, -15], [17.3, -5], [19.67, -5], [20.4, -34]], "fade_in": .04, "fade_out": .1,
  "note": "the Christmas band: 18 dB under the voice under the words, up in the wordless push-in; it stops in the black card"},
 {"file": "sfx/music_first_dance.wav", "at": AT, "music": True, "env": [[19.9, -30], [20.6, -9], [21.0, -5], [22.9, -5], [23.25, -15], [28.2, -15], [28.5, -12], [29.2, -12], [29.5, -15], [44.4, -15], [44.9, -5],
  [47.7, -5], [48.3, -15], [49.8, -15], [50.3, -7], [52.42, -7]], "fade_in": .05, "fade_out": .03,
  "note": "the first dance's band starts in the black card; up after the card, in the cake-table shot and under her last look; no swell under the laugh"},
 {"file": "sfx/hall_laugh_group.wav", "at": 34.1, "env": [[34.1, -4], [36.0, -4], [36.25, -9], [38.2, -18]], "fade_in": .12, "fade_out": .5,
  "note": "'Everybody laughs' (the brief, shot 7): it breaks out on Sophie's last word and dies away under her next line"}]
json.dump(D, open("edit/intro3_v3m.json", "w"), ensure_ascii=False, indent=1); print("edit/intro3_v3m.json written")
