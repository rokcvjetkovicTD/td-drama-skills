#!/usr/bin/env python3
"""Comfy client for the team (stdlib only). Since 2026-12-09 every Comfy generation goes through Command Center with the
task's own comfy.py (Matija, #ai-content): never api.comfy.org, never a Comfy key or network secret.

  router.py setup                                   check ffmpeg, folders (no key needed)
  router.py settings [project_dir]                  show the settings in force
  router.py new <format> <name> [final_name]        create a project folder, print its path
                                                    final_name = the file name Command Center needs (ask the user)
  router.py script <project> <link>                 download the task's comfy.py (td_task -> "comfy") into
                                                    <project>/comfy-<task>/ and check its API line
  router.py models [project]                        the models comfy.py makes, with the prices we know
  router.py estimate <jobs.json> <project>          check the jobs and price them (free, nothing is sent)
  router.py batch <jobs.json> <project> --approved [--over-budget] [--unknown-price]
                                                    make them with comfy.py; run the same jobs.json again to collect
                                                    what an interrupted run left (nothing is paid twice)
  router.py approve <project> <shot> <take>         keep one take (e.g. S03 t2), delete the rejected ones
  router.py report <project>                        cost report (markdown + Slack text)

jobs.json: a list of comfy.py jobs ({"part", "model", "res", "seconds", "prompt", "refs", "out"}; see SKILL.md), or the
old router batch format ({"model", "body", "clip"}), which is converted. refs and out may be relative to the project.
Nothing is generated without --approved. The user must have said yes to the price first.
"""
import csv, datetime as dt, importlib.util, json, os, re, shutil, subprocess, sys, threading

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = "costs.csv"
LOCK = threading.Lock()
FIELDS = ["time", "clip", "model", "est_min_usd", "est_max_usd", "request_id", "status", "file", "note"]
GOOD_API = "https://command-center.tasty-dose.com/api/aicc/comfy/"
RES_ORDER = ["360p", "480p", "540p", "720p", "1080p", "2k", "1440p", "4k"]

# ---------- settings ----------
def settings(project=None):
    s = json.load(open(os.path.join(SKILL, "config.json")))
    root = os.path.expanduser(s["projects_root"])
    for f in [os.path.join(root, "settings.json")] + ([os.path.join(project, "project.json")] if project else []):
        if os.path.exists(f):
            s.update({k: v for k, v in json.load(open(f)).items() if k in s and k != "prices_usd"})
    s["projects_root"] = os.path.expanduser(s["projects_root"])
    return s

def meta(project):
    p = os.path.join(project, "project.json")
    return json.load(open(p)) if os.path.exists(p) else {}

# ---------- comfy.py ----------
def api_line(path):
    for line in open(path, encoding="utf-8"):
        if line.startswith("API"):
            return line.strip()
    return ""

def comfy_dir(project):
    """<project>/comfy-<task>/ holding the task's comfy.py."""
    task = meta(project).get("command_center_task")
    if task and os.path.isfile(os.path.join(project, f"comfy-{task}", "comfy.py")):
        return os.path.join(project, f"comfy-{task}")
    found = sorted(d for d in os.listdir(project) if d.startswith("comfy-") and os.path.isfile(os.path.join(project, d, "comfy.py")))
    if len(found) == 1:
        return os.path.join(project, found[0])
    sys.exit("No comfy.py for this project" + (" (more than one comfy-* folder)" if found else "") +
             ": call td_task for the video, take its \"comfy\" link and run: router.py script <project> <link>")

def load_comfy(project):
    d = comfy_dir(project); p = os.path.join(d, "comfy.py")
    line = api_line(p)
    if GOOD_API.rstrip("/") not in line:
        sys.exit(f"{p} does not go through Command Center ({line or 'no API line'}): get it again with td_task and router.py script.")
    spec = importlib.util.spec_from_file_location("comfy_task", p)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return d, mod

