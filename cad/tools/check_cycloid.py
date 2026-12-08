# -*- coding: utf-8 -*-
"""Cycloidal base drive (BASE_DRIVE=CYCLOIDAL): does the reducer mesh through a whole turn of its input?

The full interference check sees the discs at the 14 task poses only, so at 14 arbitrary phases of the eccentric,
and the quick check's self-hit step looks at the gripper alone.  This check takes the built parts (discs, ring
pins, output pins, disc bearings, eccentric) and M.placements(), turns each joint through one lobe pitch
(360 / lobes of output = one turn of the eccentric) in STEPS steps and reports three lines:
  1. rules   - params/cycloid.toml against itself and params/actuators.toml: lobes == CYCLOID.ratio; eccentricity
               under the undercut limit ring_r / ring_pins; output hole = pin + 2 ecc + clearance in the built disc.
  2. mesh    - each disc against its ring pins, in the disc's plane: no overlap at any step, every pin spans the
               disc, and the disc stays within mesh_clear + SLACK of a pin (else the lobes carry nothing).
  3. output  - each disc against the output pins in its holes (no overlap, a pin within out_hole_clear / 2 + SLACK
               of its hole wall at every step) and each disc bearing against the eccentric (no overlap: the disc
               centre stays on the eccentric's journal).
closure-style API for quick_check and the test: mesh(bodies) -> (ok, lines, data).  Any other base drive: n/a, PASS.

    python -I cad/tools/run.py cad/tools/check_cycloid.py        (exit 1 on FAIL; writes nothing)
"""
import os
import re
import sys

CAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CAD)
import FreeCAD as App      # noqa: E402
import Part                # noqa: E402
import arm_model as M      # noqa: E402

V = App.Vector
STEPS = 24          # per eccentric turn (15 deg of input each)
A_TOL = 0.02        # mm^2 of overlap in the disc plane that counts as a hit
V_TOL = 0.5         # mm^3, bearing against eccentric (as check_interference.py)
SLACK = 0.05        # mm over the design clearance before the mesh counts as open
POSE = "STOW"       # the joints turn from here; the mesh does not depend on where


def _placed(shape, plc):
    s = shape.copy()
    s.Placement = plc.multiply(s.Placement)
    return s


def _find(bodies, pat):
    """[(body name, part)] whose part name matches pat, in name order."""
    rx = re.compile(pat)
    return sorted(((bn, p) for bn, ps in bodies.items() for p in ps if rx.match(p.name)), key=lambda t: t[1].name)


def _end_face(solid):
    """The disc's outline with its holes: the larger planar face square to y."""
    best = None
    for f in solid.Faces:
        if f.Surface.TypeId != "Part::GeomPlane" or abs(abs(f.normalAt(0, 0).y) - 1.0) > 1e-6:
            continue
        if best is None or f.Area > best.Area:
            best = f
    return best


def _circles(pins, plc, y):
    """The pins' sections in the plane y, as one compound of circular faces."""
    out = []
    for bn, p in pins:
        bb = _placed(p.chk, plc[bn]).BoundBox
        c = bb.Center
        out.append(Part.Face(Part.Wire(Part.makeCircle(bb.XLength / 2.0, V(c.x, y, c.z), V(0, 1, 0)))))
    return Part.makeCompound(out)


def rules():
    """Parameter rules; [] when they hold."""
    from arm import cycloid as C
    g, bad = C.G_, []
    if C.LOBES != M.CYC_R["ratio"]:
        bad.append("lobes %d != actuators.toml CYCLOID.ratio %g" % (C.LOBES, M.CYC_R["ratio"]))
    lim = g["ring_r"] / g["ring_pins"]
    if not g["ecc"] < lim:
        bad.append("ecc %.2f not under the undercut limit ring_r / ring_pins = %.2f" % (g["ecc"], lim))
    if g["out_hole_clear"] <= 0 or g["mesh_clear"] < 0:
        bad.append("out_hole_clear %.2f / mesh_clear %.2f must be positive" % (g["out_hole_clear"], g["mesh_clear"]))
    return bad


