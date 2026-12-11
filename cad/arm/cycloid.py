# -*- coding: utf-8 -*-
"""BASE_DRIVE=CYCLOIDAL (the printed prototype's J1/J2 drive, 2026-12-07): a 5010 outrunner per shoulder frame drives
the joint hub through a printed single-stage cycloidal reducer on the shoulder axis S; an absolute magnetic encoder
sits behind the motor in the encoder cap.  Sizes: params/cycloid.toml; ratings: params/actuators.toml.

Static in GROUND: frame, housing (6804, ring pins), motor can, motor stator, encoder board and cap.
With the hub (UPPER / CRANK): hub, carrier, output pins, end screw, the eccentric's 6701.
Own bodies, placed from the joint angle (cyc_placements): the two discs (J<n>_DISC_A/B) and the input (J<n>_INPUT:
eccentric, coupler, motor rotor, magnet).  For a joint angle th the discs turn by th about their own centres, which
sit ecc off S at phi (A) and phi + 180 (B), phi = -lobes * th: the true motion, so the mesh is checked at every pose.

Everything is built for the right side (+y, |y| stations) and mirrored for the left.
"""
from arm.core import *  # noqa: F401,F403

G_, EC, CP, YS, HS, CR, CN, EN, FR, MO = (CY[k] for k in ("gear", "eccentric", "coupler", "y", "housing", "carrier",
                                                             "can", "encoder", "frame", "motor"))
LOBES = G_["ring_pins"] - 1
IF_CYC_FRAME = iface.load("cycloid_housing__frame")       # housing flange <-> frame wall (probed)
IF_CYC_CAN = iface.load("motor_can__cycloid_housing")     # can flange <-> housing (probed)


def _pat(I):
    return [u(a, I["pattern"]["radius"]) for a in I["pattern"]["angles_deg"]]


def _st():
    """|y| stations of the stack (see params/cycloid.toml [y])."""
    s = {}
    s["w0"], s["w1"] = YS["wall"]
    s["b0"] = YS["bearing0"]
    s["b1"] = s["b0"] + 7.0                                   # 6804 outboard face
    s["lip1"] = s["b1"] + YS["lip_t"]
    s["c0"] = s["lip1"] + 0.3                                 # carrier disc
    s["c1"] = s["c0"] + YS["carrier_t"]
    s["hex1"] = s["b1"] + CR["hex_len"]                       # carrier hex bore end
    s["seat"] = s["hex1"] + CR["web_t"]                       # end-screw head seat = 6701 inboard face
    s["shelf"] = s["c1"] + YS["cavity_gap"]                   # ring pins stand on it
    s["dB0"] = s["shelf"] + G_["disc_gap"]
    s["dB1"] = s["dB0"] + G_["disc_t"]
    s["dA0"] = s["dB1"] + G_["disc_gap"]
    s["dA1"] = s["dA0"] + G_["disc_t"]
    s["h1"] = s["shelf"] + G_["ring_pin_len"] - G_["ring_pin_socket"]   # housing outboard face = can flange
    s["fl0"] = s["dA1"] + 0.5                                 # eccentric drive flange
    s["fl1"] = s["fl0"] + EC["flange_t"]
    s["cp0"] = s["fl1"] + CP["gap"]
    s["bell"] = s["cp0"] + CP["t"]                            # motor bell face
    s["rim"] = s["bell"] + MO["bell_len"]                     # bell's open rear rim
    s["base0"] = s["bell"] + MO["length"] - MO["base_t"]
    s["base1"] = s["bell"] + MO["length"]                     # motor base face = can end plate inboard face
    s["end1"] = s["base1"] + CN["end_t"]
    s["mag0"] = s["base1"] + MO["shaft_tail"] + 0.8
    s["mag1"] = s["mag0"] + EN["magnet"][1]
    s["pcb0"] = s["mag1"] + EN["air_gap"] + EN["chip_h"]        # board's component face (chip toward the magnet)
    s["pcb1"] = s["pcb0"] + EN["board"][2]
    s["cap1"] = s["pcb1"] + EN["board_gap"] + EN["cap_t"]
    return s


def _m(shape, sgn):
    return shape.mirror(V(0, 0, 0), V(0, 1, 0)) if sgn < 0 else shape


def _mp(pair, sgn):
    return [_m(s, sgn) for s in pair[:2]]


def _circ(n, r, a0=0.0):
    return [u(a0 + 360.0 * k / n, r) for k in range(int(n))]


