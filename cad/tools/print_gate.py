# -*- coding: utf-8 -*-
"""
Print gate: nothing for the arm gets printed unless the whole build has passed on the current design inputs.

    python -I cad/tools/print_gate.py          PRINT GATE PASS / FAIL, one line per check; exit 0 / 1

A part printed from a design that never passed the full checks is how the gear/journal, wrist shaft and level hub
problems reached the printer (2026-11-29). The gate asks the active variant's manifest (cad/out/<variant>/manifest.json)
for each check in REQUIRED: it must be PASS or WARN and FRESH (recorded on the current inputs hash, params.inputs_hash,
so any edit to model code, parameters, interfaces or vendor CAD makes it stale again).

Who calls it:
  - cad/tools/export_print.py refuses to write arm STLs on a FAIL (its --coupons mode, fit coupons and test pieces
    only, is exempt: they test fits, not the build), and writes print/GATE.md, which the STLs on GitHub carry;
  - the PreToolUse hook cad/tools/hooks/print_gate_hook.py blocks the slicer MCP on a FAIL (coupons exempt).
Plain Python (no FreeCAD): it reads the manifest and hashes the inputs.
"""
import json
import os
import sys

CAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CAD)
import params  # noqa: E402

# check -> how to refresh it (run from the repo root)
REQUIRED = {
    "quick": "python -I cad/tools/run.py cad/tools/quick_check.py",
    "interference_full": "python -I cad/tools/run.py --timeout 900 cad/check_interference.py",
    "assembly_full": "python -I cad/tools/run.py --timeout 3600 cad/tools/mcp_provider.py",
    "export_print": "python -I cad/tools/run.py cad/tools/export_print.py",
}
OK = ("PASS", "WARN")
EXEMPT_PREFIXES = ("Test_", "Coupon_")     # fit coupons and test pieces: print any time


def gate(required=REQUIRED, man=None, cur=None):
    """(ok, lines): ok only if every required check is PASS/WARN on the current inputs.
    man / cur: a manifest dict and inputs hash to judge instead of the variant's (tests)."""
    if man is None:
        p = os.path.join(CAD, "out", params.variant().lower(), "manifest.json")
        try:
            man = json.load(open(p))
        except (OSError, ValueError):
            man = {}
    if cur is None:
        cur = params.inputs_hash()
    ok, lines = True, []
    for check, how in required.items():
        e = man.get(check)
        if not e:
            ok = False
            lines.append("  %-18s MISSING   never recorded; run: %s" % (check, how))
            continue
        fresh = e.get("inputs_hash") == cur
        good = str(e.get("status", "")).upper() in OK
        if not (fresh and good):
            ok = False
        lines.append("  %-18s %-4s %-6s %s%s" % (check, e.get("status"), "FRESH" if fresh else "STALE", e.get("time", ""),
                                                "" if fresh and good else "; run: " + how))
    return ok, lines


def exempt(paths):
    """True when every model path is a fit coupon or a test piece."""
    names = [os.path.basename(str(p)) for p in paths]
    return bool(names) and all(n.startswith(EXEMPT_PREFIXES) for n in names)


def report(required=REQUIRED):
    ok, lines = gate(required)
    return ok, "PRINT GATE %s (%s, inputs %s)\n%s" % ("PASS" if ok else "FAIL", params.variant(),
                                                     params.inputs_hash()[:12], "\n".join(lines))


if __name__ == "__main__":
    ok, text = report()
    print(text)
    sys.exit(0 if ok else 1)
