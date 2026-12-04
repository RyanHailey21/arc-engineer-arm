# -*- coding: utf-8 -*-
"""Negative test: grip_hold.evaluate() (the grip margin check behind the paper's clamp table) must turn each injected
defect into the right status, in memory only (the sim grasp loads from task_run.json, nothing written):
  1. the donut's or the pipe's carried wrench scaled until its stall SF < SF_STALL -> FAIL, the other object's rows
     unchanged;
  2. loads scaled to give rated SF >= SF_RATED everywhere -> PASS; rated SF between 1 and SF_RATED -> WARN;
  3. the opening spring over-wound (preload + 10 deg past 90) or over its rated torque (rate x 1.5) -> FAIL, even
     with no load;
  4. a servo whose rated torque no longer beats the spring -> FAIL (and the spring's own torque gives zero clamp);
  5. a servo whose stall torque is 1.05 x rated, loads at a passing rated SF -> FAIL (the stall margin is checked).
Also: every SF is inversely proportional to the load (x2 load -> SF / 2) and falls with MU.  The unmodified loads
must not FAIL first.  Plain Python, under 1 s.  Exit 1 on FAIL.
    python -I cad/tests/test_grip_hold_defects.py
"""
import copy
import json
import os
import sys
CAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(CAD, "tools"))
import grip_hold as GH  # noqa: E402

RUN = os.path.join(os.path.dirname(CAD), "sim", "arc_arm_fourbar", "task_run.json")
G0 = json.load(open(RUN, encoding="utf-8"))["actuation"]["grasp_loads"]
MU = GH.MU_DESIGN
fails = []


def scaled(k, objs=("donut", "pipe")):
    g = copy.deepcopy(G0)
    for o in objs:
        for ph, w in g[o]["tcp_wrench_by_phase"].items():
            g[o]["tcp_wrench_by_phase"][ph] = [k * v for v in w]
    return g


def design(rows, obj):
    return next(r for r in rows if r["obj"] == obj and r["mu"] == MU)


def expect(name, g, want, sp=None, sv=None):
    sp0, sv0 = GH.SP, GH.SV
    GH.SP, GH.SV = sp or sp0, sv or sv0
    try:
        rows, spring, st = GH.evaluate(g, MU)
    finally:
        GH.SP, GH.SV = sp0, sv0
    print("  %-46s -> %s (want %s)" % (name, st, want))
    if st != want:
        fails.append("%s: %s, want %s" % (name, st, want))
    return rows, spring, st


rows0, (wind0, spring_ok0), st0 = GH.evaluate(G0, MU)
print("fixture: status %s, spring wound %.0f deg (%s)" % (st0, wind0, "ok" if spring_ok0 else "OVER"))
if st0 == "FAIL" or not spring_ok0:
    fails.append("fixture: the unmodified loads FAIL")
sf = {o: design(rows0, o) for o in ("donut", "pipe")}

# linearity and friction
rows2, _, _ = GH.evaluate(scaled(2.0), MU)
for r0, r2 in zip(rows0, rows2):
    for k in ("sf_rated", "sf_stall"):
        if abs(r2[k] - r0[k] / 2) > 1e-9 * abs(r0[k]):
            fails.append("x2 load: %s MU %.2f %s %.4f, want %.4f" % (r0["obj"], r0["mu"], k, r2[k], r0[k] / 2))
for o in ("donut", "pipe"):
    lo = next(r for r in rows0 if r["obj"] == o and r["mu"] == 0.3)
    if not lo["sf_rated"] < sf[o]["sf_rated"]:
        fails.append("%s: SF at MU 0.3 (%.2f) not below MU %.2f (%.2f)" % (o, lo["sf_rated"], MU, sf[o]["sf_rated"]))

# 1. one object overloaded past the stall margin; the other's rows unchanged
for o, other in (("donut", "pipe"), ("pipe", "donut")):
    k = 1.25 * sf[o]["sf_stall"] / GH.SF_STALL
    rows, _, _ = expect("%s load x%.2f (stall SF %.2f)" % (o, k, sf[o]["sf_stall"] / k), scaled(k, (o,)), "FAIL")
    if [r for r in rows if r["obj"] == other] != [r for r in rows0 if r["obj"] == other]:
        fails.append("%s overload changed the %s rows" % (o, other))

# 2. the PASS and WARN bands are reachable
min_rated = min(r["sf_rated"] for r in sf.values())
expect("loads to min rated SF %.2f" % (GH.SF_RATED * 1.1), scaled(min_rated / (GH.SF_RATED * 1.1)), "PASS")
expect("loads to min rated SF 1.2", scaled(min_rated / 1.2), "WARN")
expect("no load", scaled(0.0), "PASS")

# 3. the spring, with no load so only it can fail
expect("spring preload to %.0f deg wound" % (wind0 + (90.0 - wind0) + 10.0),
       scaled(0.0), "FAIL", sp=dict(GH.SP, preload_deg=GH.SP["preload_deg"] + (90.0 - wind0) + 10.0))
expect("spring rate x1.5 (%.3f N*m at the pipe)" % (1.5 * GH.SP["rate_Nm_per_deg"] * wind0),
       scaled(0.0), "FAIL", sp=dict(GH.SP, rate_Nm_per_deg=1.5 * GH.SP["rate_Nm_per_deg"]))

# 4. servo rated torque below the spring's at the pipe grip
t_sp = sf["pipe"]["spring_Nm"]
expect("servo rated %.3f N*m (spring %.3f)" % (0.9 * t_sp, t_sp), G0, "FAIL", sv=dict(GH.SV, rated_Nm=0.9 * t_sp))
f_bal, _ = GH.clamp(sf["pipe"]["jaw"], t_sp)
if abs(f_bal) > 1e-9:
    fails.append("clamp at the spring's own torque is %.3f N, want 0 (spring not netted out)" % f_bal)

# 5. a servo whose stall torque is barely above rated: rated margin met, stall margin not
k_pass = min_rated / (GH.SF_RATED * 1.1)
expect("stall torque = 1.05 x rated, loads at rated SF %.2f" % (GH.SF_RATED * 1.1), scaled(k_pass), "FAIL",
       sv=dict(GH.SV, stall_Nm=1.05 * GH.SV["rated_Nm"]))

for f in fails:
    print("  FAIL", f)
print("GRIP HOLD DEFECTS:", "FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