def _prism(pts, y0, y1, spline=False):
    """Closed xz profile [(x, z)] extruded y0..y1."""
    vs = [V(x, 0, z) for x, z in pts]
    if spline:
        c = Part.BSplineCurve()
        c.interpolate(vs, PeriodicFlag=True)
        w = Part.Wire([c.toShape()])
    else:
        w = Part.makePolygon(vs + vs[:1])
    s = Part.Face(w).extrude(V(0, y1 - y0, 0))
    s.translate(V(0, y0, 0))
    return s


def disc_profile(turn_deg=0.0, per_lobe=14):
    """Cycloid disc outline about its own centre.  The ring pins' centres, seen from a disc that sits ecc off S at phi
    and is turned by -phi/lobes, all run on one closed curve; the outline is that curve moved inward by the pin
    radius (+ mesh_clear).  So it meshes for exactly that motion (cyc_placements)."""
    R, e, rp = G_["ring_r"], G_["ecc"], G_["pin_d"] / 2 + G_["mesh_clear"]
    n, M = LOBES, LOBES * per_lobe
    q = []
    for i in range(M):
        ph = 2 * math.pi * n * i / M
        a = ph / n
        px, pz = R - e * math.cos(ph), -e * math.sin(ph)
        q.append((px * math.cos(a) - pz * math.sin(a), px * math.sin(a) + pz * math.cos(a)))
    out, t = [], math.radians(turn_deg)
    for i in range(M):
        (x0, z0), (x1, z1), (x, z) = q[i - 1], q[(i + 1) % M], q[i]
        tx, tz = x1 - x0, z1 - z0
        L = math.hypot(tx, tz)
        nx, nz = -tz / L, tx / L
        if nx * x + nz * z > 0:
            nx, nz = -nx, -nz
        x, z = x + rp * nx, z + rp * nz
        out.append((x * math.cos(t) - z * math.sin(t), x * math.sin(t) + z * math.cos(t)))
    return out


# ------------------------------------------------------------------ static side (GROUND)
def frame_foot_fasteners(side, sgn):
    """A printed shoulder frame's foot screws and their heat-set inserts in the base plate (either printed drive)."""
    SF, sx, z0, out = PR["shoulder_frame"], K["SX"], K["DECK_Z"] + BASE_PLATE["thickness"], []
    for i, fx in enumerate(SF["foot_screws_x"]):
        x, y = sx + fx, sgn * SF["foot_screw_y"]
        out.append(P("BHCS_M3x%d_foot_%s%d" % (SF["bolt_length"], side, i),
                     to_z(H.screw("BHCS", 3, SF["bolt_length"], 0, -1), x, y, z0 + SF["ledge"][1]), "CAT", "BHCS", "steel"))
        out.append(P("Insert_M3_base_%s%d" % (side, i), to_z((ring(0, 0, -3.8, 0, 2.0, 1.25),) * 2, x, y, z0),
                     "CAT", "INSERT", "brass", "heat-set into the base plate"))
    return out


