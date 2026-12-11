# Shot list of the final video for Command Center (td_upload_link), after C20_FUENFZIG's tmp/build_shots.py (lesson L207):
# every shot from 0 to the end without a gap; the first shot of each generation carries its prompt (at most 3000
# characters: head + storyboard), model, refs and settings. Run from the ad folder:  python3 tmp/gen/build_shots.py
import json, os, re, csv
TASK = 't_ocr8mcr'
e = json.load(open('edl.json')); starts = json.load(open('tmp/asm_starts.json')); pm = json.load(open('tmp/edl/pace_map.json'))
ent = []                                                    # (name, start, end, in point in the entry's own file)
for (f, s, z), c in zip(starts, e['clips']):
    assert os.path.basename(f) == os.path.basename(c['file']), (f, c['file'])
    ent.append((os.path.basename(f).replace('.mp4', ''), float(s), float(z), float(c['in'])))
TOTAL = round(ent[-1][2], 3)

def src_time(name, t):                                      # time in the entry's file -> time in the source clip
    if name in pm:
        m = pm[name]; seq = [k for a, b in m['segs'] for k in range(a, b)]
        return seq[min(int(round(t * 24) * float(m['speed'])), len(seq) - 1)] / 24
    return t

# the generation a shot comes from, by time in the SOURCE clip: (from, to, generation); the last row is the clip's own take
R = {'S01': [(0, 99, 'S01_t2')], 'S02': [(0, 99, 'S02_t1')], 'S03': [(0, 99, 'S03_t1')], 'S04': [(0, 99, 'S04_t1')], 'S05': [(0, 99, 'S05_t1')],
     'S06': [(0, 99, 'S06_t3')], 'S07': [(8.29, 16.38, 'S07i_t1'), (0, 99, 'S07_t1')], 'S08': [(0, 99, 'S08_t1')], 'S09': [(0, 99, 'S09_t1')],
     'S10': [(0, 99, 'S10_hf_t2')], 'S11': [(0, 99, 'S11_t2')], 'S12': [(5.0, 6.71, 'S12_E_hf_t1'), (6.71, 8.96, 'S12_B_hf_t1'), (0, 99, 'S12_t2')],
     'S13': [(0, 99, 'S13_t1')], 'S14': [(0, 99, 'S14_t1')], 'S15': [(0, 99, 'S15_hf_t1')], 'S16': [(7.21, 12.33, 'X1'), (0, 99, 'S16_hf_t1')],
     'S17': [(0, 99, 'S17_hf_t1')], 'S18': [(0, 99, 'S18_hf_t2')], 'S19': [(0, 99, 'S19_hf_t1')],
     'S20': [(0, 268 / 24, 'X20_t1'), (0, 99, 'S20')], 'S21': [(208 / 24, 286 / 24, 'X21_t2'), (0, 99, 'S21')], 'S22': [(0, 99, 'S22')],
     'S23': [(76 / 24, 168 / 24, 'X23_t1'), (0, 99, 'S23')], 'S24': [(0, 99, 'S24_t1')], 'S25': [(0, 99, 'S25_t1')], 'S26': [(0, 99, 'S26_t1')],
     'S27': [(0, 99, 'S27_t1')], 'S27b': [(0, 99, 'S27b_t1')], 'S28': [(0, 99, 'S28_t1')], 'S29': [(0, 99, 'S29_t1')], 'S30': [(0, 99, 'S30_t1')],
     'S31': [(0, 99, 'S31_t2')]}
cid = lambda name: re.match(r'S\d\d[a-z]?(?=_|$)', name).group(0) if not name.startswith('S27b') else 'S27b'
def gen_at(name, t):
    st = src_time(name, t)
    for a, b, g in R[cid(name)]:
        if a - 1e-6 <= st < b: return g
def gen_shot(name, s0, cin, a, z):                          # the generation most of a shot's frames come from
    from collections import Counter
    return Counter(gen_at(name, cin + (a - s0) + k / 24) for k in range(max(1, int(round((z - a) * 24))))).most_common(1)[0][0]

rows = {}
for fn in ('costs.csv', 'costs_higgsfield.csv'):
    for r in csv.DictReader(open(fn)): rows[r['clip']] = r
