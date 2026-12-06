# -*- coding: utf-8 -*-
"""Shape provider for the FreeCAD MCP checking tools (interference_check, hole_edge_check).

    source = {"python": r"C:\\Users\\ryanh\\light_weight_arm\\cad\\tools\\mcp_provider.py",
              "function": "shapes", "poses_function": "poses", "args": {"which": "chk"}}

shapes(pose) returns every part in its rigid-body frame plus that body's
placement, so the MCP cache recognises unchanged relative poses.
pose: a pose name from arm_model.POSES ("STOW", ...), or {"q": [th1, th2, pitch, roll], "jaw": mm}.
"""
import os
import sys

CAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if CAD not in sys.path:
    sys.path.insert(0, CAD)
import arm_model as M  # noqa: E402

_BODIES = {}


def _bodies():
    if "b" not in _BODIES:
        _BODIES["b"] = M.build_bodies()
    return _BODIES["b"]


def poses():
    return list(M.POSES)


def shapes(pose="STOW", which="chk", skip_cat=False, checked_only=True):
    if pose is None:
        pose = "STOW"
    if isinstance(pose, str):
        q, jaw = M.pose_q(pose)
    else:
        q, jaw = tuple(pose["q"]), pose.get("jaw", 2 * M.O_REF)
    plc = M.placements(*q, jaw=jaw)
    out = []
    for bname, parts in _bodies().items():
        for p in parts:
            if checked_only and not p.check:
                continue
            if skip_cat and p.kind == "CAT":
                continue
            s = p.chk if which == "chk" else p.vis
            if s is None or s.isNull():
                continue
            out.append({"name": p.name, "shape": s, "placement": plc[bname], "group": bname})
    return out


# ---- assembly insertion paths (2026-11-28: the J4 and gripper servos could not be fitted into their housings)
# A part's way in is a list of poses for the MCP interference_check: the moving parts (a servo with its horn) step
# along a polyline of offsets in the first moving part's body frame, ending at their seat (offset 0); every pose
# must be clear of the fixed parts. Sample at least every 0.5 mm so nothing thinner than that can be passed through.
#   source = {"python": ".../mcp_provider.py", "function": "insert_shapes", "poses_function": "insert_poses",
#             "args": {"moving": ["J4_Roll_Servo_STS3215", "Servo_Horn_25T_roll"], "fixed": ["Roll_Housing"],
#                      "path": [[2.8, 0, 60], [2.8, 0, 0], [0, 0, 0]]}}   # 2.8: the horn clears the 6804 rear lip
#   interference_check(source, only="^(J4_Roll_Servo|Servo_Horn_25T_roll)", against="^Roll_Housing$")