def cyc_frame(side, sgn):
    """Shoulder frame for the cycloidal drive: a standing wall with the housing's bolt circle (heat-set inserts), on
    the same foot ledge and base-plate inserts as the geared frame; two end gussets. L: the G1 ground pivot boss."""
    s, SF = _st(), PR["shoulder_frame"]
    S = (K["SX"], K["SZ"])
    sx, sz = S
    z0 = K["DECK_Z"] + BASE_PLATE["thickness"]
    x0, x1 = sx + FR["foot_x"][0], sx + FR["foot_x"][1]
    w0, w1 = s["w0"], s["w1"]
    ylo, lt = SF["ledge"]
    G1 = add(S, u(K["V1_ANG"], K["V1_LEN"]))
    pts = [(sx, sz, FR["wall_r"]), (x0 + 3, z0 + 3, 3.0), (x1 - 3, z0 + 3, 3.0), (x0 + 3, sz, 3.0), (x1 - 3, sz, 3.0)]
    if side == "L":
        pts.append((G1[0], G1[1], 9.0))
    fr = plate(pts, (w0 + w1) / 2, [(sx, sz, HS["wall_bore_d"] / 2)], t=w1 - w0)
    r = HS["wall_bore_d"] / 2                                  # teardrop roof: the frame prints standing
    c45 = r * math.sqrt(0.5)
    fr = fr.cut(_prism([(sx - c45, sz + c45), (sx + c45, sz + c45), (sx, sz + r * math.sqrt(2))], w0 - 1, w1 + 1))
    fr = fr.fuse(box(x0, w0, z0, x1, ylo, z0 + lt))                                    # foot ledge
    gt = FR["gusset_t"]
    for gx in (x0, x1 - gt):                                                           # end gussets
        g = Part.Face(Part.makePolygon([V(gx, w1 - 0.5, z0 + lt - 0.5), V(gx, ylo, z0 + lt - 0.5), V(gx, w1 - 0.5, sz - 5),
                                        V(gx, w1 - 0.5, z0 + lt - 0.5)])).extrude(V(gt, 0, 0))
        fr = fr.fuse(g)
    for (px, pz) in _pat(IF_CYC_FRAME):
        fr = fr.cut(ycyl(sx + px, sz + pz, w1 - 4.5, w1 + 1, 2.0))
    for fx in SF["foot_screws_x"]:
        fr = fr.cut(Part.makeCylinder(1.65, lt + 2, V(sx + fx, SF["foot_screw_y"], z0 - 1)))
    if side == "L":
        yb = 60.0                                               # boss past the nut trap (52.3 .. 57.7)
        fr = fr.fuse(ycyl(G1[0], G1[1], w1 - 0.5, yb, 8.0))
        hz = G1[1] - 8.0
        hn = Part.Face(Part.makePolygon([V(0, w1 - 0.5, G1[1]), V(0, yb, G1[1]), V(0, yb, hz), V(0, w1 - 0.5, hz - (yb - w1)),
                                         V(0, w1 - 0.5, G1[1])])).extrude(V(16.0, 0, 0))
        hn.translate(V(G1[0] - 8.0, 0, 0))
        fr = fr.fuse(hn)
        fr = fr.cut(ycyl(G1[0], G1[1], w0 - 1, yb + 1, 2.1))
        trap = hexhole(7.2, G1[0], G1[1], 52.3, 57.7)
        fr = fr.cut(trap.fuse(box(G1[0] - 3.6, 52.3, G1[1] - 22, G1[0] + 3.6, 57.7, G1[1])))
    fr = _m(fr.removeSplitter(), sgn)
    ledge_edge = box(x0 - 1, sgn * (SF["foot_screw_y"] + 1.0), z0 - 1, x1 + 1, sgn * (ylo + 1), z0 + lt + 1)
    fr = soften(fr, (0, 0, -1), (ledge_edge,))
    return Part_("Shoulder_Frame_%s" % side, fr, fr, "PRINT",
                 "custom: PETG print, stands on the base plate (wall + foot); 6 M3 heat-set inserts for the gearbox", "pla",
                 "J%d drive: carries the cycloid housing; 3x M3 to the base plate" % (1 if sgn < 0 else 2))


def cyc_housing():
    """Gearbox housing (prints flange down): flange on the frame wall, 6804 seat + lip, carrier cavity, ring-pin bore
    with the 31 pin grooves, heat-set inserts for the motor can.  Built about S = origin, +y."""
    s = _st()
    h = ycyl(0, 0, s["w1"], s["w1"] + YS["flange_t"], HS["flange_r"]).fuse(ycyl(0, 0, s["w1"], s["h1"], HS["body_r"]))
    h = h.cut(ycyl(0, 0, s["w1"] - 1, s["b1"], 16.0))                                      # 6804 seat (D32)
    h = h.cut(ycyl(0, 0, s["b1"] - 0.01, s["lip1"] + 0.01, HS["lip_d"] / 2))
    h = h.cut(ycyl(0, 0, s["lip1"], s["shelf"], CR["d"] / 2 + HS["carrier_clear"]))
    R, pr = G_["ring_r"], G_["pin_d"] / 2
    # the disc tips reach R - pin r + 2 ecc between the pins: the bore clears that, so each pin lies in a groove of
    # a bit under half its girth and stands in a full socket below the shelf
    h = h.cut(ycyl(0, 0, s["shelf"], s["h1"] + 1, R - pr + 2 * G_["ecc"] + G_["bore_clear"]))
    for (px, pz) in _circ(G_["ring_pins"], R):
        h = h.cut(ycyl(px, pz, s["shelf"] - G_["ring_pin_socket"], s["h1"] + 1, pr + 0.05))
    for (px, pz) in _pat(IF_CYC_FRAME):
        h = h.cut(ycyl(px, pz, s["w1"] - 1, s["w1"] + YS["flange_t"] + 1, 1.65))
    for (px, pz) in _pat(IF_CYC_CAN):
        h = h.cut(ycyl(px, pz, s["h1"] - 5.0, s["h1"] + 1, 2.0)).cut(ycyl(px, pz, s["h1"] - 7.0, s["h1"], 1.3))
    return h.removeSplitter()


