"""Stop hook: finished work gets committed (the user's rule: always commit).

When Claude ends a turn and the repo has uncommitted changes (tracked edits or new, non-ignored files), the stop is
blocked once with a reminder to run the verify skill and commit. The second stop in a row (stop_hook_active) is let
through, so work that is unfinished or waiting on the user is never forced into a commit.

Pipe-test:  echo {} | python -I cad/tools/hooks/commit_reminder.py
"""
import json
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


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
    lines = [l for l in out.splitlines() if l.strip()]
    if not lines:
        return 0
    shown = "\n".join(lines[:15]) + ("\n... %d more" % (len(lines) - 15) if len(lines) > 15 else "")
    print(json.dumps({
        "decision": "block",
        "reason": ("Uncommitted changes in the repo (%d paths):\n%s\n\nThe user's rule is to always commit finished "
                   "work: run the verify skill's checks for these paths and commit (the post-commit hook pushes). If "
                   "the work is unfinished, waiting on the user, or not yours to commit, say so in one line and stop."
                   % (len(lines), shown)),
    }))
    return 0


if __name__ == "__main__":
    sys.exit(main())
