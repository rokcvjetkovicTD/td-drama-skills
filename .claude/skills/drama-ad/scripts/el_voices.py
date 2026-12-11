"""ElevenLabs voice library search and audition.
  python3 el_voices.py search --gender female --age old --accent "" --text "warm tired"   (language = project language)
  python3 el_voices.py audition <voice_id> "<line with [tags] in the script language>" out.mp3
Pick native speakers of the script language; foreigners in the story get an accented voice speaking the script language."""
import json, sys, argparse, subprocess, urllib.parse
from common import el_key, LANG
def get(url):
    r = subprocess.run(['curl', '-s', '-H', 'xi-api-key: ' + el_key(), url], capture_output=True, text=True).stdout
    return json.loads(r)
if sys.argv[1] == 'search':
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--gender'); ap.add_argument('--age')
    ap.add_argument('--accent'); ap.add_argument('--text'); ap.add_argument('--language', default=LANG); ap.add_argument('--n', type=int, default=15)
    a = ap.parse_args()
    q = {'page_size': a.n, 'language': a.language}
    for k in ('gender', 'age', 'accent'):
        if getattr(a, k): q[k] = getattr(a, k)
    if a.text: q['search'] = a.text
    d = get('https://api.elevenlabs.io/v1/shared-voices?' + urllib.parse.urlencode(q))
    for v in d.get('voices', []):
        print(f"{v.get('voice_id')}  {v.get('name')[:28]:28s} {v.get('gender','')}/{v.get('age','')}/{v.get('accent','')}/{v.get('language','')}  "
              f"uses:{v.get('cloned_by_count', 0)}  {str(v.get('description',''))[:70]}")
    if not d.get('voices'): print("no voices found:", str(d)[:300])
elif sys.argv[1] == 'audition':
    vid, text, out = sys.argv[2], sys.argv[3], sys.argv[4]
    code = subprocess.run(['curl', '-s', '-o', out, '-w', '%{http_code}', '-H', 'xi-api-key: ' + el_key(), '-H', 'Content-Type: application/json',
        '-d', json.dumps({"text": text, "model_id": "eleven_v3", "language_code": LANG}),
        f'https://api.elevenlabs.io/v1/text-to-speech/{vid}?output_format=mp3_44100_128'], capture_output=True, text=True).stdout
    print(out, code)
