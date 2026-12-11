"""Hook pick (standing step 3, reference/craft.md section 1): list every complete sentence of the script as a
possible opening, with its line, speaker, word count and position, and write hook.md with an empty Drama / Context /
Promise table to fill in. The words are never changed; this only helps choose which complete sentence opens the ad.
Run from the ad folder after parse_script.py:
    python3 hook_pick.py [--top 12]
Ranking (a starting point, the judgement is yours): sentences of 4 to 15 words first, then first-person sentences,
then the earlier ones; a brief hook line, if plan.json has "brief_hook", is always listed first."""
import json, os, re, sys

L = json.load(open("lines.json", encoding="utf-8"))
plan = json.load(open("plan.json", encoding="utf-8")) if os.path.exists("plan.json") else {}
top = int(sys.argv[sys.argv.index("--top") + 1]) if "--top" in sys.argv else 12
FIRST = r"\b(i|my|me|ich|mein|meine|meinen|meinem|meiner|mich|mir|ik|mijn|me|yo|mi|mis|ja|mój|moja|moje|én|az én|já|můj|moje|eu|meu|minha)\b"
total = len(L)
rows = []
for k in sorted(L, key=int):
    v = L[k]; text = v["text"]
    for s in re.split(r"(?<=[.!?…])\s+(?=[\"'„“A-ZÄÖÜÁÉÍÓÚŐŰČŠŽŁŚŻ0-9])", text):
        s = s.strip()
        if not s: continue
        w = len(re.findall(r"[\w'’-]+", s))
        score = (0 if 4 <= w <= 15 else 1 if w <= 20 else 2, 0 if re.search(FIRST, s.lower()) else 1, int(k))
        rows.append((score, int(k), v.get("name", v["label"]), w, s))
rows.sort()
bh = plan.get("brief_hook")
out = ["# Hook pick", "", "Fill Drama (a person, a conflict, something wrong now), Context (who, where, what) and Promise "
       "(a reason to stay) with x for the top candidates; pick the most of the three in the fewest words "
       "(craft.md section 1). Then write plan.json \"hook\": {\"clip\", \"line\", \"sentence\"}. "
       "Where the script implies a physical event (a glass knocked over, a door slammed, an invitation dropped), note it as a "
       "possible first frame and propose it to the editor in the stage 1 flags: an action the script does not show is never added "
       "without a yes (R5).", ""]
if bh: out += [f"Brief hook line: \"{bh}\"", ""]
out += ["| Line | Speaker | Words | Where | Sentence | Drama | Context | Promise | Physical peak the script implies (propose, R5) |", "|---|---|---|---|---|---|---|---|---|"]
for score, n, who, w, s in rows[:top]:
    pos = f"{100 * (n - 1) // max(total, 1)}%"
    flag = "" if w <= 15 else " (long)" if w <= 20 else " (reading task)"
    out.append(f"| {n} | {who} | {w}{flag} | {pos} | {s} | | | | |")
open("hook.md", "w", encoding="utf-8").write("\n".join(out) + "\n")
print("\n".join(out))
print(f"\n{len(rows)} sentences; top {min(top, len(rows))} written to hook.md")
