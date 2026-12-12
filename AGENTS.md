# ARC S2 Engineer arm — working conventions

Shared instructions for every coding agent on this repo. Codex (GPT-6.3 Astra, since 2026-12-11) does the CAD work;
Claude Code reads this file through `CLAUDE.md`. Tool-specific notes are at the end.

A change is done when the checks below pass for what it touched and it is committed; the approach is yours.

Code-CAD robot arm in FreeCAD 1.1 Python (`%LOCALAPPDATA%\Programs\FreeCAD 1.1\bin\freecadcmd.exe`; pin this version).
Start with `cad/MAP.md` (generated): every module, parameter file, interface, keep-out zone, and every part with the file:line that builds it.

## Design inputs and variants
- Design inputs live in `cad/params/*.toml`, `cad/interfaces/*.toml` (mates; both parts build from the file through `cad/iface.py`), `cad/envelopes/*.toml` (field keep-outs) and `cad/data/catalogue.toml` (purchased parts). **Edit these, not literals in code.** New mates or limits go there first; when you move a part, check its mate is in `interfaces/` (a standoff moved through a parameter once left its plate holes behind).
- `cad/params/variant.toml` `build`: `PRINTED` (active since 2026-12-05) is the printed prototype, its own revision: both-sided crank yoke, shoulder frames standing on the base plate, pronounced D-flats; dimensions in `cad/params/printed.toml`. Since 2026-12-07 its J1/J2 drive is `CYCLOIDAL` (`printed_base_drive`): a 5010 outrunner, a printed 30:1 cycloidal reducer and an AS5600 magnetic encoder on each shoulder frame (`cad/params/cycloid.toml`, `cad/arm/cycloid.py`; the discs and motor rotors are their own bodies, placed from the joint angles); outputs and fingerprint `fourbar_cycloidal_printed`. The team's effort goes here. `BASE_DRIVE=GEARED` with the printed build is the first printed prototype (STS3215 base servos, `fourbar_printed`): kept, not developed. `MACHINED` is rev B (CF/6061), the released package and the reference for the final machined arm; check it with `BUILD=MACHINED` after shared-code changes (fingerprint `fourbar` must MATCH).
- `cad/params/variant.toml` also sets the gripper (`GRIP`, only `FOURBAR`) and the J1/J2 base drive (`BASE_DRIVE`: `GEARED` = rev B STS3215 + 3:1 spur stage; `DIRECT` = DM-J4340 direct drive, Fusion "Rev A", outputs and fingerprint `fourbar_direct`). Env vars override it. **Rev A / `DIRECT` is sidelined (2026-11-29): don't check, record or update it; its outputs stay as they are.**
- `import arm_model as M` (`cad/arm_model.py`) is the compatibility facade over `cad/arm/`.
- New gripper: `cad/arm/grippers/<name>.py` with a bodies function and a `placements(Hd, jaw)` function (names are free: FOURBAR's are `fourbar_bodies`, `fb_placements`), paired in `cad/arm/bodies.py` GRIPPERS, mounted on `cad/interfaces/roll_hub__gripper_palm.toml`.
- Purchased parts: look for an existing CAD model first (vendor site, GrabCAD, Printables, McMaster, KiCad libraries, and this computer, e.g. `C:\Users\ryanh\3dof_arm_fusion360\cad_models`). Load it through `cad/hardware.py` `vendor()` from `cad/vendor/`; model from a datasheet only when nothing fits, and say in `catalogue.toml` `verify` what was scaled or assumed.
- Autodesk Fusion is the design master for rev A/B; the team edits there. Fusion work follows the `fusion-change` skill, one Fusion writer at a time. The printed build has no Fusion document.

## Frames
- World/robot frame: x forward from the bumper, y left, z up from the floor.
- Gripper frame: x along the roll axis, TCP at (151, 0, −20), roll axis at z = −5.
- `jaw` = gap between the pad arcs at the TCP: pipe 13.8, donut 100, open 112.

## Checks (run from the repo root; `cad/tools/run.py` keeps freecadcmd's output and exit code)
- After a change: `python -I cad/tools/run.py cad/tools/quick_check.py` (about 90 s). PASS and fingerprint MATCH. After an *intended* geometry change, re-record with `FP_MODE=record python -I cad/tools/run.py cad/tools/fingerprint.py` (quick_check ignores `FP_MODE`) and say which parts changed. The `verify` skill picks the checks for a given diff.
- Milestones: `python -I cad/tools/run.py --timeout 900 cad/check_interference.py` (about 4 min, ground truth). Also the whole-build assembly check, `python -I cad/tools/run.py --timeout 3600 cad/tools/mcp_provider.py` (about 20 min): every part must go in, in build-guide order. The quick check runs it on changed parts. FEA and renders only on request.
- Printing is gated: `cad/tools/print_gate.py` passes only when quick, interference_full, assembly_full and export_print are PASS/WARN and FRESH. `export_print.py` refuses arm STLs without it (it writes `print/GATE.md`), and a hook blocks the slicer MCP. Fit coupons (`export_print.py --coupons`, `print/coupons/`) are exempt and go on the same plate as the parts they test.
- Slicing follows the creality-slicer MCP's house policy (its server instructions and README): pass `target=<saved printer>` and keep its defaults (auto-orient, tree(auto) supports, 0.20 mm, brim touching the part). Use one plate per printer. Any override needs a functional reason, recorded with its time and gram cost in `print/gcode/PLATES.md`. Show the slice previews before uploading; start a print only on the user's go-ahead. Reprint a failed part with its original settings and diagnose (spool, feed) before changing anything.
- `cad/out/<variant>/manifest.json` records each check's status and inputs hash (FRESH/STALE).
- The FreeCAD working document `cad/out/<variant>/ARC_Arm_<Variant>.FCStd` (Git LFS) is rebuilt by `cad/tools/working_doc.py`. A headless rebuild leaves a copy open in the GUI stale: rebuild in the GUI before showing the model, then run `import check_working_doc as W; W.main()` there.

## Guard rails
- The released package (rev B since 2026-11-19) in `cad/fab/`, `cad/fea/out/` and `cad/render/out/` changes only on request; a hook stops hand edits there. Its generators (`cad/export_fab.py`, `cad/fea/run_fea.py`, `cad/render/export_render.py`) refuse non-release variants; a non-release STEP/BOM comes from `cad/tools/export_variant.py`.
- Documentation is one PDF, `cad/docs/ARC_S2_Engineer_Arm.pdf`, rebuilt from the check results by `python -I cad/docs/paper/make_paper.py` (MiKTeX). Wording goes in `cad/docs/paper/paper.tex` (CRLF line endings); `numbers.tex` is generated. No drawings, and no parallel docs: README.md only points to the PDF, `fusion/README.md` and `sim/README.md`. Deliverables live in this GitHub repo (not OneDrive).
- Always commit finished work after its checks, without asking (the post-commit hook pushes). A Stop hook (`cad/tools/hooks/commit_reminder.py`) blocks a turn's first stop while the tree is dirty.
- The repo is **public**: no secrets, credentials, personal emails, LAN addresses or printer host names in files, commits or logs.
- Downloads, purchases, account sign-ins and permission or security settings stay with the user: ask first.
- In a running FreeCAD GUI, call `arm.reload_all()` to pick up edits. Don't drive the GUI from `execute_code_async`.
- Run long jobs (full interference, FEA, renders) in the background.

## Design requirements
- One coherent form per part: no haphazard joins, needless overhangs or stray edges.
- Round new cuts, reliefs and edges unless it hurts manufacturability.

## Agent tooling
- Shared tooling goes into the MCP servers (catalog repo, deployed nightly by mcp-manager), not new repo scripts.
- Tooling friction goes in `cad/docs/tooling_issues.md`, one TI row each.

### Codex
- Start Codex in this folder (`C:\Users\ryanh\light_weight_arm`), never the home folder. Default model `gpt-6.3-astra` (needs Codex CLI 0.177 or later).
- Skills in `.agents/skills/`: `verify`, `fusion-change`. Hooks in `.codex/hooks.json` (same scripts as Claude's): review and trust them once with `/hooks`.
- Fusion hand-off runs and briefs live in `C:\Users\ryanh\tools\_agent\codex-fusion\` (`BRIEF.md`, `work\`).

### Claude Code
- See `CLAUDE.md` for Claude-only notes (skills in `.claude/skills/`, hooks in `.claude/settings.json`).
