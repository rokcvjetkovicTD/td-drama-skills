"""One ElevenLabs dialogue-mode take for one location (all its lines in one emotional performance).
  python3 el_dialogue.py <take_id> <first_line> <last_line>
Needs lines.json with 'spoken' filled and voices.json {"Sabine": "<voice_id>", ...}.
Writes takes/<take_id>.mp3 and takes/<take_id>.json. Model eleven_v3, default stability (the 'creative' setting dropped lines)."""
import json, os, sys, subprocess, base64
from common import PROJECT, lines, el_key, LANG
tid, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
L = lines(); V = json.load(open(os.path.join(PROJECT, 'voices.json')))
missing = [n for n in range(a, b + 1) if not L[n]['spoken']]
if missing: raise SystemExit(f"lines without 'spoken' text: {missing}")
body = {"model_id": "eleven_v3", "language_code": LANG,
        "inputs": [{"text": L[n]['spoken'], "voice_id": V[L[n]['name']]} for n in range(a, b + 1)]}
os.makedirs(os.path.join(PROJECT, 'takes'), exist_ok=True)
r = subprocess.run(['curl', '-s', '-H', 'xi-api-key: ' + el_key(), '-H', 'Content-Type: application/json', '-d', json.dumps(body),
                    'https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_128'], capture_output=True, text=True).stdout
d = json.loads(r)
if 'audio_base64' not in d: raise SystemExit("ElevenLabs error: " + r[:400])
open(os.path.join(PROJECT, 'takes', tid + '.mp3'), 'wb').write(base64.b64decode(d['audio_base64']))
json.dump({k: v for k, v in d.items() if k != 'audio_base64'}, open(os.path.join(PROJECT, 'takes', tid + '.json'), 'w'))
print("take written:", os.path.join(PROJECT, 'takes', tid + '.mp3'))
