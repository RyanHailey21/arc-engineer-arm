# -*- coding: utf-8 -*-
"""Negative test: check_interference.py (the milestone ground truth) must flag the defects it exists for, injected in
memory only, with an empty in-memory boolean cache (the .cache file is neither read nor written):
  1. a real pair of parts on different bodies at STOW whose boxes meet but whose solids are clear reads 0; the same
     pair with one body moved into the other must be flagged, although the clear result is cached (the cache key
     must carry the relative placement);
  2. the same pair with one part's own shape grown into the other, body placements unchanged, must be flagged
     (the cache key must carry the part's geometry);
  3. two parts of ONE body that overlap are flagged by the static stage (same_body=True) and skipped by the motion
     stage (same_body=False); face-to-face contact (zero volume) is not flagged;
  4. a boolean that throws is flagged (-1), not read as clear;
  5. verdict() of the report: PASS for a clean report, FAIL for an overlap count in each of stages [1], [2], [3], [3b].
Exit 1 on FAIL.
    python -I cad/tools/run.py cad/tests/test_interference_defects.py
"""
import os
import sys
CAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CAD)
os.environ["QC_IMPORT"] = "1"           # import check_interference without running it
os.environ.pop("NOCACHE", None)        # the cache must be live: stale hits are one of the defects tested
import FreeCAD as App            # noqa: E402
import Part                      # noqa: E402
import check_interference as CI  # noqa: E402

V = App.Vector
fails = []
CI.CACHE.clear()

# 1. a real clear pair whose boxes meet, then its body moved into the other
q, jaw = CI.M.pose_q("STOW")
shapes = CI.pose_shapes(q, jaw)
pair = None
for i, (bi, pi, si, ki) in enumerate(shapes):
    for bj, pj, sj, kj in shapes[i + 1:]:
        if bi == bj or not si.BoundBox.intersect(sj.BoundBox):
            continue
        if si.Volume > 1.0 and sj.Volume > 1.0 and CI.overlaps(si, sj, ki, kj) == 0.0:
            pair = (bi, pi, si, ki), (bj, pj, sj, kj)
            break
    if pair:
        break
if not pair:
    fails.append("fixture: no clear part pair with meeting boxes on different bodies at STOW")
else:
    (bi, pi, si, ki), (bj, pj, sj, kj) = pair
    if not CI.CACHE:
        fails.append("fixture: the clear pair was not cached")
    d = si.BoundBox.Center - sj.BoundBox.Center             # move body j so its part's centre lands on part i's
    T = App.Placement(d, App.Rotation())
    sj2 = sj.copy()
    sj2.Placement = T.multiply(sj.Placement)
    v = CI.overlaps(si, sj2, ki, (kj[0], T.multiply(kj[1])))
    if not v > CI.TOL:
        fails.append("1 moved body: %s x %s read %.1f mm3 after the move (stale cache?)" % (pi.name, pj.name, v))
    print("1 moved body       %s x %s: %.1f -> %.1f mm3" % (pi.name, pj.name, 0.0, v))

    # 2. part j's own shape grown into part i (same body placements, so only its geometry tells the pairs apart)
    centre = kj[1].inverse().multVec(si.BoundBox.Center)    # part i's box centre in body j's frame
    grown = pj.chk.fuse(Part.makeSphere(min(si.BoundBox.DiagonalLength / 4, 20.0), centre))
    sg = grown.copy()
    sg.Placement = kj[1].multiply(grown.Placement)
    v2 = CI.overlaps(si, sg, ki, (CI.fingerprint(grown), kj[1]))
    if not v2 > CI.TOL:
        fails.append("2 grown part: %s x grown %s read %.1f mm3 (stale cache?)" % (pi.name, pj.name, v2))
    print("2 grown part       %s x %s: %.1f mm3" % (pi.name, pj.name, v2))

# 3. same-body overlap: flagged by the static stage only; face contact is not an overlap
ident = App.Placement()
a = Part.makeBox(10, 10, 10)
b = Part.makeBox(10, 10, 10, V(5, 0, 0))
c = Part.makeBox(10, 10, 10, V(10, 0, 0))                   # touches a face to face
P = CI.M.Part_
sa, sb, sc = (("BODY", P(n, s, s, "-", "-", "grey"), s, (CI.fingerprint(s), ident))
              for n, s in (("box_a", a), ("box_b", b), ("box_c", c)))
st = {(h[0], h[1]) for h in CI.check_pose([sa, sb], same_body=True)}
mo = CI.check_pose([sa, sb], same_body=False)
fc = CI.check_pose([sa, sc], same_body=True)
if ("box_a", "box_b") not in st:
    fails.append("3 same body: the static stage missed a 500 mm3 overlap inside one body")
if mo:
    fails.append("3 same body: the motion stage flagged a pair of one rigid body: %s" % mo)
if fc:
    fails.append("3 face contact: flagged as an overlap: %s" % fc)
print("3 same body        static %s, motion %s, face contact %s" % (sorted(st), mo, fc))


# 4. a boolean that throws reads -1 and is flagged
class Broken:
    def __init__(self, s):
        self.BoundBox = s.BoundBox

    def common(self, other):
        raise Part.OCCError("injected boolean failure")


v4 = CI.overlaps(Broken(a), b)
h4 = CI.check_pose([("X", sa[1], Broken(a), None), ("Y", sb[1], b, None)])
if v4 >= 0 or not h4:
    fails.append("4 boolean failure: read %s, flagged %s" % (v4, h4))
print("4 boolean failure  %s, flagged %d" % (v4, len(h4)))

# 5. verdict of the report text
clean = """[1] static assembly @STOW (all part pairs): 0 overlaps

[2] motion task poses (quick): 14 poses, 0 distinct overlapping pairs

[3] field clearance at task poses
  DONUT_LIFT      q=(  10.0,  20.0, 30.0) jaw=100.0 : clear

[3b] donut lift along the pole: 24 samples (tcp z 300..700, strafe -5..5 mm): clear"""
cases = {"clean": (clean, "PASS"),
         "[1]": (clean.replace("(all part pairs): 0 overlaps", "(all part pairs): 2 overlaps"), "FAIL"),
         "[2]": (clean.replace("0 distinct overlapping", "1 distinct overlapping"), "FAIL"),
         "[3]": (clean.replace("jaw=100.0 : clear", "jaw=100.0 : 3 overlaps"), "FAIL"),
         "[3b]": (clean.replace("strafe -5..5 mm): clear", "strafe -5..5 mm): 1 overlapping pairs"), "FAIL")}
for k, (txt, want) in cases.items():
    got = CI.verdict(txt)
    print("5 verdict %-5s    %s" % (k, got))
    if got != want:
        fails.append("5 verdict %s: %s, want %s" % (k, got, want))

print("\n%s: %d failure(s)" % ("FAIL" if fails else "PASS", len(fails)))
for f in fails:
    print("  " + f)
sys.exit(1 if fails else 0)
