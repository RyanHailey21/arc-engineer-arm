# Print gate for these STLs

Written by cad/tools/export_print.py; slice and print the arm STLs in stl/ only when this says PASS and the inputs hash matches `python -I cad/tools/print_gate.py`. Fit coupons (coupons/) can be printed any time.

```
PRINT GATE PASS (FOURBAR_PRINTED, inputs d5d4bbf0ee6a)
  quick              PASS FRESH  2026-12-06T12:22:07
  interference_full  PASS FRESH  2026-12-06T12:29:53
  assembly_full      PASS FRESH  2026-12-06T13:09:35
export_print       PASS
```
