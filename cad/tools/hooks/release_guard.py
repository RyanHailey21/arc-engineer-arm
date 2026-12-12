# -*- coding: utf-8 -*-
"""PreToolUse hook (.claude/settings.json, .codex/hooks.json): stop a hand edit to the released package.

The released package (cad/fab/, cad/fea/out/, cad/render/out/) changes only on request (AGENTS.md, Guard rails).
The release generators rewrite it through the shell and are not affected; this hook only sees file edits: Claude
Code's Edit, Write and NotebookEdit (answered "ask", so the user confirms) and Codex's apply_patch (answered "deny",
Codex has no "ask"). Everything else passes through silently. Never blocks on its own errors (exit 0, no output).

    echo '{"tool_input": {"file_path": "cad/fab/bom.csv"}}' | python -I cad/tools/hooks/release_guard.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
RELEASED = ("cad/fab/", "cad/fea/out/", "cad/render/out/")


PATCH_FILE = re.compile(r"^\*\*\* (?:Add|Update|Delete) File: (.+?)\s*$|^\*\*\* Move to: (.+?)\s*$", re.M)


def _released(path):
    full = os.path.normcase(os.path.abspath(os.path.join(ROOT, path)))
    rel = os.path.relpath(full, os.path.normcase(ROOT)).replace("\\", "/")
    return None if rel.startswith("..") or not rel.startswith(RELEASED) else rel


def decide(event):
    """Claude Code (Edit/Write/NotebookEdit): ask.  Codex (apply_patch; "ask" is unsupported there): deny."""
    ti = event.get("tool_input") or {}
    if event.get("tool_name") == "apply_patch":
        paths = [a or b for a, b in PATCH_FILE.findall(str(ti.get("command") or ""))]
        decision = "deny"
    else:
        paths = [ti.get("file_path") or ti.get("notebook_path") or ""]
        decision = "ask"
    hits = [r for r in (_released(p) for p in paths if p) if r]
    if not hits:
        return None
    return {"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": decision,
        "permissionDecisionReason": (
            "%s is in the released package, which changes only on request (AGENTS.md Guard rails). "
            "Regenerate it with its release generator instead of editing by hand, unless the user asked for "
            "this edit." % ", ".join(hits))}}


if __name__ == "__main__":
    try:
        out = decide(json.load(sys.stdin))
        if out:
            print(json.dumps(out))
    except Exception:
        pass
    sys.exit(0)
