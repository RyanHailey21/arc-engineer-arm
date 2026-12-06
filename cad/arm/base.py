# -*- coding: utf-8 -*-
"""Base: GROUND body (chassis deck, towers, J1/J2 drives) and the J1/J2 output hubs (motor_hub, joint_drive_parts).
Two base drives (params/variant.toml base_drive, $BASE_DRIVE):
  GEARED (rev B): STS3215 servo + printed m2 18T/54T spur stage on a printed drive frame per tower; the hubs carry the
         54T gears.  Mates: interfaces/drive_frame__tower.toml, base_hub__drive.toml, sts3215__cradle.toml; sizes from
         params/base_drive.toml.
  DIRECT (Fusion "Rev A"): a Damiao DM-J4340-2EC per tower, stator bolted to the tower's outboard face, output flange
         bolted to the hub flange.  Mates: interfaces/dm_j4340__tower.toml, dm_j4340__output_hub.toml.
"""
from arm.core import *  # noqa: F401,F403


def drive_layout():
    """Shoulder axis S, pinion centre and drive-frame leg points (GROUND x, z): the same on both towers."""
    S = (K["SX"], K["SZ"])
    pc = add(S, u(GEAR["pinion_angle"], GEAR_CD))
    legs = [add(S, u(a, IF_DRIVE_TOWER["pattern"]["radius"])) for a in IF_DRIVE_TOWER["pattern"]["angles_deg"]]
    return S, pc, legs


def _servo_ang():
    """Clocking of the base servos' long axis (deg, atan2(z, x)) about their spline. Rev B: the pinion direction.
    BUILD=PRINTED turns it by [shoulder_frame] servo_clock so every face of the pocket's cavity is at 45 deg (the
    frame prints standing up; at 30 deg the cavity's ceiling needed supports). Pinion, horn and its screws stay."""
    return GEAR["pinion_angle"] + (PR["shoulder_frame"]["servo_clock"] if BUILD == "PRINTED" else 0.0)


def _y_seat():
    """|y| of the base servos' horn seat: the pinion's outboard face carries the horn disc."""
    return GEAR["y0"] + GEAR["face"] + H.STS["horn_t"]


def drive_frame(sgn, extra_pts=()):
    """Printed drive frame (PETG-CF): bearing wall around S (6804 seat + outboard lip) and the STS3215 pocket that runs
    through the wall plane.  The inboard face is flat (it prints face down, no supports): three separate printed
    spacers carry it off the tower, with M3 through-bolts (interfaces/drive_frame__tower.toml).
    extra_pts: more (x, z, r) circles for the wall's outline (the printed build's foot and G1 boss)."""
    S, pc, legs = drive_layout()
    B, SR = IF_HUB_DRIVE["bearing"], IF_STS["pocket"]
    w0, w1 = B["y"]
    ang, ys = _servo_ang(), _y_seat()
    # pocket outline corners (canonical servo frame -> GROUND x, z) for the wall's hull
    c, w = SR["clearance"] + SR["wall"], H.STS["w"]
    corners = [sts_xz(px, pz, sgn, ang, *pc) for px in (H.STS["x0"] - c + 3, H.STS["x1"] + c - 3)
               for pz in (-(w + c) + 3, (w + c) - 3)]
    pts = [(S[0], S[1], DFRAME["boss_r"])] + [(x, z, DFRAME["leg_d"] / 2 + 1) for (x, z) in legs] + \
          [(x, z, 3.0) for (x, z) in corners] + list(extra_pts)
    wall = plate(pts, sgn * (w0 + w1) / 2, [(S[0], S[1], B["D"] / 2)], t=w1 - w0)
    # the servo passes through the wall plane: cut its pocket opening, then add the pocket (walls + floor)
    top_c = ys - w0                                       # wall's inboard face in the servo's canonical y
    inner = box(H.STS["x0"] - SR["clearance"], -60, -(w + SR["clearance"]), H.STS["x1"] + SR["clearance"], top_c + 1,
                w + SR["clearance"])
    wall = wall.cut(sts_place(inner, sgn * ys, sgn, ang, *pc))
    fr = wall.fuse(sts_place(sts_pocket(top_c), sgn * ys, sgn, ang, *pc))
    # bearing lip (outboard) and the M3 clearance holes through the wall at the spacer stations
    fr = fr.fuse(ring(S[0], S[1], sgn * w1, sgn * (w1 + DFRAME["lip"]), DFRAME["boss_r"] - 4, DFRAME["lip_d"] / 2))
    if BUILD == "MACHINED":
        for (x, z) in legs:
            fr = fr.cut(ycyl(x, z, sgn * (w0 - 1), sgn * (w1 + 1), IF_DRIVE_TOWER["side_b"]["clearance_d"] / 2))
    return fr.removeSplitter()


