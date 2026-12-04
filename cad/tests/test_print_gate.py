# -*- coding: utf-8 -*-
"""Negative test: the print gate (cad/tools/print_gate.py) must refuse each way a design can be unchecked, in memory:
  1. every required check PASS or WARN on the current inputs hash -> PASS (the baseline must pass);
  2. one check missing, one FAIL, one recorded on other inputs (STALE), or an unknown status -> FAIL each, naming it;
  3. the slicer hook's exemption: only when EVERY model is a Coupon_ or Test_ piece (one arm part among coupons, or no
     paths at all, is not exempt);
  4. the hook end to end: exit 2 with the report on a failing gate for an arm part, exit 0 for coupons.
Plain Python, under 2 s.  Exit 1 on FAIL.
    python -I cad/tests/test_print_gate.py
"""
import json
import os
import subprocess
import sys

CAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(CAD, "tools"))
import print_gate as G  # noqa: E402

CUR = "h" * 64
fails = []


def man(**over):
    m = {k: dict(status="PASS", inputs_hash=CUR, time="t") for k in G.REQUIRED}
    m["assembly_full"]["status"] = "WARN"
    for k, v in over.items():
        if v is None:
            m.pop(k)
        else:
            m[k].update(v)
    return m


def expect(name, ok_want, m, word=None):
    ok, lines = G.gate(man=m, cur=CUR)
    text = "\n".join(lines)
    good = ok == ok_want and (word is None or word in text)
    print("  %-34s -> %s (want %s)%s" % (name, "PASS" if ok else "FAIL", "PASS" if ok_want else "FAIL",
                                         "" if good else "   <-- WRONG\n" + text))
    if not good:
        fails.append(name)


expect("baseline", True, man())
expect("assembly_full missing", False, man(assembly_full=None), "MISSING")
expect("interference_full FAIL", False, man(interference_full=dict(status="FAIL")), "interference_full")
expect("quick STALE", False, man(quick=dict(inputs_hash="x" * 64)), "STALE")
expect("export_print status unknown", False, man(export_print=dict(status="unknown")), "export_print")
expect("empty manifest", False, {}, "MISSING")

for paths, want in (([], False), (["a/Coupon_J1_Output_Hub_D20_Brg.stl"], True),
                    (["x/Coupon_a.stl", "x/Test_Dovetail.stl"], True),
                    (["x/Coupon_a.stl", "x/Roll_Housing.stl"], False), (["Roll_Housing.stl"], False)):
    got = G.exempt(paths)
    print("  exempt %-48s -> %s (want %s)%s" % (paths, got, want, "" if got == want else "   <-- WRONG"))
    if got != want:
        fails.append("exempt %s" % paths)

hook = os.path.join(CAD, "tools", "hooks", "print_gate_hook.py")
for ti, want in (({"input_paths": ["c/Coupon_x.stl"]}, 0),):
    r = subprocess.run([sys.executable, "-I", hook], input=json.dumps({"tool_input": ti}), capture_output=True, text=True)
    print("  hook %s -> exit %d (want %d)" % (ti, r.returncode, want))
    if r.returncode != want:
        fails.append("hook coupons")
ok_now, _ = G.gate()
r = subprocess.run([sys.executable, "-I", hook], input=json.dumps({"tool_input": {"input_path": "s/Roll_Housing.stl"}}),
                   capture_output=True, text=True)
want = 0 if ok_now else 2
print("  hook arm part (gate %s now) -> exit %d (want %d)" % ("PASS" if ok_now else "FAIL", r.returncode, want))
if r.returncode != want or (want == 2 and "PRINT GATE FAIL" not in r.stderr):
    fails.append("hook arm part")

print("PRINT GATE TEST: %s" % ("PASS" if not fails else "FAIL: " + ", ".join(fails)))
sys.exit(1 if fails else 0)
