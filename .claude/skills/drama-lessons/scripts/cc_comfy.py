#!/usr/bin/env python3
"""Drama bodies (spoken clips with the scene audio as reference) through Command Center's Comfy address.

Why: since 2026-12-09 every Comfy call goes through Command Center. The team's router.py on this Mac only wraps the
house comfy.py (silent clips, image references). The editor's own instructions (~/.claude/CLAUDE.md) say spoken clips
and lip sync go on: the Comfy Router API exactly as before, with
https://command-center.tasty-dose.com/api/aicc/comfy/<task>/ in place of https://api.comfy.org/ and the header
X-TD-Key from $TD_KEY (never a Comfy key). This script does only that; the request, polling and download are the
ones of the team's router of before 2026-12-09.

    TD_TASK=<task id> python3 cc_comfy.py estimate <batch.json> <ad folder>          free, nothing is sent
    TD_TASK=<task id> python3 cc_comfy.py run <batch.json> <ad folder> --approved    only after the editor's yes

batch.json: [{"model": "byteplus/dreamina-seedance-2-5-260628", "body": "tmp/S16_t2.json", "clip": "S16_t2"}]
A body may name local media as "@file:<path>"; it is sent as base64. Results land in raw/<clip>.mp4 (images in
images/), the job in costs.csv (estimated price; Command Center writes the exact cost on the task itself, so no
td_aicc_cost). Running the same batch again asks nothing twice: each clip keeps its request in tmp/<clip>.cc.json.
Never prints the key. 480p only; stops at the project budget unless --over-budget.
"""
import base64, csv, datetime as dt, json, mimetypes, os, re, shutil, subprocess, sys, time, uuid
import urllib.error, urllib.parse, urllib.request

CC = "https://command-center.tasty-dose.com/api/aicc/comfy"
ROUTER_CFG = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'comfy-router/config.json')
FIELDS = ["time", "clip", "model", "est_min_usd", "est_max_usd", "request_id", "status", "file", "note"]
PRICE_ID = {"byteplus/dreamina-seedance-2-5-260628": "seedance_2_5", "byteplus/seedream-5-5-261028": "seedream_5_5"}
# HappyWan (editor, 2026-12-14: video only on HappyWan): not in the team price list. Command Center's estimate gives 0.10 to 2.35 USD at
# 480P for 2 to 45 s (prime 0.136 to 3.196), i.e. about 0.052 (0.071) USD a second: replace with billed figures after the first job (L277).
OWN_PER_SECOND = {"wan/happywan": {"480p": (0.050, 0.0525)}, "wan/happywan-prime": {"480p": (0.068, 0.071)}}
RES_ORDER = ["360p", "480p", "540p", "720p", "1080p", "2k", "1440p", "4k"]


def base():
    task = os.environ.get("TD_TASK", "")
    if not re.fullmatch(r"t_[a-z0-9]+|free", task):
        sys.exit("TD_TASK is not set: put TD_TASK=<task id of the video> (or TD_TASK=free) in front of the command.")
    return f"{CC}/{task}/v2/models"


def tdkey():
    """{"X-TD-Key": key} on a Mac; {} in a claude.ai/code session, where the environment's network secret adds the key."""
    k = os.environ.get("TD_KEY", "")
    if k:
        return {"X-TD-Key": k}
    if os.environ.get("CLAUDE_CODE_REMOTE"):
        return {}
    sys.exit("TD_KEY is not set in this session: the editor adds it to ~/.zshenv (TD Editor Studio > AICC script > Nastavitev).")


def call(method, url, body=None, extra=None, tries=4):
    data = json.dumps(body).encode() if body is not None else None
    for a in range(tries + 7):
        req = urllib.request.Request(url, data=data, method=method, headers={
            **tdkey(), "Content-Type": "application/json", **(extra or {})})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return {k.lower(): v for k, v in r.headers.items()}, json.loads(r.read() or b"null")
        except urllib.error.HTTPError as e:
            txt = e.read().decode(errors="replace")
            if e.code in (429, 502, 503, 504) and a < tries + 6:      # limit or a short outage: same Idempotency-Key, no double billing
                time.sleep(float(e.headers.get("Retry-After", 15))); continue
            hint = {402: "No credits on Comfy. Stop and tell the editor.", 401: "Command Center did not accept the TD key.",
                    403: "No access (the editor's Comfy key in Command Center, or the video is not theirs).",
                    422: "Wrong request fields."}.get(e.code, "")
            raise SystemExit(f"HTTP {e.code} {hint}\n{txt[:1500]}")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if a < tries:
                time.sleep(2 ** a); continue
            raise SystemExit(f"Network error: {e}")