def _pocket_web(sgn, z0):
    """BUILD=PRINTED printability: solid web from the deck up to the servo pocket's underside (tilted 30 deg, it
    printed only on supports), across the bearing wall and pocket (|y| w0 .. pocket outboard face). Outboard its
    underside rises at web_slope from a toe on the bed, through the pocket's lowest outboard corner. Vertical access
    columns stay clear over the foot screws."""
    S, pc, _legs = drive_layout()
    SF = PR["shoulder_frame"]
    w0 = IF_HUB_DRIVE["bearing"]["y"][0]
    ys, ang = _y_seat(), _servo_ang()
    pk = sts_place(sts_pocket(ys - w0), sgn * ys, sgn, ang, *pc)
    pts = sorted({(round(v.X, 3), round(v.Z, 3)) for v in pk.Vertexes})
    lo = []                                                   # lower convex hull of the pocket in the xz plane
    for p in pts:
        while len(lo) >= 2 and (lo[-1][0] - lo[-2][0]) * (p[1] - lo[-2][1]) - (lo[-1][1] - lo[-2][1]) * (p[0] - lo[-2][0]) <= 0:
            lo.pop()
        lo.append(p)
    poly = [(lo[0][0], z0)] + lo + [(lo[-1][0], z0), (lo[0][0], z0)]
    yo = max(abs(v.Y) for v in pk.Vertexes)
    web = Part.Face(Part.makePolygon([V(x, 0, z) for x, z in poly])).extrude(V(0, yo - w0, 0))
    web.translate(V(0, w0, 0))
    # 45 deg outboard underside: toe on the bed at |y| yt, through the lowest pocket point at |y| yo
    k = math.tan(math.radians(SF["web_slope"]))
    zl = min(z for _x, z in lo)
    yt = yo - (zl - z0) / k
    x0_, x1_ = lo[0][0] - 5, lo[-1][0] + 5
    tri = Part.Face(Part.makePolygon([V(x0_, yt - 1, z0 - k), V(x0_, yo + 60, z0 - k),
                                      V(x0_, yo + 60, z0 + (yo + 60 - yt) * k), V(x0_, yt - 1, z0 - k)]))
    web = web.cut(tri.extrude(V(x1_ - x0_, 0, 0)))
    tall = 200.0
    for fx in SF["foot_screws_x"]:
        web = web.cut(Part.makeCylinder(SF["access_d"] / 2, tall, V(S[0] + fx, SF["foot_screw_y"], z0 + SF["ledge"][1])))
    if sgn < 0:
        web = web.mirror(V(0, 0, 0), V(0, 1, 0))
    return web


def shoulder_frame(side, sgn):
    """BUILD=PRINTED: the drive frame stands on the base plate by itself (params/printed.toml [shoulder_frame]).
    The bearing wall runs down to the deck; a foot block (inboard of the wall, under the 54T gear) and an outboard
    ledge sit on the base plate, the ledge screwed down with M3 BHCS into heat-set inserts; a rear gusset ties wall,
    foot and ledge. On the L side a boss off the wall carries the G1 ground pivot, its M4 nyloc in a nut trap.
    Prints standing on its deck face without supports: a web fills under the servo pocket (_pocket_web), the servo
    is clocked so the pocket's cavity faces are at 45 deg (_servo_ang), a haunch carries the G1 boss and the
    horizontal bearing bores have teardrop roofs.
    Replaces the tower, its 3 spacers, 2 angle brackets and their 22 screws and nuts."""
    S = (K["SX"], K["SZ"])
    sx = S[0]
    SF = PR["shoulder_frame"]
    z0 = K["DECK_Z"] + BASE_PLATE["thickness"]
    x0, x1 = sx + SF["foot_x"][0], sx + SF["foot_x"][1]
    yi, yw = SF["inner_y"], IF_HUB_DRIVE["bearing"]["y"][1]
    ylo, lt = SF["ledge"]
    gt, gz = SF["gusset"]
    G1 = add(S, u(K["V1_ANG"], K["V1_LEN"]))
    extra = [(x0 + 3, z0 + 3, 3.0), (x1 - 3, z0 + 3, 3.0), (x0 + 3, gz - 3, 3.0)]
    if side == "L":
        extra.append((G1[0], G1[1], 9.0))
    fr = drive_frame(sgn, extra)
    fr = fr.fuse(box(x0, sgn * yi, z0, x1, sgn * yw, SF["foot_top"]))                 # foot block, under the gear
    fr = fr.fuse(box(x0, sgn * yw, z0, x1, sgn * ylo, z0 + lt))                        # outboard ledge
    fr = fr.fuse(box(x0, sgn * yi, z0, x0 + gt, sgn * ylo, gz))                         # rear gusset
    fr = fr.fuse(_pocket_web(sgn, z0))                                                # printability web
    cd, chh = SF["chassis_clear"]
    for cx, cy_ in BASE_PLATE["chassis_holes"]:      # the web covers the front M4 chassis screw head: clear it
        if cx < 0:
            continue                                  # (the foot ends 1.5 mm short of the rear one)
        x, r = sx + cx, cd / 2
        cone = Part.makeCylinder(r, chh + 1, V(x, sgn * cy_, z0 - 1)).fuse(Part.makeCone(r, 0, r, V(x, sgn * cy_, z0 + chh)))
        # ...and open it inboard (a channel with a 45 deg gable roof), so no thin wall is left at the bearing wall
        gab = Part.Face(Part.makePolygon([V(x - r, 0, z0 - 1), V(x + r, 0, z0 - 1), V(x + r, 0, z0 + chh), V(x, 0, z0 + chh + r),
                                          V(x - r, 0, z0 + chh), V(x - r, 0, z0 - 1)])).extrude(V(0, cy_ - (SF["inner_y"] - 5), 0))
        gab.translate(V(0, SF["inner_y"] - 5 if sgn > 0 else -cy_, 0))
        fr = fr.cut(cone.fuse(gab))
    if SF["teardrop"]:                              # 45 deg roofs on the horizontal bores (the frame prints standing)
        B = IF_HUB_DRIVE["bearing"]
        for r, y0_, y1_ in ((B["D"] / 2, B["y"][0] - 1, B["y"][1]), (DFRAME["lip_d"] / 2, B["y"][1] - 0.01, B["y"][1] + DFRAME["lip"] + 1)):
            c45 = r * math.sqrt(0.5)
            td = Part.Face(Part.makePolygon([V(S[0] - c45, 0, S[1] + c45), V(S[0] + c45, 0, S[1] + c45),
                                             V(S[0], 0, S[1] + r * math.sqrt(2)), V(S[0] - c45, 0, S[1] + c45)]))
            td = td.extrude(V(0, y1_ - y0_, 0))
            td.translate(V(0, sgn * y0_ if sgn > 0 else -y1_, 0))
            fr = fr.cut(td)
    for fx in SF["foot_screws_x"]:
        fr = fr.cut(Part.makeCylinder(1.65, lt + 2, V(sx + fx, sgn * SF["foot_screw_y"], z0 - 1)))
    if side == "L":
        # G1 boss from the wall to the old tower's inboard face; SB5x10 thread into a nyloc in a trap open downward
        w0 = IF_HUB_DRIVE["bearing"]["y"][0]
        fr = fr.fuse(ycyl(G1[0], G1[1], -yi, -w0, 8.0))
        # haunch under the boss (it stands 15 mm off the wall): tangent at the tip, g1_haunch deeper at the wall
        hz = G1[1] - 8.0
        hn = Part.Face(Part.makePolygon([V(0, -yi, G1[1]), V(0, -w0 - 0.5, G1[1]), V(0, -w0 - 0.5, hz - SF["g1_haunch"]),
                                         V(0, -yi, hz), V(0, -yi, G1[1])])).extrude(V(16.0, 0, 0))
        hn.translate(V(G1[0] - 8.0, 0, 0))
        fr = fr.fuse(hn)
        fr = fr.cut(ycyl(G1[0], G1[1], -yi + 1, -yw - 1, 2.1))
        trap = hexhole(7.2, G1[0], G1[1], -52.3, -57.7)
        fr = fr.cut(trap.fuse(box(G1[0] - 3.6, -52.3, G1[1] - 20, G1[0] + 3.6, -57.7, G1[1])))
    # finish: prints standing on the deck face. The ledge's outboard edges stay sharp: the foot screws sit 1.85 mm
    # from them (a fillet left 0.85 mm of wall)
    ledge_edge = box(x0 - 1, sgn * (SF["foot_screw_y"] + 1.0), z0 - 1, x1 + 1, sgn * (ylo + 1), z0 + lt + 1)
    fr = soften(fr.removeSplitter(), (0, 0, -1), (ledge_edge,))
    return Part_("Shoulder_Frame_%s" % side, fr, fr, "PRINT",
                 "custom: PETG print, stands on the base plate (bearing wall + servo pocket + foot)", "pla",
                 "J%d drive: 6804 seat, STS3215 pocket; 3x M3 to the base plate" % (1 if sgn < 0 else 2))