HF = set(r['clip'] for r in csv.DictReader(open('costs_higgsfield.csv')))
media = {v: k for k, v in json.load(open('tmp/hf/media.json')).items() if not k.startswith('_')}
hfreq = {}
for f in ('tmp/hf/requests_b6.json', 'tmp/hf/requests_b7.json', 'tmp/hf/requests_s10.json'):
    for q in json.load(open(f))['requests']: hfreq[str(q['index'])] = q['params']
refs_b7 = json.load(open('tmp/hf/refs_b7.json'))
HFKEY = {'S10_hf_t2': '10', 'S15_hf_t1': '15', 'S16_hf_t1': '16', 'S17_hf_t1': '17', 'S19_hf_t1': '19', 'S20': '20', 'S21': '21', 'S22': '22', 'S23': '23'}
HFFILE = {'S18_hf_t2': 'S18_hf.txt', 'S12_E_hf_t1': 'S12_E_hf.txt', 'S12_B_hf_t1': 'S12_B_hf.txt', 'X1': 'X1_hf.txt'}
stem = lambda p: os.path.basename(p).rsplit('.', 1)[0]

def raw_prompt(g):                                          # the text as it was sent, where we have it
    if g in HF:
        q = hfreq.get(HFKEY.get(g, ''))
        if q and q.get('prompt'): return q['prompt'].strip(), 'tmp/hf/requests (as sent)'
        f = HFFILE.get(g) or f"{g.split('_')[0]}_hf.txt"
        return (open('prompts/' + f).read().strip(), 'prompts/' + f) if os.path.exists('prompts/' + f) else (None, f)
    b = f'tmp/{g}.json'
    if os.path.exists(b):
        t = [x['text'] for x in json.load(open(b)).get('content', []) if x.get('type') == 'text']
        if t: return t[0].strip(), b
    return None, b
def short(s):
    if len(s) <= 3000: return s
    i = s.find('STORYBOARD'); head = s[:1100].rsplit('\n', 1)[0]
    if i < 0: return s[:2990] + ' […]'
    sb = s[i:]; room = 3000 - len(head) - 10
    return head + '\n[…]\n' + sb[:room - 6] + (' […]' if len(sb) > room - 6 else '')
REFS_NOTED = {'S18_hf_t2': ['Maria_mid_beige', 'Petra', 'L09_frame', 'coffee20_bag', 'L09_petra_angle', 'L09_maria_angle', 'scene audio (voice reference)'],
              'S12_E_hf_t1': ['L06_A'], 'S12_B_hf_t1': ['L08_A']}
def refs_of(g):
    if g in REFS_NOTED: return REFS_NOTED[g]
    if g in HF:
        q = hfreq.get(HFKEY.get(g, ''))
        if q:
            r = [stem(media[m['value']]) if m['value'] in media else None for m in q.get('medias', []) if m.get('role') == 'image_references']
            if r and all(r): return r[:10]
            k = g.split('_')[0]
            if k in refs_b7: return [stem(x) for x in refs_b7[k]][:10]
        return None
    b = f'tmp/{g}.json'
    if os.path.exists(b):
        c = json.load(open(b)).get('content', [])
        r = [stem(x['image_url']['url']) for x in c if x.get('type') == 'image_url']
        if any(x.get('type') == 'audio_url' for x in c): r.append('scene audio (voice reference)')
        return r[:10] or None
def meta(g):
    p, src = raw_prompt(g); r = rows.get(g, {})
    tool = 'Higgsfield' if g in HF else 'Comfy via Command Center'
    st = f"480p 9:16; {tool}; job {(r.get('request_id') or r.get('job_id') or '')[:8]}"
    if r.get('seconds'): st += f"; {r['seconds']} s"
    b = f'tmp/{g}.json'
    if g not in HF and os.path.exists(b):
        j = json.load(open(b)); st += f"; {j.get('duration')} s; sound {'on' if j.get('generate_audio') else 'off'}"
    if p and len(p) > 3000: st += f"; prompt shortened (head + storyboard) from {len(p)} chars, full text: {src}"
    m = {'model': 'seedance_2_5', 'settings': st[:200]}
    if p: m['prompt'] = short(p)
    rf = refs_of(g)
    if rf: m['refs'] = rf
    return m

