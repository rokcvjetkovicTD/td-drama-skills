"""Is each character's voice the same from clip to clip? voice_check.py compares a clip with its own scene audio, so it
cannot see a take in which a character performs far higher or lower than in the other takes (C20: Maria at 288 Hz in the
cloakroom take, 215 Hz in the hall take; the editor heard two different women).
  python3 voice_continuity.py [edl.json]        run in the ad folder, after finish_clip.sh on every clip
Per clip of the cut list and per speaker (rows of logs/<clip>_subs.log): median pitch of their speech. A speaker whose
clip median is more than 20 percent from their own median over all clips is printed as CHECK: listen to both clips side by
side, and re-record that take with calmer or stronger tags before the clip is made again; a finished clip is repaired
as R27 says, never by laying a take over its mouths."""
import json, os, re, subprocess, sys, warnings
import numpy as np
warnings.filterwarnings("ignore")
import librosa
edl = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "edl.json")); SR = 16000; T = {}
for c in edl["clips"]:
    f = c["file"]; cid = os.path.splitext(os.path.basename(f))[0]; log = f"logs/{cid}_subs.log"
    if not os.path.exists(log): continue
    x = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", f, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
    sp = {}
    for r in open(log, encoding="utf-8"):
        m = re.match(r"\s*([\d.]+)-\s*([\d.]+)\s+(\S+)\s", r)
        if m: sp.setdefault(m.group(3), []).append(x[int(float(m.group(1)) * SR):int(float(m.group(2)) * SR)])
    for who, segs in sp.items():
        f0, _, _ = librosa.pyin(np.concatenate(segs), fmin=65, fmax=500, sr=SR); f0 = f0[~np.isnan(f0)]
        if len(f0) > 20: T.setdefault(who, {})[cid] = float(np.median(f0))
bad = 0
for who, d in T.items():
    med = float(np.median(list(d.values()))); row = []
    for cid, v in d.items():
        off = (v / med - 1) * 100; flag = " CHECK" if abs(off) > 20 else ""; bad += bool(flag); row.append(f"{cid} {v:.0f} Hz ({off:+.0f}%){flag}")
    print(f"{who:8s} median {med:4.0f} Hz | " + " | ".join(row))
print("VOICE CONTINUITY OK (every speaker within 20 percent of their own median in every clip)" if not bad else f"VOICE CONTINUITY: {bad} clip(s) to listen to")