# ---------- jobs ----------
def abspath(project, p, sub=None):
    p = os.path.expanduser(p)
    if os.path.isabs(p):
        return p
    if os.path.exists(os.path.join(project, p)) or os.sep in p or not sub:
        return os.path.join(project, p)
    return os.path.join(project, sub, p)

def from_old(project, j, mod):
    """An old router batch entry ({"model", "body", "clip"}) as a comfy.py job."""
    by_router = {v[0]: k for k, v in mod.MODELS.items()}
    if j["model"] not in by_router:
        sys.exit(f"{j['clip']}: comfy.py does not make {j['model']}; it makes {', '.join(by_router)}")
    cid = by_router[j["model"]]; kind = mod.MODELS[cid][1]
    body = json.load(open(os.path.expanduser(j["body"])))
    file_of = lambda u: u[6:] if isinstance(u, str) and u.startswith("@file:") else sys.exit(
        f"{j['clip']}: a reference that is not a local file ({str(u)[:60]}): comfy.py takes local images only")
    if kind == "video":
        content = body.get("content") or []
        if any(c.get("type") in ("audio_url", "video_url") for c in content):
            sys.exit(f"{j['clip']}: it has an audio or video reference. comfy.py makes clips without sound from image "
                     "references only: a spoken, lip-synced clip cannot be made this way. Tell the editor.")
        prompt = " ".join(c.get("text", "") for c in content if c.get("type") == "text").strip()
        refs = [file_of(c["image_url"]["url"]) for c in content if c.get("type") == "image_url"]
        job = {"model": cid, "res": body.get("resolution", "480p"), "seconds": int(body.get("duration", 5)),
               "prompt": re.sub(r"@image(\d+)", r"reference image \1", prompt), "refs": refs,
               "out": os.path.join(project, "clips", j["clip"] + ".mp4")}
    else:
        size = str(body.get("size", ""))
        dims = [int(x) for x in re.findall(r"\d+", size)][:2]
        job = {"model": cid, "res": "2k" if dims and max(dims) > 1280 else "1k", "prompt": body.get("prompt", ""),
               "refs": [file_of(u) for u in body.get("image") or []], "out": os.path.join(project, "images", j["clip"] + ".png")}
    job["part"] = j.get("part") or ("body" if kind == "video" else "look:1")
    return job

def prepare(project, jobs_path, mod):
    jobs = json.load(open(jobs_path))
    if not isinstance(jobs, list):
        sys.exit("jobs.json is a list of jobs")
    out = []
    for j in jobs:
        if "body" in j and "clip" in j:
            j = from_old(project, j, mod)
        else:
            j = dict(j)
            if j.get("model") not in mod.MODELS:
                sys.exit(f"{j.get('out')}: model is one of {', '.join(mod.MODELS)}")
            kind = mod.MODELS[j["model"]][1]
            j["refs"] = [abspath(project, r, "refs") for r in j.get("refs") or []]
            j["out"] = abspath(project, j["out"], "clips" if kind == "video" else "images")
        os.makedirs(os.path.dirname(j["out"]), exist_ok=True)
        out.append(j)
    return out

def check_resolution(jobs, mod, s):
    cap = s["max_video_resolution"]
    for j in jobs:
        if mod.MODELS[j["model"]][1] == "video" and RES_ORDER.index(j["res"].lower()) > RES_ORDER.index(cap):
            sys.exit(f"Blocked: {os.path.basename(j['out'])} is {j['res']}, above the team limit {cap}.")

# ---------- prices ----------
def price(j, s):
    """(min, max) USD from the prices we know (config.json prices_usd), or None."""
    p = (s.get("prices_usd") or {}).get(j["model"], {}).get(j["res"])
    if not p:
        return None
    if "per_second" in p:
        return p["per_second"][0] * j["seconds"], p["per_second"][1] * j["seconds"]
    return p["per_image"][0], p["per_image"][1]