def cyc_can():
    """Motor can (prints end plate down): flange on the housing (keeps the ring pins in), wall round the bell with
    vent / wire slots, end plate the motor base screws to, inserts for the encoder cap."""
    s = _st()
    ri = MO["bell_d"] / 2 + MO["bell_clear"]
    ro = ri + CN["wall_t"]
    c = ycyl(0, 0, s["h1"], s["h1"] + CN["flange_t"], HS["body_r"]).fuse(ycyl(0, 0, s["h1"], s["end1"], ro))
    c = c.cut(ycyl(0, 0, s["h1"] - 1, s["base1"], ri))
    c = c.cut(ycyl(0, 0, s["base1"] - 1, s["end1"] + 1, EN["holder_d"] / 2 + EN["holder_clear"]))   # shaft tail + magnet holder
    n, w = CN["vents"]
    for k in range(int(n)):
        v = box(ri - 1, s["bell"] + 3, -w / 2, ro + 1, s["rim"], w / 2)
        v.rotate(V(0, 0, 0), V(0, 1, 0), 30 + 360.0 * k / n)
        c = c.cut(v)
    for pcd, a in MO["base_holes"]:
        px, pz = u(a, pcd / 2)
        c = c.cut(ycyl(px, pz, s["base1"] - 1, s["end1"] + 1, 1.65))
    for (px, pz) in _pat(IF_CYC_CAN):
        c = c.cut(ycyl(px, pz, s["h1"] - 1, s["h1"] + CN["flange_t"] + 1, 1.65))
    n, rr, a0 = EN["cap_screws"]
    for (px, pz) in _circ(n, rr, a0):
        c = c.cut(ycyl(px, pz, s["base1"] - 1, s["end1"] + 1, 2.0))
    return c.removeSplitter()


def cyc_cap():
    """Encoder cap (prints floor down): cup over the magnet and the encoder board, flaring at 45 deg to its three
    screws; two posts carry the board; a slot for its cable."""
    s = _st()
    r0, y0, y1 = EN["cap_d"] / 2, s["end1"], s["cap1"]
    n, rr, a0 = EN["cap_screws"]
    r1 = rr + 3.5
    cone = Part.makeCone(r1, r0, r1 - r0, V(0, y0 + 2.5, 0), V(0, 1, 0))                 # 2.5 mm flange, then the flare
    c = ycyl(0, 0, y0, y1, r0).fuse(cone).fuse(ycyl(0, 0, y0, y0 + 2.5, r1))
    c = c.cut(ycyl(0, 0, y0 - 1, y1 - EN["cap_t"], r0 - 2.0))
    for k, (px, pz) in enumerate(_circ(n, rr, a0)):
        # head seat on the flange: a square notch open outward (a round counterbore left a 0.3 mm sliver at the rim)
        notch = box(rr - 3.2, y0 + 2.5, -3.2, r1 + 5, y1 + 1, 3.2)
        notch.rotate(V(0, 0, 0), V(0, 1, 0), -(a0 + 360.0 * k / n))
        c = c.cut(ycyl(px, pz, y0 - 1, y1 + 1, 1.65)).cut(notch)
    for px, pz in EN["board_holes"]:                                                         # board posts, M3 inserts
        c = c.fuse(ycyl(px, pz, s["pcb1"], y1 - EN["cap_t"] + 0.1, EN["post_r"]))
        c = c.cut(ycyl(px, pz, s["pcb1"] - 1, s["pcb1"] + 5.0, 2.0))
    c = c.cut(box(-4, y0 - 1, -r1 - 1, 4, s["pcb1"] + 1, 0))                                   # cable slot (down)
    return c.removeSplitter()


def _motor_stator():
    s = _st()
    st = ycyl(0, 0, s["base0"], s["base1"], MO["base_d"] / 2)                      # mounting flange
    st = st.fuse(ycyl(0, 0, s["rim"] - 1.0, s["base0"], MO["neck_d"] / 2))             # tube into the bell
    st = st.fuse(ring(0, 0, s["bell"] + 5, s["rim"] - 1.0, MO["bell_d"] / 2 - 4.5, MO["tail_d"] / 2 + 0.6))   # windings
    st = st.cut(ycyl(0, 0, s["bell"], s["base1"] + 1, MO["tail_d"] / 2 + 0.6))
    for pcd, a in MO["base_holes"]:
        px, pz = u(a, pcd / 2)
        st = st.cut(ycyl(px, pz, s["base1"] - MO["base_thread"], s["base1"] + 1, 1.25))
    return st.removeSplitter()


