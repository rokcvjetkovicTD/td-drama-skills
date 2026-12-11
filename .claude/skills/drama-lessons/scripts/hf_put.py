#!/usr/bin/env python3
"""Upload local files to Higgsfield presigned URLs without retyping them.

After a Higgsfield media_upload call, the presigned URLs are in the chat transcript. This script reads the
LAST media_upload result from the transcript (.jsonl) and PUTs each named local file to its URL.

  python3 hf_put.py <transcript.jsonl | saved tool-result .txt/.json> <upload filename>=<local path> [...]

A media_upload result with many files is too large for the chat and is saved to a tool-results file: pass that file.

Prints one line per file: filename, media_id, HTTP code. Never prints a URL. Then call media_confirm.
"""
import json, re, subprocess, sys

def find_uploads(path):
    last = None
    def walk(o):
        nonlocal last
        if isinstance(o, dict):
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
        elif isinstance(o, str) and '"upload_url"' in o:
            try:
                d = json.loads(o.strip())
                if isinstance(d, dict) and 'uploads' in d: last = d
            except Exception:
                pass
    try:                                    # a saved tool-result file: the whole file is the JSON result
        d = json.load(open(path, errors='ignore'))
        if isinstance(d, dict) and 'uploads' in d: return d
        if isinstance(d, list):
            for x in d:
                if isinstance(x, dict) and 'upload_url' in str(x.get('text', '')): return json.loads(x['text'])
    except Exception:
        pass
    for line in open(path, errors='ignore'):
        if 'upload_url' not in line: continue
        try: walk(json.loads(line))
        except Exception: pass
    return last

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    want = dict(a.split('=', 1) for a in sys.argv[2:])
    d = find_uploads(sys.argv[1])
    if not d: sys.exit('no media_upload result found in the transcript')
    seen = set()
    for u in d['uploads']:
        m = re.search(r'--data-binary @(\S+)', u.get('instructions', ''))
        name = m.group(1) if m else None
        if name not in want: continue
        r = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', '-X', 'PUT',
                            '-H', 'Content-Type: ' + u['content_type'], '--data-binary', '@' + want[name],
                            u['upload_url']], capture_output=True, text=True)
        seen.add(name)
        print(name, u['media_id'], u['content_type'], 'HTTP', r.stdout.strip())
    for n in want:
        if n not in seen: print('NOT FOUND in the last upload result:', n)

if __name__ == '__main__':
    main()
