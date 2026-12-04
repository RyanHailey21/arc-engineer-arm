# Ender-3 S1 Pro PLA Print Plates (ERB 335)

Plates 1 and 3 to 6 sliced 2026-11-26 via the `creality-slicer` MCP (OrcaSlicer): Creality Ender-3 S1 Pro 0.4 mm nozzle, `0.20mm Standard @Creality Ender3S1Pro`, `Creality Generic PLA`, 210 C first layer / 205 C after, 60 C Textured PEI Plate, 3 walls, 7 top / 5 bottom layers, 25% gyroid, no supports. Plate 2 and the test pieces are the earlier Bambu Studio slices with the same settings.

All arm STLs are rotated flat onto Z=0 (`X +90 deg`), except `J1_Output_Hub` at `X -90 deg` (flange down) and `Tower_Bracket_*` as exported. The forearm A halves also turn `Z 45 deg` to fit diagonally.

**2026-11-26 re-split:** the first PLA upper arms broke their 2 mm socket cheeks when fitted. `export_print.py` now leaves at least 4 mm of material round every dovetail socket and uses one centred dovetail per split. Upper arm 6.0 mm, forearm 4.5, Rod AB / Rod 1 4.5, Rod 2 5.0 mm (column `note` in `print_list.csv`). Halves from the old plate 1 / old plate 3 do not mate with the new ones: reprint both halves of a part.

Each plate's `*_preview/` folder holds the slicer's first-layer, top and isometric views.

