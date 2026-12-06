# -*- coding: utf-8 -*-
"""Wrist: LEVEL (level member + J3 pitch STS3215 in its printed cradle), GRIPPER (pitch frame: shaft, clevis
plates, roll housing with the J4 roll STS3215, 6704 bearing) and the roll hub shared by every gripper variant (roll_hub_parts, built from
interfaces/roll_*.toml).  Roll-stage constants: HX, ROLL_Z, ROLL_XS.
"""
from arm.core import *  # noqa: F401,F403
from arm.base import *  # noqa: F401,F403
from arm.upper_arm import *  # noqa: F401,F403
from arm.forearm import *  # noqa: F401,F403


_W = params.load("wrist")            # params/wrist.toml
SERVO_ANG = _W["SERVO_ANG"]
HX = _W["HX"]
ROLL_Z = _W["ROLL_Z"]
ROLL_XS = _W["ROLL_XS"]
IF_J3 = iface.load("level_member__j3_cradle")
J3_SEAT = _W["J3_HORN_FACE"] - H.STS["horn_t"]   # J3 horn seat: the horn's disc face is the coupler face
J4_SEAT = ROLL_XS + 2.0 - H.STS["horn_t"]        # J4 horn seat: the horn's disc face stays at x=49 (roll hub rear face)


def _servo_rot():
    return App.Rotation(V(0, 1, 0), -SERVO_ANG)


def j3_cradle():
    """Printed J3 cradle in the servo's canonical frame: pocket (walls + floor + bottom-cap screw bosses), a rim at the
    top and four pillars up to the level member plate, each with an M3 heat-set insert."""
    J = IF_J3["pillars"]
    y_plate = (Y["ROCK"] - T / 2) - J3_SEAT                # level plate's outboard face in the servo frame (8.5)
    f0, f1 = J["flange"]
    cr = sts_pocket(f1)
    S, pc = H.STS, IF_STS["pocket"]
    m = pc["clearance"] + pc["wall"]
    xs = [p[0] for p in J["points"]]
    rim = box(min(xs) - J["d"] / 2, f0, -(S["w"] + m), max(xs) + J["d"] / 2, f1, S["w"] + m)
    rim = rim.cut(box(S["x0"] - pc["clearance"], f0 - 1, -(S["w"] + pc["clearance"]), S["x1"] + pc["clearance"], f1 + 1,
                      S["w"] + pc["clearance"]))
    cr = cr.fuse(rim)
    for (px, pz) in J["points"]:
        cr = cr.fuse(ycyl(px, pz, f0, y_plate, J["d"] / 2))
        cr = cr.cut(ycyl(px, pz, y_plate - J["insert_depth"], y_plate + 1, J["insert_d"] / 2))
    return cr.removeSplitter()


