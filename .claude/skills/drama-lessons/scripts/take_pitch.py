"""Median pitch of every line and every speaker in one ElevenLabs dialogue take (takes/<take>.json voice segments).
  python3 take_pitch.py <take_id> <first_line>        run in the ad folder, right after el_dialogue.py
Compare a speaker with the same speaker in the earlier takes: more than 20 percent apart is heard as another person
(C20: Maria 288 Hz in the cloakroom take, 215 Hz in the hall take). Re-record with plainer tags before using the take."""
import sys, json, subprocess, numpy as np, librosa, warnings
warnings.filterwarnings("ignore")
t, a = sys.argv[1], int(sys.argv[2]); L = json.load(open('lines.json')); d = json.load(open(f'takes/{t}.json'))
x = np.frombuffer(subprocess.run(["ffmpeg","-nostdin","-v","error","-i",f"takes/{t}.mp3","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout, np.float32)
by = {}
for s in d['voice_segments']:
    n = a + s['dialogue_input_index']; seg = x[int(s['start_time_seconds']*16000):int(s['end_time_seconds']*16000)]
    f0,_,_ = librosa.pyin(seg, fmin=80, fmax=500, sr=16000); f0 = f0[~np.isnan(f0)]
    by.setdefault(L[str(n)]['name'], []).append(f0); print(f"  line {n} {L[str(n)]['name']:7s} {np.median(f0) if len(f0) else 0:4.0f} Hz")
for k, v in by.items(): print(f"{t} {k}: median {np.median(np.concatenate(v)):.0f} Hz")
