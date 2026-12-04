# Print gate for these STLs

Written by cad/tools/export_print.py; slice and print the arm STLs in stl/ only when this says PASS and the inputs hash matches `python -I cad/tools/print_gate.py`. Fit coupons (coupons/) can be printed any time.

```
PRINT GATE PASS (FOURBAR, inputs 7f792d76cb52)
  quick              PASS FRESH  2026-12-04T08:28:30
  interference_full  PASS FRESH  2026-12-04T08:25:42
  assembly_full      PASS FRESH  2026-12-04T08:43:30
export_print       PASS
```
