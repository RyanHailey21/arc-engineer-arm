"""Append the outer-face print reliefs to an active Rev B jaw block. Never saves.

run_jaw("list") inspects the stock or finished block; run_jaw("apply") edits original stock.
All sketch expressions are in the left-jaw convention. Reflection is applied to Y only.
"""
import math

import adsk.core as C
import adsk.fusion as F


MODE = "list"
LINEAGES = {"L": "9jxUozqyT_qs53a9IWErsw", "R": "-FqalFr9QmueYJfkrbNhSw"}
V = C.ValueInput.createByString
P = C.Point3D.create


def profile(design, title, vertices, arc_edge, through, radius, sign):
    """Dimension the vertices and arc radius. The through-point picks the minor-arc branch."""
    root = design.rootComponent
    sketch = root.sketches.add(root.xYConstructionPlane)
    sketch.name = title + " profile"
    datum = sketch.sketchPoints.add(P(-100, -100, 0))
    datum.isFixed = True
    points = []
    units = design.unitsManager
    for i, (x, y) in enumerate(vertices):
        y = y if sign == 1 else "-(" + y + ")"
        xx, yy = [units.evaluateExpression(expr, "mm") for expr in (x, y)]
        point = sketch.sketchPoints.add(P(xx + .031*(i+1), yy + .043*(i+1), 0))
        for direction, expr, loc in [
            (F.DimensionOrientations.HorizontalDimensionOrientation, x, P(xx, yy-1, 0)),
            (F.DimensionOrientations.VerticalDimensionOrientation, y, P(xx-1, yy, 0)),
        ]:
            dim = sketch.sketchDimensions.addDistanceDimension(datum, point, direction, loc)
            dim.parameter.expression = "1000 mm + (" + expr + ")"
        points.append(point)
    for i, start in enumerate(points):
        end = points[(i+1) % len(points)]
        if i == arc_edge:
            middle = P(units.evaluateExpression(through[0], "mm"),
                       sign*units.evaluateExpression(through[1], "mm"), 0)
            arc = sketch.sketchCurves.sketchArcs.addByThreePoints(start, middle, end)
            dim = sketch.sketchDimensions.addRadialDimension(arc, middle)
            dim.parameter.expression = radius
        else:
            sketch.sketchCurves.sketchLines.addByTwoPoints(start, end)
    if sketch.profiles.count != 1:
        raise RuntimeError("Expected one closed " + title + " profile")
    return sketch


def bands(root, sketch, title, operation, limits):
    extrudes = root.features.extrudeFeatures
    for i, (z0, z1) in enumerate(limits):
        inp = extrudes.createInput(sketch.profiles.item(0), operation)
        inp.startExtent = F.OffsetStartDefinition.create(V(z0))
        inp.setOneSideExtent(F.DistanceExtentDefinition.create(V("("+z1+") - ("+z0+")")),
                             F.ExtentDirections.PositiveExtentDirection)
        feature = extrudes.add(inp)
        feature.name = title if i == 0 else title + " (upper band)"
    sketch.isVisible = False


