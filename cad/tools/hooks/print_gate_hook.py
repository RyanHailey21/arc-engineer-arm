"""PreToolUse hook on the slicer MCP: no G-code for arm parts unless the print gate passes (cad/tools/print_gate.py).

Fit coupons and test pieces (Coupon_*, Test_*) are exempt. On a FAIL it exits 2 with the gate's report, which
Claude Code shows to the model as the reason the slice was blocked.

Pipe-test:
  echo {"tool_name": "mcp__creality-slicer__slice_plate", "tool_input": {"input_paths": ["a/Coupon_x.stl"]}} | python -I cad/tools/hooks/print_gate_hook.py
"""
import json
import os
import sys

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, TOOLS)


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    ti = data.get("tool_input") or {}
    paths = list(ti.get("input_paths") or []) + ([ti["input_path"]] if ti.get("input_path") else [])
    import print_gate as G
    if G.exempt(paths):
        return 0
    ok, text = G.report()
    if ok:
        return 0
    sys.stderr.write(text + "\nSlicing arm parts is blocked until the whole build passes on the current design "
                     "(fit coupons and test pieces are exempt). Run the checks named above, then slice again.\n")
    return 2


if __name__ == "__main__":
    sys.exit(main())