def _motor_rotor():
    s = _st()
    rb = MO["bell_d"] / 2
    hub = MO["hub_d"] / 2
    cone = Part.makeCone(hub, rb, 4.1, V(0, s["bell"], 0), V(0, 1, 0))                # fan-spoked front, rim 4.1 behind the hub
    r = ring(0, 0, s["bell"] + 4.1, s["rim"], rb, rb - 3.0).fuse(cone)
    pcd, angs = MO["bell_pcd"], MO["bell_angles"]
    for a in angs:
        px, pz = u(a, pcd / 2)
        r = r.cut(ycyl(px, pz, s["bell"] - 1, s["bell"] + MO["bell_thread"], 1.25))
    r = r.fuse(ycyl(0, 0, s["bell"] - MO["front_shaft"], s["bell"] + 1, MO["shaft_d"] / 2))   # stub into the coupler
    r = r.fuse(ycyl(0, 0, s["bell"] + 1, s["base1"] + MO["shaft_tail"], MO["tail_d"] / 2))
    return r.removeSplitter()


def cyc_tower_side(side, sgn):
    """CYCLOIDAL: one shoulder frame and everything static on it."""
    s = _st()
    S = (K["SX"], K["SZ"])
    sx, sz = S
    jn = 1 if sgn < 0 else 2
    out = [cyc_frame(side, sgn)] + frame_foot_fasteners(side, sgn)

    def here(pair):                                             # built about S = origin, +y -> this side, at S
        return at(_mp(pair, sgn), sx, sz)

    hs = cyc_housing()
    out.append(P("Cycloid_Housing_J%d" % jn, here((hs, hs)), "PRINT",
                 "custom: PETG print, flange down: 6804 seat, %d pin grooves, 6 M3 heat-set inserts" % G_["ring_pins"], "pla",
                 "J%d gearbox housing, %d:1" % (jn, LOBES)))
    out.append(P("Brg_6804_J%d" % jn, here(H.bearing(20.0, 32.0, 7.0, s["b0"], 1)), "CAT", "6804ZZ", "alu"))
    for k, (px, pz) in enumerate(_circ(G_["ring_pins"], G_["ring_r"])):
        out.append(P("Pin_D4x%d_ring_J%d_%02d" % (G_["ring_pin_len"], jn, k),
                     here(at(H.dowel(G_["pin_d"], s["shelf"] - G_["ring_pin_socket"], s["h1"]), px, pz)), "CAT", "DOWEL", "steel",
                     "ISO 8734 4x%d, in its socket and groove (the can's flange keeps it in)" % G_["ring_pin_len"]))
    yf = s["w1"] + YS["flange_t"]
    for k, (px, pz) in enumerate(_pat(IF_CYC_FRAME)):
        out.append(P("BHCS_M3x8_housing_J%d_%d" % (jn, k), here(at(H.screw("BHCS", 3, 8, yf, -1), px, pz)), "CAT", "BHCS", "steel"))
        out.append(P("Insert_M3_wall_J%d_%d" % (jn, k), here(at((ring(0, 0, s["w1"] - 3.8, s["w1"], 2.0, 1.25),) * 2, px, pz)),
                     "CAT", "INSERT", "brass", "heat-set into the frame wall"))
    cn = cyc_can()
    out.append(P("Motor_Can_J%d" % jn, here((cn, cn)), "PRINT", "custom: PETG print, end plate down; vent slots", "pla",
                 "carries the 5010 by its base; keeps the ring pins in"))
    yc = s["h1"] + CN["flange_t"]
    for k, (px, pz) in enumerate(_pat(IF_CYC_CAN)):
        out.append(P("BHCS_M3x10_can_J%d_%d" % (jn, k), here(at(H.screw("BHCS", 3, 10, yc, -1), px, pz)), "CAT", "BHCS", "steel"))
        out.append(P("Insert_M3_housing_J%d_%d" % (jn, k), here(at((ring(0, 0, s["h1"] - 3.8, s["h1"], 2.0, 1.25),) * 2, px, pz)),
                     "CAT", "INSERT", "brass", "heat-set into the housing"))
    st = _motor_stator()
    out.append(P("J%d_Motor_5010_stator" % jn, here((st, st)), "CAT", "BLDC-5010-360KV", "motor",
                 "J%d drive, %d:1 cycloid; the bell turns with the input" % (jn, LOBES)))
    for k, (pcd, a) in enumerate(MO["base_holes"]):
        px, pz = u(a, pcd / 2)
        out.append(P("BHCS_M3x%d_motor_J%d_%d" % (CN["motor_screw"], jn, k), here(at(H.screw("BHCS", 3, CN["motor_screw"], s["end1"], -1), px, pz)),
                     "CAT", "BHCS", "steel"))
    bw, bh, bt = EN["board"]
    pcb = H.vendor("AS5600")
    pcb.translate(V(0, s["pcb0"], 0))
    chk = box(-bw / 2, s["pcb0"], -bh / 2, bw / 2, s["pcb1"], bh / 2).fuse(box(-3, s["pcb0"] - EN["chip_h"], -2.5, 3, s["pcb0"], 2.5))
    for px, pz in EN["board_holes"]:                                       # its D3.5 corner holes
        chk = chk.cut(ycyl(px, pz, s["pcb0"] - 1, s["pcb1"] + 1, 1.75))
    out.append(P("Encoder_Board_J%d" % jn, here((pcb, chk)), "CAT", "ENC-MAG", "pom", "AS5600 breakout, chip on the axis, wires soldered to its pads"))
    for k, (px, pz) in enumerate(EN["board_holes"]):
        out.append(P("BHCS_M3x6_board_J%d_%d" % (jn, k), here(at(H.screw("BHCS", 3, 6, s["pcb0"], 1), px, pz)), "CAT", "BHCS", "steel"))
        out.append(P("Insert_M3_post_J%d_%d" % (jn, k), here(at((ring(0, 0, s["pcb1"], s["pcb1"] + 3.8, 2.0, 1.25),) * 2, px, pz)),
                     "CAT", "INSERT", "brass", "heat-set into the cap's board post"))
    cap = cyc_cap()
    out.append(P("Encoder_Cap_J%d" % jn, here((cap, cap)), "PRINT", "custom: PETG print, floor down", "pla", "covers the magnet and encoder board"))
    n, rr, a0 = EN["cap_screws"]
    for k, (px, pz) in enumerate(_circ(n, rr, a0)):
        out.append(P("BHCS_M3x6_cap_J%d_%d" % (jn, k), here(at(H.screw("BHCS", 3, 6, s["end1"] + 2.5, -1), px, pz)), "CAT", "BHCS", "steel"))
        out.append(P("Insert_M3_can_J%d_%d" % (jn, k), here(at((ring(0, 0, s["end1"] - 3.8, s["end1"], 2.0, 1.25),) * 2, px, pz)),
                     "CAT", "INSERT", "brass", "heat-set into the can's end plate"))
    return out


