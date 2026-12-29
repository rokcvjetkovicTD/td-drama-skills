#!/usr/bin/env python3
"""Checks of secret_check.py: what it stops, what it lets through, and the file and line it names.

    python3 scripts/test_secret_check.py

The fake secrets are put together at run time, so this file holds none itself (GitHub's push protection and our own
check would stop it). Run it after every change to secret_check.py. Prints PASS or FAIL per case; exit code 1 when a
case fails.
"""
import os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import secret_check as sc  # noqa: E402


def j(*parts):
    return "".join(parts)


HEX48 = "0123456789abcdef" * 3
# kind -> a line it must stop (the first kind in KINDS that matches is the one named)
STOP = {
    "signed Command Center link": j("see https://command-center.tasty-dose.com/api/td/file?t=", "x" * 40),
    "signed link": j("https://bucket.s3.amazonaws.com/a.mp4?X-Amz-", "Signature=", "f" * 40),
    "signed token": j("value ", "ey", "J", "a" * 30, ".", "b" * 10, ".", "c" * 20),
    "key in a header": j('curl -H "X-TD-', 'Key: ', "k" * 32, '"'),
    "Bearer token": j("Authorization: Bear", "er ", "t" * 40),
    "key in a variable": j("ELEVENLABS_API_", "KEY=", "v" * 32),
    "key in a quoted value": j('{"api_', 'key": "', "q" * 32, '"}'),
    "ElevenLabs key": j("s", "k_", HEX48),
    "API key (sk-)": j("s", "k-ant-", "z" * 40),
    "GitHub token": j("g", "hp_", "G" * 36),
    "AWS key": j("AK", "IA", "ABCDEFGHIJKLMNOP"),
    "Google key": j("AI", "za", "S" * 35),
    "Slack token": j("xo", "xb-", "1234567890-abcdefghij"),
    "private key": j("-----BEGIN RSA PRIV", "ATE KEY-----"),
    "company e-mail": j("write to someone", "@", "tastydose.com"),
}
# lines the repo really has (or will have): none of them is a secret
PASS = [
    'curl -sS https://command-center.tasty-dose.com/api/aicc/start -H "X-TD-Key: $TD_KEY"',
    'curl -sS https://command-center.tasty-dose.com/api/aicc/start ${TD_KEY:+-H "X-TD-Key: $TD_KEY"}',
    "In a cloud session run drama-ad's ElevenLabs scripts with ELEVENLABS_API_KEY=dummy in front",
    "an xi-api-key header (the proxy fills it); storage.googleapis.com previews download directly [L349]",
    "TD key from the environment (header X-TD-Key, never printed or written, never a Comfy key, never api.comfy.org).",
    'via = f"https://command-center.tasty-dose.com/api/td/comfy/file?t={urllib.parse.quote(tok)}&u={urllib.parse.quote(u)}"',
    "m = re.search(r'^CC, TOKEN = \"[^\"]+\", \"([^\"]+)\"', open(p, encoding=\"utf-8\").read(), re.M)",
    "url=$(git remote get-url origin | sed -E 's#^git@github.com:#https://github.com/#; s#\\.git$##')",
    "Authorization: Bearer <key> unless header_name and prefix say otherwise",
    "Commit messages end with Co-Authored-By: Claude <noreply@anthropic.com>",
    "RIFE = '~/.cache/td-drama/rife_v425lite.onnx'; SHA = '702802d0862ab78f2d72133c6bc3768e7e89b81756f7cd51d1055a2fe3d06577'",
    'hf_hub_download("opencv/object_detection_yolox", F, local_dir=K, revision="78c368f74ce73ee28fc7a1be418a598c71b58b52")',
    "the editor's bearer token is added by the proxy",
]

results = []


def case(name, ok):
    results.append(ok)
    print(("PASS " if ok else "FAIL ") + name)


def kind_of(line):
    return next((k for k, rx in sc.RX if rx.search(line)), None)


for kind, line in STOP.items():
    got = kind_of(line)
    case(f"stops {kind}" + ("" if got == kind else f" (named {got})"), got == kind)
for line in PASS:
    got = kind_of(line)
    case(f"lets through: {line[:70]}" + ("" if got is None else f" (stopped as {got})"), got is None)

# a patch: the right file and line, a "+++" inside a hunk is an added line, the secret is never printed
patch = "\n".join(["\0abcdef1234567890", "", "diff --git a/x.md b/x.md", "index 1111111..2222222 100644",
                   "--- a/x.md", "+++ b/x.md", "@@ -3,0 +4,3 @@", "+clean line", "+++ an added line, not a header",
                   "+" + STOP["company e-mail"], "diff --git a/y.md b/y.md", "--- a/y.md", "+++ b/y.md",
                   "@@ -1 +1 @@", "-" + STOP["GitHub token"], "+gone"])
hits = sc.scan(patch)
case("patch: one hit, in x.md line 6 of commit abcdef12",
     [(c, p, n, k) for c, p, n, k, _ in hits] == [("abcdef12", "x.md", 6, "company e-mail")])
case("patch: a removed line is not a hit", all(p != "y.md" for _, p, _, _, _ in hits))
case("patch: the secret is hidden in what is printed", hits and "@tastydose" not in hits[0][4] and "[hidden]" in hits[0][4])

# git: --staged stops a change before it is committed; --range finds a secret in an old commit after it was removed
with tempfile.TemporaryDirectory() as d:
    def g(*a):
        return subprocess.run(["git", "-C", d, *a], capture_output=True, text=True, check=True)

    def check(*a):
        return subprocess.run([sys.executable, os.path.join(HERE, "secret_check.py"), *a], cwd=d, capture_output=True, text=True)

    g("init", "-q"); g("config", "user.email", "test@example.com"); g("config", "user.name", "test")
    open(f"{d}/a.md", "w").write("clean\n"); g("add", "a.md"); g("commit", "-qm", "base")
    base = g("rev-parse", "HEAD").stdout.strip()
    open(f"{d}/a.md", "a").write(STOP["signed Command Center link"] + "\n"); g("add", "a.md")
    staged = check("--staged", "--", "a.md")
    g("commit", "-qm", "leak")
    open(f"{d}/a.md", "w").write("clean\n"); g("commit", "-qam", "take it out")
    old = check("--range", f"{base}..HEAD")
    last = check("--range", "HEAD~1..HEAD")
    case("git: --staged stops it (exit 1)", staged.returncode == 1 and "a.md:2" in staged.stdout)
    case("git: --range finds it in the old commit after it was taken out (exit 1)", old.returncode == 1)
    case("git: a clean range passes (exit 0)", last.returncode == 0 and not last.stdout)
    case("git: no secret in anything printed", "x" * 40 not in staged.stdout + old.stdout)
    case("git: a git error is exit 2", check("--range", "no-such-ref..HEAD").returncode == 2)

print(f"{sum(results)}/{len(results)} passed")
sys.exit(0 if all(results) else 1)