def body_ground():
    S = (K["SX"], K["SZ"])
    sx, sz, zb = S[0], S[1], K["DECK_Z"]
    G1 = add(S, u(K["V1_ANG"], K["V1_LEN"]))
    out = []
    # --- base plate (params/arm.toml [base_plate]): carries the towers' four angle brackets, M4 to the chassis
    BP = BASE_PLATE
    x0, x1, hw, t = sx + BP["x"][0], sx + BP["x"][1], BP["half_width"], BP["thickness"]
    base = fillet_z(box(x0, -hw, zb, x1, hw, zb + t), BP["corner_r"])
    wl, ww, wr = BP["window"]
    base = base.cut(fillet_z(box(sx - wl / 2, -ww / 2, zb - 1, sx + wl / 2, ww / 2, zb + t + 1), wr))
    corners = [(sx + cx, sg * cy) for (cx, cy) in BP["chassis_holes"] for sg in (-1, 1)]
    for (x, y) in corners:
        base = base.cut(Part.makeCylinder(2.25, t + 2, V(x, y, zb - 1)))
    if BUILD == "PRINTED":       # heat-set insert holes for the shoulder frames' foot screws
        SF = PR["shoulder_frame"]
        for fx in SF["foot_screws_x"]:
            for sg in (-1, 1):
                # insert 3.8 long; the hole runs 0.7 deeper for the screw tip (0.5 mm floor left)
                base = base.cut(Part.makeCylinder(2.0, 4.51, V(sx + fx, sg * SF["foot_screw_y"], zb + t - 4.5)))
        base = soften(base, (0, 0, -1))
        out.append(Part_("Base_Plate", base, base, "PRINT", "custom: PETG print, 5 mm, 6x M3 heat-set inserts", "pla",
                         "4x M4 to chassis; carries both shoulder frames"))
    else:
        tapped = [(bx, sg * 64.5) for bx in (sx - 45, sx + 45) for sg in (-1, 1)]
        for (x, y) in tapped:
            base = base.cut(Part.makeCylinder(1.25, t + 2, V(x, y, zb - 1)))
        out.append(Part_("Base_Plate_AL5", base, base, "AL", "custom: 5 mm 6061, waterjet + tap", "alu",
                         "4x M4 to chassis; M3 tapped for the tower brackets"))
    for i, (x, y) in enumerate(corners):
        out.append(P("SHCS_M4x12_base_%d" % i, to_z(H.screw("SHCS", 4, 12, 0, -1), x, y, zb + t),
                     "CAT", "SHCS", "steel", "M4x12 into chassis", check=False))
    # --- towers + J1/J2 drives
    for side, sgn in (("L", -1), ("R", 1)):
        out += _dm_tower_side(side, sgn) if BASE_DRIVE == "DIRECT" else _geared_tower_side(side, sgn)
        # printed angle brackets (outboard) tower -> base (the printed build's shoulder frames stand on their own feet)
        for j, bx in enumerate((sx - 45, sx + 45) if BUILD == "MACHINED" else ()):
            yo0, yo1 = sgn * 52.5, sgn * 56.5
            br = box(bx - 8, yo0, zb + 5, bx + 8, yo1, zb + 25).fuse(box(bx - 8, yo0, zb + 5, bx + 8, sgn * 72.5, zb + 9))
            br = br.cut(ycyl(bx, zb + 17, yo0 - sgn, yo1 + sgn, 1.65))
            br = br.cut(Part.makeCylinder(1.65, 6, V(bx, sgn * 64.5, zb + 4)))
            br = fillet_z(br, 1.5)
            out.append(Part_("Tower_Bracket_%s%d" % (side, j), br, br, "PRINT", "custom: PETG-CF print", "pla"))
            bolt_len = TOWER_BRACKET["bolt_length"]
            out.append(P("BHCS_M3x%d_bracket_%s%d" % (bolt_len, side, j), at(H.screw("BHCS", 3, bolt_len, sgn * 49.5, sgn), bx, zb + 17),
                         "CAT", "BHCS", "steel"))
            out.append(P("Nyloc_M3_bracket_%s%d" % (side, j), at(H.nyloc(3, sgn * 56.5, sgn), bx, zb + 17),
                         "CAT", "NYLOC", "steel"))
            out.append(P("BHCS_M3x8_bracketbase_%s%d" % (side, j), to_z(H.screw("BHCS", 3, 8, 0, -1), bx, sgn * 64.5, zb + 9),
                         "CAT", "BHCS", "steel"))
    # --- G1 ground pivot (stage-1 level-keeping): spacer + shoulder screw + nyloc
    out.append(P("Spacer_G1", at((ring(0, 0, -49.5, -43.5, 4.5, 2.6),) * 2, G1[0], G1[1]), "AL", "custom: D9/D5.2 x 6 alu", "alu"))
    out.append(P("SB5x10_G1", at(H.shoulder(5, 10, 4, 8, -39.5, -1), G1[0], G1[1]), "CAT", "SB5", "steel"))
    out.append(P("Nyloc_M4_G1", at(H.nyloc(4, -52.5, -1), G1[0], G1[1]), "CAT", "NYLOC", "steel"))
    for i, cx in enumerate(BASE_PLATE["clips_x"]):
        out.append(P("Cable_Clip_Base_%d" % i, at(H.cable_clip(), sx + cx, zb + BASE_PLATE["thickness"], 0.0), "CAT", "CLIP", "pad",
                     "J1/J2 harness to the PDB"))
    return out