# ------------------------------------------------------------------ with the hub (UPPER / CRANK frame, S = origin)
def cyc_hub(sgn, journal=False):
    """J1/J2 output hub for the cycloidal drive (printed): flange D28, D22 shoulder through the frame wall, D20
    journal in the housing's 6804, 17 AF hex for the carrier, M4 tapped end.  Inboard side as the geared hub's."""
    from arm.base import _hub_inboard
    s = _st()
    y_in, y_fl = sgn * 47.0, sgn * 51.5
    h = ycyl(0, 0, y_fl, y_in, PR["output_hub"]["flange_d"] / 2)
    h = h.fuse(ycyl(0, 0, y_fl, sgn * s["w1"], PR["output_hub"]["flange_d"] / 2))        # D28 through the wall bore
    h = h.fuse(ycyl(0, 0, sgn * s["w1"], sgn * s["b0"], 11.0))                           # D22: the inner race only
    h = h.fuse(ycyl(0, 0, sgn * s["b0"], sgn * (s["b1"] - 0.2), 10.0))
    h = h.fuse(hexhole(CR["hex_af"], 0, 0, sgn * (s["b1"] - 0.2), sgn * (s["hex1"] - 0.2)))
    h = h.cut(ycyl(0, 0, sgn * (s["hex1"] - 10.0), sgn * (s["hex1"] + 1), 1.65))
    h = _hub_inboard(h, sgn, journal, y_in, y_fl)
    name = "J2_Output_Hub_Journal" if journal else "J1_Output_Hub"
    h = h.removeSplitter()
    return [Part_(name, h, h, "PRINT", "custom: PETG print, 17 AF hex for the cycloid carrier, " +
                  ("10 AF hex drives crank R" if journal else "14 AF hex pilot in UA-L") + "; prints hex end down", "pla")]