def body_level():
    yc = Y["ROCK"]
    st_pts = [sts_xz(px, pz, -1, SERVO_ANG) for (px, pz) in IF_J3["pillars"]["points"]]
    v2 = u(K["V2_ANG"], K["V2_LEN"])         # stage-2 lever (same as the rocker's: the parallelogram's far end)
    pts = [(0, 0, 14), (v2[0], v2[1], 8.5)] + [(x, z, 6) for (x, z) in st_pts]
    pl = plate(pts, yc, [(x, z, 1.65) for (x, z) in st_pts] + [(v2[0], v2[1], 2.55)])
    pl = pl.cut(hexhole(19, 0, 0, yc - 2, yc + 2))
    for (x, z) in st_pts:     # countersinks on the inboard face for ISO 10642
        pl = pl.cut(Part.makeCone(3.0, 1.5, 1.5, V(x, yc + T / 2, z), V(0, -1, 0)))
    out = [Part_("Wrist_Level_Member_CF3", pl, pl, "CF", "custom: 3 mm CF plate (DXF), hex af19", "cf")]
    out += level_hub("Level_Hub_Wrist")
    out += v2_pin("Dv2", *v2)
    sv, svc = H.sts3215(0.0, -1)
    out.append(Part_("J3_Wrist_Servo_STS3215", sts_place(sv, J3_SEAT, -1, SERVO_ANG), sts_place(svc, J3_SEAT, -1, SERVO_ANG),
                     "CAT", "STS3215", "motor"))
    cr = sts_place(j3_cradle(), J3_SEAT, -1, SERVO_ANG)
    out.append(Part_("Wrist_Servo_Cradle", cr, cr, "PRINT", "custom: PETG-CF print, 4x M3 heat-set inserts", "pla", "J3 STS3215 cradle"))
    out += sts_case_screws("J3", J3_SEAT, -1, SERVO_ANG)
    J = IF_J3["pillars"]
    for i, (x, z) in enumerate(st_pts):
        y_pl = yc - T / 2
        out.append(P("Insert_M3_j3cradle_%d" % i, at((ring(0, 0, y_pl, y_pl - 3.8, J["insert_d"] / 2, 1.25),) * 2, x, z),
                     "CAT", "INSERT", "brass"))
        out.append(P("CSK_M3x6_level_%d" % i, at(csk(3, IF_J3["fastener"]["length"], yc + T / 2, -1), x, z), "CAT", "CSK", "steel"))
    return out


def _to_roll_axis(pair):
    """Map a part built on the Y axis (servo/horn convention) onto the roll axis:
    servo Y -> +X, servo X -> Z, servo Z -> Y, then drop to z = ROLL_Z."""
    m = App.Matrix(0, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 1)
    pl = App.Placement(V(0, 0, ROLL_Z), App.Rotation()).multiply(App.Placement(m))
    out = []
    for s_ in pair[:2]:
        s_ = s_.copy()
        s_.Placement = pl.multiply(s_.Placement)
        out.append(s_)
    return out


def xcyl(x0, x1, r, y=0.0, z=ROLL_Z):
    x0, x1 = sorted((x0, x1))
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def _xscrew(name, x_head, length, y, z, kind="BHCS", direction=1):
    scr = H.screw(kind, 3, length, 0, direction)
    s2 = []
    for s_ in scr[:2]:
        s_ = s_.copy()
        s_.rotate(V(0, 0, 0), V(0, 0, 1), -90)        # +Y -> +X
        s_.translate(V(x_head, y, z))
        s2.append(s_)
    return P(name, s2, "CAT", kind, "steel")


IF_PALM = iface.load("roll_hub__gripper_palm")
IF_HORN = iface.load("roll_horn__roll_hub")