def _tower(side, sgn, pts_extra, holes_extra):
    """CF motor tower (3 mm plate at Y.TW): hub bore, the base drive's mounting holes (holes_extra, outline lobes
    pts_extra), the angle-bracket holes and, on the L tower, the G1 ground pivot."""
    S = (K["SX"], K["SZ"])
    sx, sz, zb = S[0], S[1], K["DECK_Z"]
    G1 = add(S, u(K["V1_ANG"], K["V1_LEN"]))
    pts = [(sx - 60, zb + 8, 3), (sx + 60, zb + 8, 3), (sx, sz, 34)] + list(pts_extra)
    holes = [(sx, sz, HUB_R + 1.5)] + list(holes_extra)
    for bx in (sx - 45, sx + 45):
        holes.append((bx, zb + 17, 1.65))
    if side == "L":
        pts.append((G1[0], G1[1], 10))
        holes.append((G1[0], G1[1], 2.1))
    tw = plate(pts, sgn * abs(Y["TW"]), holes, pockets=[((sx - 30, zb + 22, 6), (sx + 30, zb + 22, 6))])
    return Part_("Tower_%s_CF3" % side, tw, tw, "CF", "custom: 3 mm CF plate (DXF)", "cf")


def _geared_tower_side(side, sgn):
    """GEARED: one tower + its J1/J2 drive (STS3215 -> 18T pinion -> 54T gear on the hub, all on the drive frame)."""
    S = (K["SX"], K["SZ"])
    sx, sz = S
    out = []
    _S, pc, legs = drive_layout()
    ang, ys = GEAR["pinion_angle"], _y_seat()
    y_tw_in, y_tw_out = abs(Y["TW"]) - T / 2, abs(Y["TW"]) + T / 2
    LT, B = IF_DRIVE_TOWER, IF_HUB_DRIVE["bearing"]
    jn = 1 if sgn < 0 else 2
    if BUILD == "PRINTED":
        out.append(shoulder_frame(side, sgn))
        SF = PR["shoulder_frame"]
        z0 = K["DECK_Z"] + BASE_PLATE["thickness"]
        for i, fx in enumerate(SF["foot_screws_x"]):
            x, y = sx + fx, sgn * SF["foot_screw_y"]
            out.append(P("BHCS_M3x%d_foot_%s%d" % (SF["bolt_length"], side, i),
                         to_z(H.screw("BHCS", 3, SF["bolt_length"], 0, -1), x, y, z0 + SF["ledge"][1]), "CAT", "BHCS", "steel"))
            out.append(P("Insert_M3_base_%s%d" % (side, i), to_z((ring(0, 0, -3.8, 0, 2.0, 1.25),) * 2, x, y, z0),
                         "CAT", "INSERT", "brass", "heat-set into the base plate"))
    else:
        out.append(_tower(side, sgn, [(x, z, 7) for (x, z) in legs], [(x, z, LT["side_a"]["clearance_d"] / 2) for (x, z) in legs]))
        fr = drive_frame(sgn)
        out.append(Part_("Drive_Frame_%s" % side, fr, fr, "PRINT", "custom: PETG-CF print, flat back (prints face down, no supports), 3x M3 through holes", "pla",
                         "J%d bearing wall + STS3215 cradle" % jn))
        f, sp, w0, w1 = LT["fastener"], LT["spacer"], B["y"][0], B["y"][1]
        for i, (x, z) in enumerate(legs):
            s = ring(x, z, sgn * y_tw_out, sgn * w0, sp["od"] / 2, sp["clearance_d"] / 2)
            out.append(Part_("Spacer_DF_%s%d" % (side, i), s, s, "PRINT",
                             "custom: printed tube D%g x %.1f, M3 clearance" % (sp["od"], w0 - y_tw_out), "pla",
                             "drive frame %s off the tower" % side))
            out.append(P("BHCS_M3x%d_frame_%s%d" % (f["length"], side, i),
                         at(H.screw("BHCS", 3, f["length"], sgn * y_tw_in, sgn), x, z), "CAT", "BHCS", "steel"))
            out.append(P("Nyloc_M3_frame_%s%d" % (side, i), at(H.nyloc(3, sgn * w1, sgn), x, z), "CAT", "NYLOC", "steel"))
    # 6804 bearing in the frame wall (outer race static; the hub's journal turns in it)
    out.append(P("Brg_6804_J%d" % jn, at(H.bearing(B["d"], B["D"], B["B"], sgn * B["y"][0], sgn), sx, sz), "CAT", "6804ZZ", "alu"))
    # servo, its horn, the pinion and the screws (the servo turns its pinion; modelled static at the STOW clocking)
    sv, svc = H.sts3215(0.0, -1)
    sa = _servo_ang()
    out.append(Part_("J%d_Servo_STS3215" % jn, sts_place(sv, sgn * ys, sgn, sa, *pc), sts_place(svc, sgn * ys, sgn, sa, *pc),
                     "CAT", "STS3215", "motor", "J%d drive, 3:1 through the 18T/54T stage" % jn))
    hv, hc = H.sts_horn(0.0, -1)
    out.append(Part_("Servo_Horn_STS_J%d" % jn, sts_place(hv, sgn * ys, sgn, ang, *pc), sts_place(hc, sgn * ys, sgn, ang, *pc),
                     "CAT", "HORN-25T", "alu", "supplied with the servo"))
    out += sts_case_screws("J%d" % jn, sgn * ys, sgn, sa, *pc)
    m, zp = GEAR["module"], GEAR["z_pinion"]
    y_g0, y_g1 = sgn * GEAR["y0"], sgn * (GEAR["y0"] + GEAR["face"])
    pv, pchk, _rp = H.spur_gear(m, zp, min(y_g0, y_g1), max(y_g0, y_g1), 4.0, phase=ang + 180.0 + 180.0 / zp)   # a gap faces the 54T gear
    hp = IF_STS["horn"]
    for a in hp["angles_deg"]:
        px, pz = sts_xz(hp["pcd"] / 2 * math.cos(math.radians(a)), hp["pcd"] / 2 * math.sin(math.radians(a)), sgn, ang)
        pv = pv.cut(ycyl(px, pz, y_g0 - sgn, y_g1 + sgn, 1.65)).cut(ycyl(px, pz, y_g0 - sgn, sgn * (GEAR["y0"] + 3.0), 3.0))
        pchk = pchk.cut(ycyl(px, pz, y_g0 - sgn, y_g1 + sgn, 1.65)).cut(ycyl(px, pz, y_g0 - sgn, sgn * (GEAR["y0"] + 3.0), 3.0))
    out.append(P("Pinion_m2_%dT_J%d" % (zp, jn), at((pv, pchk), *pc), "PRINT", "custom: PA12 / PETG-CF print, m2 %dT, 4x M3 cbore" % zp, "pom"))
    for k, a in enumerate(hp["angles_deg"]):
        px, pz = sts_xz(hp["pcd"] / 2 * math.cos(math.radians(a)), hp["pcd"] / 2 * math.sin(math.radians(a)), sgn, ang, *pc)
        out.append(P("BHCS_M3x8_pinion_J%d_%d" % (jn, k), at(H.screw("BHCS", 3, 8, sgn * (GEAR["y0"] + 3.0), sgn), px, pz),
                     "CAT", "BHCS", "steel"))
    return out


