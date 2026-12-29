#!/usr/bin/env python3
"""What is in a sound, second by second: music, speech, laughter, a crowd, steps, silence. An ear for a session that cannot listen.

    python3 sound_tags.py <audio or video> [<from s> <to s>] [--win 3] [--hop 1] [--top 4]

Why: a level and a tempo say nothing about what sounds, and a session cannot listen. On C20_DANCE_EN (2026-12-28) the
brief said 'Everybody laughs'; the shot's note said 'the hall laughs' from the picture, the clip's own sound held a
snicker 28 dB under the voice, and the cut almost went to the editor without a laugh. One project note called a loud
stretch of the reference 'crowd laughter' and another 'the band', both from its level; the file laid as a hall laugh
was a chuckle at a restaurant table. Run this before a file is called music, a laugh, a room tone or clean, on every
stem a cut is built from, and on the cut's own stems (intercut.py writes tmp/<cut>_fx.wav and _music.wav) for every
sound the brief names.

How: the AudioSet tagger MIT/ast-finetuned-audioset-10-10-0.4593 (527 classes; 'pip install transformers', the model
comes from huggingface.co on the first run, 350 MB) on windows of 3 s every second. Each line gives the window's level
and its classes over 0.1; the last lines give the share of the seconds in which each group was heard:
  music     Music, an instrument, singing or a genre over 0.3
  speech    Speech, Conversation, Narration over 0.3
  laughter  Laughter and its kinds over 0.2
  crowd     Crowd, Chatter, Hubbub, Cheering, Applause over 0.2
A window under -55 dB is printed as near silence, whatever the tagger says about it (it names anything in silence).
The classes are a hint, not a measure of quality: a quiet tune under loud speech is often missed, so read a stem, not a mix."""
import os, subprocess, sys
import numpy as np

MODEL, REV = "MIT/ast-finetuned-audioset-10-10-0.4593", "f826b80d28226b62986cc218e5cec390b1096902"   # a fixed commit, never main
GROUPS = {"music": (.3, ("Music", "Musical instrument", "Singing", "Guitar", "Violin, fiddle", "Accordion", "Drum", "Piano", "Banjo", "Bass guitar", "Plucked string instrument",
                         "Bowed string instrument", "Folk music", "Country", "Pop music", "Dance music", "Rock music", "Bluegrass", "Music of Latin America", "Orchestra",
                         "Percussion", "Drum kit", "Acoustic guitar", "Electric guitar", "Strum", "Mandolin", "Harmonica", "Flute", "Soundtrack music", "Background music",
                         "Christmas music", "Happy music", "Independent music", "Traditional music", "Swing music", "Jazz", "Brass instrument", "Wind instrument, woodwind instrument")),
          "speech": (.3, ("Speech", "Conversation", "Narration, monologue", "Male speech, man speaking", "Female speech, woman speaking", "Child speech, kid speaking")),
          "laughter": (.2, ("Laughter", "Giggle", "Chuckle, chortle", "Belly laugh", "Snicker", "Baby laughter")),
          "crowd": (.2, ("Crowd", "Chatter", "Hubbub, speech noise, speech babble", "Cheering", "Applause", "Clapping", "Children shouting"))}

def load(path, a=None, b=None):
    cmd = ["ffmpeg", "-nostdin", "-v", "error"] + (["-ss", str(a)] if a is not None else []) + (["-t", str(b - a)] if b is not None else []) + ["-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32)

def tags(x, win=3.0, hop=1.0):
    """[(start s, level dB, {class: probability})] for a mono 16 kHz signal"""
    import torch
    from transformers import ASTFeatureExtractor, ASTForAudioClassification
    from transformers.utils import logging; logging.set_verbosity_error()
    fe = ASTFeatureExtractor.from_pretrained(MODEL, revision=REV); m = ASTForAudioClassification.from_pretrained(MODEL, revision=REV).eval(); lab = m.config.id2label
    n, h = int(win * 16000), int(hop * 16000); starts = list(range(0, max(1, len(x) - n + h), h)) or [0]; out = []
    for i in range(0, len(starts), 8):
        seg = [x[s:s + n] for s in starts[i:i + 8]]
        with torch.no_grad(): p = torch.sigmoid(m(**fe(seg, sampling_rate=16000, return_tensors="pt")).logits).numpy()
        for s, w, q in zip(starts[i:i + 8], seg, p):
            out.append((s / 16000, float(20 * np.log10(np.sqrt((w ** 2).mean()) + 1e-9)), {lab[k]: float(q[k]) for k in np.argsort(q)[::-1][:12]}))
    return out

def main():
    a, o, it = [], {}, iter(sys.argv[1:])
    for v in it:
        if v.startswith("--"): o[v[2:]] = float(next(it))
        else: a.append(v)
    if not a: sys.exit(__doc__)
    t0, t1 = (float(a[1]), float(a[2])) if len(a) > 2 else (None, None); x = load(a[0], t0, t1); win, hop, top = o.get("win", 3.0), o.get("hop", 1.0), int(o.get("top", 4))
    if len(x) < 8000: sys.exit(f"{a[0]}: no sound to read")
    rows = tags(x, win, hop); base = t0 or 0.0; heard = {g: 0 for g in GROUPS}; quiet = 0
    print(f"{a[0]}: {len(x) / 16000:.1f} s" + (f" from {t0:.1f} s" if t0 else "") + f", windows of {win:g} s")
    for s, lv, p in rows:
        if lv < -55: quiet += 1; print(f"  {base + s:6.1f} s  {lv:6.1f} dB  near silence"); continue
        for g, (thr, names) in GROUPS.items(): heard[g] += any(p.get(k, 0) >= thr for k in names)
        print(f"  {base + s:6.1f} s  {lv:6.1f} dB  " + ", ".join(f"{k} {v:.2f}" for k, v in list(p.items())[:top] if v >= .1))
    n = len(rows); print(f"{os.path.basename(a[0])}: " + ", ".join(f"{g} in {100 * v / n:.0f} percent" for g, v in heard.items()) + f", near silence in {100 * quiet / n:.0f} percent of {n} windows")

if __name__ == "__main__":
    main()