def run_jaw(mode=MODE):
    app = C.Application.get()
    doc = app.activeDocument
    model = F.Design.cast(app.activeProduct)
    root = model.rootComponent
    side = doc.name.rsplit("_", 1)[-1]
    if side not in LINEAGES or doc.dataFile.id != "urn:adsk.wipprod:dm.lineage:"+LINEAGES[side]:
        raise ValueError("Activate the original Rev B Jaw_Block_L or Jaw_Block_R document")
    if mode not in ("list", "apply"):
        raise ValueError(mode)
    if root.bRepBodies.count != 1:
        raise ValueError("Expected one jaw block")
    body = root.bRepBodies.item(0)
    bounds = body.preciseBoundingBox
    actual = [v*10 for pt in (bounds.minPoint,bounds.maxPoint) for v in pt.asArray()]
    expected = [117.732,1.292,-26,177,38.880,33] if side=="L" else [117.732,-38.880,-26,177,-1.292,33]
    volume = body.volume*1000
    extrudes = root.features.extrudeFeatures
    relief_names = ("Print blades cut", "Print blades cut (upper band)",
                    "Outer ear teardrop", "Outer ear teardrop (upper band)")
    corner_names = ("Pocket corner wall", "Outer ear fill", "Outer ear fill (upper band)")
    have_reliefs = [bool(extrudes.itemByName(name)) for name in relief_names]
    have_corners = [bool(extrudes.itemByName(name)) for name in corner_names]
    if any(have_reliefs) != all(have_reliefs) or any(have_corners) != all(have_corners):
        raise ValueError("Incomplete set of jaw print features")
    pending = ([] if all(have_reliefs) else list(relief_names)) + ([] if all(have_corners) else list(corner_names))
    report = dict(side=side, volume_mm3=volume, bounds_mm=actual, pending=pending)
    if mode == "list" or not pending:
        return report
    expected_stock = 40786.05 if all(have_reliefs) else 40989.6
    if abs(volume-expected_stock)>1 or max(abs(a-b) for a,b in zip(actual,expected))>.01:
        raise ValueError("Unexpected jaw stock")
    if model.timeline.markerPosition != model.timeline.count:
        raise ValueError("Move the timeline to the end first")

    sign = 1 if side=="L" else -1
    if not all(have_reliefs):
        add_reliefs(model, root, sign)
    for name, x0, x1, y0, y1, limits in [
        ("Pocket corner wall", "front_x - 0.8 mm", "front_x", "16 mm", "19.5 mm",
         [("FB_ZFB_2_Ref", "FB_ZFT_1_Ref")]),
        ("Outer ear fill", "drive_x", "rear_x", "idler_y + 2.5 mm", "top_edge",
         [("FB_ZLUG_1_Ref","FB_ZLUG_2_Ref"), ("FB_ZG_1_Ref","FB_ZG_2_Ref")]),
    ]:
        rectangle = profile(model, name, [(x0,y0),(x1,y0),(x1,y1),(x0,y1)], None,None,None,sign)
        bands(root,rectangle,name,F.FeatureOperations.JoinFeatureOperation,limits)
    model.computeAll()
    report["finished_volume_mm3"] = root.bRepBodies.item(0).volume*1000
    report["issues"] = [t.name for t in model.timeline if t.healthState != F.FeatureHealthStates.HealthyFeatureHealthState]
    if root.bRepBodies.count!=1 or abs(report["finished_volume_mm3"]-40830.20)>1 or report["issues"]:
        raise RuntimeError(str(report))
    return report


def add_reliefs(model, root, sign):
    # Lengths inside square roots are normalized to mm for Fusion's unit evaluator.
    def chord(r, dx):
        return "1 mm * sqrt((("+r+")/1 mm)^2 - (("+dx+")/1 mm)^2)"
    xs = "slot_end"
    xl, xr = xs+" - 4.6 mm", xs+" + 3 mm"
    low = "drive_y - ear_radius - 1 mm"
    yw = "gap_half - PAD_R_Ref + "+chord("pad_clear_radius","K_GRIP_Ref-slot_end")
    r = "ear_radius + 0.05 mm"
    dy = chord(r,"slot_end-drive_x")
    cut = profile(model,"Print blades cut",
                  [(xl,"-10 mm"),(xr,"-10 mm"),(xr,low),(xs,low),(xs,"drive_y - "+dy),
                   (xs,"drive_y + "+dy),(xs,yw),(xl,yw)],4,("drive_x + "+r,"drive_y"),r,sign)
    bands(root,cut,"Print blades cut",F.FeatureOperations.CutFeatureOperation,
          [("FB_ZFB_2_Ref - 1 mm","FB_ZLUG_1_Ref"),("FB_ZLUG_2_Ref","FB_ZFT_1_Ref")])

    q = "ear_radius / sqrt(2)"
    tear = profile(model,"Outer ear teardrop",
                   [("drive_x - "+q,"idler_y + "+q),
                    ("drive_x - 2*("+q+") + top_edge - idler_y","top_edge"),("drive_x","top_edge")],
                   2,("drive_x + ear_radius*cos(112.5 deg)","idler_y + ear_radius*sin(112.5 deg)"),
                   "ear_radius",sign)
    bands(root,tear,"Outer ear teardrop",F.FeatureOperations.JoinFeatureOperation,
          [("FB_ZLUG_1_Ref","FB_ZLUG_2_Ref"),("FB_ZG_1_Ref","FB_ZG_2_Ref")])


def run(context):
    return run_jaw(MODE)