def mesh(bodies=None, steps=None):
    """(ok, lines, data).  lines end in PASS or FAIL, one per check of the module docstring."""
    if M.BASE_DRIVE != "CYCLOIDAL":
        return True, ["cycloid: n/a (BASE_DRIVE=%s)  PASS" % M.BASE_DRIVE], dict(na=True)
    from arm import cycloid as C
    g = C.G_
    bodies = bodies if bodies is not None else M.build_bodies()
    steps = steps or STEPS
    (th1, th2, pitch, roll), jaw = M.pose_q(POSE)
    r_bad = rules()
    m_bad, o_bad = [], []
    d = dict(steps=steps, ring_gap=[None, None], out_gap=[None, None], discs=0)

    def span(lo, hi, v):
        return [v if lo is None else min(lo, v), v if hi is None else max(hi, v)]

    for jn in (1, 2):
        ring = _find(bodies, r"Pin_D4x\d+_ring_J%d_" % jn)
        outp = _find(bodies, r"Pin_D4x\d+_out_J%d_" % jn)
        ecc = _find(bodies, r"Cycloid_Eccentric_J%d$" % jn)
        if len(ring) != g["ring_pins"] or len(outp) != g["out_pins"] or len(ecc) != 1:
            m_bad.append("J%d: %d ring pins, %d output pins, %d eccentric in the model (cycloid.toml: %d, %d, 1)"
                         % (jn, len(ring), len(outp), len(ecc), g["ring_pins"], g["out_pins"]))
            continue
        for which in "AB":
            disc = _find(bodies, r"Cycloid_Disc_%s_J%d$" % (which, jn))
            brg = _find(bodies, r"Brg_\d+_disc%s_J%d$" % (which, jn))
            if len(disc) != 1 or len(brg) != 1:
                m_bad.append("J%d disc %s: %d disc, %d bearing in the model" % (jn, which, len(disc), len(brg)))
                continue
            d["discs"] += 1
            tag = "J%d disc %s" % (jn, which)
            face0 = _end_face(disc[0][1].chk)
            holes = sorted(round(w.BoundBox.XLength, 3) for w in face0.Wires[1:])
            want = round(g["pin_d"] + 2 * g["ecc"] + g["out_hole_clear"], 3)
            if holes.count(want) != g["out_pins"]:
                r_bad.append("%s: %d holes of D%.2f (pin + 2 ecc + clearance), cycloid.toml has %d output pins"
                             % (tag, holes.count(want), want, g["out_pins"]))
            hit = dict(ring=0.0, out=0.0, brg=0.0)
            for k in range(steps):
                dth = 360.0 / C.LOBES * k / steps
                plc = M.placements(th1 + (dth if jn == 1 else 0.0), th2 + (dth if jn == 2 else 0.0), pitch, roll, jaw=jaw)
                dsolid = _placed(disc[0][1].chk, plc[disc[0][0]])
                face = _placed(face0, plc[disc[0][0]])
                y, bb = face.BoundBox.Center.y, dsolid.BoundBox
                if k == 0:
                    for bn, p in ring + outp:
                        pb = _placed(p.chk, plc[bn]).BoundBox
                        if pb.YMin > bb.YMin + 1e-6 or pb.YMax < bb.YMax - 1e-6:
                            m_bad.append("%s: %s (y %.2f..%.2f) does not span the disc (y %.2f..%.2f)"
                                         % (tag, p.name, pb.YMin, pb.YMax, bb.YMin, bb.YMax))
                for key, pins in (("ring", ring), ("out", outp)):
                    cs = _circles(pins, plc, y)
                    hit[key] = max(hit[key], face.common(cs).Area)
                    d[key + "_gap"] = span(*d[key + "_gap"], face.distToShape(cs)[0])
                e_ = _placed(ecc[0][1].chk, plc[ecc[0][0]])
                hit["brg"] = max(hit["brg"], _placed(brg[0][1].chk, plc[brg[0][0]]).common(e_).Volume)
            if hit["ring"] > A_TOL:
                m_bad.append("%s cuts its ring pins: %.2f mm2 at the worst step" % (tag, hit["ring"]))
            if hit["out"] > A_TOL:
                o_bad.append("%s cuts its output pins: %.2f mm2 at the worst step" % (tag, hit["out"]))
            if hit["brg"] > V_TOL:
                o_bad.append("%s: its bearing cuts the eccentric, %.1f mm3 (disc centre off the journal)" % (tag, hit["brg"]))
    if d["discs"] and d["ring_gap"][1] is not None:
        if d["ring_gap"][1] > g["mesh_clear"] + SLACK:
            m_bad.append("a disc is %.3f mm off every ring pin at some step (mesh_clear %.2f + %.2f): no mesh"
                         % (d["ring_gap"][1], g["mesh_clear"], SLACK))
        if d["out_gap"][1] > g["out_hole_clear"] / 2 + SLACK:
            o_bad.append("no output pin within %.3f mm of its hole wall at some step (out_hole_clear / 2 = %.2f + %.2f)"
                         % (d["out_gap"][1], g["out_hole_clear"] / 2, SLACK))
    d["ring_gap"] = [None if v is None else round(v, 4) for v in d["ring_gap"]]
    d["out_gap"] = [None if v is None else round(v, 4) for v in d["out_gap"]]
    d["problems"] = r_bad + m_bad + o_bad

    def line(n, what, bad, note):
        return "[%d] %-7s %s  %s" % (n, what, "; ".join(bad) if bad else note, "FAIL" if bad else "PASS")

    fmt = lambda v: "none" if v[0] is None else "%.3f..%.3f mm" % tuple(v)   # noqa: E731
    lines = [line(1, "rules", r_bad, "%d lobes = ratio %g, ecc %.2f < %.2f" % (C.LOBES, M.CYC_R["ratio"], g["ecc"],
                                                                                g["ring_r"] / g["ring_pins"])),
             line(2, "mesh", m_bad, "%d discs x %d steps of one eccentric turn: 0 overlaps, nearest ring pin %s"
                  % (d["discs"], steps, fmt(d["ring_gap"]))),
             line(3, "output", o_bad, "nearest output pin %s; disc bearings clear of the eccentrics" % fmt(d["out_gap"]))]
    return not d["problems"], lines, d


def main():
    ok, lines, _d = mesh()
    for ln in lines:
        print(ln)
    print("CYCLOID %s: %s" % (M.VARIANT.lower(), "PASS" if ok else "FAIL"))
    sys.stdout.flush()
    return 0 if ok else 1


if __name__ == "__main__" and not os.environ.get("QC_IMPORT"):
    rc = main()
    if rc:
        sys.exit(rc)
