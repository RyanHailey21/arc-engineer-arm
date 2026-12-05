# -*- coding: utf-8 -*-
"""
Fit coupons: a small print of every fit in the arm, cut from the real part geometry, printed on the same plate as the parts they test.

    python -I cad/tools/run.py cad/tools/export_print.py --coupons      (writes them; no print gate needed)

A fit is where a printed part's bore, journal or hex wraps a mating part in the assembled model (STOW):
  - round: coaxial cylinders of the two parts within FIT_DR of each other in radius (bearing seats, pin and shaft bores,
    inserts, shoulder screws, journals in bores);
  - flat: facing parallel planes FLAT_GAP apart over FLAT_AREA or more (a hex in a hex bore, a key in a slot).
Screws in clearance or tapped holes are not fits (Test_Fit_Small covers those sizes). The coupon is the printed part
cut down to a zone round the fit: for a round fit a cylinder WALL mm larger than the fit and 1 mm longer each side,
for a flat fit the faces' box plus WALL. It keeps the part's own frame, so it is printed the way the part is (the
part's note in print_list.csv), and it has the part's exact bore, wall and layer direction. When both parts are
printed, both coupons are written and they test against each other; otherwise test it with the bought part.
One coupon per part and fit size (a pattern of equal holes, or the mirrored L/R part, gives one).

Why: the printed gear hex, the hub journal and the D4 pin bores were first tried on full parts (2026-11-29).
"""
import re

import FreeCAD as App
import Part

FIT_DR = 0.6         # mm radius difference that still counts as a fit (press, slip and printed clearance)
FLAT_GAP = (0.02, 0.6)
FLAT_AREA = 4.0      # mm2 of facing area
WALL = 5.0
MAX_LEN = 20.0       # a long journal is cut to this much of its length
NOT_FITS = re.compile(r"^(BHCS|SHCS|CSK|NYLOC|SET|PAN|NUT|WASHER|SCREW|ECLIP|Eclip)", re.I)
PART_SHARE = 0.6     # a coupon over this share of its part is the part: print that instead
PRINTED_SKIP = ("CAT", "RUBBER")


def _cyls(shape):
    out = []
    for f in shape.Faces:
        s = f.Surface
        if s.__class__.__name__ != "Cylinder" or not (1.0 <= s.Radius <= 30.0):
            continue
        a = App.Vector(s.Axis).normalize()
        ts = [p.dot(a) for e in f.Edges for p in e.discretize(8)]
        u0, u1, v0, v1 = f.ParameterRange
        p = f.valueAt((u0 + u1) / 2, (v0 + v1) / 2)
        d = p.sub(App.Vector(s.Center))
        radial = d.sub(App.Vector(a).multiply(d.dot(a)))
        outer = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2).dot(radial) > 0   # material inside the face: a journal
        out.append((App.Vector(s.Center), a, s.Radius, min(ts), max(ts), outer))
    return out


def _planes(shape):
    out = []
    for f in shape.Faces:
        if f.Surface.__class__.__name__ != "Plane" or f.Area < FLAT_AREA:
            continue
        if f.Area > 900.0:        # a plate's broad face is a contact, not a fit
            continue
        n = f.normalAt(*f.Surface.parameter(f.CenterOfMass))
        out.append((f, App.Vector(n).normalize()))
    return out


def _axis_dist(c1, a1, c2):
    d = c2.sub(c1)
    return d.sub(App.Vector(a1).multiply(d.dot(a1))).Length


def _key(name):
    return re.sub(r"_[LR](?=_|$)|_[LR](?=\d)|_\d+$", "", name)


def find(parts):
    """parts: {name: (kind, src, world_vis_shape, body_placement, body_vis_shape)}. Returns fit records."""
    printed = [n for n, v in parts.items() if v[0] not in PRINTED_SKIP]
    cyls, planes, boxes = {}, {}, {}
    for n, v in parts.items():
        boxes[n] = v[2].BoundBox
    fits, seen = [], set()
    for pn in printed:
        kind, src, pw, plc, pb = parts[pn]
        pbb = App.BoundBox(boxes[pn])
        pbb.enlarge(1.0)
        for qn, qv in parts.items():
            if qn == pn or NOT_FITS.match(qv[1] or "") or NOT_FITS.match(qn) or not pbb.intersect(boxes[qn]):
                continue
            if qn in printed and (qn, pn) in seen:
                continue
            if pn not in cyls:
                cyls[pn] = _cyls(pw)
            if qn not in cyls:
                cyls[qn] = _cyls(qv[2])
            found = None
            for (c1, a1, r1, t0, t1, o1) in cyls[pn]:
                for (c2, a2, r2, u0, u1, o2) in cyls[qn]:
                    if a1.cross(a2).Length > 1e-3 or abs(r1 - r2) > FIT_DR or _axis_dist(c1, a1, c2) > 0.05:
                        continue
                    s = 1.0 if a1.dot(a2) > 0 else -1.0
                    lo, hi = max(t0, min(s * u0, s * u1)), min(t1, max(s * u0, s * u1))
                    if hi - lo < 0.3:
                        continue
                    if found is None or (hi - lo) > found["len"]:
                        found = dict(kind="round", part=pn, mate=qn, c=c1, a=a1, rp=r1, rq=r2, lo=lo, hi=hi, len=hi - lo,
                                     po=o1, qo=o2)
            if found is None:
                if pn not in planes:
                    planes[pn] = _planes(pw)
                if qn not in planes:
                    planes[qn] = _planes(qv[2])
                bb, area, gaps = None, 0.0, []
                for fp, n1 in planes[pn]:
                    for fq, n2 in planes[qn]:
                        if n1.dot(n2) > -0.999:
                            continue
                        eb = App.BoundBox(fp.BoundBox)
                        eb.enlarge(FLAT_GAP[1])
                        if not eb.intersect(fq.BoundBox):
                            continue
                        gap = abs(fq.CenterOfMass.sub(fp.CenterOfMass).dot(n1))
                        if not (FLAT_GAP[0] <= gap <= FLAT_GAP[1]):
                            continue
                        com = fp.copy()
                        com.translate(App.Vector(n1).multiply(gap))
                        try:
                            a = com.common(fq).Area
                        except Part.OCCError:
                            continue
                        if a < FLAT_AREA:
                            continue
                        area += a
                        gaps.append(gap)
                        b = App.BoundBox(fp.BoundBox)
                        b.add(fq.BoundBox)
                        bb = b if bb is None else bb.united(b)
                if bb is not None and len(gaps) >= 2:          # one facing pair is a contact, a fit needs walls round it
                    found = dict(kind="flat", part=pn, mate=qn, box=bb, gap=min(gaps), area=area)
            if found:
                seen.add((pn, qn))
                fits.append(found)
    return fits