def motor_hub(sgn, journal=False):
    """J1/J2 output hub (6061, turned): flange inside the tower bore, then the stub (interfaces/base_hub__drive.toml)
    - D28 collar, 22.5 AF hex for the 54T gear, D22 race shoulder, D20 journal in the drive frame's 6804, M4 tapped end.
    J1: 3x M3 tapped PCD20 for UA-L + pilot.  J2: D12 h6 journal through UA-R 6701 to the crank.
    BASE_DRIVE=DIRECT: the flange-only hub on the DM-J4340 output flange instead (dm_hub)."""
    if BASE_DRIVE == "DIRECT":
        return dm_hub(sgn, journal)
    st = IF_HUB_DRIVE["stub"]
    y_fl = sgn * st["collar_y"][0]                                        # flange outboard face (51.5)
    y_in = sgn * 47.0
    h = ycyl(0, 0, y_fl, y_in, PR["output_hub"]["flange_d"] / 2 if BUILD == "PRINTED" else HUB_R)
    h = h.fuse(ycyl(0, 0, sgn * st["collar_y"][0], sgn * st["collar_y"][1], st["collar_d"] / 2))
    h = h.fuse(hexhole(st["hex_af"], 0, 0, sgn * st["hex_y"][0], sgn * st["hex_y"][1]))
    h = h.fuse(ycyl(0, 0, sgn * st["shoulder_y"][0], sgn * st["shoulder_y"][1], st["shoulder_d"] / 2))   # race shoulder
    h = h.fuse(ycyl(0, 0, sgn * st["journal_y"][0], sgn * st["journal_y"][1], st["journal_d"] / 2))
    h = h.cut(ycyl(0, 0, sgn * (st["journal_y"][1] - st["end_depth"]), sgn * (st["journal_y"][1] + 1), st["end_tap_d"] / 2))
    parts = []
    h = _hub_inboard(h, sgn, journal, y_in, y_fl)
    name = "J2_Output_Hub_Journal" if journal else "J1_Output_Hub"
    if BUILD == "PRINTED":
        parts.append(Part_(name, h.removeSplitter(), h.removeSplitter(), "PRINT",
                           "custom: PETG print, " + ("10 AF hex drives crank R" if journal else "14 AF hex pilot in UA-L, D12 seat for crank L's 6701") + "; prints journal end down", "pla"))
    else:
        parts.append(Part_(name, h.removeSplitter(), h.removeSplitter(), "AL", "custom: 6061 turned + milled hex", "alu"))
    return parts


