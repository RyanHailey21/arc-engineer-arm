# -*- coding: utf-8 -*-
"""Negative test: cad/tools/fit_coupons.py (the fit finder behind `export_print.py --coupons`, TI-051) must find each
kind of fit and only fits, on small parts built in memory (no arm model):
  1. a printed block's D4.1 bore on a bought D4 pin -> one round fit, one coupon (the block's), smaller than the block;
  2. not fits: a BHCS screw in the same bore (NOT_FITS), a pin 0.8 mm smaller in radius (over FIT_DR), a pin 0.2 mm
     off the bore's axis, and two blocks with one pair of faces 0.2 mm apart (a contact, not a fit) -> none;
  3. a hex key in a hex bore with 0.2 mm side gaps -> one flat fit, gap 0.2;
  4. a printed washer on the pin: the fit is found, but its coupon would be most of the part, so none is written;
  5. a printed shaft in a printed bore -> both coupons, each named and described from its own side (the shaft's a
     journal of its own diameter, the bore's a bore of its own), also line to line (equal radii);
  6. the same block placed twice (an L/R pair) on two pins -> one coupon that also stands for the other, cut in the
     part's own frame (inside the body's box, not the world's).
Each case checks what an exported coupon set would show, so a broken finder fails here, not at the printer.
FreeCAD shapes only, a few seconds.  Exit 1 on FAIL.
    python -I cad/tools/run.py cad/tests/test_fit_coupons_defects.py
"""
import math
import os
import sys

CAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(CAD, "tools"))
import FreeCAD as App  # noqa: E402
import Part  # noqa: E402
import fit_coupons as FC  # noqa: E402

V = App.Vector
fails = []


def entry(kind, src, body, at=None):
    """fit_coupons' part tuple: (kind, src, world shape, body placement, body shape)."""
    plc = App.Placement(at or V(0, 0, 0), App.Rotation())
    w = body.copy()
    w.Placement = plc.multiply(w.Placement)
    return (kind, src, w, plc, body)


def block(r_bore):
    b = Part.makeBox(30, 30, 20, V(-15, -15, 0))
    return b.cut(Part.makeCylinder(r_bore, 20, V(0, 0, 0)))


def pin(r, dx=0.0):
    return Part.makeCylinder(r, 30, V(dx, 0, -5))


def hexagon(af, h, z0):
    r = af / math.sqrt(3.0)
    pts = [V(r * math.cos(math.radians(60 * i)), r * math.sin(math.radians(60 * i)), z0) for i in range(7)]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, h))


def expect(name, ok, detail=""):
    print("  %-62s %s%s" % (name, "ok" if ok else "WRONG", "" if ok else "   " + detail))
    if not ok:
        fails.append(name)


def fits_of(parts):
    return FC.find(parts)


# 1. bore on a bought pin
P = {"Block_A": entry("PRINT", "", block(2.05)), "Pin_D4": entry("CAT", "PIN_D4x30", pin(2.0))}
f, c = fits_of(P), FC.coupons(P)
expect("1 D4.1 bore on a bought pin: one round fit",
       len(f) == 1 and f[0]["kind"] == "round" and FC.label(f[0]) == "D4.1", repr([(x["kind"], FC.label(x)) for x in f]))
expect("1 one coupon, the block's, smaller than the block",
       len(c) == 1 and c[0][1] == "Block_A" and 5.0 < c[0][3].Volume < FC.PART_SHARE * P["Block_A"][4].Volume,
       repr([(x[0], round(x[3].Volume)) for x in c]))
expect("1 coupon text says bought: test with the real part", bool(c) and "bought" in c[0][4], c[0][4] if c else "")

# 2. not fits
for name, parts in (
        ("2 BHCS screw in the bore: not a fit",
         {"Block_A": entry("PRINT", "", block(2.05)), "BHCS_M4x30": entry("CAT", "BHCS_M4x30", pin(2.0))}),
        ("2 pin 0.8 mm smaller in radius: not a fit",
         {"Block_A": entry("PRINT", "", block(2.85)), "Pin_D4": entry("CAT", "PIN_D4x30", pin(2.05))}),
        ("2 pin 0.2 mm off the bore axis: not a fit",
         {"Block_A": entry("PRINT", "", block(2.25)), "Pin_D4": entry("CAT", "PIN_D4x30", pin(2.0, dx=0.2))}),
        ("2 one pair of faces 0.2 mm apart: a contact, not a fit",
         {"Cube_A": entry("PRINT", "", Part.makeBox(10, 10, 10)),
          "Cube_B": entry("CAT", "CUBE", Part.makeBox(10, 10, 10, V(0, 0, 10.2)))})):
    f = fits_of(parts)
    expect(name, f == [], repr([(x["kind"], x["part"], x["mate"]) for x in f]))

