"""Pace pass on the first 100 s (editor 2026-12-10: "Da, naredi v12"): dead pauses out, tension pauses kept,
push-ins and punch-ins, S02 6 % faster. Works on the un-subtitled treatment files tmp/<clip>_TV.mp4 (same frames as
the finished clips), then burns the subtitles again with the team's subs.py, so zooms do not scale the subtitles.
Writes tmp/edl/<clip>_p.mp4, logs/<clip>_p_subs.log and tmp/edl/pace_map.json (kept frame ranges, for remapping
sound moments). Run from the ad folder. Every ffmpeg call has a timeout; no file gets exact digital silence.

A segment is [first frame, end frame (exclusive), zoom at start, zoom at end, focus x, focus y, frame where the zoom
stops growing (optional)]; zoom 1 = untouched. The focus point stays where it is on screen while the picture grows."""
import json, os, subprocess, sys, wave
import cv2, numpy as np

SR = 48000; W, H = 480, 854; S = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), 'drama-ad/scripts')
Z = lambda a, b, z0=1.0, z1=1.0, fx=0.5, fy=0.4, stop=None: [a, b, z0, z1, fx, fy, stop]
PLAN = {
 'S01': dict(lines=(1, 2), src_entry='S01_a', speed=1.0, segs=[
    Z(18, 72),                                   # Vanessa: 0.5 s before her line instead of 1.25 s
    Z(72, 141, 1.12, 1.12, 0.50, 0.40),          # Maria's close-up, tighter than in the hook
    Z(141, 175),                                 # Vanessa and Thomas after 'Raus aus meinem Haus.': 1.4 s of 2.2 s
    Z(204, 227)]),                               # Maria's tear (the dark frames 193-203 stay out)
 'S02': dict(lines=(3, 3), src_entry='S02', speed=1.06, segs=[
    Z(36, 77), Z(77, 120), Z(120, 205),          # the empty hall before she walks in is cut (1.5 s)
    Z(205, 265, 1.00, 1.10, 0.48, 0.40)]),       # her back at the stairs, listening: slow push-in
 'S03': dict(lines=(4, 7), src_entry='S03', speed=1.0, segs=[
    Z(3, 22), Z(50, 103), Z(103, 144), Z(163, 229), Z(229, 264), Z(270, 321), Z(321, 370), Z(370, 384)]),
 'S04': dict(lines=(8, 8), src_entry='S04', speed=1.0, segs=[
    Z(27, 41),                                   # Maria: 0.6 s
    Z(49, 165, 1.00, 1.08, 0.55, 0.30),          # Thomas, the insult: slow push-in
    Z(165, 175),                                 # Maria, while his last words still play
    Z(175, 218, 1.15, 1.15, 0.47, 0.32),         # punch-in on her face on the boom (7.29 s)
    Z(218, 286),
    Z(286, 347, 1.00, 1.06, 0.50, 0.42),         # the still wide shot: slow push-in
    Z(347, 408),
    Z(408, 467, 1.00, 1.08, 0.50, 0.42),         # Thomas's smirk before 'Und sie hat eine Taille.'
    Z(467, 499, 1.12, 1.12, 0.47, 0.30)]),       # Maria's tears: punch-in
 'S05': dict(lines=(9, 9), src_entry='S05', speed=1.0, segs=[
    Z(12, 26), Z(36, 82), Z(82, 151),
    Z(151, 226, 1.00, 1.04, 0.50, 0.28),         # Maria: slow push-in
    Z(242, 302, 1.10, 1.13, 0.50, 0.28),         # the pause before 'Also werden wir beide...' cut with a punch-in
    Z(302, 331)]),                               # Thomas 1.2 s; the wide shot after him is dropped
 'S06': dict(lines=(10, 13), src_entry='S06', speed=1.0, segs=[
    Z(20, 78), Z(78, 129), Z(139, 180), Z(180, 229),
    Z(245, 398, 1.00, 1.10, 0.58, 0.28, 384),    # Maria, '32 Jahre...': push-in that lands on 'gepasst.'
    Z(405, 474), Z(474, 540), Z(540, 569)]),     # Sabine's look 1.2 s; the last wide shot is dropped
}
if os.path.exists('tmp/pace_auto_plan.json'):                 # S07 to S31: planned by tmp/gen/pace_auto.py
    for k_, v_ in json.load(open('tmp/pace_auto_plan.json')).items(): PLAN[k_] = dict(v_, lines=tuple(v_['lines']))
AUDIO_ONLY = '--audio-only' in sys.argv        # new sound into the files that exist, the picture and the subtitles stay
only = [a for a in sys.argv[1:] if not a.startswith('--')] or list(PLAN)
run = lambda cmd, t=300, **k: subprocess.run(cmd, capture_output=True, text=True, timeout=t, **k)
pmap = json.load(open('tmp/edl/pace_map.json')) if os.path.exists('tmp/edl/pace_map.json') else {}