def roll_hub_parts():
    """Roll horn + 6061 roll hub + horn screws, shared by every gripper variant.  The two bolt patterns
    come from interfaces/roll_horn__roll_hub.toml (rear) and roll_hub__gripper_palm.toml (front)."""
    horn = _to_roll_axis(H.sts_horn(J4_SEAT, -1))
    for h_ in horn:                             # supplied disc clocked with its holes on 0/90/180/270 (as the vendor part)
        h_.rotate(V(0, 0, ROLL_Z), V(1, 0, 0), IF_HORN["pattern"]["angles_deg"][0] - 45.0)
    out = [P("Servo_Horn_25T_roll", horn, "CAT", "HORN-25T", "alu", "supplied with the J4 STS3215")]
    fx, fl = IF_PALM.frame_x, IF_PALM["flange"]
    RB, rx = _W["roll_bearing"], IF_HORN.frame_x
    x_wall = rx + RB["rear_wall"]                               # front of the rear wall (centre screw head face)
    x_sh = RB["x0"] + RB["B"] + RB["shoulder_gap"]              # shoulder ahead of the bearing's inner race
    # One piece, D20 journal through the 6704: it slides in from the front, onto the horn's set-screw studs.
    hub = xcyl(rx, x_sh, fl["journal_od"] / 2).fuse(xcyl(x_sh, fx - fl["thickness"], RB["shoulder_d"] / 2))
    hub = hub.fuse(xcyl(fx - fl["thickness"], fx, fl["od"] / 2)).cut(xcyl(x_wall, fx + 1, RB["hub_bore"] / 2))
    hub = hub.cut(xcyl(rx - 1, x_wall + 0.5, IF_HORN["centre_screw"]["clearance_d"] / 2))
    for (y, z) in IF_HORN.points_yz():          # stud holes through the rear wall
        hub = hub.cut(Part.makeCylinder(IF_HORN["side_b"]["clearance_d"] / 2, IF_HORN["side_b"]["depth"], V(rx - 1.0, y, z), V(1, 0, 0)))
    sa = IF_PALM["side_a"]
    for (y, z) in IF_PALM.points_yz():          # tapped M3 in the front flange only
        hub = hub.cut(Part.makeCylinder(sa["drill_d"] / 2, sa["drill_depth"], V(fx - fl["thickness"], y, z), V(1, 0, 0)))
    out.append(Part_("Roll_Hub", hub, hub, "AL", "custom: 6061 turned, D20 journal in 6704", "alu"))
    fz = IF_HORN["fastener"]
    for i, (y, z) in enumerate(IF_HORN.points_yz()):     # set-screw studs in the horn's tapped holes
        st = Part.makeCylinder(0.41 * 3, fz["length"], V(fz["head_face_x"], y, z), V(1, 0, 0))
        out.append(P("SET_M3x%d_rollhorn_%d" % (fz["length"], i), (st, st), "CAT", "SET", "steel"))
    cs = IF_HORN["centre_screw"]
    out.append(_xscrew("BHCS_M3x%d_rollhub" % cs["length"], cs["head_face_x"], cs["length"], 0.0, ROLL_Z, direction=-1))
    return out