def priced(jobs, s):
    rows, lo, hi, unknown = [], 0.0, 0.0, 0
    for j in jobs:
        pr = price(j, s)
        if pr:
            lo += pr[0]; hi += pr[1]
        else:
            unknown += 1
        rows.append((j, pr))
    return rows, lo, hi, unknown

# ---------- ledger ----------
def ledger_rows(project):
    p = os.path.join(project, LEDGER)
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []

def ledger_add(project, **row):
    with LOCK:
        p = os.path.join(project, LEDGER); new = not os.path.exists(p)
        with open(p, "a", newline="") as f:
            w = csv.DictWriter(f, FIELDS)
            if new: w.writeheader()
            w.writerow({"time": dt.datetime.now().isoformat(timespec="seconds"), **row})

def spent(project):
    return sum(float(r["est_max_usd"] or 0) for r in ledger_rows(project) if r["status"] in ("done", "failed_billed", "submitted"))

def budget_gate(project, s, add_max, over):
    total = spent(project) + add_max
    if total > s["budget_per_project_usd"] and not over:
        sys.exit(f"Budget stop: this would bring the project to ${total:.2f} (budget ${s['budget_per_project_usd']}). "
                 f"Ask the user; rerun with --over-budget only after a clear yes.")

# ---------- commands ----------
def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    flags = {x for x in sys.argv[1:] if x.startswith("--")}
    if not a: sys.exit(__doc__)
    cmd = a[0]
    if cmd == "setup":
        s = settings(); ok = True
        for t in ("ffmpeg", "ffprobe", "curl"):
            print(("OK   " if shutil.which(t) else "FAIL ") + t + ("" if shutil.which(t) else " missing")); ok &= bool(shutil.which(t))
        print("OK   no Comfy key needed: generations go through Command Center with the task's comfy.py")
        if os.environ.get("COMFY_API_KEY"):
            print("NOTE COMFY_API_KEY is still set but is no longer used: remove it from ~/.claude/settings.json")
        os.makedirs(s["projects_root"], exist_ok=True); print("OK   projects folder", s["projects_root"])
        print("SETUP PASS" if ok else "SETUP FAIL")
    elif cmd == "settings":
        print(json.dumps(settings(a[1] if len(a) > 1 else None), indent=1))
    elif cmd == "new":
        s = settings(); fmt, name = a[1], a[2]
        slug = re.sub(r"[^A-Za-z0-9_-]+", "-", name).strip("-")
        p = os.path.join(s["projects_root"], fmt, f"{dt.date.today():%Y-%m-%d}_{slug}")
        cc = a[3] if len(a) > 3 else ""
        for d in ("clips", "images", "audio", "refs", "final", "logs", "tmp"): os.makedirs(os.path.join(p, d), exist_ok=True)
        if not os.path.exists(os.path.join(p, "project.json")):
            json.dump({"format": fmt, "name": name, "final_name": cc, "created": dt.datetime.now().isoformat(timespec="seconds"),
                       "budget_per_project_usd": s["budget_per_project_usd"]}, open(os.path.join(p, "project.json"), "w"), indent=1)
        print(p)
    elif cmd == "script":
        project, link = a[1], a[2]
        if "api.comfy.org" in link:
            sys.exit("That link goes to api.comfy.org: take the \"comfy\" link from td_task.")
        m = meta(project)
        tmp = os.path.join(project, "tmp", "comfy.py.download"); os.makedirs(os.path.dirname(tmp), exist_ok=True)
        r = subprocess.run(["curl", "-sSL", "--fail", "-o", tmp, link], capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"Download failed: {r.stderr.strip()[:300]}")
        line = api_line(tmp)
        if GOOD_API.rstrip("/") not in line:
            os.remove(tmp)
            sys.exit(f"The script's API line is not Command Center's ({line or 'none'}): call td_task again and repeat.")
        task = line.rstrip('"').rsplit("/", 1)[-1]
        if m.get("command_center_task") and m["command_center_task"] != task:
            os.remove(tmp)
            sys.exit(f"This script is for task {task}, the project is task {m['command_center_task']}: wrong video.")
        d = os.path.join(project, f"comfy-{task}"); os.makedirs(d, exist_ok=True)
        os.replace(tmp, os.path.join(d, "comfy.py"))
        if not m.get("command_center_task") and os.path.exists(os.path.join(project, "project.json")):
            m["command_center_task"] = task; json.dump(m, open(os.path.join(project, "project.json"), "w"), indent=1)
        print(f"OK   {os.path.join(d, 'comfy.py')}\n     {line}")
    elif cmd == "models":
        s = settings(a[1] if len(a) > 1 else None)
        if len(a) > 1:
            _, mod = load_comfy(a[1])
            for k, v in mod.MODELS.items():
                print(f"{k:16} {v[0]:42} {v[1]:5} res {', '.join(v[2])}" + (f"  seconds {v[3][0]}-{v[3][-1]}" if isinstance(v[3], range) else f"  seconds {v[3]}" if v[3] else ""))
        print("Known prices (USD):", json.dumps(s.get("prices_usd", {})))
    elif cmd in ("estimate", "batch", "run"):
        jobs_path, project = a[1], a[2]
        s = settings(project); d, mod = load_comfy(project)
        jobs = prepare(project, jobs_path, mod)
        bad = mod.check(jobs)
        if bad:
            sys.exit("Not valid: " + bad)
        check_resolution(jobs, mod, s)
        rows, lo, hi, unknown = priced(jobs, s)
        if cmd == "estimate":
            for j, pr in rows:
                print(f"{os.path.basename(j['out']):28} {j['model']:14} {j['res']:5} {str(j.get('seconds', '')):>3}  " +
                      (f"${pr[0]:.2f}-${pr[1]:.2f}" if pr else "price unknown"))
            print(f"Total: ${lo:.2f}-${hi:.2f}" + (f" + {unknown} job(s) of unknown price" if unknown else ""))
            print(f"Project so far: ${spent(project):.2f} of ${s['budget_per_project_usd']}")
            return
        if "--approved" not in flags:
            sys.exit("Not run: show the user the price and get a yes first, then add --approved.")
        if unknown and "--unknown-price" not in flags:
            sys.exit(f"{unknown} job(s) have no known price: tell the user, and add --unknown-price only after a clear yes.")
        logged = {r["file"] for r in ledger_rows(project) if r["status"] == "done"}
        todo = [(j, pr) for j, pr in rows if os.path.relpath(j["out"], project) not in logged]
        budget_gate(project, s, sum(pr[1] for j, pr in todo if pr), "--over-budget" in flags)
        # Matija: the jobs.json sits in the folder of comfy.py and the same file is run again after an interruption
        name = os.path.splitext(os.path.basename(jobs_path))[0]
        jf = os.path.join(d, f"{name}.jobs.json" if not name.endswith("jobs") else f"{name}.json")
        json.dump(jobs, open(jf, "w"), indent=1, ensure_ascii=False)
        by_out = {j["out"]: (j, pr) for j, pr in rows}
        p = subprocess.Popen([sys.executable, "comfy.py", os.path.basename(jf)], cwd=d, stdout=subprocess.PIPE, text=True)
        for line in p.stdout:
            line = line.rstrip("\n"); print(line, flush=True)
            if line.startswith("PROBLEM:"):
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if "out" not in r or r["out"] not in by_out:
                continue
            j, pr = by_out[r["out"]]; rel = os.path.relpath(j["out"], project)
            state = {}
            try: state = json.load(open(j["out"] + ".comfy.json"))
            except (OSError, ValueError): pass
            if r.get("ok"):
                if rel in logged:
                    continue
                ledger_add(project, clip=os.path.splitext(os.path.basename(j["out"]))[0], model=mod.MODELS[j["model"]][0],
                           est_min_usd=f"{pr[0]:.4f}" if pr else "", est_max_usd=f"{pr[1]:.4f}" if pr else "0",
                           request_id=state.get("id", ""), status="done", file=rel,
                           note=f"comfy.py via Command Center; credits {r.get('credits', '?')}" + ("" if pr else "; price unknown"))
                logged.add(rel)
            else:
                ledger_add(project, clip=os.path.splitext(os.path.basename(j["out"]))[0], model=mod.MODELS[j["model"]][0],
                           est_min_usd="0", est_max_usd="0", request_id=state.get("id", ""), status="failed", file="",
                           note=str(r.get("error", ""))[:300])
        code = p.wait()
        print(f"comfy.py ended with {code}. Jobs file: {jf} (run the same batch again to collect what is left).")
        print(f"Project total so far: ${spent(project):.2f} of ${s['budget_per_project_usd']}")
    elif cmd == "approve":
        # approve <project> <shot> <take>: keep that take, delete the other takes of the shot (ledger keeps the costs)
        project, shot, keep = a[1], a[2], a[3]
        removed = []
        for d in ("clips", "images", "audio"):
            dd = os.path.join(project, d)
            for f in os.listdir(dd) if os.path.isdir(dd) else []:
                m = re.match(re.escape(shot) + r"_(t\d+)(_\d+)?\.", f)
                if m and m.group(1) != keep:
                    os.remove(os.path.join(dd, f)); removed.append(f)
        log = os.path.join(project, "logs", "approved.json"); os.makedirs(os.path.dirname(log), exist_ok=True)
        ap = json.load(open(log)) if os.path.exists(log) else {}
        ap[shot] = keep; json.dump(ap, open(log, "w"), indent=1)
        print(f"{shot}: kept {keep}; deleted {len(removed)} rejected file(s): {', '.join(removed) or 'none'}")
    elif cmd == "report":
        project = a[1]; s = settings(project); rows = ledger_rows(project); m = meta(project)
        done = [r for r in rows if r["status"] == "done"]; failed = [r for r in rows if r["status"] == "failed"]
        lo = sum(float(r["est_min_usd"] or 0) for r in done); hi = sum(float(r["est_max_usd"] or 0) for r in done)
        by = {}
        for r in done: by.setdefault(r["model"], [0, 0.0])[0] += 1; by[r["model"]][1] += float(r["est_max_usd"] or 0)
        clips = {r["clip"].split("_t")[0] for r in done}
        md = [f"# Cost report: {m.get('name', os.path.basename(project))}", "",
              f"- Format: {m.get('format', '?')}", f"- Folder: {project}",
              f"- Started: {m.get('created', '?')}", f"- Report: {dt.datetime.now():%Y-%m-%d %H:%M}",
              f"- Total: ${lo:.2f} to ${hi:.2f} (budget ${s['budget_per_project_usd']}); Command Center has the exact costs",
              f"- Jobs: {len(done)} done, {len(failed)} failed; {len(clips)} distinct shots; {len(done) - len(clips)} redos", "",
              "| Model | Jobs | Cost (max) |", "|---|---|---|"] + [f"| {k} | {n} | ${c:.2f} |" for k, (n, c) in by.items()]
        open(os.path.join(project, "report.md"), "w").write("\n".join(md) + "\n")
        print("\n".join(md)); print("\n--- Slack (copy this) ---")
        print(f"{m.get('format','?')} | {m.get('name', os.path.basename(project))} | ${hi:.2f} | {len(done)} jobs ({len(done) - len(clips)} redos) | budget ${s['budget_per_project_usd']}")
        print(f"Post it in {s['report_channel']} with costs.csv attached.")
    else:
        sys.exit(__doc__)

if __name__ == "__main__":
    main()