def cyc_output_parts(sgn, jn):
    """What turns with the J1 / J2 hub: the carrier on the hub's hex, its output pins, the M4 end screw that clamps
    the 6804 inner race between the hub's shoulder and the carrier's boss, and the eccentric's 6701."""
    s = _st()
    c = ycyl(0, 0, s["b1"], s["c0"], CR["boss_d"] / 2).fuse(ycyl(0, 0, s["c0"], s["c1"], CR["d"] / 2))
    c = c.cut(hexhole(CR["hex_af"] + CR["hex_clear"], 0, 0, s["b1"] - 1, s["hex1"]))
    c = c.cut(ycyl(0, 0, s["hex1"] - 1, s["seat"] + 1, 2.15))
    c = c.cut(ycyl(0, 0, s["seat"], s["c1"] + 1, 9.0))                                      # 6701 seat (D18)
    pins = _circ(G_["out_pins"], G_["out_r"])
    y_p0 = s["c1"] - G_["out_pin_seat"]
    for (px, pz) in pins:
        c = c.cut(ycyl(px, pz, y_p0, s["c1"] + 1, G_["pin_d"] / 2))
    c = c.removeSplitter()
    out = [P("Cycloid_Carrier_J%d" % jn, _mp((c, c), sgn), "PRINT",
             "custom: PETG print, boss down: %g AF hex bore, %d pressed D4 pins, 6701 seat" % (CR["hex_af"] + CR["hex_clear"], G_["out_pins"]),
             "pla", "gearbox output, on the hub's hex")]
    for k, (px, pz) in enumerate(pins):
        out.append(P("Pin_D4x%d_out_J%d_%d" % (G_["out_pin_len"], jn, k),
                     _mp(at(H.dowel(G_["pin_d"], y_p0, y_p0 + G_["out_pin_len"]), px, pz), sgn), "CAT", "DOWEL", "steel",
                     "ISO 8734 4x%d, pressed into the carrier" % G_["out_pin_len"]))
    rt, rw = G_["pin_ring"]
    rg = ring(0, 0, s["dA1"] + 0.5, s["dA1"] + 0.5 + rt, G_["out_r"] + rw, G_["out_r"] - rw)
    for (px, pz) in pins:
        rg = rg.cut(ycyl(px, pz, s["dA1"], s["dA1"] + rt + 1, G_["pin_d"] / 2))
    rg = rg.removeSplitter()
    out.append(P("Pin_Ring_J%d" % jn, _mp((rg, rg), sgn), "PRINT", "custom: PETG print, flat: ties the %d output pin ends" % G_["out_pins"], "pla"))
    out.append(P("BHCS_M4x%d_hub_J%d" % (CR["end_screw"], jn), _mp(H.screw("BHCS", 4, CR["end_screw"], s["seat"], -1), sgn),
                 "CAT", "BHCS", "steel", "clamps carrier, 6804 inner race and hub"))
    out.append(P("Brg_6701_ecc_J%d" % jn, _mp(H.bearing(12.0, 18.0, 4.0, s["seat"], 1), sgn), "CAT", "6701ZZ", "alu",
                 "inboard support of the eccentric, in the carrier"))
    return out


# ------------------------------------------------------------------ moving bodies (S = origin)
def _disc(which):
    """Disc A (outboard, +ecc at phi) or B (inboard, opposite; its lobes half a pitch on, so both sit on the same
    output pins)."""
    s = _st()
    y0, y1 = (s["dA0"], s["dA1"]) if which == "A" else (s["dB0"], s["dB1"])
    d, D, B = EC["brg_a"] if which == "A" else EC["brg_b"]
    dsc = _prism(disc_profile(0.0 if which == "A" else 180.0 / LOBES), y0, y1, spline=True)
    dsc = dsc.cut(ycyl(0, 0, y0 - 1, y1 + 1, D / 2))
    rh = G_["pin_d"] / 2 + G_["ecc"] + G_["out_hole_clear"] / 2
    for (px, pz) in _circ(G_["out_pins"], G_["out_r"]):
        dsc = dsc.cut(ycyl(px, pz, y0 - 1, y1 + 1, rh))
    yb = (y0 + y1) / 2 - B / 2
    return dsc, H.bearing(d, D, B, yb, 1)


def _disc_body(sgn, jn, which):
    def f():
        dsc, brg = _disc(which)
        return [P("Cycloid_Disc_%s_J%d" % (which, jn), _mp((dsc, dsc), sgn), "PRINT",
                  "custom: PETG / nylon print, flat: %d lobes, %d output holes" % (LOBES, G_["out_pins"]), "pom"),
                P("Brg_%s_disc%s_J%d" % ("6704" if which == "A" else "6702", which, jn), _mp(brg, sgn), "CAT",
                  "6704ZZ" if which == "A" else "6702ZZ", "alu", "disc %s on the eccentric" % which)]
    return f


