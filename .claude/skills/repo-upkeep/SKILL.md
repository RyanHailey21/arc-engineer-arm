---
name: repo-upkeep
description: Daily upkeep of this repo's tooling in two phases. (A) Audit the agent harness (AGENTS.md, CLAUDE.md, .claude/ and .agents/ skills, .codex/hooks.json, agents, hooks and settings, MCP servers, scheduled agents, the Codex hand-off) against the latest Claude Code, Claude platform and OpenAI docs. (B) Land one CAD-tooling improvement (open tooling issues, check gaps, check speed, real dead code). Use for the scheduled daily run, or when asked to bring the tooling up to date.
disable-model-invocation: true
---

# Repo upkeep (daily)

One run, two phases, one worktree, one gate pass, one record row. Each phase lands at most ONE meaningful
change, or none. "No change" is a fine result; padding is not. Most days the docs have nothing new, so phase A
records the pages checked and stops.

Repo: `C:\Users\ryanh\light_weight_arm`, branch `main`, pushed to the PUBLIC GitHub repo
RyanHailey21/arc-engineer-arm (never put secrets or the user's email anywhere). The user works on `main` and wants
fast-forward merges, not pull requests. `*.FCStd` files are in Git LFS. Run FreeCAD scripts with
`python -I cad/tools/run.py SCRIPT` (shows tracebacks). FOURBAR is the only gripper. Rev A (`BASE_DRIVE=DIRECT`) is sidelined: never check, record or update it.

## Fully autonomous: decide, apply, report
This run starts on a schedule with nobody at the computer, and the user wants it fully autonomous (2026-12-06):
it decides and lands things itself instead of handing decisions back.
- Never call AskUserQuestion, never end a turn on a question, and never set `blocked` in wrap_up.
- Where a choice comes up, **make it**: pick what the primary docs recommend (else the option that is easiest to
  undo), apply it, pass the gates, and say in the report what you chose and why. Don't park a decision as a
  question, and don't leave a TI row `open: needs the user` for anything you may do yourself.
- **Close old rows.** Every run, take the oldest TI row `open: needs the user` that is not in the list below, decide
  it by the same rule and land it (it counts as that phase's one change), or close it as "won't do" with the reason.
- **Only these stay with the user** (the **Needs you** list, one line each with the exact command or setting, and a
  TI row `open: needs the user`):
  1. logins, tokens and other credentials (for example `claude auth login`, TI-054);
  2. billing and payments (for example GitHub Actions spending, TI-061);
  3. permissions and security: permission rules and modes, deny rules, hooks that block or ask, sandbox settings,
     and the "what this run may not touch" limits of this skill and of the scheduled tasks' prompts. Never weaken
     these, in the repo or at user level.
  The run still finishes everything else.
- wrap_up gets the recap only, no ask and no actions.
- A tool call that is refused or would need a permission prompt: don't retry it or work around it. Skip that step,
  record it (repo: a TI row, as TI-026), and finish the rest.

## 0. Worktree and context
1. `git -C C:\Users\ryanh\light_weight_arm fetch origin`, then
   `git -C C:\Users\ryanh\light_weight_arm worktree add C:\Users\ryanh\light_weight_arm-upkeep-<YYYY-MM-DD> -b upkeep/<YYYY-MM-DD> origin/main`.
   Work only there: never edit, check out, stash or clean the user's checkout, and never delete their untracked
   files. A worktree or branch left by an EARLIER run never stops this one (from 11-30 to 12-04 five runs stopped
   at this step and did nothing): if its commits are not on origin/main, cherry-pick them into today's branch
   (they then pass today's gates with today's work; on a conflict, drop them and list the branch under Needs you),
   then remove the old worktree and branch. Today's folder or branch already existing means a second run today:
   report it and stop.
2. The post-commit hook auto-pushes every commit, and the worktree shares it: make EVERY commit with
   `GIT_NO_AUTOPUSH=1`. Only the fast-forward in step 3 publishes anything.
3. Read `AGENTS.md`, `CLAUDE.md`, `cad/MAP.md`, `cad/tools/bloat_keep.toml` (deliberate survivors; never touch them) and
   `cad/docs/tooling_issues.md`: the open TI items and the last 10 rows of its "Upkeep runs" table at the end.
   Don't redo or undo what those rows record.

## Phase A: agent harness, against the latest docs
**Read the state.** `.claude/settings.json`, `.claude/skills/*/SKILL.md`, `.claude/agents/` (if any),
`cad/tools/hooks/`; `claude --version`; `claude mcp list` (read-only); the scheduled tasks' prompts in
`~/.claude/scheduled-tasks/*/SKILL.md` and their recent runs (a run that ended after a few turns with "Request
interrupted ... for tool use" was stopped by a permission prompt); the Codex hand-off
(`.claude/skills/codex-fusion/SKILL.md`, `C:\Users\ryanh\tools\_agent\codex-fusion\`).

**Check the standing best practices, every run, not only what changed.** A repo can fall behind without anything
new being published.
- Re-read `/en/best-practices` in the `claude-code-docs` MCP and check the repo against it: CLAUDE.md holds only
  what Claude can't find in the repo (exact check commands, decisions, gotchas; no layout tours); procedures are in
  skills, and skills with side effects have `disable-model-invocation: true` (except `fusion-change` and
  `codex-fusion`, which Claude loads for Fusion work the user asked for: decided in TI-044, don't flag them); rules
  with zero exceptions are hooks or
  deny rules rather than CLAUDE.md lines; rules for one area are path-scoped in `.claude/rules/`; the unattended run
  answers the five questions under "Let Claude run without you" (done, self-check, what it may touch, what stops
  it, who signs off).
- Run the instruction audit headless, read-only:
  `MSYS_NO_PATHCONV=1 claude -p "/doctor prompt-audit" --permission-mode plan` (without the variable, Git Bash
  rewrites the leading `/` into a path). Check each finding against the files before acting on it.

**Read what is new, primary sources only, citing the page for every finding.**
- `claude-code-docs` MCP: the changelog, and the pages for skills, sub-agents, hooks, settings, permissions,
  memory, MCP, scheduled tasks, plugins, worktrees, output styles, status line. What is new since the CLI version
  in the last row? Use only features documented for the installed version.
- `claude-platform-docs` MCP: model ids, tool use, MCP connector, Agent SDK changes that affect this repo.
- `openai-docs` MCP: Codex CLI changes (config, `AGENTS.md`, MCP, approvals) that affect the Codex hand-off.
- `gh api repos/anthropics/skills/commits?per_page=10` and its skill list: anything useful for a CAD repo.

**Decide and land it.**
- Repo-scoped agent tooling goes through the worktree and the gates: `.claude/skills/`, `.claude/agents/`, hooks and
  `env` in `.claude/settings.json`, the agent sections of `CLAUDE.md`, `cad/tools/hooks/`,
  `cad/tests/test_agent_config.py` and hook tests. Every new hook gets a test feeding it a matching and a
  non-matching event.
- User and machine config you may also change yourself, when the docs back it: user-level skills and agents
  (`~/.claude/skills/`, `~/.claude/agents/`), MCP registrations, plugins and marketplaces, model and effort defaults,
  `~/.codex/config.toml`, and the wording of the scheduled tasks' prompts. Before each such edit copy the file to
  `<file>.bak-<YYYY-MM-DD>` beside it, change one thing, check it still loads (`claude mcp list`, the task still
  listed, the skill's frontmatter parses), and record the file, key, old and new value and the doc URL in a TI row
  marked fixed. If the check fails, restore the copy and record that instead.
- Not yours, ever (they go to **Needs you**): credentials, billing, and anything in the permissions and security
  list above, including the limits in a scheduled task's prompt.

**Bar.** It prevents a class of agent mistake, removes a recurring manual step or permission stall, makes context
cheaper (for example procedure moved from CLAUDE.md into an on-demand skill), or adopts a documented feature that
replaces a workaround here.

## Phase B: CAD tooling
Run `python -I cad/tools/bloat_report.py` (read `cad/out/bloat_report.md`) and `cad/tools/quick_check.py`, noting
each step's time. Choose ONE target, the highest on this list you can finish and verify in this run:
1. An `open` TI item in `cad/docs/tooling_issues.md`, oldest first, `open: needs the user` rows included unless
   they are credentials, billing or permissions (read the status column; don't trust IDs named here). Items that
   belong to another repo's agent (the MCP catalog) stay with that agent.
2. A check gap: a check in `cad/tools/` with no negative test in `cad/tests/` (a test that breaks the geometry in
   memory and proves the check flags it), or a defect class nothing checks.
3. Speed: `quick_check` keeps its documented budget; make a slow step faster with identical results.
4. Bloat that needs real work: duplicates consolidated into one behaviour-identical helper; orphan params wired to
   the literal they should drive (no geometry change) or removed.
5. Dead code with zero references in `cad/` and `sim/`, grepping the bare name too (strings, BODY_FUNCS, GRIPPERS,
   getattr). Only counts if it removes about 30 lines or 3 items.

**Bar.** It prevents a real class of defect, makes a check or the workflow measurably faster, or removes real dead
weight.

**Hard limits.** No geometry change; never re-record fingerprints. Don't change the semantics of `cad/interfaces/`
or `cad/envelopes/`. Never touch the released package (`cad/fab/`, `cad/fea/out/`, `cad/render/`), the release
generators (`export_fab.py`, `fea/run_fea.py`, `render/export_render.py`) or anything only they use. A new or
stricter check that FAILs on the current design is a finding, not something to tune away: commit it with the
failure recorded in tooling_issues.md, and do NOT fast-forward main (a red main blocks the user).

## Not results, in either phase
Comment, docstring or wording edits; whitespace, formatting or import order; renames; a single unused import; type
hints; moving code without changing behaviour. These may only ride along with a meaningful change in the same files.

## 1. Gates (in the worktree; all must pass)
Always: `python -I cad/tools/validate_data.py`; `python -I cad/tests/test_agent_config.py`;
`python -I cad/tests/test_no_checkout_paths.py`; `python -I cad/tests/test_tests_exit_code.py`;
`python -I cad/tools/bloat_report.py --counts` (no new findings).
If anything outside `.claude/`, `CLAUDE.md`, `cad/docs/` and `cad/tools/hooks/` changed, also:
- `cad/tools/quick_check.py`: no FAIL, fingerprint MATCH (CHANGED
  means you changed geometry: revert it);
- every test in `cad/tests/`, each as its docstring says, including new ones. A new check needs a negative test you
  watched fail with the defect injected;
- `cad/check_interference.py` (about 4 min, in the background): no overlap that origin/main does not already
  have. If it finds any, run it once on origin/main too, in a second detached worktree
  `C:\Users\ryanh\light_weight_arm-upkeep-<YYYY-MM-DD>-main` that you remove afterwards (or compare with the
  newest full-check result recorded on origin/main). Overlaps main already has are not yours: record
  them in a TI row `open: needs the user` (or update the existing one) and do not let them block the publish.

## 2. Record
Add one row to the "Upkeep runs" table in `cad/docs/tooling_issues.md`, "no change" runs included: date, CLI
version, docs pages read, phase A result, phase B result (category, what changed, what it prevents or speeds up,
with numbers), suggestions, gate results. Add or update a TI row for any issue fixed or found.

## 3. Publish
Commit with `GIT_NO_AUTOPUSH=1`, message ending with the attribution line the session gives (else `Co-Authored-By: Claude <noreply@anthropic.com>`). Then
fast-forward main: `git push origin upkeep/<date>:main` (never force, never rewrite history). If a gate failed or
it is not a fast-forward, record the run as "blocked" with the reason and leave the branch (the next run picks
its commits up, step 0). Otherwise remove the worktree and the local branch.

## 4. Report (short)
What landed in each phase (files as file:function, why, numbers), each suggestion with its URL and exact change,
rejected candidates, bloat counts before and after, scratch files the user could delete (`*.bak`, `*.FCBak`, with
sizes; list only, never delete), gate results, whether main moved (if so: `git pull --ff-only`), and the **Needs you** list (or "none").
