"""Lay the three ElevenLabs music tracks under the cut (run from the ad folder):
    music_mix_v14.py <base video without the tension bed> <out video>
- each track is set to the same loudness with ONE gain (no dynamic levelling: the quiet parts stay quiet), put at its
  start in the cut (music/plan.json) and crossfaded 1.5 s into the next;
- the bed sits BED dB under the dialogue level, shaped by music_cues.json with 1.5 s ramps (no steps);
- under speech the music ducks by up to DUCK dB (fast down, slow up), keyed by the cut's own sound;
- the result is brought back to -16 LUFS with one gain and checked for true peak. The picture is copied."""
import json, subprocess, sys, wave
import numpy as np

SR = 48000; BED = -9.0; DUCK = 8.0      # first mix at -16 left the music 21 to 39 dB under the dialogue: mostly inaudible
base, out = sys.argv[1], sys.argv[2]
def load(f, ch=2):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f, '-vn', '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, timeout=300).stdout
    return np.frombuffer(r, np.float32).astype(np.float64).reshape(-1, ch)
def lufs(x):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'info', '-f', 'f64le', '-ar', str(SR), '-ac', str(x.shape[1]), '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=x.tobytes(), capture_output=True, timeout=600).stderr.decode(errors='ignore')
    tail = r[r.rfind('Integrated loudness'):]
    I = float(tail.split('I:')[1].split('LUFS')[0]); pk = float(tail.split('Peak:')[1].split('dBFS')[0])
    return I, pk
d = load(base); N = len(d); dur = N / SR
plan = json.load(open('music/plan.json')); cues = json.load(open('music_cues.json'))['cues']
keys = sorted(plan, key=lambda k: plan[k]['start']); mus = np.zeros((N, 2)); xf = int(1.5 * SR)
for i, k in enumerate(keys):
    x = load(f'music/{k}.mp3'); I, _ = lufs(x); x *= 10 ** ((-18.0 - I) / 20)
    s = int(plan[k]['start'] * SR); e = int(plan[keys[i + 1]]['start'] * SR) + xf if i + 1 < len(keys) else N
    seg = x[:max(0, e - s)].copy(); L = len(seg)
    if i > 0: k_ = min(xf, L); seg[:k_] *= np.linspace(0, 1, k_)[:, None]
    k_ = min(xf, L); seg[-k_:] *= np.linspace(1, 0, k_)[:, None]                # into the next track, or the end of the ad
    mus[s:s + L] += seg[:N - s]
    print(f"{k}: {len(x)/SR:.1f} s generated, {I:.1f} LUFS, placed {s/SR:.1f}-{(s+L)/SR:.1f} s" + ('' if len(x) >= e - s - xf else f"   <- SHORT by {(e - s - len(x))/SR:.1f} s: silence before the next track"))
# cue envelope with ramps
env = np.zeros(N); t = np.arange(N) / SR
for c in cues: env[(t >= c['start']) & (t < c['end'])] = c['db']
w = int(1.5 * SR); env = np.convolve(np.pad(env, (w // 2, w - w // 2 - 1), mode='edge'), np.ones(w) / w, 'valid')
# ducking keyed by the cut's own sound (speech): fast down, slow up
mono = d.mean(axis=1); h = int(0.02 * SR); lv = np.sqrt(np.convolve(mono ** 2, np.ones(h) / h, 'same'))
act = np.sqrt(np.mean(lv[lv > 0.25 * np.percentile(lv, 95)] ** 2)); key = np.clip(lv / (0.35 * act), 0, 1)
g = np.zeros(N); a_up = 1 - np.exp(-1 / (0.03 * SR)); a_dn = 1 - np.exp(-1 / (0.45 * SR)); v = 0.0
ks = key[::48]                                               # 1 ms steps are plenty for an envelope
gs = np.zeros(len(ks)); au = 1 - np.exp(-1 / 30.0); ad = 1 - np.exp(-1 / 450.0)
for i, kv in enumerate(ks):
    v += (kv - v) * (au if kv > v else ad); gs[i] = v
g = np.interp(np.arange(N), np.arange(len(ks)) * 48, gs)
gain = 10 ** ((BED + env - DUCK * g) / 20) * (act / 10 ** (-18.0 / 20)) * 10 ** (0 / 20)      # BED dB under the dialogue level
m = mus * gain[:, None]
mix = d + m; I, pk = lufs(mix); mix *= 10 ** ((-16.0 - I) / 20); I2, pk2 = lufs(mix)
if pk2 > -1.0: mix *= 10 ** ((-1.0 - pk2) / 20); I2, pk2 = lufs(mix)
w_ = wave.open('tmp/v14_mix.wav', 'wb'); w_.setnchannels(2); w_.setsampwidth(2); w_.setframerate(SR); w_.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes()); w_.close()
r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', base, '-i', 'tmp/v14_mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], capture_output=True, text=True, timeout=600)
assert r.returncode == 0, r.stderr[-300:]
sp = g > 0.5; rel = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12) - 20 * np.log10(act)
print(f"music against the dialogue level: under speech {rel(m.mean(axis=1)[sp]):+.1f} dB, in pauses {rel(m.mean(axis=1)[~sp]):+.1f} dB | cut {I2:.1f} LUFS, peak {pk2:.1f} dBFS | {out}")