def _hub_inboard(h, sgn, journal, y_in, y_fl):
    """Inboard side of either base drive's hub (the same on GEARED and DIRECT: the upper arm and crank don't change).
    J1: pilot into UA-L + 3x M3 tapped PCD20.  J2: D12 h6 journal through the UA-R 6701, drive flat, M4 tapped end.
    BUILD=PRINTED (params/printed.toml): J1's pilot is a 14 AF hex in UA-L, then a D14 shoulder and a D12 seat for
    crank L's 6701 (crank L turns with J2 on it); J2's journal ends in a 10 AF hex that drives crank R."""
    if BUILD == "PRINTED":
        if not journal:
            jp = PR["j1_pilot"]
            sh_d, sh_y0, sh_y1 = jp["shoulder"]
            hx = hexhole(jp["hex_af"], 0, 0, y_in, sgn * sh_y0)
            hx.rotate(V(0, 0, 0), V(0, 1, 0), 30)       # flats toward the 3 M3 screws (as UA-L's hole)
            h = h.fuse(hx)
            h = h.fuse(ycyl(0, 0, sgn * sh_y0, sgn * sh_y1, sh_d / 2))
            h = h.fuse(ycyl(0, 0, sgn * sh_y1, sgn * jp["end_y"], jp["round_d"] / 2))
            for a_ in UA_HUB_SCREWS:
                p = u(a_, 10.0)
                h = h.cut(ycyl(p[0], p[1], y_in, y_fl, 1.25))
            h = h.cut(ycyl(0, 0, sgn * (jp["end_y"] - 0.01), sgn * (jp["end_y"] + 9.5), 1.7))   # M4 tapped end
        else:
            cy = PR["crank_yoke"]
            hx0, hx1 = cy["hub_hex_y"]
            h = h.fuse(ycyl(0, 0, y_in, sgn * hx1, 6.0))
            h = h.fuse(hexhole(cy["hub_hex_af"], 0, 0, sgn * hx1, sgn * hx0))
            h = h.cut(ycyl(0, 0, sgn * (hx0 - 0.01), sgn * (hx0 + 9.5), 1.7))               # M4 tapped end
        return h
    if not journal:
        h = h.fuse(ycyl(0, 0, y_in, sgn * 44.5, 6.0))                     # pilot into UA-L
        for a_ in UA_HUB_SCREWS:
            p = u(a_, 10.0)
            h = h.cut(ycyl(p[0], p[1], y_in, y_fl, 1.25))                 # 4.5 drill (full flange): 3 mm of thread
    else:
        h = h.fuse(ycyl(0, 0, y_in, sgn * 33.0, 6.0))                      # D12 journal
        fy = sorted((sgn * 32.5, sgn * 36.5))
        tool = box(5.5, fy[0], -7, 7.0, fy[1], 7)
        if BASE_DRIVE == "GEARED":
            runout = IF_HUB_DRIVE["stub"]["flat_runout"]
            end = sgn * 36.5
            corners = [V(5.5, end - sgn * runout, -7), V(5.5, end, -7), V(5.5 + runout, end, -7)]
            ramp = Part.Face(Part.makePolygon(corners + corners[:1])).extrude(V(0, 0, 14))
            tool = tool.cut(ramp)
        h = h.cut(tool)
        h = h.cut(ycyl(0, 0, sgn * 33.0, sgn * 42.5, 1.7))               # M4 tapped end, 9.5 drill: 8 thread > 7.2 screw
    return h