for cid in only:
    p = PLAN[cid]; src = f'tmp/{cid}_TV.mp4'
    cap = cv2.VideoCapture(src); frames = []
    while True:
        ok, f = cap.read()
        if not ok: break
        frames.append(f)
    cap.release(); assert frames[0].shape[:2] == (H, W), frames[0].shape
    x = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', src, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, timeout=120).stdout, np.float32).astype(np.float64)
    # how loud is what gets cut out (between the first and the last kept frame)? speech must not be in it
    h = int(0.05 * SR); env = np.array([np.sqrt(np.mean(x[i:i + h] ** 2) + 1e-12) for i in range(0, len(x) - h, h)]); ref = np.percentile(env, 95)
    kept = [(s[0], s[1]) for s in p['segs']]; worst = -99
    for (a0, a1), (b0, b1) in zip(kept, kept[1:]):
        if b0 > a1:
            e = env[int(a1 / 24 * 20):max(int(a1 / 24 * 20) + 1, int(b0 / 24 * 20))]; worst = max(worst, 20 * np.log10(e.max() / ref))
    out_f = []; out_a = []; FZ = int(round(p['freeze'] * 24)) if p.get('freeze') else None
    def fade_len(i0):                            # a loud edge (a breath, the tail of a sound) gets a soft 100 ms fade, a quiet one 8 ms
        lv = np.sqrt(np.mean(x[max(0, i0):i0 + h] ** 2) + 1e-12)
        return int((0.10 if lv > ref * 10 ** (-24 / 20) else 0.008) * SR)
    for si, (a, b, z0, z1, fx, fy, stop) in enumerate(p['segs']):
        n = b - a; stop_i = (stop - a) if stop else n - 1
        for i in range(0 if not AUDIO_ONLY else n, n):
            z = z0 + (z1 - z0) * min(1.0, i / max(1, stop_i))
            fr = frames[a + i]
            if FZ is not None and a + i >= FZ:        # the photo: a white flash on the shutter, then the picture stands still and creeps in
                kf = a + i - FZ; fr = frames[FZ]; z = 1.0 + 0.03 * kf / max(1, b - FZ); wv = [1.0, 0.7, 0.4, 0.15][kf] if kf < 4 else 0
                if wv: fr = cv2.addWeighted(fr, 1 - wv, np.full_like(fr, 255), wv, 0)
            if abs(z - 1) > 1e-4:
                M = np.float32([[z, 0, (1 - z) * fx * W], [0, z, (1 - z) * fy * H]])
                fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
            out_f.append(fr)
        seg = x[int(round(a / 24 * SR)):int(round(b / 24 * SR))].copy()
        if len(seg) < int(round(n / 24 * SR)): seg = np.concatenate([seg, np.zeros(int(round(n / 24 * SR)) - len(seg))])
        joined_before = si > 0 and p['segs'][si - 1][1] == a       # the shot simply continues from the segment before: no fade,
        joined_after = si < len(p['segs']) - 1 and p['segs'][si + 1][0] == b   # speech may run across this picture cut
        if not joined_before: k = min(fade_len(int(a / 24 * SR)), len(seg) // 3); seg[:k] *= np.linspace(0, 1, k)
        if not joined_after: k = min(fade_len(int(b / 24 * SR) - h), len(seg) // 3); seg[-k:] *= np.linspace(1, 0, k)
        out_a.append(seg)
    aud = np.concatenate(out_a)
    if AUDIO_ONLY: out_f = [None] * pmap[f'{cid}_p']['frames']
    elif p['speed'] != 1.0:
        m = int(len(out_f) / p['speed']); out_f = [out_f[min(len(out_f) - 1, int(round(j * p['speed'])))] for j in range(m)]
    if p['speed'] != 1.0:
        r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f64le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f"atempo={p['speed']}", '-f', 'f64le', '-'], input=aud.tobytes(), capture_output=True, timeout=120)
        aud = np.frombuffer(r.stdout, np.float64).copy()
    L = int(round(len(out_f) / 24 * SR)); aud = np.concatenate([aud, np.zeros(max(0, L - len(aud)))])[:L]
    aud = aud + np.random.default_rng(3).normal(0, 10 ** (-90 / 20), L)
    w = wave.open(f'tmp/{cid}_p_a.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(aud, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
    if AUDIO_ONLY:
        for f in (f'tmp/{cid}_p_TV.mp4', f'tmp/edl/{cid}_p.mp4'):
            r = run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f, '-i', f'tmp/{cid}_p_a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', f[:-4] + '_new.mp4'], 120)
            assert r.returncode == 0, r.stderr[-300:]; os.replace(f[:-4] + '_new.mp4', f)
        print(f"{cid}: sound rebuilt, {len(out_f)} frames, {L / SR:.2f} s", flush=True); continue
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-an', '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-bf', '0', '-pix_fmt', 'yuv420p', f'tmp/{cid}_p_v.mp4'], stdin=subprocess.PIPE)
    for fr in out_f: enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait(timeout=300)
    r = run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'tmp/{cid}_p_v.mp4', '-i', f'tmp/{cid}_p_a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', f'tmp/{cid}_p_TV.mp4'], 120)
    assert r.returncode == 0, r.stderr[-300:]
    a, b = p['lines']
    r = run(['python3', f'{S}/subs.py', f'tmp/{cid}_p_TV.mp4', str(a), str(b), f'tmp/edl/{cid}_p.mp4'], 900)
    open(f'logs/{cid}_p_subs.log', 'w').write(r.stdout + r.stderr)
    rows = [l.rstrip()[:110] for l in (r.stdout + r.stderr).splitlines() if l[:9].strip()[:1].isdigit() and '-' in l[:9]]
    pmap = json.load(open('tmp/edl/pace_map.json')) if os.path.exists('tmp/edl/pace_map.json') else {}      # read again: two builds may run side by side
    pmap[f'{cid}_p'] = dict(src=p['src_entry'], clip=cid, speed=p['speed'], segs=kept, frames=len(out_f))
    json.dump(pmap, open('tmp/edl/pace_map.json', 'w'), indent=1)
    was = (kept[-1][1] - kept[0][0]) / 24
    print(f"{cid}: {len(out_f)} frames = {len(out_f)/24:.2f} s | loudest cut-out part {worst:+.0f} dB against speech{'   <- CHECK: speech in a cut?' if worst > -14 else ''} | subs.py exit {r.returncode}, {len(rows)} subtitle rows | exists {os.path.exists(f'tmp/edl/{cid}_p.mp4')}", flush=True)
    for l in rows: print('     ' + l, flush=True)
