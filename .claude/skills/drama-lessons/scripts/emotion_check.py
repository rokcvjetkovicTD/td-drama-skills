"""Emotion check of the dialogue before the clips are made (reference/craft.md section 5). Since 2026-12-28 an ad has no
takes (R14, R16, L640): the stretches without a hit are checked here and the delivery of each hit by preflight.py; the
tag checks below run only for an ad still made with takes. Run from the ad folder after parse_script.py:
    python3 emotion_check.py
Needs plan.json "hits": [line numbers] (every insult, betrayal, humiliation, rejection, shocking reveal, and the after
triumph). For each hit it shows the hit line's tags and the tags of the next line spoken by someone else (the answer of
the hurt character), and warns when the answer carries no audible pain, or when a hurt line has only flat tags."""
import json, re, sys

L = json.load(open("lines.json", encoding="utf-8"))
plan = json.load(open("plan.json", encoding="utf-8"))
hits = [int(h) for h in plan.get("hits", [])]
if not hits: sys.exit("plan.json has no \"hits\": mark every insult, betrayal, humiliation and shocking reveal first (craft.md section 5)")
PAIN = (r"break|tear|trembl|shak|sob|chok|crack|gasp|hurt|cry|crying|fighting|wound|stunned|shock|desperate|pleading|furious|anger|angry|bitter|devastat|laugh(ing)? through"
        r"|proud|glow|relieved|triumph|beaming|joy|radiant|breathless|elated")   # pain after a hurt, glow after a triumph
FLAT = r"^(quiet|quietly|controlled|flat|calm|dry|tired|neutral|soft|softer|steady|cold)(,\s*(quiet|quietly|controlled|flat|calm|dry|tired|neutral|soft|steady|cold|very quiet))*$"
tags = lambda n: re.findall(r"\[([^\]]+)\]", L[str(n)].get("spoken", "") or "")
warn = []
print("| Hit | Speaker | Hit tags | Answer | Answer tags |\n|---|---|---|---|---|")
keys = sorted(int(k) for k in L)
takes = any((v.get("spoken") or "").strip() for v in L.values())
if not takes: print("no takes in this ad (R16, L640): the tags are not checked; preflight.py checks how each hit is said")
for h in hits:
    if str(h) not in L: warn.append(f"WARN hit line {h} does not exist in lines.json"); continue
    who = L[str(h)].get("name", L[str(h)]["label"])
    ans = next((n for n in keys if n > h and L[str(n)].get("name", L[str(n)]["label"]) != who), None)
    at = tags(ans) if ans else []
    print(f"| {h} | {who} | {', '.join(tags(h)) or '-'} | {ans or '-'} {L[str(ans)].get('name', '') if ans else ''} | {', '.join(at) or '-'} |")
    if not takes: continue
    if not L[str(h)].get("spoken"): warn.append(f"WARN line {h}: no spoken text yet (write the tags first)")
    if ans:
        if not any(re.search(PAIN, t, re.I) for t in at):
            warn.append(f"WARN line {ans} ({L[str(ans)].get('name', '')}), the answer to hit {h}: no audible emotion in the tags; after a hurt add how it hurts ([hurt], [stunned], [shaky breath], [bitter]; a crying tag only at a tear peak), after a triumph a glow ([proud, glowing], [laughing through tears])")
        for t in at:
            if re.match(FLAT, t.strip(), re.I): warn.append(f"WARN line {ans}: the tag [{t}] alone flattens the reaction; give it the feeling under it ([quiet, hurt], [controlled, bitter])")
# tears as in real life (R15, R21, L490): crying tags only at plan.json "tear_peaks" (the peak line and its answer), a man almost never
CRY = r"cry|crying|sob|tear|voice breaking|breaking voice|choked|weep"
MALE = r"^(?:MAN|HUSBAND|EX-HUSBAND|FATHER|DAD|SON|BOYFRIEND|BROTHER|GRANDFATHER|GRANDPA|UNCLE|WAITER|BOSS)\b"
peaks = [int(p) for p in plan.get("tear_peaks", [])]
allowed = set(peaks)
for p in peaks:
    if str(p) in L:
        w_ = L[str(p)].get("name", L[str(p)]["label"])
        nxt = next((n for n in keys if n > p and L[str(n)].get("name", L[str(n)]["label"]) != w_), None)
        if nxt: allowed.add(nxt)
males = {n for n, c in (plan.get("characters") or {}).items() if isinstance(c, dict) and str(c.get("gender", "")).lower().startswith("m")}
for n in keys:
    crying = [t for t in tags(n) if re.search(CRY, t, re.I)]
    if not crying: continue
    who = L[str(n)].get("name", L[str(n)]["label"])
    if re.match(MALE, L[str(n)].get("label", "").upper()) or who in males:
        warn.append(f"WARN line {n} ({who}): a man's line with [{crying[0]}]; his hurt goes in the breath and the voice ([shaky breath], [bitter], [hurt]), R15")
    elif n not in allowed:
        warn.append(f"WARN line {n} ({who}): [{crying[0]}] outside plan.json \"tear_peaks\"" + ("" if peaks else " (mark the ad's one or two peaks there)") + "; [hurt], [shaky breath] or [stunned] carry it (R15, R21)")
# swings: a stretch over about 30 s without a hit loses viewers (craft.md 1); time estimated from words
wpm = plan.get("wpm", 130)   # German drama scripts about 130 spoken words per minute (process.md 1)
t, times = 0.0, {}
for n in keys:
    times[n] = t; t += len(re.findall(r"[\w'’-]+", L[str(n)]["text"])) / wpm * 60
marks = [0.0] + sorted(times[h] for h in hits if h in times) + [t]
for a_, b_ in zip(marks, marks[1:]):
    if b_ - a_ > 30:
        first = next((n for n in keys if times[n] >= a_), keys[0]); last = max((n for n in keys if times[n] < b_), default=keys[-1])
        warn.append(f"WARN lines {first} to {last}: about {b_ - a_:.0f} s without a hit; plan a visible swing there (a reaction CU, a reveal insert, a sting, a tighter cut), craft.md 1")
print("\n".join(warn) if warn else "")
print(f"EMOTION CHECK: {len(hits)} hit(s), " + (f"{len(warn)} WARNING(S): fix the tags before recording" if warn else "OK"))