def joint_drive_parts(sgn, jn):
    """What turns with the J1 (UPPER) / J2 (CRANK) hub besides the hub itself: GEARED the 54T gear + its end screw
    (drive_gear_parts); DIRECT the DM-J4340 output flange (rotor) + the hub screws and dowels (dm_output_parts)."""
    return dm_output_parts(sgn, jn) if BASE_DRIVE == "DIRECT" else drive_gear_parts(sgn, jn)


def drive_gear_parts(sgn, jn):
    """54T m2 gear on the hub stub's hex (turns with the joint's body) + the M4 end screw and spacer that clamp the
    bearing's inner race against the hex shoulder."""
    m, zg = GEAR["module"], GEAR["z_gear"]
    y0, y1 = sgn * GEAR["y0"], sgn * (GEAR["y0"] + GEAR["face"])
    g, gc, _rp = H.spur_gear(m, zg, min(y0, y1), max(y0, y1), 4.0, phase=GEAR["pinion_angle"])     # a tooth faces the pinion at STOW
    hx = hexhole(IF_HUB_DRIVE["gear_bore"]["hex_af"], 0, 0, y0 - sgn, y1 + sgn)
    g, gc = g.cut(hx), gc.cut(hx)
    n, r, rr = GEAR["lightening"]
    for k in range(int(n)):
        p = u(30 + 360.0 * k / n, rr)
        g, gc = g.cut(ycyl(p[0], p[1], y0 - sgn, y1 + sgn, r)), gc.cut(ycyl(p[0], p[1], y0 - sgn, y1 + sgn, r))
    out = [Part_("Drive_Gear_m2_%dT_J%d" % (zg, jn), g, gc, "PRINT", "custom: PA12 / PETG-CF print, m2 %dT, %g AF hex bore" % (zg, IF_HUB_DRIVE["gear_bore"]["hex_af"]), "pom")]
    es = IF_HUB_DRIVE["end_screw"]
    race = sgn * IF_HUB_DRIVE["bearing"]["y"][1]
    head = race + sgn * es["spacer_t"]
    spacer = ring(0, 0, race, head, es["spacer_od"] / 2, es["spacer_id"] / 2)
    out.append(Part_("Spacer_6804_J%d" % jn, spacer, spacer, "AL", "custom: 6061 inner-race retainer", "alu"))
    out.append(P("SHCS_M%dx%d_hub_J%d" % (es["size"], es["length"], jn),
                 H.screw("SHCS", es["size"], es["length"], head, -sgn), "CAT", "SHCS", "steel",
                 "clamps 6804 inner race through retaining spacer"))
    return out


# ---------------------------------------------------------------- BASE_DRIVE=DIRECT: Damiao DM-J4340-2EC per tower
def _dm_angles(angles, sgn):
    """Pattern angles of the R motor -> this side's motor (the L motor is turned 180 deg about z: a -> 180 - a)."""
    return [(180.0 - a if sgn < 0 else a) for a in angles]


def _dm_motor_placement(sgn, x=0.0, z=0.0):
    """Vendor frame (axis +y, output face y=0, body +y) -> output face at |y| = output_face_y, body outboard."""
    return App.Placement(V(x, sgn * IF_DM_TOWER["motor"]["output_face_y"], z), App.Rotation(V(0, 0, 1), 180 if sgn < 0 else 0))


_DM = {}


def dm_split():
    """DM-J4340 vendor model (vendor frame) split into the stator and the output flange (rotor): the rotor is the
    vendor geometry within the output radius (+0.15) from the output face to the bottom of its tapped holes."""
    if "s" not in _DM:
        mo, fl = IF_DM_TOWER["motor"], IF_DM_HUB["side_b"]
        m = H.vendor("DM4340")
        cut = Part.makeCylinder(mo["output_r"] + 0.15, fl["thread_depth"] + 0.15, V(0, -0.1, 0), V(0, 1, 0))
        _DM["s"] = m.cut(cut)
        _DM["r"] = m.common(cut)
    return _DM["s"].copy(), _DM["r"].copy()


def _dm_tower_side(side, sgn):
    """DIRECT: one tower (stator screw circle + dowels from interfaces/dm_j4340__tower.toml) and its DM-J4340 stator."""
    S = (K["SX"], K["SZ"])
    sx, sz = S
    I, out = IF_DM_TOWER, []
    jn = 1 if sgn < 0 else 2
    mo, dw, f = I["motor"], I["dowels"], I["fastener"]
    screws = [add(S, u(a, I["pattern"]["radius"])) for a in _dm_angles(I["pattern"]["angles_deg"], sgn)]
    dowels = [add(S, u(a, dw["radius"])) for a in _dm_angles(dw["angles_deg"], sgn)]
    y_tw_in = abs(Y["TW"]) - T / 2
    out.append(_tower(side, sgn, [], [(x, z, I["side_a"]["clearance_d"] / 2) for (x, z) in screws] +
                      [(x, z, dw["d"] / 2) for (x, z) in dowels]))
    # stator: vendor geometry (vis); check solid = front ring around the output flange (tapped screw circle and dowel
    # holes from the interface) + the housing behind the rotor's tapped holes
    st, _rot = dm_split()
    st.Placement = _dm_motor_placement(sgn, sx, sz).multiply(st.Placement)
    y_st, y_rr = mo["stator_face_y"], mo["output_face_y"] + IF_DM_HUB["side_b"]["thread_depth"] + 0.5
    chk = ring(sx, sz, sgn * y_st, sgn * y_rr, mo["housing_r"], mo["output_r"] + 0.5)
    chk = chk.fuse(ycyl(sx, sz, sgn * y_rr, sgn * (mo["output_face_y"] + mo["length"]), mo["housing_r"]))
    sb = I["side_b"]
    for (x, z) in screws:
        chk = chk.cut(ycyl(x, z, sgn * (y_st - 0.1), sgn * (y_st + sb["thread_depth"]), sb["drill_d"] / 2))
    for (x, z) in dowels:
        chk = chk.cut(ycyl(x, z, sgn * (y_st - 0.1), sgn * (dw["y"][1] + 0.5), dw["d"] / 2))
    out.append(Part_("J%d_Motor_DM-J4340_stator" % jn, st, chk.removeSplitter(), "CAT", "DM-J4340-2EC", "motor",
                     "J%d direct drive; rotor (output flange) turns with the hub" % jn))
    for i, (x, z) in enumerate(screws):
        out.append(P("BHCS_M3x%d_motor%s_%d" % (f["length"], side, i), at(H.screw("BHCS", 3, f["length"], sgn * y_tw_in, sgn), x, z),
                     "CAT", "BHCS", "steel"))
    for i, (x, z) in enumerate(dowels):
        out.append(P("Dowel_3x7_motor%s_%d" % (side, i), at(H.dowel(dw["d"], sgn * dw["y"][0], sgn * dw["y"][1]), x, z),
                     "CAT", "DOWEL", "steel", "ISO 8734 3x7 (McMaster 91595A113)"))
    return out