def body_gripper():
    """Pitch frame: wrist shaft + pitch horn/coupler, clevis plates, roll
    housing with the J4 roll servo and the 6704 support bearing."""
    out = []
    # D10 shaft, stepped to D6 x 4 at the horn end so the coupler clears the commercial horn's PCD14 screws
    YF = _W["J3_HORN_FACE"]
    y_d10 = YF + 4.0                 # D10 from the wrist hub bearing's outboard face (-40): its whole inner race on D10
    sh = ycyl(0, 0, y_d10, 27.0, 5.0).fuse(ycyl(0, 0, YF, y_d10, 3.0))     # D6 step clears the M3 BHCS heads too
    # one 0.5 mm drive flat, under the _L clevis only: the shaft goes in from the _R side, and a round D10 cannot
    # pass a D-bore, so the _R clevis bore is round (assembly_check, 2026-11-29). Torque: coupler -> shaft -> _L clevis.
    # BUILD=PRINTED: pronounced flats (params/printed.toml [wrist_drive]): 1.5 on the D10, 1.0 on the D6 step
    WD = PR["wrist_drive"]
    f10 = 5.0 - (WD["d10_flat"] if BUILD == "PRINTED" else 0.5)
    f6 = 3.0 - (WD["d6_flat"] if BUILD == "PRINTED" else 0.5)
    fc = WD["clear"] if BUILD == "PRINTED" else 0.1                       # D-bore flat over the shaft flat
    sh = sh.cut(box(f10, y_d10, -6, 6.0, -21.5, 6))       # out to the D6 step, so the _L end passes the D-bore too
    sh = sh.cut(box(f6, YF - 0.5, -4, 4.0, y_d10, 4))                      # flat on the D6 step (coupler)
    sh = sh.cut(ycyl(0, 0, 25.0, 25.94, 6.0).cut(ycyl(0, 0, 24.9, 26.0, 3.5)))   # e-clip groove D7 x 0.94
    out.append(Part_("Wrist_Shaft_D10x71", sh, sh, "STEEL", "custom: cut from McMaster 6112K47 D10 h6 rod, D6x4 ground step, D-flats, e-clip groove", "steel"))
    ec = H.eclip(10, 25.0, 1)
    out.append(P("Eclip_D10_wrist", (ec[0], ycyl(0, 0, 25.0, 25.9, 8.5).cut(ycyl(0, 0, 24, 27, 3.5))), "CAT", "ECLIP", "steel"))
    out.append(P("Servo_Horn_25T_pitch", H.sts_horn(J3_SEAT, -1), "CAT", "HORN-25T", "alu", "supplied with the J3 STS3215"))
    cp = ring(0, 0, YF, YF + 2.0, 12.0, 3.075)               # D6 bore on the stepped shaft end (mid-limit 6.15)
    cp = cp.fuse(ycyl(0, 0, YF, YF + 2.0, 3.075).common(box(f6 + fc, YF, -4, 4.0, YF + 2.0, 4)))   # D-bore flat
    y_head = YF + 2.0                               # screw head face = coupler's inboard face (0.35 clear of the hub)
    for k in range(4):
        p = u(45 + 90 * k, H.HORN_PCD / 2)
        cp = cp.cut(ycyl(p[0], p[1], YF - 1, y_head + 1, 1.65))
    out.append(Part_("Wrist_Shaft_Coupler", cp, cp, "AL", "custom: 6061, D6 D-bore on the shaft step, 4x M3 clearance (horn)", "alu"))
    for k in range(4):
        p = u(45 + 90 * k, H.HORN_PCD / 2)
        out.append(P("BHCS_M3x5_horn_%d" % k, at(H.screw("BHCS", 3, 5, y_head, -1), p[0], p[1]), "CAT", "BHCS", "steel"))   # 92095A177
    cl_holes = [(20, ROLL_Z - 15), (30, ROLL_Z + 30), (48, ROLL_Z - 15), (48, ROLL_Z + 30)]   # #1 at x30: its boss clears the forearm sweep
    for side, yc in (("L", -23.5), ("R", 23.5)):
        cl = plate([(0, 0, 12), (8, ROLL_Z - 22, 4), (54, ROLL_Z - 22, 4), (54, ROLL_Z + 38, 4), (8, ROLL_Z + 38, 4)], yc,
                   [(0, 0, 5.075)] + [(x, z, 1.65) for (x, z) in cl_holes],
                   pockets=[((28, ROLL_Z + 8, 5), (40, ROLL_Z + 8, 5))])
        if side == "L":     # D-bore at mid-limit (10.15 / 4.6); the _R clevis is a plain D10.15 bore
            cl = cl.fuse(ycyl(0, 0, yc - 1.5, yc + 1.5, 5.075).common(box(f10 + fc, yc - 1.5, -6, 6.0, yc + 1.5, 6)))
        sgn = -1 if side == "L" else 1
        if side == "L":     # belt side: flush countersunk screws (the GT2 belt passes 1.5 mm outboard)
            for (x, z) in cl_holes:
                cl = cl.cut(Part.makeCone(3.0, 1.5, 1.5, V(x, -25.0, z), V(0, 1, 0)))
        out.append(Part_("Clevis_%s_CF3" % side, cl, cl, "CF", "custom: 3 mm CF plate (DXF), " +
                         ("D-bore, 4x csk" if side == "L" else "plain D10.15 bore"), "cf"))
        for j, (x, z) in enumerate(cl_holes):
            if side == "L":
                out.append(P("CSK_M3x6_clevis_%s%d" % (side, j), at(csk(3, 6, -25.0, 1), x, z), "CAT", "CSK", "steel"))
            else:
                out.append(P("BHCS_M3x6_clevis_%s%d" % (side, j), at(H.screw("BHCS", 3, 6, sgn * 25.0, -sgn), x, z),
                             "CAT", "BHCS", "steel"))
            out.append(P("Insert_M3_clevis_%s%d" % (side, j), at((ring(0, 0, sgn * 22.0, sgn * 18.2, 2.0, 1.25),) * 2, x, z),
                         "CAT", "INSERT", "brass"))
    # roll housing (PETG-CF): side walls, ear bulkhead, bearing front plate, floor
    hz0, hz1 = ROLL_Z - 22.0, ROLL_Z + 40.0
    pk = IF_STS["pocket"]
    inner = J4_SEAT + H.STS["bottom"] - 0.05  # same bottom-cap mounting stack as the other servo cradles
    rear = inner - pk["floor"]
    hs = box(rear, 20, hz0, 60, 22, hz1).fuse(box(rear, -22, hz0, 60, -20, hz1))
    hs = hs.fuse(box(53, -22, hz0, 60, 22, hz1)).fuse(box(rear, -22, hz0, 60, 22, hz0 + 3))
    # Open tray: lower the servo ahead of its bosses, then slide it back. The lead follows the rear slot.
    wx, _, wy0, wy1 = pk["window"]
    back = box(rear, -22, hz0, inner, 22, hz1).cut(box(rear - 1, wy0, ROLL_Z + wx, inner + 1, wy1, hz1 + 1))
    boss_end = J4_SEAT + H.STS["boss_y"]
    for sx, y in H.STS["screws"]:
        z = ROLL_Z + sx
        boss = xcyl(inner, boss_end, pk["boss_d"] / 2, y, z)
        if sx > wx:
            boss = boss.cut(box(inner - 1, -22, hz0, boss_end + 1, 22, z - _W["roll_tray"]["boss_flat"]))
        back = back.fuse(boss).cut(xcyl(rear - 1, boss_end + 1, IF_STS["case_screw"]["clearance_d"] / 2, y, z))
    hs = hs.fuse(back)
    RT = _W["roll_tray"]
    fy0, fy1 = abs(Y["FL"]) - 1.5 - RT["forearm_notch_gap"], abs(Y["FL"]) + 1.5 + RT["forearm_notch_gap"]
    for sg in (-1, 1):      # the forearm plates swing through the back wall as the wrist pitches (bosses are inside |y| 13.8)
        y0_, y1_ = sorted((sg * fy0, sg * fy1))
        hs = hs.cut(box(rear - 1, y0_, hz0 + 3, inner, y1_, hz1 + 1))
    RB = _W["roll_bearing"]
    x_lip = RB["x0"] - RB["lip_t"]
    hs = hs.fuse(box(x_lip, -22, hz0, RB["x0"], 22, hz1)).cut(xcyl(x_lip - 1, RB["x0"] + 1, RB["lip_d"] / 2))   # rear lip
    hs = hs.cut(xcyl(RB["x0"], 61, RB["D"] / 2))                                   # 6704 seat, pressed in from the front
    for (x, z) in cl_holes:
        for sg in (-1, 1):                          # 2 mm inside boss: 4 mm wall for the 3.8 mm insert (94180A331)
            hs = hs.fuse(ycyl(x, z, sg * 20.0, sg * 18.0, 3.6))
            hs = hs.cut(ycyl(x, z, sg * 22.5, sg * 17.5, 2.0))
    hs = hs.removeSplitter()
    out.append(Part_("Roll_Housing", hs, hs, "PRINT", "custom: PETG-CF print, M3 inserts", "pla",
                     "Print on tray floor; locally support the 2 to 2.65 mm projecting bosses."))
    sv, svc = _to_roll_axis(H.sts3215(J4_SEAT, -1))
    out.append(Part_("J4_Roll_Servo_STS3215", sv, svc, "CAT", "STS3215", "motor"))
    for p_ in sts_case_screws("J4", J4_SEAT, -1):
        v_, c_ = _to_roll_axis((p_.vis, p_.chk))
        out.append(Part_(p_.name, v_, c_, p_.kind, p_.src, p_.color, p_.note))
    brg = [b_.copy() for b_ in H.bearing(RB["d"], RB["D"], RB["B"], 0, 1)[:2]]
    for b_ in brg:
        b_.rotate(V(0, 0, 0), V(0, 0, 1), -90)
        b_.translate(V(RB["x0"], 0, ROLL_Z))
    out.append(P("Brg_Roll_6704", brg, "CAT", "6704ZZ", "alu"))
    return out
