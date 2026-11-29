"""Stop hook: finished work gets committed (the user's rule: always commit), without nagging mid-work.

Blocks a stop with a reminder to verify and commit only when
  - source files are dirty (generated outputs alone never trigger it: check results, STLs, G-code, Fusion snapshots,
    fingerprints, the PDF and its generated parts change on every check run and ride along with the next commit), and
  - that set of dirty source files has not been reported before in this session (one reminder per new set of edits,
    not one per turn while a check or another agent is still running).
The second stop in a row (stop_hook_active) is always let through.

Pipe-test:  echo {"session_id": "t"} | python -I cad/tools/hooks/commit_reminder.py
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
GENERATED = ("cad/out/", "fusion/snapshot/", "fusion/checks/out/", "cad/tests/fingerprints/", "cad/docs/paper/build/",
             "cad/docs/paper/fig/", "cad/docs/paper/numbers.tex", "cad/docs/ARC_S2_Engineer_Arm.pdf", "cad/MAP.md")
STATE = os.path.join(tempfile.gettempdir(), "arm-commit-reminder")


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        data = {}
    if data.get("stop_hook_active"):
        return 0
    try:
        out = subprocess.run(["git", "-C", REPO, "status", "--porcelain"], capture_output=True, text=True,
                             timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return 0
    src = sorted(l for l in out.splitlines() if l.strip() and not l[3:].strip('"').startswith(GENERATED))
    if not src:
        return 0
    key = hashlib.sha1("\n".join(src).encode()).hexdigest()
    os.makedirs(STATE, exist_ok=True)
    mark = os.path.join(STATE, "%s.txt" % "".join(c for c in str(data.get("session_id", "none")) if c.isalnum() or c in "-_"))
    try:
        if open(mark).read().strip() == key:
            return 0
    except OSError:
        pass
    open(mark, "w").write(key)
    shown = "\n".join(src[:15]) + ("\n... %d more" % (len(src) - 15) if len(src) > 15 else "")
    print(json.dumps({
        "decision": "block",
        "reason": ("Uncommitted source changes (%d paths):\n%s\n\nThe user's rule is to always commit finished work: "
                   "run the verify skill's checks for these paths and commit (the post-commit hook pushes). If the "
                   "work is unfinished or waiting on the user, say so in one line and stop; this reminder will not "
                   "repeat until the set of changed files changes." % (len(src), shown)),
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