def zone(f):
    if f["kind"] == "round":
        lo, hi = f["lo"] - 1.0, f["hi"] + 1.0
        if hi - lo > MAX_LEN:
            hi = lo + MAX_LEN
        r = max(f["rp"], f["rq"]) + WALL
        base = App.Vector(f["c"]).add(App.Vector(f["a"]).multiply(lo - f["c"].dot(f["a"])))
        return Part.makeCylinder(r, hi - lo, base, f["a"])
    b = App.BoundBox(f["box"])
    b.enlarge(WALL)
    return Part.makeBox(b.XLength, b.YLength, b.ZLength, App.Vector(b.XMin, b.YMin, b.ZMin))


def side(f, who):
    """(own radius, other's radius, own surface is a journal) of a round fit, seen from `who` (its part or its mate)."""
    if who == f["part"]:
        return f["rp"], f["rq"], f["po"]
    return f["rq"], f["rp"], f["qo"]


def label(f, who=None):
    if f["kind"] == "round":
        return "D%g" % round(2 * side(f, who or f["part"])[0], 2)
    return "flat%.2f" % f["gap"]


def _sig(shape, f, mate_src, who):
    """Geometry signature: equal coupons (a pattern of equal holes, mirrored or repeated parts) print once."""
    b = shape.BoundBox
    return (round(shape.Volume / 5.0), tuple(sorted(round(x, 0) for x in (b.XLength, b.YLength, b.ZLength))),
            label(f, who), mate_src)


def coupons(parts):
    """[(file stem, part, mate, shape in the part's body frame, what)]: one per distinct coupon geometry. A coupon that
    would be most of its part (a washer, a sleeve, a short spacer) is skipped: print the part itself."""
    out, sigs, stems = [], {}, set()
    printed = {n for n, v in parts.items() if v[0] not in PRINTED_SKIP}
    for f in find(parts):
        z = zone(f)
        for who, other in ((f["part"], f["mate"]), (f["mate"], f["part"])):
            if who not in printed:
                continue
            kind, src, w, plc, body = parts[who]
            zb = z.copy()
            zb.Placement = plc.inverse().multiply(zb.Placement)
            try:
                c = body.common(zb)
            except Part.OCCError:
                continue
            if c.isNull() or c.Volume < 5.0 or c.Volume > PART_SHARE * body.Volume:
                continue
            mate_src = parts[other][1] if other not in printed else _key(other)
            sg = _sig(c, f, mate_src, who)
            if sg in sigs:
                sigs[sg].append(who)
                continue
            sigs[sg] = [who]
            c = c.removeSplitter()
            if f["kind"] == "round":
                r_own, r_other, journal = side(f, who)
                what = "D%.2f %s on %s D%.2f (%s)" % (2 * r_own, "journal" if journal else "bore", other,
                                                    2 * r_other, "printed: test with its coupon" if other in printed else "bought: test with the real part")
            else:
                what = "flat fit, %.2f mm gap, on %s (%s)" % (f["gap"], other, "printed: test with its coupon" if other in printed else "bought: test with the real part")
            stem = "Coupon_%s_%s_%s" % (who, label(f, who).replace(".", "p"), re.sub(r"[^A-Za-z0-9]+", "", other)[:18])
            while stem in stems:
                stem += "x"
            stems.add(stem)
            out.append([stem, who, other, c, what, sigs[sg]])
    # name every part a coupon stands for (the same fit in a mirrored or repeated part)
    return [(s, who, other, c, what + ("; also stands for %s" % ", ".join(sorted(set(same) - {who})) if len(set(same)) > 1 else ""))
            for s, who, other, c, what, same in out]
