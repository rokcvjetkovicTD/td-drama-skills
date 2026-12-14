#!/usr/bin/env python3
"""HappyWan body from a clip's Seedance-style body (editor, 2026-12-14: video only on HappyWan, L281).

The prompt and body of a clip are still written as the team template says (prompts/<clip>.txt with @image1, @audio1;
tmp/<clip>_t<k>.json with the "content" list), so preflight.py and the lessons keep working. This script derives what
HappyWan takes: {"input": {"prompt", "media", "negative_prompt"?}, "parameters": {"resolution": "480P", "ratio": "9:16",
"duration", "audio", "watermark": false}}; reference images and reference audio keep their order, and the prompt names
them "Image N" and "Audio N" (counted per type), as the model's schema says.

    python3 wan_body.py tmp/S01_t1.json [--negative "<up to 500 characters>"] [--silent]    ->  tmp/S01_t1.wan.json

Limits checked here (schema of wan/happywan, read 2026-12-14): duration 2 to 45 s; at most 50 reference images;
reference audio 2 to 45 s each, 45 s in total, at most 10; a first or last frame cannot be mixed with references.
Run it from the ad folder; send the result with cc_comfy.py ({"model": "wan/happywan", "body": "tmp/S01_t1.wan.json"})."""
import json, re, subprocess, sys

argv = sys.argv[1:]; neg = ""
if "--negative" in argv:
    i = argv.index("--negative"); neg = argv[i + 1]; del argv[i:i + 2]
a = [x for x in argv if not x.startswith("--")]
if len(a) != 1: sys.exit(__doc__)
src = a[0]; b = json.load(open(src))
text = "\n".join(c["text"] for c in b["content"] if c["type"] == "text")
imgs = [c["image_url"]["url"] for c in b["content"] if c["type"] == "image_url"]
auds = [c["audio_url"]["url"] for c in b["content"] if c["type"] == "audio_url"]
dur = int(b["duration"])
if not 2 <= dur <= 45: sys.exit(f"duration {dur} s: HappyWan takes 2 to 45 s")
if len(imgs) > 50: sys.exit("more than 50 reference images")
if len(auds) > 10: sys.exit("more than 10 reference audio clips")
total = 0.0
for u in auds:
    p = u[6:] if u.startswith("@file:") else None
    if p:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout or 0)
        if not 2 <= d <= 45: sys.exit(f"{p}: {d:.1f} s; a HappyWan reference audio is 2 to 45 s long")
        total += d
if total > 45: sys.exit(f"reference audio {total:.1f} s in total; HappyWan takes at most 45 s")
for n in sorted({int(x) for x in re.findall(r"@image(\d+)", text)}):
    if n > len(imgs): sys.exit(f"the prompt names @image{n} but the body has {len(imgs)} image(s)")
text = re.sub(r"@image(\d+)", r"Image \1", text); text = re.sub(r"@audio(\d+)", r"Audio \1", text)
if "@" in text: sys.exit("a reference tag is left in the prompt: " + re.findall(r"\S*@\S*", text)[0])
if len(text) > 25000: sys.exit(f"prompt {len(text)} characters; HappyWan takes at most 25,000")
if len(neg) > 500: sys.exit("negative prompt over 500 characters")
out = {"input": {"prompt": text,
                 "media": [{"type": "reference_image", "url": u} for u in imgs] + [{"type": "reference_audio", "url": u} for u in auds]},
       "parameters": {"resolution": "480P", "ratio": "9:16", "duration": dur,
                      "audio": "--silent" not in sys.argv and bool(b.get("generate_audio", True)), "watermark": False}}
if neg: out["input"]["negative_prompt"] = neg
dst = re.sub(r"\.json$", ".wan.json", src)
json.dump(out, open(dst, "w"), ensure_ascii=False, indent=1)
print(f"{dst}: {dur} s, {len(imgs)} image(s), {len(auds)} audio, prompt {len(text)} characters" + (f", negative {len(neg)}" if neg else ""))
