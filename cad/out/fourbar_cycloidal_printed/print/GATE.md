# Print gate for these STLs

Written by cad/tools/export_print.py; slice and print the arm STLs in stl/ only when this says PASS and the inputs hash matches `python -I cad/tools/print_gate.py`. Fit coupons (coupons/) can be printed any time.

```
PRINT GATE PASS (FOURBAR_CYCLOIDAL_PRINTED, inputs c3f0dcb8877a)
  quick              PASS FRESH  2026-12-07T17:30:50
  interference_full  PASS FRESH  2026-12-07T17:35:35
  assembly_full      PASS FRESH  2026-12-07T18:09:41
export_print       PASS
```
