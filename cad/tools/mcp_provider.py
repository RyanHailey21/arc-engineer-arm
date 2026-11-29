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