# shot boundaries: the picture cuts of the final file + the entry starts + the places where the generation changes inside an entry
estart = [round(s, 4) for _, s, _, _ in ent[1:]]
gchange = []
for name, s, z, cin in ent:
    n = int(round((z - s) * 24)); prev = None
    for k in range(n):
        g = gen_at(name, cin + k / 24)
        if prev is not None and g != prev: gchange.append(round(s + k / 24, 4))
        prev = g
det = [round(float(x), 4) for x in open('tmp/final_cuts.txt') if x.strip()]
gchange = [min(det, key=lambda c: abs(c - g)) if min(abs(c - g) for c in det) <= 2 / 24 + 1e-6 else g for g in gchange]   # snap to the real cut
must = set(estart) | set(gchange)
cuts = sorted(set([round(float(x), 4) for x in open('tmp/final_cuts.txt') if x.strip()]) | must)
b = [0.0]
for c in cuts:
    near = min(must, key=lambda m: abs(m - c))
    if c not in must and abs(near - c) < 3 / 24: continue             # a detected cut one or two frames off a known one
    if c - b[-1] >= 3 / 24 - 1e-6 and TOTAL - c >= 3 / 24: b.append(c)
    elif c in must and len(b) > 1: b[-1] = c
b.append(TOTAL)
W = [(m.group(1), float(m.group(2)), float(m.group(3))) for m in re.finditer(r'(\S+?)\[([\d.]+)-([\d.]+)\]', open('tmp/v18_words.txt').read())]
shots = []; seen = set(); gens = []
for a, z in zip(b, b[1:]):
    mid = (a + z) / 2; name, s0, s1, cin = next((x for x in ent if x[1] <= mid < x[2]), ent[-1]); g = gen_shot(name, s0, cin, a, z)
    ws = ' '.join(w for w, w0, w1 in W if a - 0.05 <= (w0 + w1) / 2 < z)
    label = f"{cid(name)} ({g}{', Higgsfield' if g in HF else ''})" + (' hook' if 'hook' in name else '')
    sh = {'from': round(a, 3), 'to': round(z, 3), 'what': (label + ': ' + (ws if ws else 'no words'))[:200]}
    if g not in seen: sh.update(meta(g)); seen.add(g)
    shots.append(sh); gens.append(g)
flags = []
s28 = next(x for x in ent if x[0] == 'S28')
hit = [(w0, w1) for w, w0, w1 in W if s28[1] <= w0 < s28[2] and 'büro' in w.lower()]
if hit:
    flags.append({'from': round(max(s28[1], hit[0][0] - 1.2), 2), 'to': round(hit[0][1] + 0.2, 2),
                  'why': "Speech check: 'vor seinem Büro' is heard as 'vor einem Büro'. The editor knows and has not asked for a fix. A fix would be a rebuild of the s from Sabine's own sounds in this clip (no generation); a whole-sentence swap was rejected earlier (another voice)."})
args = {'task_id': TASK, 'kind': 'final', 'intro': 'I1', 'shots': shots, 'flags': flags}
json.dump({'tool': 'td_upload_link', 'args': args}, open('tmp/td_upload_final.json', 'w'), ensure_ascii=False)
print('shots', len(shots), 'from', shots[0]['from'], 'to', shots[-1]['to'], '| total', TOTAL, '| gaps', sum(1 for x, y in zip(shots, shots[1:]) if abs(x['to'] - y['from']) > 1e-6), '| shortest', round(min(x['to'] - x['from'] for x in shots), 3))
print('generations', len(seen), '| with prompt', sum(1 for x in shots if 'prompt' in x), '| without refs', [g for g, x in zip(gens, shots) if 'model' in x and 'refs' not in x], '| missing prompt', [g for g, x in zip(gens, shots) if 'model' in x and 'prompt' not in x])
print('longest prompt', max(len(x.get('prompt', '')) for x in shots), '| flags', [(f['from'], f['to']) for f in flags], '| payload bytes', os.path.getsize('tmp/td_upload_final.json'))
print('generation changes inside entries:', gchange)
for x in shots[:5] + [y for y in shots if 'X2' in y['what'] or 'S07i' in y['what'] or 'X1' in y['what'] or 'S12_' in y['what']][:14]: print(' ', x['from'], x['to'], x['what'][:110], '| prompt' if 'prompt' in x else '')