# 3. hex key in a hex bore
hb = Part.makeBox(30, 30, 20, V(-15, -15, 0)).cut(hexagon(5.9, 20, 0))
P = {"Hex_Block": entry("PRINT", "", hb), "Hex_Key": entry("CAT", "HEXKEY_5p5", hexagon(5.5, 30, -5))}
f = fits_of(P)
expect("3 hex key in a hex bore, 0.2 mm side gaps: one flat fit",
       len(f) == 1 and f[0]["kind"] == "flat" and abs(f[0]["gap"] - 0.2) < 0.01,
       repr([(x["kind"], round(x.get("gap", -1), 3)) for x in f]))
expect("3 its coupon is written", len(FC.coupons(P)) == 1, "")

# 4. a washer: the fit is real, but the coupon would be the part
ring = Part.makeCylinder(4.0, 3, V(0, 0, 0)).cut(Part.makeCylinder(2.05, 3, V(0, 0, 0)))
P = {"Washer_P": entry("PRINT", "", ring), "Pin_D4": entry("CAT", "PIN_D4x30", pin(2.0))}
expect("4 printed washer on a pin: fit found", len(fits_of(P)) == 1, "")
expect("4 ... but no coupon (over PART_SHARE: print the part)", FC.coupons(P) == [], repr([x[0] for x in FC.coupons(P)]))

# 5. printed shaft in a printed bore
P = {"Bore_Block": entry("PRINT", "", block(3.15)),
     "Shaft_P": entry("PRINT", "", Part.makeCylinder(3.0, 60, V(0, 0, -20)))}
c = FC.coupons(P)
who = sorted((x[1], x[4].split(" (")[0], x[0]) for x in c)
expect("5 printed D6 shaft in a printed D6.3 bore: each coupon told from its own side",
       who == [("Bore_Block", "D6.30 bore on Shaft_P D6.00", "Coupon_Bore_Block_D6p3_ShaftP"),
               ("Shaft_P", "D6.00 journal on Bore_Block D6.30", "Coupon_Shaft_P_D6_BoreBlock")], repr(who))
expect("5 ... each says printed: test with its coupon", len(c) == 2 and all("printed" in x[4] for x in c), "")
P = {"Bore_Block": entry("PRINT", "", block(3.0)),
     "Shaft_P": entry("PRINT", "", Part.makeCylinder(3.0, 60, V(0, 0, -20)))}
who = sorted((x[1], x[4].split()[1]) for x in FC.coupons(P))
expect("5 line-to-line D6 on D6: bore and journal still told apart",
       who == [("Bore_Block", "bore"), ("Shaft_P", "journal")], repr(who))

# 6. the same block twice (L/R): one coupon, cut in the part's own frame
body = block(2.05)
P = {"Block_L": entry("PRINT", "", body, V(0, 100, 50)), "Block_R": entry("PRINT", "", body, V(0, -100, 50)),
     "Pin_1": entry("CAT", "PIN_D4x30", pin(2.0), V(0, 100, 50)),
     "Pin_2": entry("CAT", "PIN_D4x30", pin(2.0), V(0, -100, 50))}
c = FC.coupons(P)
expect("6 L/R pair: one coupon that also stands for the other",
       len(c) == 1 and "also stands for Block_" in c[0][4], repr([(x[0], x[4]) for x in c]))
bb = App.BoundBox(body.BoundBox)
bb.enlarge(0.01)
expect("6 coupon in the body's frame (inside the body's box)", len(c) == 1 and bb.isInside(c[0][3].BoundBox),
       repr(c[0][3].BoundBox) if c else "")

print("FIT COUPONS DEFECTS: %s (%d wrong)" % ("FAIL" if fails else "PASS", len(fails)))
sys.exit(1 if fails else 0)
