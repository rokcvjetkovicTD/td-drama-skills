#!/usr/bin/env python3
"""The editor's recipe of a submitted film in layers (td_edit), as sent for C20_GIFTTAG_EN (539 s, 228 shots, 2026-12-29: accepted).
Four layers: the picture without captions and labels, with the voices as its own sound; music; effects; captions (.ass) and time labels.
Run in the ad folder, one step after the other:
  recipe_layers_example.py stems              tmp/recipe/voice.wav, effects.wav, music.wav from the final mix and the stems of each part
  recipe_layers_example.py files              the four files to send, AAC 256k (the picture's encode is made before: see PICTURE)
  recipe_layers_example.py recipe <ids.json>  tmp/recipe/recipe.json, with the Drive ids td_edit_file's uploads answered: {"film", "music", "effects"}
Why the stems are measured and not only added: the parts were levelled again after their stems were written, some with a gain of their own for the
music. The voice's and the effects' gain is read on the high end (second difference), where music hardly plays; the music is what is left of the
mix, so the three always add up to the mix exactly. Check: at most 0.05 of the voice found again in the music layer, second by second."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
FPS, SR, SPF = 24, 48000, 2000; R = "tmp/recipe"; os.makedirs(R, exist_ok=True); MIX = "tmp/final/mix.wav"      # the whole film's mix before the limiter
PICTURE = f"{R}/picture.mp4"  # ffmpeg -i tmp/final/graded.mp4 -an -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv (2 min, in the background)
PARTS = [("open5", 0, 4278), ("dinner", 4855, 1640), ("kitchen", 6495, 3677), ("call", 10172, 1121), ("ending", 11293, 1653)]   # stems tmp/_fin_<name>_voice.wav, _fx.wav; first frame, frames
MUSIC_ONLY = [("tmp/rc8_mirror_music.wav", 4278, 577)]                                       # a part whose music alone is on disk: voice and effects stay together
LABELS = [("THAT EVENING", 1903, 1952, .5, .5), ("WEEK 1", 3814, 3850, .194, .256), ("WEEK 3", 4017, 4050, .198, .256), ("WEEK 5", 4220, 4269, .198, .256), ("SIX WEEKS LATER", 4285, 4331, .5, .5), ("EIGHT WEEKS LATER", 10173, 10225, .5, .265)]   # text, frames, centre 0-1
def st(f, n): y = sf.read(f, dtype="float32", always_2d=True)[0]; y = np.repeat(y, 2, 1) if y.shape[1] == 1 else y; y = y[:n]; return np.vstack([y, np.zeros((n - len(y), 2), np.float32)])
def stems():
    M = sf.read(MIX, dtype="float32", always_2d=True)[0]; V, F, U = (np.zeros_like(M) for _ in range(3)); hf = lambda x: np.diff(x, n=2, axis=0); dot = lambda a, b: float(a.astype(np.float64) @ b.astype(np.float64))
    for n, a, k in PARTS:
        s = slice(a * SPF, (a + k) * SPF); m = M[s]; v, f = st(f"tmp/_fin_{n}_voice.wav", len(m)), st(f"tmp/_fin_{n}_fx.wav", len(m)); x, y, b = hf(v).ravel(), hf(f).ravel(), hf(m).ravel()
        g = np.linalg.lstsq(np.array([[dot(x, x), dot(x, y)], [dot(x, y), dot(y, y)]]), np.array([dot(x, b), dot(y, b)]), rcond=None)[0]; V[s], F[s] = g[0] * v, g[1] * f; U[s] = m - V[s] - F[s]; print(n, "voice %.2f dB, effects %.2f dB" % tuple(20 * np.log10(np.maximum(g, 1e-6))))
    for f, a, k in MUSIC_ONLY:
        s = slice(a * SPF, (a + k) * SPF); m = M[s]; y = st(f, len(m)); lo = lambda x: np.add.reduceat(x, np.arange(0, len(x), 64), axis=0).ravel(); g = dot(lo(y), lo(m)) / dot(lo(y), lo(y)); U[s] = g * y; V[s] = m - U[s]; print(f, "music %.2f dB" % (20 * np.log10(g)))
    print("sum against the mix, biggest difference:", float(np.abs(V + F + U - M).max())); [sf.write(f"{R}/{n}.wav", x, SR, subtype="FLOAT") for n, x in (("voice", V), ("effects", F), ("music", U))]
    v, u = hf(V.mean(1, keepdims=True)).ravel(), hf(U.mean(1, keepdims=True)).ravel(); q = sorted(((abs(dot(u[i:i + SR], v[i:i + SR]) / e), i // SR) for i in range(0, len(v) - SR, SR) if (e := dot(v[i:i + SR], v[i:i + SR])) > 1e-3), reverse=True); print("voice left in the music layer, worst seconds:", [(f"{t // 60}:{t % 60:02d}", round(x, 3)) for x, t in q[:5]])
def files():
    ff = lambda *a: subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *a], check=True)
    for n in ("music", "effects", "voice"): ff("-i", f"{R}/{n}.wav", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"{R}/{n}.m4a")
    ff("-i", PICTURE, "-i", f"{R}/voice.m4a", "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", f"{R}/picture_voices.mp4"); print("send with td_edit_file:", [f"{R}/{x}" for x in ("picture_voices.mp4", "music.m4a", "effects.m4a")])
def recipe(ids):
    ids = json.load(open(ids)); S = json.load(open("final/shots.json"))["shots"]; f = [round(float(s["from"]) * FPS) for s in S] + [round(float(S[-1]["to"]) * FPS)]; D = round(f[-1] / FPS, 3); assert f[0] == 0 and all(b > a for a, b in zip(f, f[1:])), "shot list has a gap"
    m = lambda i, k, n: {"id": i, "kind": k, "name": n, "duration": D, "drive": ids[i]}
    r = {"v": 1, "media": [m("film", "video", "picture_voices.mp4"), m("music", "audio", "music.m4a"), m("effects", "audio", "effects.m4a")], "shots": [{"media": "film", "in": round(a / FPS, 4), "out": round(b / FPS, 4)} for a, b in zip(f, f[1:])], "music": {"media": "music", "db": 0}, "sfx": [{"media": "effects", "t": 0, "db": 0}],
         "captions": {"name": "TV", "ass": open("tmp/final/all.ass", encoding="utf-8").read()}, "texts": [{"text": t, "t": round(a / FPS, 3), "d": round((b - a) / FPS, 3), "x": x, "y": y, "size": 40, "bg": "#121212", "color": "#FFFFFF", "font": "Inter Medium", "anim": "fade"} for t, a, b, x, y in LABELS]}
    json.dump(r, open(f"{R}/recipe.json", "w"), ensure_ascii=False); print(len(r["shots"]), "shots,", r["captions"]["ass"].count("\nDialogue:"), "captions,", len(LABELS), "labels,", os.path.getsize(f"{R}/recipe.json") // 1024, "KB (at most 256)")
if __name__ == "__main__": {"stems": stems, "files": files, "recipe": recipe}[sys.argv[1]](*sys.argv[2:])