def dm_hub(sgn, journal=False):
    """DIRECT J1/J2 output hub (6061, turned + drilled): flange inside the tower bore, bolted to the DM-J4340 output
    flange (interfaces/dm_j4340__output_hub.toml: 6x M3 counterbored from the inboard side on PCD27, 3x D4 dowels on
    PCD24); the inboard side (UA-L pilot + screws / J2 journal) is the GEARED hub's."""
    I = IF_DM_HUB
    F, dw, sa = I["flange"], I["dowels"], I["side_a"]
    y_fl, y_in = sgn * F["face_y"], sgn * F["inboard_y"]
    h = ycyl(0, 0, y_fl, y_in, F["radius"])
    for a in _dm_angles(I["pattern"]["angles_deg"], sgn):
        p = u(a, I["pattern"]["radius"])
        h = h.cut(ycyl(p[0], p[1], y_fl, y_in, sa["clearance_d"] / 2)).cut(
            ycyl(p[0], p[1], y_in, sgn * F["counterbore_seat_y"], sa["counterbore_d"] / 2))
    for a in _dm_angles(dw["angles_deg"], sgn):
        p = u(a, dw["radius"])
        h = h.cut(ycyl(p[0], p[1], y_fl, sgn * dw["y"][0], dw["d"] / 2))
    h = _hub_inboard(h, sgn, journal, y_in, y_fl)
    name = "J2_Output_Hub_Journal" if journal else "J1_Output_Hub"
    return [Part_(name, h.removeSplitter(), h.removeSplitter(), "AL", "custom: 6061 turned + drilled", "alu",
                  "bolts to the DM-J4340 output flange")]


def dm_output_parts(sgn, jn):
    """DIRECT: the DM-J4340 output flange (rotor, turns with the hub; in the driven body's frame) + the hub's 6 SHCS
    and 3 dowels into it."""
    I = IF_DM_HUB
    mo, sb, dw, f = IF_DM_TOWER["motor"], I["side_b"], I["dowels"], I["fastener"]
    _st, rot = dm_split()
    rot.Placement = _dm_motor_placement(sgn).multiply(rot.Placement)
    y0, y1 = sgn * mo["output_face_y"], sgn * (mo["output_face_y"] + sb["thread_depth"])
    chk = ycyl(0, 0, y0, y1, mo["output_r"] - 0.1)
    for a in _dm_angles(I["pattern"]["angles_deg"], sgn):
        p = u(a, I["pattern"]["radius"])
        chk = chk.cut(ycyl(p[0], p[1], y0 - sgn, y1 + sgn, sb["drill_d"] / 2))
    for a in _dm_angles(dw["angles_deg"], sgn):
        p = u(a, dw["radius"])
        chk = chk.cut(ycyl(p[0], p[1], y0 - sgn, sgn * (dw["y"][1] + 0.5), dw["d"] / 2))
    out = [Part_("J%d_Motor_DM-J4340_rotor" % jn, rot, chk.removeSplitter(), "CAT", "DM-J4340-2EC", "motor",
                 "output flange of the vendor model (mass share: params/actuators.toml DM_J4340.rotor_share)")]
    y_seat = sgn * I["flange"]["counterbore_seat_y"]
    for i, a in enumerate(_dm_angles(I["pattern"]["angles_deg"], sgn)):
        p = u(a, I["pattern"]["radius"])
        out.append(P("SHCS_M3x%d_hub_J%d_%d" % (f["length"], jn, i), at(H.screw("SHCS", 3, f["length"], y_seat, sgn), p[0], p[1]),
                     "CAT", "SHCS", "steel"))
    for i, a in enumerate(_dm_angles(dw["angles_deg"], sgn)):
        p = u(a, dw["radius"])
        out.append(P("Dowel_4x5_hub_J%d_%d" % (jn, i), at(H.dowel(dw["d"], sgn * dw["y"][0], sgn * dw["y"][1]), p[0], p[1]),
                     "CAT", "DOWEL", "steel", "ISO 8734 4x5 (McMaster 91595A123)"))
    return out