def _input_body(sgn, jn):
    def f():
        s, e = _st(), G_["ecc"]
        dB, dA = EC["brg_b"][0], EC["brg_a"][0]
        ec = ycyl(0, 0, s["seat"] + 0.3, s["c1"] - 0.3, EC["spigot_d"] / 2)
        ec = ec.cut(ycyl(0, 0, s["seat"], s["seat"] + 3.0, EC["spigot_bore"] / 2))
        ec = ec.fuse(ycyl(0, 0, s["c1"] - 0.3, s["dB0"] - 0.2, EC["collar_d"] / 2))
        ec = ec.fuse(ycyl(-e, 0, s["dB0"] - 0.2, s["dA0"] - 0.3, dB / 2))
        ec = ec.fuse(ycyl(e, 0, s["dA0"] - 0.3, s["fl0"] - 0.7, dA / 2))
        ec = ec.fuse(ycyl(e, 0, s["fl0"] - 0.7, s["fl0"], dA / 2 + 1.2))
        ec = ec.fuse(ycyl(0, 0, s["fl0"], s["fl1"], EC["flange_d"] / 2))
        nd, rd, dd, dc = EC["dogs"]
        cp = ycyl(0, 0, s["cp0"], s["bell"], CP["d"] / 2).cut(ycyl(0, 0, s["cp0"] - 1, s["bell"] + 1, CP["bore_d"] / 2))
        for (px, pz) in _circ(nd, rd, 90.0):
            ec = ec.cut(ycyl(px, pz, s["fl0"] - 1, s["fl1"] + 1, (dd + dc) / 2))
            cp = cp.fuse(ycyl(px, pz, s["fl0"] + 0.3, s["cp0"], dd / 2))
        pcd, angs = MO["bell_pcd"], MO["bell_angles"]
        scr = []
        y_seat = s["cp0"]                                        # button heads stand in the gap to the flange
        for k, a in enumerate(angs):
            px, pz = u(a, pcd / 2)
            cp = cp.cut(ycyl(px, pz, s["cp0"] - 1, s["bell"] + 1, 1.65))
            scr.append(P("BHCS_M3x%d_coupler_J%d_%d" % (CP["screw"], jn, k), _mp(at(H.screw("BHCS", 3, CP["screw"], y_seat, 1), px, pz), sgn), "CAT", "BHCS", "steel"))
        ec, cp = ec.removeSplitter(), cp.removeSplitter()
        rot = _motor_rotor()
        md, mt = EN["magnet"]
        hold = ring(0, 0, s["base1"] + 0.5, s["mag1"], EN["holder_d"] / 2, MO["tail_d"] / 2)
        hold = hold.fuse(ycyl(0, 0, s["base1"] + MO["shaft_tail"], s["mag0"], EN["holder_d"] / 2))
        hold = hold.cut(ycyl(0, 0, s["mag0"], s["mag1"] + 1, md / 2)).removeSplitter()
        mag = ycyl(0, 0, s["mag0"], s["mag1"], md / 2)
        return [P("Cycloid_Eccentric_J%d" % jn, _mp((ec, ec), sgn), "PRINT",
                  "custom: PETG print, flange down: D%g and D%g journals %g off axis, 180 deg apart" % (dB, dA, e), "pla",
                  "gearbox input; both disc bearings go on from the spigot end"),
                P("Motor_Coupler_J%d" % jn, _mp((cp, cp), sgn), "PRINT", "custom: PETG print, flat: 4x M3 to the bell, 3 drive dogs", "pla"),
                P("J%d_Motor_5010_rotor" % jn, _mp((rot, rot), sgn), "CAT", "BLDC-5010-360KV", "motor", "bell and shaft"),
                P("Magnet_Holder_J%d" % jn, _mp((hold, hold), sgn), "PRINT", "custom: PETG print, pressed and glued on the shaft end", "pla"),
                P("Magnet_D6x2.5_J%d" % jn, _mp((mag, mag), sgn), "CAT", "MAG-D6x2.5", "steel", "diametric, glued in the holder")] + scr
    return f


def cyc_bodies():
    out = {}
    for jn, sgn in ((1, -1), (2, 1)):
        out["J%d_DISC_A" % jn] = _disc_body(sgn, jn, "A")
        out["J%d_DISC_B" % jn] = _disc_body(sgn, jn, "B")
        out["J%d_INPUT" % jn] = _input_body(sgn, jn)
    return out


def cyc_placements(th1, th2):
    """Placements of the disc and input bodies for the joint angles (deg): J1 turns with UPPER (th1), J2 with CRANK
    (th2 + 180)."""
    S, e, out = (K["SX"], K["SZ"]), G_["ecc"], {}
    for jn, th in ((1, th1), (2, th2 + 180.0)):
        phi = -LOBES * th
        for which, ph in (("A", phi), ("B", phi + 180.0)):
            c = add(S, u(ph, e))
            out["J%d_DISC_%s" % (jn, which)] = App.Placement(V(c[0], 0, c[1]), App.Rotation(V(0, 1, 0), -th))
        out["J%d_INPUT" % jn] = App.Placement(V(S[0], 0, S[1]), App.Rotation(V(0, 1, 0), -phi))
    return out
