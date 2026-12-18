"""Music for C20_TAILLE with ElevenLabs Music (editor chose this source on 2026-12-10), three instrumental tracks whose
sections are as long as the parts of rough cut v13, so each mood changes on its scene. Nothing is generated without
'--go' (the price is asked first): without it the plans are only printed with their lengths and the list price.
usage (from the ad folder): mk_music.py [--go] [T1 T2 T3]
Writes music/T1.mp3, music/T2.mp3, music/T3.mp3 and music/plan.json (the plans and where each track starts in the cut)."""
import json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), 'drama-ad/scripts'))
from common import el_key

BASE = ["cinematic underscore for a TV drama", "felt piano", "warm string ensemble", "slow, around 70 BPM", "intimate, close recording", "instrumental"]
NEG = ["vocals", "singing", "choir", "lyrics", "drums", "percussion", "electronic beat", "guitar solo", "epic trailer hits"]
C = lambda name, sec, styles: {"text": f"[{name}]", "duration_ms": int(round(sec * 1000)), "positive_styles": BASE + styles, "negative_styles": NEG, "context_adherence": "high"}
TRACKS = {   # start in the cut (s), chunks
 'T1': (0.0, [
    C('Arrival', 19.4, ["minor key", "suspended, uneasy", "single held low string note", "sparse piano notes", "tension under the surface"]),
    C('Confrontation', 66.7, ["minor key", "dark and sparse", "low cello and double bass drone", "very few piano notes", "restrained, leaving room for dialogue"]),
    C('Lonely nights', 46.4, ["minor key", "melancholic solo piano melody", "soft sustained violins", "lonely, quiet"]),
    C('Trying everything', 65.4, ["minor key", "uneasy, slightly more motion", "repeating piano figure", "low strings", "restrained"]),
    C('Breaking point', 20.2, ["minor key", "almost silent", "one fragile piano phrase", "fading into stillness"])]),
 'T2': (218.1, [
    C('A friend arrives', 60.0, ["gentle and curious", "soft felt piano", "light warm pad", "neutral to hopeful", "very sparse, leaving room for dialogue"]),
    C('The explanation', 66.8, ["calm and steady", "soft piano pattern", "a first hint of hope", "light pizzicato strings", "very sparse, leaving room for dialogue"])]),
 'T3': (344.9, [
    C('First cup', 88.4, ["major key", "warm and hopeful", "piano with growing strings", "gentle forward motion", "morning light"]),
    C('The reveal and the party', 44.4, ["major key", "uplifting", "full warm strings", "a gentle swell", "proud and bright"]),
    C('Confession', 46.3, ["tender", "stripped back to solo piano", "one held string line", "quiet, vulnerable"]),
    C('Home', 58.4, ["major key", "warm resolution", "piano and strings rising to a soft climax", "a clear, gentle ending"])]),
}
go = '--go' in sys.argv; only = [a for a in sys.argv[1:] if not a.startswith('--')] or list(TRACKS)
os.makedirs('music', exist_ok=True); total = 0
for k in only:
    start, chunks = TRACKS[k]; sec = sum(c['duration_ms'] for c in chunks) / 1000; total += sec
    print(f"{k}: starts at {int(start//60)}:{start%60:04.1f} in the cut, {sec:.1f} s, list price {sec/60*0.15:.2f} USD | " + ' | '.join(f"{c['text']} {c['duration_ms']/1000:.0f}s" for c in chunks))
    if not go: continue
    body = {"composition_plan": {"chunks": chunks}, "model_id": "music_v2_5"}
    r = subprocess.run(['curl', '-s', '-o', f'music/{k}.mp3', '-w', '%{http_code}', '--max-time', '900', '-X', 'POST', 'https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192',
                        '-H', 'xi-api-key: ' + el_key(), '-H', 'Content-Type: application/json', '-d', json.dumps(body)], capture_output=True, text=True, timeout=960)
    print('   HTTP', r.stdout.strip(), '->', f'music/{k}.mp3', os.path.getsize(f'music/{k}.mp3') if os.path.exists(f'music/{k}.mp3') else 0, 'bytes', flush=True)
json.dump({k: {"start": v[0], "chunks": v[1]} for k, v in TRACKS.items()}, open('music/plan.json', 'w'), indent=1, ensure_ascii=False)
print(f"total {total:.1f} s = {total/60:.2f} min, list price {total/60*0.15:.2f} USD" + ('' if go else '   (nothing generated: add --go)'))
