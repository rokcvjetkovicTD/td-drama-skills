#!/usr/bin/env python3
"""Stops keys, tokens, signed links and company e-mails before they go public (the repo is public since 2026-12-29).

    python3 scripts/secret_check.py --staged [path ...]         what the next commit would add (save_lessons.sh, before it commits)
    python3 scripts/secret_check.py --range origin/main..HEAD   every commit a push would publish (save_lessons.sh, before it pushes)
    python3 scripts/secret_check.py --all                       every commit of HEAD (an audit)
    git diff | python3 scripts/secret_check.py -                any git patch on stdin

Only added lines are checked, in every commit of a range and not only its last state: a secret taken out later is
still in the history that a push publishes. A hit is printed as file:line, its kind and the line with the secret
hidden; the secret itself is never printed. Exit code 1 on a hit, 2 when git fails, 0 when clean.
A false alarm is fixed here, in KINDS (with a case in test_secret_check.py), never by going around the check.
"""
import re, subprocess, sys

# A variable or a placeholder ($TD_KEY, <key>, {token}, dummy) is not a value.
NOT_A_VALUE = r"(?![$<{]|dummy\b)"
KINDS = [
    # Command Center's file links carry a signed token with the editor's e-mail in it (valid 24 h).
    ("signed Command Center link", r"(?:command-center\.tasty-dose\.com|/api/td/)\S*?[?&]t=[A-Za-z0-9._~%-]{16,}"),
    ("signed link", r"(?i)[?&](?:x-(?:amz|goog|tos)-signature|signature|sig|access_token|token)=[A-Za-z0-9._~%+/=-]{16,}"),
    ("signed token", r"eyJ[A-Za-z0-9_-]{15,}\.[A-Za-z0-9_-]{4,}"),
    ("key in a header", r"(?i)(?:x-td-key|xi-api-key|x-api-key|api-key)[\"']?\s*[:=]\s*[\"']?" + NOT_A_VALUE + r"[A-Za-z0-9_-]{16,}"),
    ("Bearer token", r"(?i)\bbearer\s+" + NOT_A_VALUE + r"[A-Za-z0-9._~+/-]{20,}"),
    ("key in a variable", r"(?<![A-Za-z0-9_])[A-Z][A-Z0-9_]*(?:API_KEY|TD_KEY|ACCESS_KEY|SECRET_KEY|PRIVATE_KEY|TOKEN|SECRET|PASSWORD)"
                          r"\s*[:=]\s*[\"']?" + NOT_A_VALUE + r"[A-Za-z0-9_./+=-]{16,}"),
    ("key in a quoted value", r"(?i)(?:api[_-]?key|token|secret|password)[\"']?\s*[:=]\s*[\"']" + NOT_A_VALUE + r"[A-Za-z0-9_./+=-]{20,}[\"']"),
    ("ElevenLabs key", r"(?<![A-Za-z0-9])sk_[a-f0-9]{32,}"),
    ("API key (sk-)", r"(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}"),
    ("GitHub token", r"(?<![A-Za-z0-9])(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})"),
    ("AWS key", r"(?<![A-Za-z0-9])AKIA[0-9A-Z]{16}(?![A-Za-z0-9])"),
    ("Google key", r"(?<![A-Za-z0-9])AIza[0-9A-Za-z_-]{35}"),
    ("Slack token", r"(?<![A-Za-z0-9])xox[abprs]-[A-Za-z0-9-]{10,}|hooks\.slack\.com/services/[A-Za-z0-9/]{20,}"),
    ("private key", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("company e-mail", r"(?i)[A-Za-z0-9._%+-]+@tastydose(?:group)?\.com"),
]
RX = [(kind, re.compile(p)) for kind, p in KINDS]
DIFF = ["-U0", "--no-color", "--no-ext-diff", "--no-renames"]


def hide(line):
    """The line with every secret replaced by [hidden], cut to about 160 characters around the first one."""
    for _, rx in RX:
        line = rx.sub("[hidden]", line)
    line = line.strip()
    if len(line) > 160:
        a = max(0, line.find("[hidden]") - 70)
        line = ("..." if a else "") + line[a:a + 160] + ("..." if a + 160 < len(line) else "")
    return line


def scan(patch):
    """[(commit, path, line, kind, hidden line)] for every added line of a git patch that holds a secret."""
    hits, commit, path, n, header = [], "", None, 0, False
    for raw in patch.splitlines():
        if raw.startswith("\0"):                       # --format=%x00%H: a new commit
            commit, path, header = raw[1:9], None, False
            continue
        if raw.startswith("diff --git "):
            path, header = None, True
            continue
        if header:                                     # index, mode, ---, +++ lines up to the first hunk
            if raw.startswith("+++ "):
                p = raw[4:].strip()
                path = None if p == "/dev/null" else (p[2:] if p.startswith("b/") else p)
            if not raw.startswith("@@"):
                continue
            header = False
        if raw.startswith("@@"):
            m = re.match(r"@@ -\S+ \+(\d+)", raw)
            n = int(m.group(1)) if m else 0
            continue
        if raw.startswith("+") and path:
            line = raw[1:]
            for kind, rx in RX:
                if rx.search(line):
                    hits.append((commit, path, n, kind, hide(line)))
                    break
            n += 1
        elif raw.startswith(" "):
            n += 1
    return hits


def git(*args):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *args], capture_output=True)
    if r.returncode:
        sys.stderr.write(r.stderr.decode("utf-8", "replace"))
        sys.exit(2)
    return r.stdout.decode("utf-8", "replace")


def main(a):
    if a[:1] == ["--staged"]:
        patch = git("diff", "--cached", *DIFF, "--", *[p for p in a[1:] if p != "--"])
    elif a[:1] == ["--range"] and len(a) == 2:
        patch = git("log", "-p", *DIFF, "--format=%x00%H", a[1])
    elif a == ["--all"]:
        patch = git("log", "-p", *DIFF, "--format=%x00%H", "HEAD")
    elif a == ["-"]:
        patch = sys.stdin.read()
    else:
        print(__doc__)
        sys.exit(2)
    hits = scan(patch)
    for commit, path, n, kind, line in hits:
        print(f"WARN secret: {path}:{n}" + (f" (commit {commit})" if commit else "") + f" {kind}: {line}")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
