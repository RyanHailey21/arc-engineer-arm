# -*- coding: utf-8 -*-
"""Negative test: check_cycloid.mesh() (quick_check's cycloid step) must flag each defect class, injected in memory
only, on its own line ([1] rules, [2] mesh, [3] output), after the unmodified model PASSes all three:
  1. ratio      actuators.toml CYCLOID.ratio 29 with 30 lobes                     -> [1]
  2. wrong way  disc A of J1 turned +th instead of -th about its centre           -> [2]
  3. open mesh  disc A of J1 built with mesh_clear 0.4 (the check expects 0.1)    -> [2] only
  4. short pin  one ring pin of J1 moved 6 mm inboard, out of disc A's plane      -> [2] only
  5. holes      disc B of J2 built with out_hole_clear -0.3 (holes under size)    -> [1] and [3], not [2]
  6. journal    the J2 input (eccentric) placed a quarter turn off its discs      -> [3] only
Any other base drive has no cycloid: the check must answer n/a and PASS, and the test stops there.  Exit 1 on FAIL.
    python -I cad/tools/run.py cad/tests/test_cycloid_defects.py        (BUILD=MACHINED: n/a)
"""
import copy
import os
import sys
CAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CAD)
sys.path.insert(0, os.path.join(CAD, "tools"))
os.environ["QC_IMPORT"] = "1"
import FreeCAD as App            # noqa: E402
import arm_model as M            # noqa: E402
import check_cycloid as K        # noqa: E402

STEPS = 6
fails = []


def status(bodies):
    ok, lines, _d = K.mesh(bodies, steps=STEPS)
    return ok, [ln.rstrip().endswith("PASS") for ln in lines], lines


def expect(label, bodies, want):
    """want: per line True (must PASS), False (must FAIL) or None (either)."""
    ok, st, lines = status(bodies)
    if ok or any(w is not None and w != s for w, s in zip(want, st)):
        fails.append("%s: expected %s, got %s: %s" % (label, want, st, " | ".join(lines)))


def done():
    print("TEST %s: %s/%s cycloid mesh check, %s%s" % ("FAIL" if fails else "PASS", M.GRIP, M.BASE_DRIVE, NOTE,
                                                       "".join("\n  " + f for f in fails)))
    sys.stdout.flush()
    sys.exit(1 if fails else 0)


if M.BASE_DRIVE != "CYCLOIDAL":
    ok, st, lines = status(None)
    if not ok or len(lines) != 1 or "n/a" not in lines[0]:
        fails.append("no cycloid in this build, expected one n/a PASS line: " + " | ".join(lines))
    NOTE = "n/a for this base drive"
    done()

from arm import cycloid as C     # noqa: E402
NOTE = "6 defects injected"
B = M.build_bodies()
ok, st, lines = status(B)
if not ok or st != [True, True, True]:
    fails.append("fixture: unmodified model does not PASS: " + " | ".join(lines))

# 1. ratio
ratio = M.CYC_R["ratio"]
M.CYC_R["ratio"] = ratio - 1
try:
    expect("ratio", B, [False, True, True])
finally:
    M.CYC_R["ratio"] = ratio

# 2 + 6. placements: a disc turned the wrong way; the input a quarter turn off
real_placements = M.placements


def patched(body, fn):
    def f(*a, **kw):
        plc = real_placements(*a, **kw)
        plc[body] = fn(plc[body], a[0], a[1])
        return plc
    return f


Y = App.Vector(0, 1, 0)
for label, body, fn, want in (
        ("wrong way", "J1_DISC_A", lambda p, th1, th2: App.Placement(p.Base, App.Rotation(Y, th1)), [True, False, None]),
        ("journal", "J2_INPUT", lambda p, th1, th2: p.multiply(App.Placement(App.Vector(), App.Rotation(Y, 90.0))),
         [True, True, False])):
    M.placements = patched(body, fn)
    try:
        expect(label, B, want)
    finally:
        M.placements = real_placements


# 3 + 5. a disc built from a changed parameter (the check still reads the real one)
def rebuilt(body, sgn, jn, which, key, val):
    old = C.G_[key]
    C.G_[key] = val
    try:
        parts = C._disc_body(sgn, jn, which)()
    finally:
        C.G_[key] = old
    b = dict(B)
    b[body] = parts
    return b


expect("open mesh", rebuilt("J1_DISC_A", -1, 1, "A", "mesh_clear", 0.4), [True, False, True])
expect("holes", rebuilt("J2_DISC_B", 1, 2, "B", "out_hole_clear", -0.3), [False, True, False])

# 4. one ring pin out of disc A's plane (6 mm toward the arm's centre plane)
b = dict(B)
b["GROUND"] = list(B["GROUND"])
i = next(k for k, p in enumerate(b["GROUND"]) if p.name == "Pin_D4x14_ring_J1_00")
pin = copy.copy(b["GROUND"][i])
s = pin.chk.copy()
s.translate(App.Vector(0, 6.0 if s.BoundBox.Center.y < 0 else -6.0, 0))
pin.chk = s
b["GROUND"][i] = pin
expect("short pin", b, [True, False, True])

ok, st, _lines = status(B)
if not ok or st != [True, True, True]:
    fails.append("model not restored after the test")
done()
