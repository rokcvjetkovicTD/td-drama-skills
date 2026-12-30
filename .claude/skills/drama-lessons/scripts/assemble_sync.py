"""TV-drama assembly: trims each clip, hard cuts on picture, continuous room tone per location
(J-cut: the next location's ambience fades in before the cut), short audio crossfades at every join,
spot sound effects on the action, final loudness -16 LUFS. usage: python3 assemble.py edl.json out.mp4
edl["rooms"][loc]: {"file", "db" (under the dialogue), optional "lead": seconds the place's sound leads the picture cut,
default 0.7; 0 starts it on the cut, as overrides.md O24 asks for a new place at the same time (C20, 2026-12-22)}."""
import json, sys, os, subprocess, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'drama-ad/scripts'))
from common import TMP
SR = 48000
edl = json.load(open(sys.argv[1])); out = sys.argv[2]
W, H = map(int, subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0',edl['clips'][0]['file']],capture_output=True,text=True).stdout.split(',')[:2])   # 480x854 drafts, 1080x1920 after finalizing
def load(f, a=0, d=None):
    # From the start of a file: no -ss. "-ss 0" makes ffmpeg seek, and in a file whose picture has no B-frames (a
    # lossless intermediate, a clip encoded another way) the seek lands after the sound's first packet: AAC then fills
    # its noise bands with other random numbers and the same clip comes out numerically different (C20_TRAKTOR_DE,
    # 2026-12-22: a rebuilt clip with a bit-identical sound stream changed the sound of the whole cut).
    cmd = ['ffmpeg','-v','error'] + (['-ss',str(a)] if a else []) + (['-t',str(d)] if d else []) + ['-i',f,'-vn','-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout, np.float32).astype(np.float64)
def frame_of(v):   # a time within 0.01 frame of a frame boundary is that frame: round(319/24, 6) = 13.291667 took frame 320
    x = v * 24; r = round(x)   # (C20 rough cut v1, 2026-12-22; tools.md, Edit lists); otherwise the next frame, as before
    return int(r) if abs(x - r) < 0.01 else math.ceil(x - 1e-6)
clips = edl['clips']; starts = []; t = 0.0
# FRAME-EXACT (project copy of the team's assemble.py): the team version trims the picture with -ss/-t and emits one
# frame more per entry than the sound is long, so the picture falls behind the sound by one frame per entry
# (0.57 s after 25 entries). Here each entry is a whole number of frames, the same source frames as before without the
# duplicate, and the sound is cut to exactly those frames.
for c in clips:
    nb = int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v:0','-show_entries','stream=nb_read_packets','-of','csv=p=0',c['file']],capture_output=True,text=True).stdout.strip().strip(','))
    c['k1'] = max(0, frame_of(c['in'])); c['k2'] = min(nb - 1, frame_of(c['out']))
    c['a_in'] = c['k1'] / 24; c['dur'] = (c['k2'] - c['k1'] + 1) / 24
    starts.append(t); t += c['dur']
total = t; N = int(total * SR) + SR
# 1 picture: trimmed clips, hard cuts. Every entry is encoded on its own, half the cores at a time, and kept in tmp/asm_parts under the MD5
#   of its picture and its frames: a new version of a cut encodes only the entries that changed (C20 rough cut v2, 2026-12-22: one pass over
#   33 entries took minutes for a cut in which one shot was new). The parts are joined without re-encoding: the same settings, no B-frames
#   and no colour tags (S01 had none, the rest had bt709: a mix changes the stream header at a join). Anything unequal falls back to one pass.
import hashlib
from concurrent.futures import ThreadPoolExecutor
PARTS = os.path.join(TMP, 'asm_parts'); os.makedirs(PARTS, exist_ok=True); V = os.path.join(TMP, 'asm_v.mp4')
ENC = ['-r', '24', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium']
def nfr(p): return int(subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v:0','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(',') or 0)
def header(p): return subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_data_hash','MD5','-show_entries','stream=extradata_hash','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip()
def part(ic):
    i, c = ic; n = c['k2'] - c['k1'] + 1
    md5 = subprocess.run(['ffmpeg','-nostdin','-v','error','-i',c['file'],'-map','0:v:0','-c','copy','-f','md5','-'],capture_output=True,text=True,check=True).stdout.strip()
    p = os.path.join(PARTS, hashlib.sha1(f"{md5}|{c['k1']}|{c['k2']}|{W}x{H}|crf17 bf0 untagged".encode()).hexdigest()[:20] + '.mp4')
    if os.path.exists(p) and nfr(p) == n: return p, 0
    q = p[:-4] + f'.{i}.new.mp4'
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',c['file'],'-an','-vf',f"trim=start_frame={c['k1']}:end_frame={c['k2'] + 1},setpts=PTS-STARTPTS,scale={W}:{H},setsar=1,format=yuv420p,"
                    "setparams=range=unspecified:color_primaries=unknown:color_trc=unknown:colorspace=unknown",*ENC,'-bf','0','-threads','2',q],check=True)
    os.replace(q, p); return p, 1
with ThreadPoolExecutor(max(1, (os.cpu_count() or 2) // 2)) as ex: made = list(ex.map(part, enumerate(clips)))
parts = [p for p, _ in made]; want = [c['k2'] - c['k1'] + 1 for c in clips]
if os.path.exists(V): os.remove(V)   # never take the picture of an earlier run for this one
if [nfr(p) for p in parts] == want and len({header(p) for p in parts}) == 1:
    lst = os.path.join(TMP, 'asm_parts.txt'); open(lst, 'w').write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','concat','-safe','0','-i',lst,'-c','copy',V],check=True)
if not os.path.exists(V) or nfr(V) != sum(want) or len({header(p) for p in parts}) != 1:
    print('parts not equal: one pass'); fc = []; args = []
    for i, c in enumerate(clips):
        args += ['-i', c['file']]
        fc.append(f"[{i}:v]trim=start_frame={c['k1']}:end_frame={c['k2'] + 1},setpts=PTS-STARTPTS,scale={W}:{H},setsar=1,format=yuv420p[v{i}]")
    fc.append("".join(f"[v{i}]" for i in range(len(clips))) + f"concat=n={len(clips)}:v=1:a=0[v]")
    subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',';'.join(fc),'-map','[v]',*ENC,V],check=True)
print(f"picture: {sum(want)} frames, {sum(m for _, m in made)} of {len(clips)} entries encoded, the rest reused")
# 2 production sound: each clip's own audio, 40 ms crossfade at joins
dia = np.zeros(N); xf = int(0.04 * SR)
for c, s in zip(clips, starts):
    a = load(c['file'], c['a_in'], c['dur'] + 0.04); i0 = int(s * SR)
    f = np.ones(len(a)); f[:xf] = np.linspace(0, 1, xf); f[-xf:] = np.linspace(1, 0, xf)
    L = min(len(a), N - i0); dia[i0:i0 + L] += (a * f)[:L]
act = np.sqrt(np.mean(dia[np.abs(dia) > 0.05 * np.max(np.abs(dia))] ** 2))
# 3 room tone per location: continuous across clips of the same place, J-cut lead-in, short tail
fx = np.zeros(N); locs = []
for c, s in zip(clips, starts):
    if locs and locs[-1][0] == c['loc']: locs[-1][2] = s + c['dur']
    else: locs.append([c['loc'], s, s + c['dur']])
PRE, POST = 0.7, 0.4
for loc, a, b in locs:
    room = edl.get('rooms', {}).get(loc)
    if not room: continue      # a place without a room: an ad on the voice chain "raw", whose clips carry their own room (process.md 7)
    r = load(room['file']); r /= np.sqrt(np.mean(r ** 2)) + 1e-9
    lead = room.get('lead', PRE)   # optional: 0 starts a new place's sound on the picture cut (overrides.md O24)
    a0 = max(0, a - lead); b0 = min(total, b + POST); L = int((b0 - a0) * SR)
    bed = np.zeros(L); pos = 0; xr = min(int(1.0 * SR), len(r) // 2)   # a file of 1 s or less looped forever (C20, 2026-12-22)
    while pos < L:
        seg = r.copy(); n = min(len(seg), L - pos)
        if pos: k = min(xr, n); seg[:k] *= np.linspace(0, 1, k); bed[pos:pos + k] *= np.linspace(1, 0, k)
        bed[pos:pos + n] += seg[:n]; pos += len(seg) - xr
    env = np.ones(L); fi = int(lead * SR) if a > 0 else int(0.3 * SR); fo = int(POST * SR)
    env[:fi] = np.linspace(0, 1, fi); env[-fo:] = np.linspace(1, 0, fo)
    i0 = int(a0 * SR); fx[i0:i0 + L] += bed * env * act * 10 ** (room['db'] / 20)
# 4 spot effects on the action
for e in edl['spots']:
    s = load(e['file']); s /= np.sqrt(np.mean(s[np.abs(s) > 0.02 * np.max(np.abs(s))] ** 2)) + 1e-9
    t0 = starts[e['clip']] + e['t'] - clips[e['clip']]['a_in']
    if t0 < 0 or t0 > total: continue
    i0 = int(t0 * SR); L = min(len(s), N - i0); fx[i0:i0 + L] += s[:L] * act * 10 ** (e['db'] / 20)
# 5 beds (our addition): a low tension or mood bed under a stretch of entries, looped, faded in and out, and ducked
#   under the voices. edl["beds"]: {"file", "db" (under the dialogue, -28 to -32), "from": entry, "to": entry,
#   optional "t0"/"t1": seconds inside the from/to clip file, "duck": extra dB down while someone speaks (default 5)}
if edl.get('beds'):
    w = int(0.05 * SR); e = np.sqrt(np.convolve(dia ** 2, np.ones(w) / w, 'same'))
    speech = np.convolve((e > 0.25 * act).astype(float), np.ones(int(0.5 * SR)) / int(0.5 * SR), 'same')      # 0..1, half a second smooth
for bd in edl.get('beds', []):
    cf, ct = clips[bd['from']], clips[bd['to']]
    a0 = starts[bd['from']] + (bd['t0'] - cf['a_in'] if 't0' in bd else 0.0)
    b0 = starts[bd['to']] + (bd['t1'] - ct['a_in'] if 't1' in bd else ct['dur'])
    a0 = max(0.0, a0); b0 = min(total, b0); L = int((b0 - a0) * SR)
    if L <= SR: continue
    r = load(bd['file']); r /= np.sqrt(np.mean(r ** 2)) + 1e-9
    bed = np.zeros(L); pos = 0; xr = min(int(1.0 * SR), len(r) // 2)   # a file of 1 s or less looped forever (C20, 2026-12-22)
    while pos < L:
        seg = r.copy(); n = min(len(seg), L - pos)
        if pos: k = min(xr, n); seg[:k] *= np.linspace(0, 1, k); bed[pos:pos + k] *= np.linspace(1, 0, k)
        bed[pos:pos + n] += seg[:n]; pos += len(seg) - xr
    env = np.ones(L); fi = min(int(1.5 * SR), L // 3) if a0 > 0 else int(0.3 * SR); fo = min(int(2.0 * SR), L // 3)
    env[:fi] = np.linspace(0, 1, fi); env[-fo:] = np.linspace(1, 0, fo)
    i0 = int(a0 * SR); duck = 10 ** (-bd.get('duck', 5) * speech[i0:i0 + L] / 20)
    fx[i0:i0 + L] += bed * env * duck * act * 10 ** (bd['db'] / 20)
if os.environ.get('ASM_STEMS'):   # stems for the editor's recipe (td_edit): the clips' own sound and everything the edit added, on one scale
    from scipy.io import wavfile as _w
    for _n, _x in (('dia', dia), ('fx', fx)):
        _w.write(f"{os.environ['ASM_STEMS']}_{_n}.wav", SR, _x[:int(total * SR)].astype(np.float32))
mix = dia + fx; mix = mix[:int(total * SR)]; mix = mix / np.max(np.abs(mix)) * 0.8
# the last loudness step. loudnorm in one pass rides the level: it lifts every pause by 2 to 3 dB, and with it the air of the place (C20_NEIGHBOUR_EN
# rough cut v5, 2026-12-28: a bed laid 53 dB under at 1 to 4 kHz came out 50 under). With a clean voice chain ("restore", "clean") or
# edl["final"] = "gain" it is one fixed gain to -16 LUFS and a limiter for the peaks; edl["final"] = "loudnorm" keeps the old step.
try: chain = json.load(open('plan.json')).get('voice_chain')
except Exception: chain = None
last = 'loudnorm=I=-16:TP=-1.5:LRA=9'
if (edl.get('final') or ('gain' if chain in ('restore', 'clean') else 'loudnorm')) == 'gain':
    import re
    m = subprocess.run(['ffmpeg','-nostdin','-hide_banner','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-af','aformat=channel_layouts=stereo,ebur128=framelog=quiet','-f','null','-'],input=mix.tobytes(),capture_output=True).stderr.decode()
    gdb = -16 - float(re.findall(r'I:\s+(-?[0-9.]+) LUFS', m)[-1]); last = f'volume={gdb:.2f}dB,alimiter=limit=0.82:attack=3:release=60:level=false'
    print(f"last step: one gain of {gdb:+.1f} dB to -16 LUFS, loudest peak {20 * math.log10(0.8) + gdb:+.1f} dB before the limiter (-1.7)")
subprocess.run(['ffmpeg','-v','error','-y','-f','f64le','-ar',str(SR),'-ac','1','-i','-','-i',os.path.join(TMP, 'asm_v.mp4'),
  '-filter_complex',f'[0:a]{last},aformat=channel_layouts=stereo[a]','-map','1:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',out],input=mix.tobytes(),check=True)
json.dump([[c["file"], round(s_, 4), round(s_ + c["dur"], 4)] for c, s_ in zip(clips, starts)], open(os.path.join(TMP, "asm_starts.json"), "w"))
print("assembled", out, round(total, 2), "s;", " | ".join(f"{l} {a:.1f}-{b:.1f}" for l, a, b in locs))
