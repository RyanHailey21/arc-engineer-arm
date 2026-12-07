# -*- coding: utf-8 -*-
"""Negative test: build_guide.assign() (the step list of the build guide) must flag the defects it exists for,
injected into copies of STEPS and of the model's part list, in memory only (nothing is written):
  0. the real model with the real STEPS has no problem, and every part has an owner;
  1. a new part that no step's regexes take;
  2. a step whose regexes match nothing (its parts are then left over too);
  3. a step that mounts a step which is not built on the bench;
  4. a bench step that no step mounts;
  5. a bench step mounted by a step that comes before it;
  6. a bench step mounted twice;
  7. a step key used twice;
  8. a part two steps match goes to the first of them, without a problem.
Exit 1 on FAIL.  Run for both builds (BUILD=MACHINED and the default):
    python -I cad/tools/run.py cad/tests/test_build_guide_defects.py
"""
import copy
import os
import sys
CAD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, CAD)
sys.path.insert(0, os.path.join(CAD, "tools"))
os.environ["QC_IMPORT"] = "1"           # import build_guide without running it
import build_guide as BG         # noqa: E402

fails = []
named = [(p.name, b) for b, ps in BG.M.build_bodies().items() for p in ps]


def run(label, want, steps=None, parts=None, edit=None):
    """assign() on copies; `want` is the text one problem must contain (None: no problem at all)."""
    st = copy.deepcopy(BG.STEPS) if steps is None else steps
    if edit:
        edit({s["key"]: s for s in st})
    owner, problems = BG.assign(named if parts is None else parts, st)
    ok = (not problems) if want is None else any(want in p for p in problems)
    print("%-28s %-4s %d problem(s)%s" % (label, "ok" if ok else "MISS", len(problems),
                                           ": " + problems[0] if problems else ""))
    if not ok:
        fails.append("%s: wanted %s, got %s" % (label, want or "no problem", problems[:3] or "none"))
    return owner, problems, st


# 0. the real model is clean
owner, problems, st = run("0 real model (%s)" % BG.M.BUILD, None)
if len(owner) != len(named) or sum(len(s["names"]) for s in st) != len(named):
    fails.append("0 real model: %d parts, %d owners, %d in the steps" % (len(named), len(owner), sum(len(s["names"]) for s in st)))

# 1. a part nobody takes
run("1 unassigned part", "no step for Mystery_Bracket", parts=named + [("Mystery_Bracket", "base")])

# 2. a step that matches nothing
_, problems, _ = run("2 empty step", "step rods has no parts", edit=lambda s: s["rods"].update(parts=[r"^nothing$"]))
if not any(p.startswith("no step for Rod_") for p in problems):
    fails.append("2 empty step: the rods were not reported as left over")

# 3. a mount of something that is not built on the bench (base is the first step, so only the bench rule can fire)
_, problems, _ = run("3 mount of a non-bench step", "step chassis mounts base, which is not a bench step",
                     edit=lambda s: s["chassis"].update(mount=["base"]))
run("3 mount of an unknown step", "step chassis mounts nowhere, which is not a bench step",
    edit=lambda s: s["chassis"].update(mount=["nowhere"]))

# 4. a bench step nobody mounts
run("4 bench step never mounted", "bench step head is never mounted", edit=lambda s: s["roll"].pop("mount"))

# 5. a bench step built after the step that mounts it
st = copy.deepcopy(BG.STEPS)
keys = [s["key"] for s in st]
i, j = keys.index("jaws"), keys.index("head")
if not i < j:
    fails.append("fixture: jaws is no longer before head")
st[i], st[j] = st[j], st[i]
run("5 mounted before it is built", "step head mounts jaws before it is built", steps=st)

# 6. a bench step mounted twice
run("6 bench step mounted twice", "bench step head is mounted 2 times", edit=lambda s: s["chassis"].update(mount=["head"]))

# 7. a step key used twice
st = copy.deepcopy(BG.STEPS)
st.append(dict(st[-1]))
run("7 step key used twice", "step key chassis is used twice", steps=st)

# 8. first matching step wins, silently
st = copy.deepcopy(BG.STEPS)
st[-1]["parts"] = st[-1]["parts"] + [r"^Base_Plate"]
owner, problems, _ = run("8 part matched by two steps", None, steps=st)
plate = [n for n, _ in named if n.startswith("Base_Plate")]
if not plate or any(owner.get(n) != "base" for n in plate):
    fails.append("8 two steps: Base_Plate went to %s, want base" % sorted({owner.get(n) for n in plate}))

print("\n%s: %d failure(s)" % ("FAIL" if fails else "PASS", len(fails)))
for f in fails:
    print("  " + f)
sys.exit(1 if fails else 0)
