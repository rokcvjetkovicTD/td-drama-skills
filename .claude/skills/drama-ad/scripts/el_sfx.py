"""ElevenLabs sound effect.  python3 el_sfx.py "<description>" <seconds 0.5-22> sfx/<name>.mp3 [prompt_influence 0.55]
Room tones: 22 s, described as calm ambience with 'no music, no clear words'. Spot effects: 1 to 3 s, one action, close."""
import json, sys, subprocess
from common import el_key
text, sec, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
pi = float(sys.argv[4]) if len(sys.argv) > 4 else 0.55
code = subprocess.run(['curl', '-s', '-o', out, '-w', '%{http_code}', '-H', 'xi-api-key: ' + el_key(), '-H', 'Content-Type: application/json',
    '-d', json.dumps({"text": text, "duration_seconds": sec, "prompt_influence": pi}), 'https://api.elevenlabs.io/v1/sound-generation'],
    capture_output=True, text=True).stdout
print(out, code)