| File | Parts | Layers / Max Z | Time | Filament | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `test_pieces_S1Pro_PLA.gcode` | `Test_Dovetail`, `Test_Fit_Large`, `Test_Fit_Small` | 35 / 7.0 mm | 3h 45m | 34.5 g | **Printed** on `saed` (fits verified; dovetail 0.15 mm unchanged) |
| `plate1_upper_rods_S1Pro_PLA.gcode` | `Upper_Arm_L_CF3_A/B`, `Upper_Arm_R_CF3_A/B`, `Rod_1_CF3_A/B` (6) | 15 / 3.0 mm | 5h 35m | 62.6 g | **Printed** on `kate` 11-26 (re-sliced, 4 mm sockets) |
| `plate2_gears_crank_rocker_S1Pro_PLA.gcode` | `Drive_Gear_m2_54T_J1/J2`, `Pinion_m2_18T_J1/J2`, `Crank_CF3`, `Level_Rocker_CF3` (6) | 45 / 9.0 mm | 14h 37m | 122.4 g | **Printed** on `kate` (unchanged) |
| `plate3_forearmB_rod2_S1Pro_PLA.gcode` | `Forearm_L_CF3_B`, `Forearm_R_CF3_B`, `Rod_2_CF4_A/B` (4) | 20 / 4.0 mm | 3h 42m | 41.3 g | **Printed** on `a1` 11-26 (1h 13m, 34.7 g) |
| `plate4_hubs_clevises_rodab_S1Pro_PLA.gcode` | `Rod_AB_CF3_A/B`, `Wrist_Level_Member_CF3`, `Clevis_L/R_CF3`, `J1_Output_Hub`, `Level_Hub_Elbow/Wrist`, `Wrist_Shaft_Coupler`, `Tower_Bracket_L0/L1/R0/R1` (13) | 135 / 27.0 mm | 6h 33m | 70.1 g | **Partial (10/13)** on `steve` 11-26; 3 failed: `Level_Hub_Elbow` & `Level_Hub_Wrist` (CAD floating shell: D14 OD inside D15 bore) and `J1_Output_Hub` (D39 flange overhang, needs supports) |
| `plate4b_hubs_S1Pro_PLA.gcode` | `Level_Hub_Elbow`, `Level_Hub_Wrist` (fixed 11-27: D15.2 x 0.6 shoulder joins the D14 neck to the 6700 seat, one solid), `J1_Output_Hub` (pilot down, as plate 4) (3) | 135 / 27.0 mm | 1h 55m | 14.3 g | **Printed** on `steve` 11-27 (tree(auto) supports: 2.5 mm ring under J1 flange + level hubs inner shoulder; replaces plate 4's three failed parts). **11-28: a level hub broke** at the seat/neck joint, which was a 0.1 mm ring in one layer. **Reprint both hubs** from the new STLs: the bearing seat moved 1 mm outboard (the hex runs on 1 mm past the plate), so a solid 1 mm D19 floor joins the seat to the neck. Print standing on the hex end, no supports |
| `plate5_forearmL_A_S1Pro_PLA.gcode` | `Forearm_L_CF3_A` (266 mm, diagonal) | 15 / 3.0 mm | 1h 27m | 17.3 g | **Printed** on `a1` 11-26 (27 min, 14.2 g, no brim) |
| `plate6_forearmR_A_S1Pro_PLA.gcode` | `Forearm_R_CF3_A` (266 mm, diagonal) | 15 / 3.0 mm | 1h 27m | 17.3 g | **Failed on `kate` 11-27** (lifted off bed with no brim; cancelled). Reprinted on plate 12 (`k1se-home`, 5 mm brim) |
| `plate7_gripper_links_K1SE_PLA.gcode` | `Link_LD/LI/RD/RI_bot/hi/lo_CF3` (12), `Finger_L/R_bot_CF3`, `Sector_m1_77T_L/R` (16) | 25 / 5.0 mm | 1h 33m | 41.2 g | **Printed** on `k1se-home` 11-27 (second run, with a 5 mm outer brim and glue on the textured PEI; the first run lifted off the bed at 35%; Generic PLA @K1 SE-all 220/60 C) |
| `plate8_drive_frame_L_spacers_K2_PETG.gcode` | `Drive_Frame_L` (reworked 11-26: no legs, prints face down), `Spacer_DF_L0-2`, `Spacer_DF_R0-2` (7) | 195 / 39.0 mm | 3h 03m | 87.2 g | **Printed** on `k2-home` 11-27 (home K2, Generic PETG @K2-all 250/70 C, auto-orient, auto-brim, no supports) |
| `plate9_drive_frame_R_K2_PETG.gcode` | `Drive_Frame_R` (reworked) | 195 / 39.0 mm | 3h 07m | 87.9 g | Superseded for prototype by `a1_plate7_drive_frame_R_spacers_PLA.gcode.3mf` (**Printed** on `a1` 11-27 with tree(auto) supports + 6x `Spacer_DF`, 3h 03m, 79.7 g) |
| `plate10_towerL_S1Pro_PLA.gcode` | `Tower_L_CF3` (152 x 141 x 3.0 mm, flat) | 15 / 3.0 mm | 3h 51m | 48.2 g | **Printed** on `saed` 11-27 |
| `plate11_towerR_S1Pro_PLA.gcode` | `Tower_R_CF3` (152 x 126 x 3.0 mm, flat) | 15 / 3.0 mm | 3h 37m | 45.1 g | **Printed** on `kate` 11-27 |
| `plate12_final_K1SE_PLA.gcode` | `Forearm_R_CF3_A` (diagonal), `Pad_L`, `Pad_R` (rigid, standing upright, no supports needed), `Shim_A`, `Shim_Ev1`, `Spacer_B`, `Spacer_G1`, `Sleeve_E_outer`, `Washer_Dv2_head`, `Washer_Ev2_head`, `Washer_PTFE_Dv2`, `Washer_PTFE_E` (12) | 287 / 46.0 mm | 2h 12m | 47.3 g | **Printed** on `k1se-home` 11-27 (0.16mm Optimal @K1 SE, Generic PLA @K1 SE-all, 3 walls, 25% gyroid, 7/5 shells, 5 mm brim; the last 12 STLs). Two of the small round parts came out with slight layer separation; reprint those two when needed |
| `plate13_standoffs_vert_S1Pro_PLA.gcode` | `Standoff_D6_L0/L1/R0/R1` (4, vertical, 8 mm merged outer brim) | 230 / 46.0 mm | 58m | 5.3 g | **Printed** on `steve` 11-28 (0.24 mm L1, 65 C L1 bed, fan off first 3 layers, `M420 S1 Z10`) |
| `plate14_roll_hub_S1Pro_PLA.gcode` | `Roll_Hub` (1, flange down, 5 mm outer brim) | 80 / 16.0 mm | 37m | 5.1 g | **Printed** on `saed` 11-28 (0.24 mm L1, 65 C L1 bed, fan off first 3 layers, `M420 S1 Z10`). **Superseded 11-29** by the 6704 hub (plate 15) |
| `plate13a_palm_housing_hubs_K1SE_PLA.gcode` | `Gripper_Palm`, `Roll_Housing`, `Link_LD_lo_CF3`, `Level_Hub_Elbow/Wrist`, `Spacer_6804` x2 (7; reprints after the 11-28 servo-fit change) | - | 4h 11m | 111 g | **Printed** on `k1se-home` 11-29 except `Roll_Housing`, which stopped partway up: the filament had come out of the extruder's grip (feed loss, not the slice) |
| `plate13b_jaws_output_hubs_K1SE_PLA.gcode` | `Jaw_Block_L/R`, `J1_Output_Hub`, `J2_Output_Hub_Journal` (4) | - | 3h 36m | 77 g | **Printing** on `k1se-home` 11-29 |
| `plate13c_roll_housing_K2_PETG.gcode` | `Roll_Housing` (6805 seat) | - | 1h 56m | 38 g | **Printing** on `k2-home` 11-29, **superseded** by plate 15 (the K1 SE PLA version was not used). K2 slices override `retraction_distances_when_cut` to 18 (OrcaSlicer/OrcaSlicer#17996) |
| `plate15_roll6704_hub_housing_K1SE_PLA.gcode` / `_K2_PETG.gcode` | `Roll_Housing` (D27 seat + 3 mm rear lip), `Roll_Hub` (D20 journal, flange down) (2): J4 roll support moved to a 6704ZZ 20x27x4 (J1/J2 keep the 6804s) | 310 / 62.0 mm | 1h 41m (K1 SE) / 2h 07m (K2) | 44 / 45 g | Never printed at home; printing at ERB 335 on `steve` as `plate18_roll6704_S1Pro_PLA.gcode` |
| `plate15_forearmL_A_brim_S1Pro_PLA.gcode` | `Forearm_L_CF3_A` (diagonal, 5 mm brim; tight Ender interference reprint) | 15 / 3.0 mm | 1h 43m | 18.4 g | **Printed** on `steve` 11-28 (`M420 S1 Z10`, 0.24 mm L1, 65 C L1 bed) |
| `plate16_forearmR_A_brim_S1Pro_PLA.gcode` | `Forearm_R_CF3_A` (diagonal, 5 mm brim; tight Ender interference reprint) | 15 / 3.0 mm | 1h 43m | 18.4 g | **Printed** on `saed` 11-28 |
| `plate17_forearmLR_B_brim_S1Pro_PLA.gcode` | `Forearm_L_CF3_B`, `Forearm_R_CF3_B` (2, flat, 5 mm brim; tight Ender interference reprint) | 15 / 3.0 mm | 2h 20m | 22.1 g | **Printed** on `kate` 11-28 |
| `plate18_roll6704_S1Pro_PLA.gcode` | `Roll_Housing` (6704ZZ, tray floor down), `Roll_Hub` (D20 journal, flange down) (2) | 310 / 62.0 mm | 5h 46m | 46.3 g | **Printing** on `steve` 11-29 (tree(auto) supports, 5 mm brim, `M420 S1 Z10`) |
| `plate19_jawL_fingerL_S1Pro_PLA.gcode` | `Jaw_Block_L` (integrated grip faces, `d1389da`, outer face down), `Finger_L_bot_CF3` (2) | 189 / 38.0 mm | 5h 09m | 42.0 g | **Printing** on `saed` 11-29 (no supports, 5 mm brim, `M420 S1 Z10`) |
| `plate20_jawR_fingerR_S1Pro_PLA.gcode` | `Jaw_Block_R` (integrated grip faces, `d1389da`, outer face down), `Finger_R_bot_CF3` (2) | 189 / 38.0 mm | 5h 10m | 42.1 g | **Printing** on `kate` 11-29 (no supports, 5 mm brim, `M420 S1 Z10`) |

## Bambu Lab Plates (2026-11-26 to 2026-11-29, PLA 220 C / 45-65 C PEI/CryoGrip, 3 walls, 25% gyroid)
- **Printed on `p1s-2` (11-26):** `Roll_Housing`, `Wrist_Servo_Cradle`, `J2_Output_Hub_Journal`, `Elbow_Shaft_D10x101`, `Wrist_Shaft_D10x70`, `FA_Standoff_D8_0/1`, `UA_Standoff_D8_0/1` (9 parts, tree auto supports, 3h 55m, 112.7 g)
- **Printed on `a1` (11-27):** `a1_plate7_drive_frame_R_spacers_PLA.gcode.3mf` (`Drive_Frame_R` reworked + `Spacer_DF_L0-2` + `Spacer_DF_R0-2`, tree(auto) supports, 3h 03m, 79.7 g)
- **Printed on `p1s-2` (11-27):** `p1s_plateD_base_plate_PLA.gcode.3mf` (`Base_Plate_AL5`, 1h 58m, 64.4 g)
- **Printed on `a1` (11-28):** `a1_plate8_drive_frame_L_PLA.gcode.3mf` (`Drive_Frame_L` reworked reprint with full tree(auto) supports replacing unsupported plate 8 frame, 2h 49m, 74.5 g)
- **Printed on `p1s-2` (11-28):** `p1s2_plateC1_gripper_palm_PLA.gcode.3mf` (`Gripper_Palm` solo; superseded by `plate13a` on `k1se-home`)
- **Printed on `p1s-1` (11-28):** `p1s1_plateC2_jaws_v2_cryo_PLA.gcode.3mf` (`Jaw_Block_L/R` v4; superseded by integrated-grip `d1389da` on `saed`/`kate`)
- **Printing / queued on `a1` (11-29):** `a1_plate9_all4_matched_PLA.gcode.3mf` (`Drive_Gear_m2_54T_J1`, `Drive_Gear_m2_54T_J2`, `J1_Output_Hub`, `J2_Output_Hub_Journal` matched 22.5/22.7 AF set, compact center diamond, no brim on gears, full tree(auto) supports on hubs, 4h 49m, 104.0 g)
- **Superseded:** `p1s_plateC_gripper_rigid_PLA.gcode.3mf` failed on `p1s-1` 11-27 (wood PLA) and was split across `p1s-2` (C1), `p1s-1` (C2 v2), `steve` (plate 13), and `saed` (plate 14).

## 2026-12-04: overlap fixes (reprint) and fit coupons
- **Reprint (the full interference check found them clashing):** `Roll_Housing` (back wall cut through in the forearm plates' layers), `Wrist_Servo_Cradle` (J3 servo 1 mm outboard: pillars 1 mm longer), `Wrist_Shaft_Coupler` (1 mm outboard), `Wrist_Shaft_D10x71` (was D10x70: D10 now under the wrist hub bearing's whole race), `Sleeve_E_outer` (4 mm, was 5).
- **Print first:** the fit coupons in `../coupons/` (`coupons.csv` says what each one tests). They are exempt from the print gate; the arm STLs are written only when `../GATE.md` says PASS.
- **Sliced 2026-12-04 (gate PASS, inputs 7f792d76cb52):** home printers. Settings: 3 walls, 25 % gyroid, tree(auto) supports, 5 mm brim, Textured PEI. Coupons print in the same orientation as their part. All four are uploaded; filament tracking checked each one against the loaded spool (K2 s1 PETG, K1 SE s2 PLA).

| G-code | Parts | Time | Filament | Status |
|---|---|---|---|---|
| `plate20a_coupons_K2_PETG.gcode` | Roll_Housing D27 (6704) seat coupon, Roll_Housing clevis insert, Wrist_Servo_Cradle insert, all flat with the bore vertical (0.20 Standard K2) | 12m | 3.5 g | Uploaded to `k2-home` |
| `plate20b_housing_cradle_K2_PETG.gcode` | `Roll_Housing` on its rear face (y +90°): D27 seat axis vertical, so the bearing bore prints round; `Wrist_Servo_Cradle` pillars up (x +90°) | 3h 8m | 74.4 g | Uploaded to `k2-home`, after the coupons fit |

Orientation rule: bearing seats and shafts print with their axis vertical, and round parts never stand on their rim. A first slice stood the housing in its body frame (D27 axis horizontal) and stood its coupons on their rims to match; that was wrong and was replaced before printing. The housing's clevis insert holes now run horizontal, so their coupon (flat) only checks the nominal bore.
| `plate21a_coupons_K1SE_PLA.gcode` | Wrist shaft D10 on the 6700, D6 in the coupler, D10 in Clevis_L; coupler D6 bore; all upright (0.16 Optimal K1 SE) | 10m | 1.4 g | Uploaded to `k1se-home` |
| `plate21b_shaft_coupler_sleeve_K1SE_PLA.gcode` | `Wrist_Shaft_D10x71` upright, D10 end down (no supports); `Wrist_Shaft_Coupler`, `Sleeve_E_outer` flat | 52m | 5.4 g | Uploaded to `k1se-home`, after the coupons fit |

## Remaining Un-Sliced Parts
None: every STL is on a plate. `Forearm_R_CF3_A`, `Pad_L/R` and the 9 small parts printed on plate 12 (`k1se-home`); two small round parts separated slightly and need a quick reprint. Bond 1.6 mm (1/16 in) solid neoprene (3M 300LSE transfer tape or CA) on each pad's R50 arc and both V flanks after printing (`Grip_Rubber_L/R` in the BOM).
