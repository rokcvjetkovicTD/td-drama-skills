#!/usr/bin/env python3
"""Music for one act with ElevenLabs Music, as the editor approved it (C20_GIFTTAG_EN kitchen-to-mirror v3a, editor
2026-12-21: 'Verzija A', after the benchmark analysis, reference/benchmark.md V1): ONE continuous theme for the act
(R31, L479): soft felt piano in broken chords over a warm string pad, one warm major key for the whole act, about
70 BPM, no drums, pulses or drones. The chunks only follow the picture's beats; the swells, the lift of a wordless
montage and the resolve are made in the mix (mix_act_stereo_example.py), not in the composition.
Copy into the ad folder, set T (the beats in the cut's seconds) and the chunk texts, run without --go for the plan and
the list price (0.15 USD a minute, asked before), then with --go (ELEVENLABS_API_KEY=dummy in the cloud).
Afterwards measure the key per 5 s (L511: a named minor key was ignored once) and the loudness per 5 s (the track
fades out by itself over its last 5 to 8 s)."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), "drama-ad/scripts"))
from common import el_key
NAME = "K2M_v3A"                       # music/<NAME>.mp3
BASE = ["intimate cinematic underscore for a British TV drama", "soft felt piano playing gentle broken chords",
        "warm sustained string pad underneath", "close, warm, soft recording", "instrumental",
        "one continuous piece that never stops", "slow, about 70 BPM"]
NEG = ["vocals", "singing", "choir", "lyrics", "drums", "percussion", "beat", "pulse", "heartbeat", "ticking",
       "drone", "riser", "sub bass", "synth", "trailer hits", "horror", "ominous", "suspense"]
C = lambda name, sec, styles, neg=(): {"text": f"[{name}]", "duration_ms": int(round(sec * 1000)), "positive_styles": BASE + styles,
                                        "negative_styles": NEG + list(neg), "context_adherence": "high"}
# the beats of the act in the cut (s): the gift seen, the decision, glare into the mornings, glare into the mirror, the end
T = [0.0, 30.167, 54.8, 77.083, 87.125, 116.5]
L = [round(b - a, 3) for a, b in zip(T, T[1:])]
CHUNKS = [C("The search and the memories", L[0], ["G major", "warm, tender, quietly sad, compassionate", "low intensity, soft and steady"], ["fade-out"]),
          C("The gift and the hurt", L[1], ["G major", "a little more feeling: the strings swell gently, then settle", "tender, compassionate"], ["fade-out"]),
          C("The decision and the first cup", L[2], ["G major", "the same theme becomes warmer and brighter", "high strings join with a simple gentle melody", "a hint of hope, gentle curiosity"], ["fade-out"]),
          C("Mornings", L[3], ["G major", "the theme grows fuller with gentle forward motion", "morning light, hopeful", "moderate intensity, still soft"], ["fade-out"]),
          C("The mirror", L[4], ["G major", "intimate again under her words, then a warm emotional swell in the last ten seconds", "relief and quiet joy", "resolves on a final held G major chord"])]
sec = sum(c["duration_ms"] for c in CHUNKS) / 1000
print(f"{NAME}: {sec:.1f} s, list price {sec / 60 * 0.15:.3f} USD | " + " | ".join(f"{c['text']} {c['duration_ms'] / 1000:.1f}s" for c in CHUNKS))
os.makedirs("music", exist_ok=True)
json.dump({"start": T[0], "bounds": T, "chunks": CHUNKS}, open(f"music/{NAME}_plan.json", "w"), indent=1, ensure_ascii=False)
if "--go" in sys.argv:
    out = f"music/{NAME}.mp3"; body = {"composition_plan": {"chunks": CHUNKS}, "model_id": "music_v2_5"}
    r = subprocess.run(["curl", "-s", "-o", out, "-w", "%{http_code}", "--max-time", "900", "-X", "POST", "https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192",
                        "-H", "xi-api-key: " + el_key(), "-H", "Content-Type: application/json", "-d", json.dumps(body)], capture_output=True, text=True, timeout=960)
    print("HTTP", r.stdout.strip(), "->", out, os.path.getsize(out) if os.path.exists(out) else 0, "bytes")