def insert_poses(path, step=0.5, **_):
    """Offsets along the polyline `path` ([[dx, dy, dz], ...], mm), at most `step` apart, endpoints included."""
    out = [list(path[0])]
    for a, b in zip(path, path[1:]):
        n = max(1, int(-(-max(abs(b[i] - a[i]) for i in range(3)) // step)))
        out += [[a[i] + (b[i] - a[i]) * k / n for i in range(3)] for k in range(1, n + 1)]
    return out


def insert_shapes(pose, moving, fixed, arm_pose="STOW", which="vis", **_):
    """Moving parts offset by `pose` ([dx, dy, dz] in the first moving part's body frame), fixed parts in place."""
    import FreeCAD as App
    q, jaw = M.pose_q(arm_pose)
    plc = M.placements(*q, jaw=jaw)
    where = {p.name: (bn, p) for bn, ps in _bodies().items() for p in ps}
    ref = plc[where[moving[0]][0]]
    d = ref.Rotation.multVec(App.Vector(*(pose or (0, 0, 0))))
    out = []
    for names, grp, shift in ((moving, "moving", d), (fixed, "fixed", App.Vector())):
        for n in names:
            if n == "Grip_Lead_Exit":
                from arm.grippers.fourbar import FB, SERVO_MOUNT as mount
                from arm.core import box
                import hardware
                x, y = FB["XG"] + mount["plug_x"], FB["YG"] + mount["plug_y"]
                z = FB["SEAT_Z"] + hardware.STS["bottom"]
                dx, dy = mount["plug_half_x"], mount["plug_half_y"]
                bn = "HEAD"
                s = box(x - dx, y - dy, z - mount["lead_drop"], x + dx, y + dy, z)
            else:
                bn, p = where[n]
                s = p.vis if which == "vis" else p.chk
            pl = App.Placement(plc[bn])
            pl.Base = pl.Base + shift
            out.append({"name": n, "shape": s, "placement": pl, "group": grp})
    return out


# ---- every part's way in (2026-11-29: the 54T gears' hex bore could not pass the hubs' D20 journal)
# Assembly by disassembly, in build-guide order (cad/out/<variant>/build/steps.json): in each step, with the parts
# already built (context + mounted sub-assemblies) and the step's other new parts in place, some new part must be able
# to slide straight out to free space; remove it and repeat. A part that never can is STUCK: it cannot be fitted in any
# order. Directions tried: the part's cylinder axes (bores, shafts, screws), then its body-frame axes, both senses;
# declared non-straight paths (ASSEMBLY_PATHS, the servos) are checked as polylines. Motion uses conservative
# advancement: while the part is clear it jumps by its distance to the obstacles; in contact it steps STEP_MM and
# fails when an overlap exceeds TOL_MM3 (line-to-line fits overlap 0).
ASSEMBLY_PATHS = {      # part: polyline of offsets in its body frame from the seat outwards (the reverse of its way in)
    "J4_Roll_Servo_STS3215": [[0, 0, 0], [2.8, 0, 0], [2.8, 0, 60]],
    "Grip_Servo_STS3215": [[0, 0, 0], [40, 0, 0]],
}
# snapped, bonded, bent, or pressed onto their own servo spline: not slid on as rigid bodies
ASSEMBLY_FLEX = ("Torsion_Spring", "Eclip", "Grip_Rubber", "Cable_Clip", "PClip", "Servo_Horn_")
STEP_MM, TOL_MM3 = 0.5, 0.5
# Known and accepted: not reported. Each with the reason and the date it was judged.
ASSEMBLY_KNOWN = {
    "SB5x8_Dv2": "head grazes the _L clevis corner (~3 mm3) pulled straight out; tilt it in (2026-11-29)",
    "Washer_Dv2_head": "comes off after SB5x8_Dv2",
    "Washer_PTFE_Dv2": "comes off after SB5x8_Dv2",
    "BHCS_M5x70_B": "BUILD=PRINTED pivot B: the level rocker's tip covers the head at STOW and PIPE_GRASP; fit it with "
                    "the forearm swung (clear at the other 10 poses) (2026-12-05)",
}


def _world_parts(pose="STOW"):
    q, jaw = M.pose_q(pose)
    plc = M.placements(*q, jaw=jaw)
    out = {}
    for bn, ps in _bodies().items():
        for p in ps:
            s = p.chk if (p.chk is not None and not p.chk.isNull()) else p.vis
            if s is None or s.isNull():
                continue
            w = s.copy()
            w.Placement = plc[bn].multiply(w.Placement)
            out[p.name] = (w, plc[bn])
    return out


def _directions(shape, body_plc):
    import FreeCAD as App
    area = {}
    for f in shape.Faces:
        if f.Surface.__class__.__name__ == "Cylinder":
            a = App.Vector(f.Surface.Axis).normalize()
            key = tuple(round(abs(c), 3) for c in a)
            prev = area.get(key, (0.0, a))
            area[key] = (prev[0] + f.Area, prev[1])
    dirs = [a for _, (_, a) in sorted(area.items(), key=lambda kv: -kv[1][0])][:3]
    rot = body_plc.Rotation
    dirs += [rot.multVec(App.Vector(*e)) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    out = []
    for d in dirs:
        for s in (1, -1):
            v = App.Vector(d) * s
            if not any((v - w).Length < 1e-3 for w in out):
                out.append(v)
    return out


def _overlap(a, b):
    if not a.BoundBox.intersect(b.BoundBox):
        return 0.0
    try:
        return a.common(b).Volume
    except Exception:
        return 0.0


def _slide(shape, path, obstacles, free_of=None):
    """Move `shape` along the world polyline `path` (Vectors, offsets from the seat). Returns (ok, blocker, mm3).
    An overlap the part already has at its seat (modelled thread engagement, press fits: the interference check's
    business) is the baseline; it blocks only if the overlap grows beyond that by more than TOL_MM3.
    free_of: shapes the part touches at its seat; once it is 0.5 mm clear of all of them it is out (True)."""
    base = {n: _overlap(shape, o) for n, o in obstacles if shape.BoundBox.intersect(o.BoundBox)}
    for a, b in zip(path, path[1:]):
        seg = b - a
        L = seg.Length
        if L < 1e-9:
            continue
        u = seg * (1.0 / L)
        t = STEP_MM
        while t <= L + 1e-9:
            m = shape.copy()
            m.translate(a + u * t)
            gap = 1e9
            for n, o in obstacles:
                if not m.BoundBox.intersect(o.BoundBox):
                    continue
                v = _overlap(m, o) - base.get(n, 0.0)
                if v > TOL_MM3:
                    return False, n, v
                try:
                    gap = min(gap, m.distToShape(o)[0])
                except Exception:
                    gap = 0.0
            if free_of and t >= 1.0:
                try:
                    if all(m.distToShape(c)[0] > 0.5 for c in free_of):
                        return True, None, 0.0
                except Exception:
                    pass
            if t >= L - 1e-9:
                break
            t = min(L, t + max(STEP_MM, gap))
    return True, None, 0.0


def _clear_len(shape, contacts, d):
    """Travel along d until the part's box has passed every contact's box (box corners projected on d) + 0.5 mm."""
    import itertools
    import FreeCAD as App

    def proj(bb):
        vals = [App.Vector(x, y, z).dot(d) for x, y, z in itertools.product((bb.XMin, bb.XMax), (bb.YMin, bb.YMax),
                                                                              (bb.ZMin, bb.ZMax))]
        return min(vals), max(vals)
    lo, _ = proj(shape.BoundBox)
    hi = max([proj(o.BoundBox)[1] for o in contacts] + [proj(shape.BoundBox)[1]])
    return max(STEP_MM, hi - lo + 0.5)


def _escapes(name, shape, body_plc, obstacles):
    """(True, None) if the part can leave its seat: its declared path, else a straight line out along one of its
    directions; else (False, (direction, blocker, mm3)) for the least-blocked direction."""
    import FreeCAD as App
    # the parts it touches at its seat (within 0.05 mm): it must slide clear of them; beyond that it can be tilted away
    near = App.BoundBox(shape.BoundBox)
    near.enlarge(0.1)
    contacts = []
    for _, o in obstacles:
        if near.intersect(o.BoundBox):
            try:
                if shape.distToShape(o)[0] < 0.05:
                    contacts.append(o)
            except Exception:
                contacts.append(o)
    loc = App.BoundBox(shape.BoundBox)
    for o in contacts:
        loc.add(o.BoundBox)
    reach = loc.DiagonalLength + 1.0           # for a declared path; straight lines use _clear_len per direction
    if name in ASSEMBLY_PATHS:
        rot = body_plc.Rotation
        path = [rot.multVec(App.Vector(*p)) for p in ASSEMBLY_PATHS[name]]
        ok, n, v = _slide(shape, path, obstacles)
        return (True, None) if ok else (False, ("declared path", n, v))
    worst = None
    for d in _directions(shape, body_plc):
        sweep = App.BoundBox(shape.BoundBox)
        far = shape.copy()
        far.translate(d * reach)
        sweep.add(far.BoundBox)
        obs = [(n, o) for n, o in obstacles if sweep.intersect(o.BoundBox)]
        if not obs:
            return True, None
        ok, n, v = _slide(shape, [App.Vector(), d * _clear_len(shape, contacts, d)], obs, free_of=contacts)
        if ok:
            return True, None
        if worst is None or v < worst[2]:
            worst = ((round(d.x, 2), round(d.y, 2), round(d.z, 2)), n, v)
    return False, worst


def _clusters(names, world, gap=0.5):
    """Group parts whose bounding boxes touch (within gap): the separate sub-assemblies of one mount."""
    import FreeCAD as App
    parent = {n: n for n in names}

    def root(n):
        while parent[n] != n:
            parent[n] = parent[parent[n]]
            n = parent[n]
        return n
    boxes = {}
    for n in names:
        bb = App.BoundBox(world[n][0].BoundBox)
        bb.enlarge(gap)
        boxes[n] = bb
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if boxes[a].intersect(boxes[b]):
                parent[root(a)] = root(b)
    groups = {}
    for n in names:
        groups.setdefault(root(n), []).append(n)
    return list(groups.values())


def assembly_check(steps_json=None, only=None, log=print):
    """Assembly-by-disassembly over the build steps. only: changed part names; every step that has one of them as a
    new or a mounted part is judged in full (a changed part can trap its neighbours), the others are skipped.
    Returns a list of findings {step, part, blocker, mm3, how}."""
    import json
    if steps_json is None:
        import params
        steps_json = os.path.join(params.out_dir("build"), "steps.json")
    data = json.load(open(steps_json))
    world = _world_parts(data.get("pose", "STOW"))
    findings = []
    for st in data["steps"]:
        new = [n for n in st["parts"]["new"] if n in world and not n.startswith(ASSEMBLY_FLEX)]
        if only is not None and not any(n in only for n in st["parts"]["new"] + st["parts"]["mount"]):
            continue
        built = [n for n in st["parts"]["context"] if n in world]
        mounted = [n for n in st["parts"]["mount"] if n in world]
        if mounted:     # each sub-assembly mounted in this step moves as one rigid unit, in any order with the new parts
            import Part
            for grp in _clusters(mounted, world):
                biggest = max(grp, key=lambda m: world[m][0].Volume)
                key = "MOUNT:%s:%s" % (st["key"], biggest)
                world[key] = (Part.makeCompound([world[m][0] for m in grp]), world[biggest][1])
                new = new + [key]
        # an accepted part goes in last by hand (tilted, as its reason says), so it comes out first and never blocks
        # the others: SB5x8_Dv2 stayed as an obstacle and trapped the roll housing unit (2026-12-04)
        remaining, why_by = [n for n in new if n not in ASSEMBLY_KNOWN], {}
        progress = True
        while remaining and progress:
            progress = False
            for n in list(remaining):
                obstacles = [(m, world[m][0]) for m in built + remaining if m != n]
                ok, why = _escapes(n, world[n][0], world[n][1], obstacles)
                if ok:
                    remaining.remove(n)
                    progress = True
                else:
                    why_by[n] = why
        for n in remaining:
            if n in ASSEMBLY_KNOWN:
                continue
            why = why_by.get(n) or ("", "", 0.0)
            f = dict(step=st["key"], part=n, how=str(why[0]), blocker=why[1] or "", mm3=round(why[2] or 0.0, 1))
            findings.append(f)
            log("  STUCK %-14s %-30s blocked by %s (%.1f mm3) along %s" % (f["step"], n, f["blocker"], f["mm3"], f["how"]))
    return findings


if __name__ == "__main__":
    import time
    t0 = time.time()
    names = set(os.environ["ASM_ONLY"].split(",")) if os.environ.get("ASM_ONLY") else None
    fs = assembly_check(only=names)
    st = "PASS" if not fs else "FAIL"
    print("ASSEMBLY %s: %d stuck part(s) in %.0f s" % (st, len(fs), time.time() - t0))
    if names is None:       # the whole build: evidence for the print gate (cad/tools/print_gate.py)
        import json
        import params
        rep = os.path.join(params.out_dir(), "assembly_full.json")
        json.dump(dict(stuck=fs, seconds=round(time.time() - t0)), open(rep, "w"), indent=1)
        params.record("assembly_full", st, [rep], "%d stuck part(s) over the build-guide steps" % len(fs))