def load_body(path):
    body = json.load(open(path))
    def fix(o):
        if isinstance(o, str) and o.startswith("@file:"):
            p = os.path.expanduser(o[6:])
            mt = "audio/mpeg" if p.endswith(".mp3") else mimetypes.guess_type(p)[0] or "application/octet-stream"
            return f"data:{mt};base64," + base64.b64encode(open(p, "rb").read()).decode()
        if isinstance(o, dict): return {k: fix(v) for k, v in o.items()}
        if isinstance(o, list): return [fix(v) for v in o]
        return o
    body = fix(body)
    if len(json.dumps(body)) > 95 * 1024 * 1024:
        sys.exit("The request is over 95 MB: shrink the reference files.")
    return body


def check_resolution(body):
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("resolution", "rs") and isinstance(v, str) and v.lower() in RES_ORDER and RES_ORDER.index(v.lower()) > RES_ORDER.index("480p"):
                    sys.exit(f"Blocked: resolution {v} is above the team limit 480p.")
                walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
    walk(body)


def wan_params(body):
    """(duration, resolution in lower case) of a Wan or HappyWan body ({"input": ..., "parameters": ...}), else None."""
    par = body.get("parameters") if isinstance(body.get("input"), dict) else None
    return (par.get("duration"), str(par.get("resolution", "")).lower()) if par else None


def images(body):
    """the reference images of a still's body"""
    x = body.get("image") or []; return x if isinstance(x, list) else [x]


def price(model, body):
    wp = wan_params(body)
    if wp and model in OWN_PER_SECOND and wp[1] in OWN_PER_SECOND[model] and wp[0]:
        lo, hi = OWN_PER_SECOND[model][wp[1]]; return lo * wp[0], hi * wp[0]
    # Seedream 5.5 as billed (C20_NEIGHBOUR_EN, 82 stills, December 2026): 0.035 USD up to about 4.2 megapixels, 0.079 at 8.3 (3840x2160,
    # 2880x2880), and 0.008 for each reference image. The router's list knows one price for all of them; in between: both ends are shown.
    size = re.fullmatch(r"(\d+)x(\d+)", str(body.get("size", "")))
    if "seedream-5-5" in model and size:
        mp = int(size[1]) * int(size[2]) / 1e6; refs = 0.008 * len(images(body))
        return (0.035 if mp < 8 else 0.079) + refs, (0.035 if mp <= 4.3 else 0.079) + refs
    cfg = json.load(open(ROUTER_CFG)); p = cfg.get("prices_usd", {}).get(PRICE_ID.get(model, ""), {})
    if "duration" in body and body.get("resolution") in p:
        lo, hi = p[body["resolution"]]["per_second"]; return lo * body["duration"], hi * body["duration"]
    for v in p.values():
        if "per_image" in v: return tuple(v["per_image"])
    return None


def rows(project):
    p = os.path.join(project, "costs.csv")
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []


def ledger_add(project, **row):
    p = os.path.join(project, "costs.csv"); new = not os.path.exists(p)
    with open(p, "a", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        if new: w.writeheader()
        w.writerow({"time": dt.datetime.now().isoformat(timespec="seconds"), **row})


def set_status(project, rid, status, file=None, note=None):
    rs = rows(project)
    for r in rs:
        if r["request_id"] == rid:
            r["status"] = status
            if file is not None: r["file"] = file
            if note is not None: r["note"] = note
    with open(os.path.join(project, "costs.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(rs)


def spent(project):
    return sum(float(r["est_max_usd"] or 0) for r in rows(project) if r["status"] in ("done", "failed_billed", "submitted"))


def outputs(res):
    found = []
    def walk(o, k=""):
        if isinstance(o, str) and re.match(r"https?://", o) and k not in ("cancel_url", "status_url", "response_url") and not k.startswith("upstream_"):
            found.append(o)
        elif isinstance(o, dict):
            for kk, v in o.items(): walk(v, kk)
        elif isinstance(o, list):
            for v in o: walk(v, k)
    walk(res); return list(dict.fromkeys(found))


def cc_file_token(project):
    """The task token inside <project>/comfy-<TD_TASK>/comfy.py (router.py script puts it there), or ''."""
    p = os.path.join(project, f"comfy-{os.environ.get('TD_TASK', '')}", "comfy.py")
    if not os.path.exists(p):
        return ""
    m = re.search(r'^CC, TOKEN = "[^"]+", "([^"]+)"', open(p, encoding="utf-8").read(), re.M)
    return m.group(1) if m else ""


def run_job(model, body, project, clip, lo, hi):
    sp = os.path.join(project, "tmp", f"{clip}.cc.json")
    st = json.load(open(sp)) if os.path.exists(sp) else {"key": str(uuid.uuid4())}
    B = base(); t0 = time.time()
    if not st.get("id"):
        json.dump(st, open(sp, "w"))
        _, sub = call("POST", f"{B}/{model}/requests", body, {"Idempotency-Key": st["key"]})
        st["id"] = sub["request_id"]; json.dump(st, open(sp, "w"))
        ledger_add(project, clip=clip, model=model, est_min_usd=f"{lo:.4f}", est_max_usd=f"{hi:.4f}", request_id=st["id"], status="submitted", file="", note="via Command Center")
        print(f"[{clip}] submitted {st['id']}", flush=True)
    rid = st["id"]
    while True:
        h, s = call("GET", f"{B}/{model}/requests/{rid}/status")
        if s.get("error_type") or s.get("status") in ("FAILED", "CANCELLED", "ERROR"):
            set_status(project, rid, "failed", note=json.dumps(s)[:300]); os.remove(sp)
            return f"[{clip}] failed: {json.dumps(s)[:400]}"
        if s.get("status") == "COMPLETED": break
        time.sleep(float(h.get("retry-after", 5)))
    h, res = call("GET", f"{B}/{model}/requests/{rid}")          # through Command Center: this is when the cost is written
    urls = outputs(res)
    if not urls:
        return f"[{clip}] completed but no output link: {json.dumps(res)[:500]}"
    vids = [x for x in urls if os.path.splitext(urllib.parse.urlparse(x).path)[1].lower() in (".mp4", ".mov", ".webm")]
    u = (vids or urls)[0]; ext = os.path.splitext(urllib.parse.urlparse(u).path)[1] or ".mp4"   # a Wan result may also carry a last-frame image link
    dest = os.path.join(project, "raw" if ext in (".mp4", ".mov", ".webm") else "images", clip + ext)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        with urllib.request.urlopen(u, timeout=600) as r, open(dest + ".part", "wb") as f:
            shutil.copyfileobj(r, f)
    except (urllib.error.URLError, OSError):
        # a cloud session does not reach the provider's file host (volces.com): fetch it through Command Center, as the
        # house comfy.py does, with the task token of the comfy.py in this ad folder (never printed)
        tok = cc_file_token(project)
        if not tok:
            raise
        via = f"https://command-center.tasty-dose.com/api/td/comfy/file?t={urllib.parse.quote(tok)}&u={urllib.parse.quote(u, safe='')}"
        req = urllib.request.Request(via, headers=tdkey())
        with urllib.request.urlopen(req, timeout=600) as r, open(dest + ".part", "wb") as f:
            shutil.copyfileobj(r, f)
    # a download cut off mid-way (a restarted session, a dropped proxy connection) leaves a truncated file that looks
    # finished: decode it once and refuse it, so the job is not marked done and the same batch can fetch it again
    chk = subprocess.run(["ffmpeg", "-v", "error", "-i", dest + ".part", "-f", "null", "-"], capture_output=True, text=True)
    if chk.returncode != 0 or chk.stderr.strip():
        os.remove(dest + ".part")
        return f"[{clip}] download incomplete or broken, not marked done: run the same batch again (within 24 h): {chk.stderr.strip()[:200]}"
    os.replace(dest + ".part", dest)
    os.makedirs(os.path.join(project, "logs"), exist_ok=True)
    json.dump({"model": model, "request_id": rid, "result": res}, open(os.path.join(project, "logs", f"{clip}.result.json"), "w"), indent=1)
    cr = h.get("x-comfy-credits-used", "")
    set_status(project, rid, "done", os.path.relpath(dest, project), note=f"via Command Center; took {int(time.time() - t0)} s" + (f"; credits {cr}" if cr else ""))
    st["done"] = True; json.dump(st, open(sp, "w"))
    return f"[{clip}] ok {os.path.relpath(dest, project)}" + (f" credits {cr}" if cr else "")


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; flags = {x for x in sys.argv[1:] if x.startswith("--")}
    if len(a) != 3 or a[0] not in ("estimate", "run"):
        sys.exit(__doc__)
    cmd, batch, project = a[0], json.load(open(a[1])), os.path.abspath(a[2])
    os.chdir(project); base()
    # the task token inside comfy-<task>/comfy.py lasts 24 h and the result file is fetched with it: a batch that runs
    # past that hour ends in "401 Unauthorized" at the download, with the job already billed (C20_TRAKTOR_DE S04_t2)
    cp = os.path.join(project, f"comfy-{os.environ.get('TD_TASK', '')}", "comfy.py")
    if cmd == "run" and os.path.exists(cp):
        left = 24 - (time.time() - os.path.getmtime(cp)) / 3600
        if left < 2:
            sys.exit(f"The task's comfy.py is {24 - left:.1f} h old and its token lasts 24 h: get it again first (td_task, then router.py script "
                     f"<project> <link in comfy.script>), then run this batch. Nothing was sent.")
    jobs = []; total_lo = total_hi = 0.0
    for j in batch:
        body = load_body(j["body"]); check_resolution(body); pr = price(j["model"], body)
        if pr is None:
            sys.exit(f"{j['clip']}: no known price for {j['model']}: tell the editor and ask.")
        jobs.append((j["model"], body, j["clip"], pr[0], pr[1])); total_lo += pr[0]; total_hi += pr[1]
        wp = wan_params(body)
        if wp:
            media = body["input"].get("media", [])
            audio = sum(1 for m in media if m.get("type") == "reference_audio"); img = sum(1 for m in media if m.get("type") in ("reference_image", "first_frame", "last_frame"))
            res, dur, snd = wp[1], wp[0], body["parameters"].get("audio", True)
        else:
            audio = sum(1 for c in body.get("content", []) if c.get("type") == "audio_url"); img = sum(1 for c in body.get("content", []) if c.get("type") == "image_url")
            res, dur, snd = body.get("resolution", ""), body.get("duration", ""), body.get("generate_audio")
            if body.get("size"):      # a still
                print(f"{j['clip']:<22} {j['model']:<30} {body['size']}  refs {len(images(body))} img  ${pr[0]:.3f}" + (f" to ${pr[1]:.3f}" if pr[1] - pr[0] > 1e-6 else "")); continue
        print(f"{j['clip']:<12} {j['model']:<42} {res} {dur} s  refs {img} img + {audio} audio  sound {'on' if snd else 'off'}  ${pr[0]:.2f}-${pr[1]:.2f}")
    try: jb = json.load(open("plan.json", encoding="utf-8")).get("job_brief") or {}      # a drama ad's folder: the job brief of R51
    except (OSError, ValueError): jb = None
    if jb is not None and not (jb.get("job") and jb.get("answered")):
        print("WARN brief  plan.json \"job_brief\" " + ("has no answer yet" if jb.get("job") else "is missing") + ": brief the editor on what is under way before this generation and write the answer (R51, process.md 10, The job brief)")
    if not os.environ.get("TD_KEY") and not cc_file_token(project):     # a cloud session (the proxy adds the key) without a house script beside the batch: TD_TASK=free, or a task whose kit was never downloaded here
        print("WARN fetch  a cloud session without the task's house script in this folder: the result is fetched straight from the provider's storage host, which the cloud environment must allow "
              "(a free job has no house script at all). Say so with the price; if the download stops with the proxy's 403, the clip is made and paid: get the host allowed and run the same batch again (tools.md, cc_comfy.py)")
    so_far = spent(project); budget = json.load(open("project.json")).get("budget_per_project_usd", 50)
    print(f"Total: ${total_lo:.3f}-${total_hi:.3f} (at the 211 credits to the dollar of December 2026: {total_lo * 211:.2f}-{total_hi * 211:.2f} credits)\nProject so far: ${so_far:.2f} of ${budget}")
    if cmd == "estimate":
        return
    if "--approved" not in flags:
        sys.exit("Nothing sent: run needs --approved, and only after the editor's yes to this price.")
    if so_far + total_hi > budget and "--over-budget" not in flags:
        sys.exit(f"Budget stop: this would bring the project to ${so_far + total_hi:.2f} (budget ${budget}). Ask the editor.")
    tdkey()
    for model, body, clip, lo, hi in jobs:
        print(run_job(model, body, project, clip, lo, hi), flush=True)


if __name__ == "__main__":
    main()
