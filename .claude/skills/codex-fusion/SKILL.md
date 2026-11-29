---
name: codex-fusion
description: Hand Fusion placement or assembly work to the long-lived Codex session that has the Fusion MCP (model and thread id in run_codex_visible.ps1), or ask it how to do something in Fusion. Use when a Fusion edit fails through the API from here (occurrence moves revert, nested placements, configured designs) or the user asks to delegate to Codex.
---

# Delegate Fusion work to Codex

Codex keeps a long-lived Fusion thread. It is good at native occurrence placement, joints in nested assemblies
and configured designs, where API edits from here have reverted or been ignored. It is a second Fusion writer:
while it runs, you make no Fusion edits.

Files: `C:\Users\ryanh\tools\_agent\codex-fusion\` (`BRIEF.md` holds its standing rules; `work\` holds the
briefs and reports).

## Steps
1. Write the brief to `work\resume_prompt_<N+1>.txt` (next free N). Include:
   - the goal and the acceptance test, in numbers (for example the overlap limit in mm³, the poses to test);
   - the documents it may save, by name; it stops on anything outside the list;
   - the report file to write, `work\<topic>_report.md`, with the measurements;
   - "Do not launch or kill Fusion; the watchdog does."
   No double quotes anywhere in the brief: it is passed as one argument. Give every file as an absolute path:
   Codex starts in the project folder (`C:\Users\ryanh\light_weight_arm`, never the home folder), with the
   codex-fusion folder added as a writable directory, so `work\...` is not relative to its working directory.
2. Stop any earlier Codex window first: find `powershell.exe` processes whose command line contains
   `run_codex_visible.ps1` (`Get-CimInstance Win32_Process`) and end each with `taskkill /PID <id> /T /F`.
3. Launch it outside this session's job object, so it survives the turn:
   `Invoke-CimMethod Win32_Process -MethodName Create -Arguments @{CommandLine = 'powershell.exe -NoExit -ExecutionPolicy Bypass -File C:\Users\ryanh\tools\_agent\codex-fusion\run_codex_visible.ps1'}`.
   The script runs the newest `work\resume_prompt_*.txt`, in the project folder (`codex resume ... -C <project>
   --add-dir <codex-fusion>`). For any other Codex use, start it the same way: `cd C:\Users\ryanh\light_weight_arm; codex`.
4. Wait for the report file with a background loop (`run_in_background`), not by polling. Typing into the Codex
   window does not work when the laptop lid is closed; to steer it, write a new brief and restart it.
5. Check its work yourself: re-snapshot and run the checks (the `fusion-change` skill, steps 3 to 7). A report
   is a claim, not evidence.
6. The window closes by itself: `run_codex_visible.ps1` starts a hidden `close_when_done.ps1` that waits for the
   report file named in the brief to end with the brief's last `... DONE` marker (e.g. `FUSION DONE`), then ends
   the window 30 s later. So every brief names its report by absolute path and ends with a `<WORD> DONE` line.
   If a window is still open after its report is done, close it with step 2.
