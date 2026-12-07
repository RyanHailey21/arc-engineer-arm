# Model map (generated - do not edit)

Regenerate with `cad/tools/make_map.py` (once per variant).  Search here first: every part links to the
file:line that builds it; parameters, interfaces and keep-outs are data files.  Active variant comes from
`params/variant.toml` (override with GRIP and BASE_DRIVE).  Inputs hash at generation: `c3f0dcb8877ae684`.

## Model modules (`cad/arm/`)

| Module | What it holds | Builders and key functions |
|---|---|---|
| [arm/base.py](arm/base.py) | Base: GROUND body (chassis deck, towers, J1/J2 drives) and the J1/J2 output hubs (motor_hub, joint_drive_parts). Two base drives (params/variant.toml base_drive, $BASE_DRIVE): GEARED (rev B): STS3215 servo + printed m2 18T/54T spur stage on a printed drive frame per tower; the hubs carry the 54T gears. Mates: interfaces/drive_frame__tower.toml, base_hub__drive.toml, sts3215__cradle.toml; sizes from params/base_drive.toml. DIRECT (Fusion "Rev A"): a Damiao DM-J4340-2EC per tower, stator bolted to the tower's outboard face, output flange bolted to the hub flange. Mates: interfaces/dm_j4340__tower.toml, dm_j4340__output_hub.toml. | `drive_layout` :14, `drive_frame` :34, `shoulder_frame` :100, `body_ground` :170, `motor_hub` :302, `joint_drive_parts` :376, `drive_gear_parts` :384, `dm_split` :422, `dm_hub` :469, `dm_output_parts` :490 |
| [arm/bodies.py](arm/bodies.py) | Body registry: the arm bodies plus the active gripper variant's bodies (GRIPPERS[GRIP]), and build_bodies(). | `build_bodies` :44 |
| [arm/core.py](arm/core.py) | Shared core of the arm model: frames and global parameters (K, Y, T), jaw/pad geometry shared by every gripper, actuators (STS_R, BASE_R) and base-drive interfaces, purchased-part catalogue (CAT), materials (MAT), the Part_ record and the geometry helpers (box, ycyl, plate, at, to_z, ...). Every other arm module star-imports this one. | `u` :93, `add` :98, `ycyl` :102, `ring` :107, `box` :111, `hexhole` :116, `plate` :145, `link_pockets` :200, `fillet_z` :219, `soften` :335, `at` :355, `to_z` :364, `P` :375, `mirror_y` :379, `csk` :388, `sts_place` :415, `sts_xz` :427, `sts_pocket` :435, `sts_case_screws` :451 |
| [arm/cycloid.py](arm/cycloid.py) | BASE_DRIVE=CYCLOIDAL (the printed prototype's J1/J2 drive, 2026-12-07): a 5010 outrunner per shoulder frame drives the joint hub through a printed single-stage cycloidal reducer on the shoulder axis S; an absolute magnetic encoder sits behind the motor in the encoder cap. Sizes: params/cycloid.toml; ratings: params/actuators.toml. | `disc_profile` :85, `frame_foot_fasteners` :111, `cyc_frame` :123, `cyc_housing` :170, `cyc_can` :191, `cyc_cap` :216, `cyc_tower_side` :261, `cyc_hub` :315, `cyc_output_parts` :334, `cyc_bodies` :433, `cyc_placements` :442 |
| [arm/forearm.py](arm/forearm.py) | Forearm: FOREARM, ROCKER, ROD2 and the level-keeping hubs. | `level_hub` :15, `v2_pin` :35, `body_rod2` :54, `body_forearm` :68, `body_rocker` :126 |
| [arm/grippers/fourbar.py](arm/grippers/fourbar.py) | Gripper variant FOURBAR (concept): gear-synchronised parallel four-bar, STS3215 direct drive, torsion-spring release. API: fourbar_bodies(), fb_placements(Hd, jaw). Parameters in FB. | `fb_theta` :23, `zc` :32, `zprism` :37, `zlink` :42, `stadium` :50, `fb_pivots` :64, `body_fb_palm` :72, `body_fb_link` :191, `body_fb_jaw` :276, `fb_placements` :412, `fourbar_bodies` :431 |
| [arm/kinematics.py](arm/kinematics.py) | Kinematics and poses: joints, ik, placements (arm + active gripper), placed, part_mass_g, static_torques, POSES / SEQUENCES / pose_q. | `joints` :11, `ik` :21, `placements` :41, `placed` :57, `part_mass_g` :69, `static_torques` :78, `torques_from_coms` :94, `pose_q` :141 |
| [arm/upper_arm.py](arm/upper_arm.py) | Upper arm: UPPER (J1-driven upper-arm plates), CRANK (J2-driven crank) and the parallel rods (body_rod). | `body_upper` :13, `body_crank` :89, `body_rod` :130 |
| [arm/wrist.py](arm/wrist.py) | Wrist: LEVEL (level member + J3 pitch STS3215 in its printed cradle), GRIPPER (pitch frame: shaft, clevis plates, roll housing with the J4 roll STS3215, 6704 bearing) and the roll hub shared by every gripper variant (roll_hub_parts, built from interfaces/roll_*.toml). Roll-stage constants: HX, ROLL_Z, ROLL_XS. | `j3_cradle` :26, `body_level` :46, `xcyl` :86, `roll_hub_parts` :106, `body_gripper` :136 |

## Parameters (`cad/params/`)

- [actuators.toml](params/actuators.toml): `STS3215` (rated_Nm, stall_Nm, hold_frac); `BASE` (ratio, efficiency); `DM_J4340` (rated_Nm, peak_Nm, hold_frac, rotor_share); `BUS` (baud, J1, J2, J3, J4, GRIP); `M5010` (kv, rated_A, hold_frac, rotor_share); `CYCLOID` (ratio, efficiency)
- [arm.toml](params/arm.toml): `T`; `K` (SX, SZ, L1, L2, L3, GRIP, DROP, V1_LEN, V1_ANG, V2_LEN, V2_ANG, DECK_Z); `Y` (FL, ROD2, ROCK, ROD1, UA, TW, RAB, CRANK); `level_keeping` (ROD2_T, ROD2_W); `j1_hub` (HUB_R, UA_HUB_SCREWS); `harness` (UA_CLIP_YZ); `base_plate` (x, half_width, thickness, corner_r, chassis_holes, window, clips_x); `tower_bracket` (bolt_length)
- [base_drive.toml](params/base_drive.toml): `GEAR` (module, z_gear, z_pinion, face, y0, pinion_angle, lightening); `FRAME` (lip, lip_d, boss_r, leg_d)
- [cycloid.toml](params/cycloid.toml): `motor` (bell_d, length, base_d, base_t, shaft_d, shaft_tail, base_holes, base_thread, bell_pcd, bell_angles, bell_thread, bell_clear); `gear` (ring_pins, ring_r, pin_d, ecc, disc_t, disc_gap, mesh_clear, out_pins, out_r, out_hole_clear, ring_pin_len, ring_pin_socket, bore_clear, out_pin_len, pin_ring, out_pin_seat); `eccentric` (spigot_d, spigot_bore, collar_d, brg_b, brg_a, flange_d, flange_t, dogs); `coupler` (d, t, gap, bore_d, screw); `y` (wall, bearing0, lip_t, flange_t, carrier_t, cavity_gap); `housing` (lip_d, flange_r, body_r, carrier_clear, wall_bore_d); `carrier` (d, boss_d, hex_af, hex_clear, hex_len, web_t, end_screw); `can` (flange_t, wall_t, end_t, vents, motor_screw); `encoder` (magnet, holder_d, holder_clear, air_gap, board, cap_d, cap_t, cap_screws); `frame` (foot_x, gusset_t, wall_r)
- [gripper_fourbar.toml](params/gripper_fourbar.toml): `FB` (XG, YG, L, S, E, TEETH, XMAX, PIN_R, ZL0, ZL1, ZG, ZSEC, ZPAD, ZFT, ZFB, WALL_GAP, ZLB, ZGB, SEAT_Z, Y_OUT, ZLUG); `servo_mount` (cap_seat_allowance, rail_half_width, head_recess, head_clearance_d, lead_slot_y, lead_slot_back, plug_half_x, plug_half_y, plug_x, plug_y, lead_drop); `horn_link` (pilot_bottom, pilot_d, assembly_gap, ear_radius, through_d, countersink_d, head_rim, head_pocket_d, head_pocket_depth, fastener_length, pin_length); `SPRING` (pn, od, wire, length, arbor_d, max_torque_Nm, rate_Nm_per_deg, preload_deg)
- [materials.toml](params/materials.toml): `CF`; `PRINT`; `AL`; `STEEL`; `TPU`; `BRASS`; `SHIM`; `PTFE`; `RUBBER`
- [pads.toml](params/pads.toml): `PAD_R`; `NOTCH`; `WRAP`; `RUBBER_T`; `PIPE_OD`
- [printed.toml](params/printed.toml): `shoulder_frame` (inner_y, foot_x, foot_top, ledge, gusset, foot_screws_x, foot_screw_y, bolt_length, web_slope, access_d, chassis_clear, g1_haunch, servo_clock, teardrop); `crank_yoke` (hub_hex_af, hex_clear, boss_r, plate_y, plate_y_l, boss_y_r, boss_y_l, plate_bed_y_l, race_relief_d_l, hub_hex_y, pin_tube, race_boss, a_bolt, b_bolt, b_boss); `soften` (enabled, fillet_r, chamfer, min_edge, face_factor, max_cos, down_cos, max_volume_pct); `output_hub` (flange_d); `j1_pilot` (hex_af, shoulder, round_d, end_y); `wrist_drive` (d10_flat, d6_flat, clear)
- [variant.toml](params/variant.toml): `grip`; `base_drive`; `printed_base_drive`; `release`; `release_base_drive`; `build`; `release_build`
- [wrist.toml](params/wrist.toml): `SERVO_ANG`; `HX`; `ROLL_Z`; `ROLL_XS`; `J3_HORN_FACE`; `roll_tray` (boss_flat, forearm_notch_gap); `roll_bearing` (d, D, B, x0, lip_d, lip_t, shoulder_d, shoulder_gap, hub_bore, rear_wall)

- [catalogue.toml](data/catalogue.toml): purchased parts (33 entries) - desc, mass, source, verify

## Interfaces (`cad/interfaces/`)

- [base_hub__drive.toml](interfaces/base_hub__drive.toml): Hub stub: D28 collar, 22.5 AF hex carrying the 54T gear, D20 journal in a 6804 bearing in the drive frame; an M4 screw and retaining spacer clamp the inner race
- [cycloid_housing__frame.toml](interfaces/cycloid_housing__frame.toml): Housing flange on the frame wall's outboard face: 6x M3x8 BHCS through the 5 mm flange into heat-set inserts in the wall - parts: Shoulder_Frame_L / Shoulder_Frame_R / Cycloid_Housing_J1 / Cycloid_Housing_J2
- [dm_j4340__output_hub.toml](interfaces/dm_j4340__output_hub.toml): Hub flange bolts to the DM-J4340 output flange: 6x M3 SHCS on PCD 27, counterbored from the hub's inboard side, + 3x D4 dowels on PCD 24 - parts: J1_Output_Hub / J2_Output_Hub_Journal / J1_Motor_DM-J4340_rotor / J2_Motor_DM-J4340_rotor
- [dm_j4340__tower.toml](interfaces/dm_j4340__tower.toml): DM-J4340 stator front face bolts to the tower's outboard face: 6x M3 BHCS on PCD 50 from inside the tower + 2x D3 dowels - parts: Tower_L_CF3 / Tower_R_CF3 / J1_Motor_DM-J4340_stator / J2_Motor_DM-J4340_stator
- [drive_frame__tower.toml](interfaces/drive_frame__tower.toml): Drive frame bolts to the tower's outboard face over 3 printed D10 spacers: M3x30 BHCS from inside the tower, through spacer and frame wall, nyloc on the wall's outboard face - parts: Tower_L_CF3 / Tower_R_CF3 / Drive_Frame_L / Drive_Frame_R
- [level_member__j3_cradle.toml](interfaces/level_member__j3_cradle.toml): J3 cradle's four pillars bolt to the level member plate: 4x M3 countersunk from the plate's inboard face into heat-set inserts
- [motor_can__cycloid_housing.toml](interfaces/motor_can__cycloid_housing.toml): Motor can flange on the housing's outboard face (it keeps the ring pins in): 6x M3x10 BHCS through the 4 mm flange into heat-set inserts in the housing - parts: Cycloid_Housing_J1 / Cycloid_Housing_J2 / Motor_Can_J1 / Motor_Can_J2
- [roll_horn__roll_hub.toml](interfaces/roll_horn__roll_hub.toml): Roll hub rear wall is driven by the J4 roll servo's 25T disc horn through 4x M3 set-screw studs; one M3x10 centre screw into the spline retains hub and horn - parts: Servo_Horn_25T_roll / Roll_Hub
- [roll_hub__gripper_palm.toml](interfaces/roll_hub__gripper_palm.toml): Gripper palm bolts to the front face of the roll hub flange with 4x M3 - parts: Roll_Hub / Gripper_Palm
- [sts3215__cradle.toml](interfaces/sts3215__cradle.toml): STS3215 sits in a printed pocket, fixed by its 4 bottom-cap screws (PA2.0 x 12) through the cradle floor; output via the supplied horn
- [ua_plate__ua_standoff.toml](interfaces/ua_plate__ua_standoff.toml): Upper-arm plates L/R tied by D8 standoffs: M3 clearance holes in both plates, M3-tapped standoff ends, BHCS from outboard - parts: Upper_Arm_L_CF3 / Upper_Arm_R_CF3

## Envelopes (`cad/envelopes/`)

- [field.toml](envelopes/field.toml): `donut_plate_floor` @ DONUT_APPROACH, DONUT_PICK; `lower_tier` @ DONUT_APPROACH, DONUT_PICK, DONUT_LIFT; `pole_above_fingers` @ DONUT_LIFT; `pole_below_donut` @ DONUT_LIFT; `perimeter_wall_at_chute` @ PIPE_CHUTE, PIPE_CHUTE_ROLL90; `scoring_platform` @ DONUT_PLACE

## Checks and outputs

- `tools/quick_check.py` (~25-30 s, every edit) -> `out/<variant>/quick.json`
- `check_interference.py`, `tools/check_holes.py`, `tools/check_engagement.py` -> `out/<variant>/`; each run is logged in `out/<variant>/manifest.json` with the inputs hash
- `tools/fingerprint.py` -> regression guard against `tests/fingerprints/<variant>.json`
- release generators (export_fab, fea/run_fea, render/export_render) build the release variant (`params/variant.toml` release) into `fab/`, `fea/out/`, `render/`
- `docs/paper/make_paper.py` -> `docs/ARC_S2_Engineer_Arm.pdf`, the product summary (from the check results)

## Parts by variant

### Parts - variant FOURBAR (253 parts)

| Body | Part | Kind | Source / note | Mass g | Built at |
|---|---|---|---|---|---|
| GROUND | Base_Plate_AL5 | AL | custom: 5 mm 6061, waterjet + tap | 269.5 | [arm/base.py:71](arm/base.py#L71) body_ground |
| GROUND | Tower_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 68.8 | [arm/base.py:118](arm/base.py#L118) _tower |
| GROUND | Drive_Frame_L | PRINT | custom: PETG-CF print, flat back (prints face down, no supports), 3x M3 through holes | 78.8 | [arm/base.py:133](arm/base.py#L133) _geared_tower_side |
| GROUND | Spacer_DF_L0 | PRINT | custom: printed tube D10 x 12.0, M3 clearance | 0.6 | [arm/base.py:138](arm/base.py#L138) _geared_tower_side |
| GROUND | Spacer_DF_L1 | PRINT | custom: printed tube D10 x 12.0, M3 clearance | 0.6 | [arm/base.py:138](arm/base.py#L138) _geared_tower_side |
| GROUND | Spacer_DF_L2 | PRINT | custom: printed tube D10 x 12.0, M3 clearance | 0.6 | [arm/base.py:138](arm/base.py#L138) _geared_tower_side |
| GROUND | Pinion_m2_18T_J1 | PRINT | custom: PA12 / PETG-CF print, m2 18T, 4x M3 cbore | 4.6 | [arm/base.py:162](arm/base.py#L162) _geared_tower_side |
| GROUND | Tower_Bracket_L0 | PRINT | custom: PETG-CF print | 1.6 | [arm/base.py:86](arm/base.py#L86) body_ground |
| GROUND | Tower_Bracket_L1 | PRINT | custom: PETG-CF print | 1.6 | [arm/base.py:86](arm/base.py#L86) body_ground |
| GROUND | Tower_R_CF3 | CF | custom: 3 mm CF plate (DXF) | 64.3 | [arm/base.py:118](arm/base.py#L118) _tower |
| GROUND | Drive_Frame_R | PRINT | custom: PETG-CF print, flat back (prints face down, no supports), 3x M3 through holes | 78.8 | [arm/base.py:133](arm/base.py#L133) _geared_tower_side |
| GROUND | Spacer_DF_R0 | PRINT | custom: printed tube D10 x 12.0, M3 clearance | 0.6 | [arm/base.py:138](arm/base.py#L138) _geared_tower_side |
| GROUND | Spacer_DF_R1 | PRINT | custom: printed tube D10 x 12.0, M3 clearance | 0.6 | [arm/base.py:138](arm/base.py#L138) _geared_tower_side |
| GROUND | Spacer_DF_R2 | PRINT | custom: printed tube D10 x 12.0, M3 clearance | 0.6 | [arm/base.py:138](arm/base.py#L138) _geared_tower_side |
| GROUND | Pinion_m2_18T_J2 | PRINT | custom: PA12 / PETG-CF print, m2 18T, 4x M3 cbore | 4.6 | [arm/base.py:162](arm/base.py#L162) _geared_tower_side |
| GROUND | Tower_Bracket_R0 | PRINT | custom: PETG-CF print | 1.6 | [arm/base.py:86](arm/base.py#L86) body_ground |
| GROUND | Tower_Bracket_R1 | PRINT | custom: PETG-CF print | 1.6 | [arm/base.py:86](arm/base.py#L86) body_ground |
| GROUND | Spacer_G1 | AL | custom: D9/D5.2 x 6 alu | 0.7 | [arm/base.py:95](arm/base.py#L95) body_ground |
| GROUND | SHCS_M4x12_base (x4) | CAT | SHCS | 4.0 | [arm/base.py:74](arm/base.py#L74) body_ground |
| GROUND | BHCS_M3x30_frame_L (x6) | CAT | BHCS | 6.0 | [arm/base.py:141](arm/base.py#L141) _geared_tower_side |
| GROUND | Nyloc_M3_frame_L (x6) | CAT | NYLOC | 3.0 | [arm/base.py:143](arm/base.py#L143) _geared_tower_side |
| GROUND | Brg_6804_J (x2) | CAT | 6804ZZ | 38.0 | [arm/base.py:145](arm/base.py#L145) _geared_tower_side |
| GROUND | J1_Servo_STS (x2) | CAT | STS3215 | 120.0 | [arm/base.py:148](arm/base.py#L148) _geared_tower_side |
| GROUND | Servo_Horn_STS_J (x2) | CAT | HORN-25T | 6.0 | [arm/base.py:151](arm/base.py#L151) _geared_tower_side |
| GROUND | PAN_M2x12_J (x8) | CAT | PAN-M2x12 | 2.4 | [arm/core.py:325](arm/core.py#L325) sts_case_screws |
| GROUND | BHCS_M3x8_pinion_J (x8) | CAT | BHCS | 8.0 | [arm/base.py:165](arm/base.py#L165) _geared_tower_side |
| GROUND | BHCS_M3x12_bracket_L (x4) | CAT | BHCS | 4.0 | [arm/base.py:88](arm/base.py#L88) body_ground |
| GROUND | Nyloc_M3_bracket_L (x4) | CAT | NYLOC | 2.0 | [arm/base.py:90](arm/base.py#L90) body_ground |
| GROUND | BHCS_M3x8_bracketbase_L (x4) | CAT | BHCS | 4.0 | [arm/base.py:92](arm/base.py#L92) body_ground |
| GROUND | SB5x10_G1 | CAT | SB5 | 4.0 | [arm/base.py:96](arm/base.py#L96) body_ground |
| GROUND | Nyloc_M4_G1 | CAT | NYLOC | 0.5 | [arm/base.py:97](arm/base.py#L97) body_ground |
| GROUND | Cable_Clip_Base (x2) | CAT | CLIP | 2.0 | [arm/base.py:99](arm/base.py#L99) body_ground |
| UPPER | Upper_Arm_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 32.0 | [arm/upper_arm.py:27](arm/upper_arm.py#L27) body_upper |
| UPPER | Upper_Arm_R_CF3 | CF | custom: 3 mm CF plate (DXF) | 31.4 | [arm/upper_arm.py:27](arm/upper_arm.py#L27) body_upper |
| UPPER | J1_Output_Hub | AL | custom: 6061 turned + milled hex | 37.1 | [arm/base.py:189](arm/base.py#L189) motor_hub |
| UPPER | Drive_Gear_m2_54T_J1 | PRINT | custom: PA12 / PETG-CF print, m2 54T, 22.7 AF hex bore | 42.9 | [arm/base.py:234](arm/base.py#L234) drive_gear_parts |
| UPPER | Spacer_6804_J1 | AL | custom: 6061 inner-race retainer | 3.0 | [arm/base.py:239](arm/base.py#L239) drive_gear_parts |
| UPPER | UA_Standoff_D8_0 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 10.7 | [arm/upper_arm.py:37](arm/upper_arm.py#L37) body_upper |
| UPPER | UA_Standoff_D8_1 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 10.7 | [arm/upper_arm.py:37](arm/upper_arm.py#L37) body_upper |
| UPPER | Brg_6700_Elbow_UA_L | CAT | 6700ZZ | 2.0 | [arm/upper_arm.py:28](arm/upper_arm.py#L28) body_upper |
| UPPER | Brg_6700_Elbow_UA_R | CAT | 6700ZZ | 2.0 | [arm/upper_arm.py:29](arm/upper_arm.py#L29) body_upper |
| UPPER | Brg_6701_Shoulder_UA_R | CAT | 6701ZZ | 3.0 | [arm/upper_arm.py:30](arm/upper_arm.py#L30) body_upper |
| UPPER | SHCS_M4x8_hub_J1 | CAT | SHCS | 1.0 | [arm/base.py:240](arm/base.py#L240) drive_gear_parts |
| UPPER | BHCS_M3x6_UA_hub (x3) | CAT | BHCS | 3.0 | [arm/upper_arm.py:35](arm/upper_arm.py#L35) body_upper |
| UPPER | PClip_UA (x2) | CAT | PCLIP | 2.0 | [arm/upper_arm.py:41](arm/upper_arm.py#L41) body_upper |
| UPPER | BHCS_M3x8_UA_st_0L (x4) | CAT | BHCS | 4.0 | [arm/upper_arm.py:44](arm/upper_arm.py#L44) body_upper |
| CRANK | Crank_CF3 | CF | custom: 3 mm CF plate (DXF), D-bore on journal flat | 7.6 | [arm/upper_arm.py:56](arm/upper_arm.py#L56) body_crank |
| CRANK | J2_Output_Hub_Journal | AL | custom: 6061 turned + milled hex | 40.5 | [arm/base.py:189](arm/base.py#L189) motor_hub |
| CRANK | Drive_Gear_m2_54T_J2 | PRINT | custom: PA12 / PETG-CF print, m2 54T, 22.7 AF hex bore | 42.9 | [arm/base.py:234](arm/base.py#L234) drive_gear_parts |
| CRANK | Spacer_6804_J2 | AL | custom: 6061 inner-race retainer | 3.0 | [arm/base.py:239](arm/base.py#L239) drive_gear_parts |
| CRANK | Shim_A | SHIM | custom: 301 SS shim stock 1.5, laser cut | 0.4 | [arm/upper_arm.py:62](arm/upper_arm.py#L62) body_crank |
| CRANK | SHCS_M4x8_hub_J2 | CAT | SHCS | 1.0 | [arm/base.py:240](arm/base.py#L240) drive_gear_parts |
| CRANK | Washer_M4_crank | CAT | WASHER | 0.3 | [arm/upper_arm.py:59](arm/upper_arm.py#L59) body_crank |
| CRANK | SHCS_M4x8_crank | CAT | SHCS | 1.0 | [arm/upper_arm.py:60](arm/upper_arm.py#L60) body_crank |
| CRANK | SB5x8_A | CAT | SB5 | 4.0 | [arm/upper_arm.py:64](arm/upper_arm.py#L64) body_crank |
| CRANK | Nyloc_M4_A | CAT | NYLOC | 0.5 | [arm/upper_arm.py:65](arm/upper_arm.py#L65) body_crank |
| ROD_AB | Rod_AB_CF3 | CF | custom: 3 mm CF plate (DXF) | 17.3 | [arm/upper_arm.py:73](arm/upper_arm.py#L73) body_rod |
| ROD_AB | Brg_MR105_Rod_AB (x2) | CAT | MR105ZZ | 2.4 | [arm/upper_arm.py:75](arm/upper_arm.py#L75) body_rod |
| ROD1 | Rod_1_CF3 | CF | custom: 3 mm CF plate (DXF) | 17.3 | [arm/upper_arm.py:73](arm/upper_arm.py#L73) body_rod |
| ROD1 | Brg_MR105_Rod (x2) | CAT | MR105ZZ | 2.4 | [arm/upper_arm.py:75](arm/upper_arm.py#L75) body_rod |
| FOREARM | Forearm_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 37.8 | [arm/forearm.py:77](arm/forearm.py#L77) body_forearm |
| FOREARM | Forearm_R_CF3 | CF | custom: 3 mm CF plate (DXF) | 37.8 | [arm/forearm.py:77](arm/forearm.py#L77) body_forearm |
| FOREARM | Elbow_Shaft_D10x101 | STEEL | custom: cut from McMaster 6112K47 D10 h6 rod, ground e-clip grooves | 61.7 | [arm/forearm.py:83](arm/forearm.py#L83) body_forearm |
| FOREARM | FA_Standoff_D8_0 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 4.0 | [arm/forearm.py:92](arm/forearm.py#L92) body_forearm |
| FOREARM | FA_Standoff_D8_1 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 4.0 | [arm/forearm.py:92](arm/forearm.py#L92) body_forearm |
| FOREARM | Spacer_B | AL | custom: D9/D5.2 x 8 alu | 0.9 | [arm/forearm.py:97](arm/forearm.py#L97) body_forearm |
| FOREARM | Brg_6700_Wrist_FA_L | CAT | 6700ZZ | 2.0 | [arm/forearm.py:78](arm/forearm.py#L78) body_forearm |
| FOREARM | Brg_6700_Wrist_FA_R | CAT | 6700ZZ | 2.0 | [arm/forearm.py:79](arm/forearm.py#L79) body_forearm |
| FOREARM | Elbow_Clamp_Collar_L (x2) | CAT | COLLAR10 | 50.0 | [arm/forearm.py:89](arm/forearm.py#L89) body_forearm |
| FOREARM | Eclip_D10_elbow_L (x2) | CAT | ECLIP | 0.6 | [arm/forearm.py:90](arm/forearm.py#L90) body_forearm |
| FOREARM | BHCS_M3x6_FA_st_0L (x4) | CAT | BHCS | 4.0 | [arm/forearm.py:94](arm/forearm.py#L94) body_forearm |
| FOREARM | SB5x12_B | CAT | SB5 | 4.0 | [arm/forearm.py:98](arm/forearm.py#L98) body_forearm |
| FOREARM | Nyloc_M4_B | CAT | NYLOC | 0.5 | [arm/forearm.py:99](arm/forearm.py#L99) body_forearm |
| ROCKER | Level_Rocker_CF3 | CF | custom: 3 mm CF plate (DXF), hex af19 | 16.0 | [arm/forearm.py:112](arm/forearm.py#L112) body_rocker |
| ROCKER | Level_Hub_Elbow | AL | custom: 6061 turned hub, hex key af19, 6700 seat | 3.6 | [arm/forearm.py:31](arm/forearm.py#L31) level_hub |
| ROCKER | Washer_Ev2_head | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:41](arm/forearm.py#L41) v2_pin |
| ROCKER | Washer_PTFE_Ev2 | PTFE | custom: PTFE sheet 1.0, laser cut | 0.1 | [arm/forearm.py:43](arm/forearm.py#L43) v2_pin |
| ROCKER | Sleeve_E_outer | AL | custom: D13/D10 sleeve | 0.7 | [arm/forearm.py:115](arm/forearm.py#L115) body_rocker |
| ROCKER | Washer_PTFE_E | PTFE | custom: PTFE rod D13, turned thrust sleeve | 0.7 | [arm/forearm.py:117](arm/forearm.py#L117) body_rocker |
| ROCKER | Shim_Ev1 | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:118](arm/forearm.py#L118) body_rocker |
| ROCKER | Level_Hub_Elbow_Brg_6700 | CAT | 6700ZZ | 2.0 | [arm/forearm.py:32](arm/forearm.py#L32) level_hub |
| ROCKER | SB5x8_Ev2 | CAT | SB5 | 4.0 | [arm/forearm.py:49](arm/forearm.py#L49) v2_pin |
| ROCKER | Nyloc_M4_Ev2 | CAT | NYLOC | 0.5 | [arm/forearm.py:50](arm/forearm.py#L50) v2_pin |
| ROCKER | SB5x4_Ev1 | CAT | SB5 | 4.0 | [arm/forearm.py:120](arm/forearm.py#L120) body_rocker |
| ROCKER | Nyloc_M4_Ev1 | CAT | NYLOC | 0.5 | [arm/forearm.py:121](arm/forearm.py#L121) body_rocker |
| ROD2 | Rod_2_CF4 | CF | custom: 4 mm CF plate (DXF) | 33.1 | [arm/forearm.py:62](arm/forearm.py#L62) body_rod2 |
| ROD2 | Brg_MR105_Rod (x2) | CAT | MR105ZZ | 2.4 | [arm/forearm.py:64](arm/forearm.py#L64) body_rod2 |
| LEVEL | Wrist_Level_Member_CF3 | CF | custom: 3 mm CF plate (DXF), hex af19 | 13.3 | [arm/wrist.py:55](arm/wrist.py#L55) body_level |
| LEVEL | Level_Hub_Wrist | AL | custom: 6061 turned hub, hex key af19, 6700 seat | 3.6 | [arm/forearm.py:31](arm/forearm.py#L31) level_hub |
| LEVEL | Washer_Dv2_head | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:41](arm/forearm.py#L41) v2_pin |
| LEVEL | Washer_PTFE_Dv2 | PTFE | custom: PTFE sheet 1.0, laser cut | 0.1 | [arm/forearm.py:43](arm/forearm.py#L43) v2_pin |
| LEVEL | Wrist_Servo_Cradle | PRINT | custom: PETG-CF print, 4x M3 heat-set inserts | 17.5 | [arm/wrist.py:62](arm/wrist.py#L62) body_level |
| LEVEL | Level_Hub_Wrist_Brg_6700 | CAT | 6700ZZ | 2.0 | [arm/forearm.py:32](arm/forearm.py#L32) level_hub |
| LEVEL | SB5x8_Dv2 | CAT | SB5 | 4.0 | [arm/forearm.py:49](arm/forearm.py#L49) v2_pin |
| LEVEL | Nyloc_M4_Dv2 | CAT | NYLOC | 0.5 | [arm/forearm.py:50](arm/forearm.py#L50) v2_pin |
| LEVEL | J3_Wrist_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/wrist.py:59](arm/wrist.py#L59) body_level |
| LEVEL | PAN_M2x12_J (x4) | CAT | PAN-M2x12 | 1.2 | [arm/core.py:325](arm/core.py#L325) sts_case_screws |
| LEVEL | Insert_M3_j3cradle (x4) | CAT | INSERT | 1.2 | [arm/wrist.py:67](arm/wrist.py#L67) body_level |
| LEVEL | CSK_M3x6_level (x4) | CAT | CSK | 4.0 | [arm/wrist.py:69](arm/wrist.py#L69) body_level |
| GRIPPER | Wrist_Shaft_D10x70 | STEEL | custom: cut from McMaster 6112K47 D10 h6 rod, D6x4 ground step, D-flats, e-clip groove | 41.0 | [arm/wrist.py:147](arm/wrist.py#L147) body_gripper |
| GRIPPER | Wrist_Shaft_Coupler | AL | custom: 6061, D6 D-bore on the shaft step, 4x M3 clearance (horn) | 2.1 | [arm/wrist.py:156](arm/wrist.py#L156) body_gripper |
| GRIPPER | Clevis_L_CF3 | CF | custom: 3 mm CF plate (DXF), D-bore, 4x csk | 18.0 | [arm/wrist.py:171](arm/wrist.py#L171) body_gripper |
| GRIPPER | Clevis_R_CF3 | CF | custom: 3 mm CF plate (DXF), plain D10.15 bore | 18.1 | [arm/wrist.py:171](arm/wrist.py#L171) body_gripper |
| GRIPPER | Roll_Housing | PRINT | custom: PETG-CF print, M3 inserts | 28.6 | [arm/wrist.py:208](arm/wrist.py#L208) body_gripper |
| GRIPPER | Eclip_D10_wrist | CAT | ECLIP | 0.3 | [arm/wrist.py:149](arm/wrist.py#L149) body_gripper |
| GRIPPER | Servo_Horn_25T_pitch | CAT | HORN-25T | 3.0 | [arm/wrist.py:150](arm/wrist.py#L150) body_gripper |
| GRIPPER | BHCS_M3x5_horn (x4) | CAT | BHCS | 4.0 | [arm/wrist.py:159](arm/wrist.py#L159) body_gripper |
| GRIPPER | CSK_M3x6_clevis_L (x4) | CAT | CSK | 4.0 | [arm/wrist.py:175](arm/wrist.py#L175) body_gripper |
| GRIPPER | Insert_M3_clevis_L (x8) | CAT | INSERT | 2.4 | [arm/wrist.py:179](arm/wrist.py#L179) body_gripper |
| GRIPPER | BHCS_M3x6_clevis_R (x4) | CAT | BHCS | 4.0 | [arm/wrist.py:177](arm/wrist.py#L177) body_gripper |
| GRIPPER | J4_Roll_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/wrist.py:211](arm/wrist.py#L211) body_gripper |
| GRIPPER | PAN_M2x12_J (x4) | CAT | PAN-M2x12 | 1.2 | [arm/wrist.py:214](arm/wrist.py#L214) body_gripper |
| GRIPPER | Brg_Roll_6704 | CAT | 6704ZZ | 6.0 | [arm/wrist.py:219](arm/wrist.py#L219) body_gripper |
| HEAD | Roll_Hub | AL | custom: 6061 turned, D20 journal in 6704 | 17.3 | [arm/wrist.py:126](arm/wrist.py#L126) roll_hub_parts |
| HEAD | Gripper_Palm | PRINT | custom: PETG-CF print (concept) | 61.6 | [arm/grippers/fourbar.py:169](arm/grippers/fourbar.py#L169) body_fb_palm |
| HEAD | Servo_Horn_25T_roll | CAT | HORN-25T | 3.0 | [arm/wrist.py:112](arm/wrist.py#L112) roll_hub_parts |
| HEAD | SET_M3x5_rollhorn (x4) | CAT | SET | 1.2 | [arm/wrist.py:130](arm/wrist.py#L130) roll_hub_parts |
| HEAD | BHCS_M3x10_rollhub (x5) | CAT | BHCS | 5.0 | [arm/wrist.py:99](arm/wrist.py#L99) _xscrew |
| HEAD | Grip_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/grippers/fourbar.py:87](arm/grippers/fourbar.py#L87) body_fb_palm |
| HEAD | PAN_M2x12_grip (x4) | CAT | PAN-M2x12 | 1.2 | [arm/grippers/fourbar.py:166](arm/grippers/fourbar.py#L166) body_fb_palm |
| HEAD | Pin_D4x14_ground_LI (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:179](arm/grippers/fourbar.py#L179) body_fb_palm |
| HEAD | Pin_D4x30_ground_RD | CAT | PIN-D4x30 | 3.0 | [arm/grippers/fourbar.py:179](arm/grippers/fourbar.py#L179) body_fb_palm |
| HEAD | Pin_D4x8_ground_bot_LD (x4) | CAT | PIN-D4x8 | 3.2 | [arm/grippers/fourbar.py:183](arm/grippers/fourbar.py#L183) body_fb_palm |
| HEAD | Torsion_Spring_Open | CAT | 9271K56 | 3.5 | [arm/grippers/fourbar.py:186](arm/grippers/fourbar.py#L186) body_fb_palm |
| JAW_L | Jaw_Block_L | PRINT | custom: PETG-CF print (concept) | 52.4 | [arm/grippers/fourbar.py:393](arm/grippers/fourbar.py#L393) body_fb_jaw |
| JAW_L | Grip_Rubber_L | RUBBER | custom: 1.6 mm solid neoprene sheet (40-60A), bonded (transfer tape or CA) on the jaw bloc | 4.8 | [arm/grippers/fourbar.py:398](arm/grippers/fourbar.py#L398) body_fb_jaw |
| JAW_L | Pin_D4x14_coupler_L (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:404](arm/grippers/fourbar.py#L404) body_fb_jaw |
| JAW_L | Pin_D4x14_coupler_bot_L (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:407](arm/grippers/fourbar.py#L407) body_fb_jaw |
| JAW_R | Jaw_Block_R | PRINT | custom: PETG-CF print (concept) | 52.4 | [arm/grippers/fourbar.py:393](arm/grippers/fourbar.py#L393) body_fb_jaw |
| JAW_R | Grip_Rubber_R | RUBBER | custom: 1.6 mm solid neoprene sheet (40-60A), bonded (transfer tape or CA) on the jaw bloc | 4.8 | [arm/grippers/fourbar.py:398](arm/grippers/fourbar.py#L398) body_fb_jaw |
| JAW_R | Pin_D4x14_coupler_R (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:404](arm/grippers/fourbar.py#L404) body_fb_jaw |
| JAW_R | Pin_D4x14_coupler_bot_R (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:407](arm/grippers/fourbar.py#L407) body_fb_jaw |
| LK_LD | Link_LD_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.6 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Link_LD_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Link_LD_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Sector_m1_77T_L | PRINT | custom: POM/PA12 sector gear m1 77T, 5 thick (concept) | 3.4 | [arm/grippers/fourbar.py:232](arm/grippers/fourbar.py#L232) body_fb_link |
| LK_LD | CSK_M3x6_grip_horn (x2) | CAT | CSK | 2.0 | [arm/grippers/fourbar.py:212](arm/grippers/fourbar.py#L212) body_fb_link |
| LK_LD | Washer_LD | CAT | WASHER-D4 | 0.3 | [arm/grippers/fourbar.py:235](arm/grippers/fourbar.py#L235) body_fb_link |
| LK_LD | Servo_Horn_STS_disc | CAT | HORN-25T | 3.0 | [arm/grippers/fourbar.py:244](arm/grippers/fourbar.py#L244) body_fb_link |
| LK_LD | BHCS_M3x6_grip_spline | CAT | BHCS | 1.0 | [arm/grippers/fourbar.py:245](arm/grippers/fourbar.py#L245) body_fb_link |
| LK_LD | Pin_D4x17_ground_LD | CAT | PIN-D4x17 | 1.7 | [arm/grippers/fourbar.py:248](arm/grippers/fourbar.py#L248) body_fb_link |
| LK_LI | Link_LI_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LI | Link_LI_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LI | Link_LI_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Sector_m1_77T_R | PRINT | custom: POM/PA12 sector gear m1 77T, 5 thick (concept) | 3.4 | [arm/grippers/fourbar.py:232](arm/grippers/fourbar.py#L232) body_fb_link |
| LK_RD | Washer_RD | CAT | WASHER-D4 | 0.3 | [arm/grippers/fourbar.py:235](arm/grippers/fourbar.py#L235) body_fb_link |
| LK_RI | Link_RI_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RI | Link_RI_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RI | Link_RI_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |

### Parts - variant FOURBAR_CYCLOIDAL_PRINTED (394 parts)

| Body | Part | Kind | Source / note | Mass g | Built at |
|---|---|---|---|---|---|
| GROUND | Base_Plate | PRINT | custom: PETG print, 5 mm, 6x M3 heat-set inserts | 74.4 | [arm/base.py:191](arm/base.py#L191) body_ground |
| GROUND | Shoulder_Frame_L | PRINT | custom: PETG print, stands on the base plate (wall + foot); 6 M3 heat-set inserts for the  | 98.2 | [arm/cycloid.py:165](arm/cycloid.py#L165) cyc_frame |
| GROUND | Cycloid_Housing_J1 | PRINT | custom: PETG print, flange down: 6804 seat, 31 pin grooves, 6 M3 heat-set inserts | 108.7 | [arm/cycloid.py:273](arm/cycloid.py#L273) cyc_tower_side |
| GROUND | Motor_Can_J1 | PRINT | custom: PETG print, end plate down; vent slots | 32.7 | [arm/cycloid.py:287](arm/cycloid.py#L287) cyc_tower_side |
| GROUND | Encoder_Cap_J1 | PRINT | custom: PETG print, floor down | 7.1 | [arm/cycloid.py:305](arm/cycloid.py#L305) cyc_tower_side |
| GROUND | Shoulder_Frame_R | PRINT | custom: PETG print, stands on the base plate (wall + foot); 6 M3 heat-set inserts for the  | 94.5 | [arm/cycloid.py:165](arm/cycloid.py#L165) cyc_frame |
| GROUND | Cycloid_Housing_J2 | PRINT | custom: PETG print, flange down: 6804 seat, 31 pin grooves, 6 M3 heat-set inserts | 108.7 | [arm/cycloid.py:273](arm/cycloid.py#L273) cyc_tower_side |
| GROUND | Motor_Can_J2 | PRINT | custom: PETG print, end plate down; vent slots | 32.7 | [arm/cycloid.py:287](arm/cycloid.py#L287) cyc_tower_side |
| GROUND | Encoder_Cap_J2 | PRINT | custom: PETG print, floor down | 7.1 | [arm/cycloid.py:305](arm/cycloid.py#L305) cyc_tower_side |
| GROUND | Spacer_G1 | AL | custom: D9/D5.2 x 6 alu | 0.7 | [arm/base.py:222](arm/base.py#L222) body_ground |
| GROUND | SHCS_M4x12_base (x4) | CAT | SHCS | 4.0 | [arm/base.py:200](arm/base.py#L200) body_ground |
| GROUND | BHCS_M3x12_foot_L (x6) | CAT | BHCS | 6.0 | [arm/cycloid.py:116](arm/cycloid.py#L116) frame_foot_fasteners |
| GROUND | Insert_M3_base_L (x6) | CAT | INSERT | 1.8 | [arm/cycloid.py:118](arm/cycloid.py#L118) frame_foot_fasteners |
| GROUND | Brg_6804_J (x2) | CAT | 6804ZZ | 38.0 | [arm/cycloid.py:276](arm/cycloid.py#L276) cyc_tower_side |
| GROUND | Pin_D4x14_ring_J (x62) | CAT | DOWEL | 62.0 | [arm/cycloid.py:278](arm/cycloid.py#L278) cyc_tower_side |
| GROUND | BHCS_M3x8_housing_J (x12) | CAT | BHCS | 12.0 | [arm/cycloid.py:283](arm/cycloid.py#L283) cyc_tower_side |
| GROUND | Insert_M3_wall_J (x12) | CAT | INSERT | 3.6 | [arm/cycloid.py:284](arm/cycloid.py#L284) cyc_tower_side |
| GROUND | BHCS_M3x10_can_J (x12) | CAT | BHCS | 12.0 | [arm/cycloid.py:291](arm/cycloid.py#L291) cyc_tower_side |
| GROUND | Insert_M3_housing_J (x12) | CAT | INSERT | 3.6 | [arm/cycloid.py:292](arm/cycloid.py#L292) cyc_tower_side |
| GROUND | J1_Motor_5010_stator (x2) | CAT | BLDC-5010-360KV | 110.0 | [arm/cycloid.py:295](arm/cycloid.py#L295) cyc_tower_side |
| GROUND | BHCS_M3x8_motor_J (x8) | CAT | BHCS | 8.0 | [arm/cycloid.py:299](arm/cycloid.py#L299) cyc_tower_side |
| GROUND | Encoder_Board_J (x2) | CAT | ENC-MAG | 4.0 | [arm/cycloid.py:303](arm/cycloid.py#L303) cyc_tower_side |
| GROUND | BHCS_M3x6_cap_J (x6) | CAT | BHCS | 6.0 | [arm/cycloid.py:308](arm/cycloid.py#L308) cyc_tower_side |
| GROUND | Insert_M3_can_J (x6) | CAT | INSERT | 1.8 | [arm/cycloid.py:309](arm/cycloid.py#L309) cyc_tower_side |
| GROUND | SB5x10_G1 | CAT | SB5 | 4.0 | [arm/base.py:223](arm/base.py#L223) body_ground |
| GROUND | Nyloc_M4_G1 | CAT | NYLOC | 0.5 | [arm/base.py:224](arm/base.py#L224) body_ground |
| GROUND | Cable_Clip_Base (x2) | CAT | CLIP | 2.0 | [arm/base.py:226](arm/base.py#L226) body_ground |
| UPPER | Upper_Arm_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 31.7 | [arm/upper_arm.py:31](arm/upper_arm.py#L31) body_upper |
| UPPER | Upper_Arm_R_CF3 | CF | custom: 3 mm CF plate (DXF) | 31.4 | [arm/upper_arm.py:31](arm/upper_arm.py#L31) body_upper |
| UPPER | J1_Output_Hub | PRINT | custom: PETG print, 17 AF hex for the cycloid carrier, 14 AF hex pilot in UA-L; prints hex | 8.1 | [arm/cycloid.py:330](arm/cycloid.py#L330) cyc_hub |
| UPPER | Cycloid_Carrier_J1 | PRINT | custom: PETG print, boss down: 17.2 AF hex bore, 6 pressed D4 pins, 6701 seat | 15.7 | [arm/cycloid.py:347](arm/cycloid.py#L347) cyc_output_parts |
| UPPER | Pin_Ring_J1 | PRINT | custom: PETG print, flat: ties the 6 output pin ends | 1.9 | [arm/cycloid.py:359](arm/cycloid.py#L359) cyc_output_parts |
| UPPER | UA_Standoff_D8_0 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 10.7 | [arm/upper_arm.py:46](arm/upper_arm.py#L46) body_upper |
| UPPER | UA_Standoff_D8_1 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 10.7 | [arm/upper_arm.py:46](arm/upper_arm.py#L46) body_upper |
| UPPER | Brg_6700_Elbow_UA_L | CAT | 6700ZZ | 2.0 | [arm/upper_arm.py:32](arm/upper_arm.py#L32) body_upper |
| UPPER | Brg_6700_Elbow_UA_R | CAT | 6700ZZ | 2.0 | [arm/upper_arm.py:33](arm/upper_arm.py#L33) body_upper |
| UPPER | Brg_6701_Shoulder_UA_R | CAT | 6701ZZ | 3.0 | [arm/upper_arm.py:34](arm/upper_arm.py#L34) body_upper |
| UPPER | Pin_D4x20_out_J (x6) | CAT | DOWEL | 6.0 | [arm/cycloid.py:351](arm/cycloid.py#L351) cyc_output_parts |
| UPPER | BHCS_M4x8_hub_J1 | CAT | BHCS | 1.0 | [arm/cycloid.py:360](arm/cycloid.py#L360) cyc_output_parts |
| UPPER | Brg_6701_ecc_J1 | CAT | 6701ZZ | 3.0 | [arm/cycloid.py:362](arm/cycloid.py#L362) cyc_output_parts |
| UPPER | Washer_M4_crankL | CAT | WASHER | 0.3 | [arm/upper_arm.py:39](arm/upper_arm.py#L39) body_upper |
| UPPER | SHCS_M4x8_crankL | CAT | SHCS | 1.0 | [arm/upper_arm.py:40](arm/upper_arm.py#L40) body_upper |
| UPPER | BHCS_M3x6_UA_hub (x3) | CAT | BHCS | 3.0 | [arm/upper_arm.py:44](arm/upper_arm.py#L44) body_upper |
| UPPER | PClip_UA (x2) | CAT | PCLIP | 2.0 | [arm/upper_arm.py:50](arm/upper_arm.py#L50) body_upper |
| UPPER | BHCS_M3x8_UA_st_0L (x4) | CAT | BHCS | 4.0 | [arm/upper_arm.py:53](arm/upper_arm.py#L53) body_upper |
| CRANK | Crank_R | PRINT | custom: PETG print, 4 mm, 10 AF hex on the J2 hub | 5.5 | [arm/upper_arm.py:86](arm/upper_arm.py#L86) _printed_crank |
| CRANK | Crank_L | PRINT | custom: PETG print, 4 mm, 6701 on the J1 hub, driven through the A bolt | 4.2 | [arm/upper_arm.py:86](arm/upper_arm.py#L86) _printed_crank |
| CRANK | J2_Output_Hub_Journal | PRINT | custom: PETG print, 17 AF hex for the cycloid carrier, 10 AF hex drives crank R; prints he | 7.9 | [arm/cycloid.py:330](arm/cycloid.py#L330) cyc_hub |
| CRANK | Cycloid_Carrier_J2 | PRINT | custom: PETG print, boss down: 17.2 AF hex bore, 6 pressed D4 pins, 6701 seat | 15.7 | [arm/cycloid.py:347](arm/cycloid.py#L347) cyc_output_parts |
| CRANK | Pin_Ring_J2 | PRINT | custom: PETG print, flat: ties the 6 output pin ends | 1.9 | [arm/cycloid.py:359](arm/cycloid.py#L359) cyc_output_parts |
| CRANK | Tube_A | PRINT | custom: PETG print, D8/D5.2 x 55 | 1.2 | [arm/upper_arm.py:108](arm/upper_arm.py#L108) body_crank |
| CRANK | Pin_D4x20_out_J (x6) | CAT | DOWEL | 6.0 | [arm/cycloid.py:351](arm/cycloid.py#L351) cyc_output_parts |
| CRANK | BHCS_M4x8_hub_J2 | CAT | BHCS | 1.0 | [arm/cycloid.py:360](arm/cycloid.py#L360) cyc_output_parts |
| CRANK | Brg_6701_ecc_J2 | CAT | 6701ZZ | 3.0 | [arm/cycloid.py:362](arm/cycloid.py#L362) cyc_output_parts |
| CRANK | Brg_6701_Crank_L | CAT | 6701ZZ | 3.0 | [arm/upper_arm.py:99](arm/upper_arm.py#L99) body_crank |
| CRANK | Washer_M4_crank | CAT | WASHER | 0.3 | [arm/upper_arm.py:101](arm/upper_arm.py#L101) body_crank |
| CRANK | SHCS_M4x8_crank | CAT | SHCS | 1.0 | [arm/upper_arm.py:102](arm/upper_arm.py#L102) body_crank |
| CRANK | BHCS_M5x80_A | CAT | BHCS | 1.0 | [arm/upper_arm.py:110](arm/upper_arm.py#L110) body_crank |
| CRANK | Nyloc_M5_A | CAT | NYLOC | 0.5 | [arm/upper_arm.py:112](arm/upper_arm.py#L112) body_crank |
| ROD_AB | Rod_AB_CF3 | CF | custom: 3 mm CF plate (DXF) | 17.3 | [arm/upper_arm.py:134](arm/upper_arm.py#L134) body_rod |
| ROD_AB | Rod_AB_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 17.3 | [arm/upper_arm.py:134](arm/upper_arm.py#L134) body_rod |
| ROD_AB | Brg_MR105_Rod_AB (x4) | CAT | MR105ZZ | 4.8 | [arm/upper_arm.py:136](arm/upper_arm.py#L136) body_rod |
| ROD1 | Rod_1_CF3 | CF | custom: 3 mm CF plate (DXF) | 17.3 | [arm/upper_arm.py:134](arm/upper_arm.py#L134) body_rod |
| ROD1 | Brg_MR105_Rod (x2) | CAT | MR105ZZ | 2.4 | [arm/upper_arm.py:136](arm/upper_arm.py#L136) body_rod |
| FOREARM | Forearm_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 38.3 | [arm/forearm.py:87](arm/forearm.py#L87) body_forearm |
| FOREARM | Forearm_R_CF3 | CF | custom: 3 mm CF plate (DXF) | 38.3 | [arm/forearm.py:87](arm/forearm.py#L87) body_forearm |
| FOREARM | Elbow_Shaft_D10x101 | STEEL | custom: cut from McMaster 6112K47 D10 h6 rod, ground e-clip grooves | 61.7 | [arm/forearm.py:93](arm/forearm.py#L93) body_forearm |
| FOREARM | FA_Standoff_D8_0 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 4.0 | [arm/forearm.py:102](arm/forearm.py#L102) body_forearm |
| FOREARM | FA_Standoff_D8_1 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 4.0 | [arm/forearm.py:102](arm/forearm.py#L102) body_forearm |
| FOREARM | Tube_B | PRINT | custom: PETG print, D8/D5.2 x 33 | 0.7 | [arm/forearm.py:114](arm/forearm.py#L114) body_forearm |
| FOREARM | Brg_6700_Wrist_FA_L | CAT | 6700ZZ | 2.0 | [arm/forearm.py:88](arm/forearm.py#L88) body_forearm |
| FOREARM | Brg_6700_Wrist_FA_R | CAT | 6700ZZ | 2.0 | [arm/forearm.py:89](arm/forearm.py#L89) body_forearm |
| FOREARM | Elbow_Clamp_Collar_L (x2) | CAT | COLLAR10 | 50.0 | [arm/forearm.py:99](arm/forearm.py#L99) body_forearm |
| FOREARM | Eclip_D10_elbow_L (x2) | CAT | ECLIP | 0.6 | [arm/forearm.py:100](arm/forearm.py#L100) body_forearm |
| FOREARM | BHCS_M3x6_FA_st_0L (x4) | CAT | BHCS | 4.0 | [arm/forearm.py:104](arm/forearm.py#L104) body_forearm |
| FOREARM | BHCS_M5x70_B | CAT | BHCS | 1.0 | [arm/forearm.py:116](arm/forearm.py#L116) body_forearm |
| FOREARM | Nyloc_M5_B | CAT | NYLOC | 0.5 | [arm/forearm.py:117](arm/forearm.py#L117) body_forearm |
| ROCKER | Level_Rocker_CF3 | CF | custom: 3 mm CF plate (DXF), hex af19 | 16.0 | [arm/forearm.py:135](arm/forearm.py#L135) body_rocker |
| ROCKER | Level_Hub_Elbow | AL | custom: 6061 turned hub, hex key af19, 6700 seat | 3.6 | [arm/forearm.py:31](arm/forearm.py#L31) level_hub |
| ROCKER | Washer_Ev2_head | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:41](arm/forearm.py#L41) v2_pin |
| ROCKER | Washer_PTFE_Ev2 | PTFE | custom: PTFE sheet 1.0, laser cut | 0.1 | [arm/forearm.py:43](arm/forearm.py#L43) v2_pin |
| ROCKER | Sleeve_E_outer | AL | custom: D13/D10 x 4 sleeve | 0.6 | [arm/forearm.py:139](arm/forearm.py#L139) body_rocker |
| ROCKER | Washer_PTFE_E | PTFE | custom: PTFE rod D13, turned thrust sleeve | 0.7 | [arm/forearm.py:141](arm/forearm.py#L141) body_rocker |
| ROCKER | Shim_Ev1 | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:142](arm/forearm.py#L142) body_rocker |
| ROCKER | Level_Hub_Elbow_Brg_6700 | CAT | 6700ZZ | 2.0 | [arm/forearm.py:32](arm/forearm.py#L32) level_hub |
| ROCKER | SB5x8_Ev2 | CAT | SB5 | 4.0 | [arm/forearm.py:49](arm/forearm.py#L49) v2_pin |
| ROCKER | Nyloc_M4_Ev2 | CAT | NYLOC | 0.5 | [arm/forearm.py:50](arm/forearm.py#L50) v2_pin |
| ROCKER | SB5x4_Ev1 | CAT | SB5 | 4.0 | [arm/forearm.py:144](arm/forearm.py#L144) body_rocker |
| ROCKER | Nyloc_M4_Ev1 | CAT | NYLOC | 0.5 | [arm/forearm.py:145](arm/forearm.py#L145) body_rocker |
| ROD2 | Rod_2_CF4 | CF | custom: 4 mm CF plate (DXF) | 33.1 | [arm/forearm.py:62](arm/forearm.py#L62) body_rod2 |
| ROD2 | Brg_MR105_Rod (x2) | CAT | MR105ZZ | 2.4 | [arm/forearm.py:64](arm/forearm.py#L64) body_rod2 |
| LEVEL | Wrist_Level_Member_CF3 | CF | custom: 3 mm CF plate (DXF), hex af19 | 13.3 | [arm/wrist.py:55](arm/wrist.py#L55) body_level |
| LEVEL | Level_Hub_Wrist | AL | custom: 6061 turned hub, hex key af19, 6700 seat | 3.6 | [arm/forearm.py:31](arm/forearm.py#L31) level_hub |
| LEVEL | Washer_Dv2_head | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:41](arm/forearm.py#L41) v2_pin |
| LEVEL | Washer_PTFE_Dv2 | PTFE | custom: PTFE sheet 1.0, laser cut | 0.1 | [arm/forearm.py:43](arm/forearm.py#L43) v2_pin |
| LEVEL | Wrist_Servo_Cradle | PRINT | custom: PETG-CF print, 4x M3 heat-set inserts | 17.6 | [arm/wrist.py:62](arm/wrist.py#L62) body_level |
| LEVEL | Level_Hub_Wrist_Brg_6700 | CAT | 6700ZZ | 2.0 | [arm/forearm.py:32](arm/forearm.py#L32) level_hub |
| LEVEL | SB5x8_Dv2 | CAT | SB5 | 4.0 | [arm/forearm.py:49](arm/forearm.py#L49) v2_pin |
| LEVEL | Nyloc_M4_Dv2 | CAT | NYLOC | 0.5 | [arm/forearm.py:50](arm/forearm.py#L50) v2_pin |
| LEVEL | J3_Wrist_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/wrist.py:59](arm/wrist.py#L59) body_level |
| LEVEL | PAN_M2x12_J (x4) | CAT | PAN-M2x12 | 1.2 | [arm/core.py:460](arm/core.py#L460) sts_case_screws |
| LEVEL | Insert_M3_j3cradle (x4) | CAT | INSERT | 1.2 | [arm/wrist.py:67](arm/wrist.py#L67) body_level |
| LEVEL | CSK_M3x6_level (x4) | CAT | CSK | 4.0 | [arm/wrist.py:69](arm/wrist.py#L69) body_level |
| GRIPPER | Wrist_Shaft_D10x71 | STEEL | custom: cut from McMaster 6112K47 D10 h6 rod, D6x4 ground step, D-flats, e-clip groove | 40.7 | [arm/wrist.py:154](arm/wrist.py#L154) body_gripper |
| GRIPPER | Wrist_Shaft_Coupler | AL | custom: 6061, D6 D-bore on the shaft step, 4x M3 clearance (horn) | 2.1 | [arm/wrist.py:164](arm/wrist.py#L164) body_gripper |
| GRIPPER | Clevis_L_CF3 | CF | custom: 3 mm CF plate (DXF), D-bore, 4x csk | 18.1 | [arm/wrist.py:179](arm/wrist.py#L179) body_gripper |
| GRIPPER | Clevis_R_CF3 | CF | custom: 3 mm CF plate (DXF), plain D10.15 bore | 18.1 | [arm/wrist.py:179](arm/wrist.py#L179) body_gripper |
| GRIPPER | Roll_Housing | PRINT | custom: PETG-CF print, M3 inserts | 27.5 | [arm/wrist.py:221](arm/wrist.py#L221) body_gripper |
| GRIPPER | Eclip_D10_wrist | CAT | ECLIP | 0.3 | [arm/wrist.py:156](arm/wrist.py#L156) body_gripper |
| GRIPPER | Servo_Horn_25T_pitch | CAT | HORN-25T | 3.0 | [arm/wrist.py:157](arm/wrist.py#L157) body_gripper |
| GRIPPER | BHCS_M3x5_horn (x4) | CAT | BHCS | 4.0 | [arm/wrist.py:167](arm/wrist.py#L167) body_gripper |
| GRIPPER | CSK_M3x6_clevis_L (x4) | CAT | CSK | 4.0 | [arm/wrist.py:183](arm/wrist.py#L183) body_gripper |
| GRIPPER | Insert_M3_clevis_L (x8) | CAT | INSERT | 2.4 | [arm/wrist.py:187](arm/wrist.py#L187) body_gripper |
| GRIPPER | BHCS_M3x6_clevis_R (x4) | CAT | BHCS | 4.0 | [arm/wrist.py:185](arm/wrist.py#L185) body_gripper |
| GRIPPER | J4_Roll_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/wrist.py:224](arm/wrist.py#L224) body_gripper |
| GRIPPER | PAN_M2x12_J (x4) | CAT | PAN-M2x12 | 1.2 | [arm/wrist.py:227](arm/wrist.py#L227) body_gripper |
| GRIPPER | Brg_Roll_6704 | CAT | 6704ZZ | 6.0 | [arm/wrist.py:232](arm/wrist.py#L232) body_gripper |
| J1_DISC_A | Cycloid_Disc_A_J1 | PRINT | custom: PETG / nylon print, flat: 30 lobes, 6 output holes | 10.0 | [arm/cycloid.py:386](arm/cycloid.py#L386) f |
| J1_DISC_A | Brg_6704_discA_J1 | CAT | 6704ZZ | 6.0 | [arm/cycloid.py:388](arm/cycloid.py#L388) f |
| J1_DISC_B | Cycloid_Disc_B_J1 | PRINT | custom: PETG / nylon print, flat: 30 lobes, 6 output holes | 10.8 | [arm/cycloid.py:386](arm/cycloid.py#L386) f |
| J1_DISC_B | Brg_6702_discB_J1 | CAT | 6702ZZ | 3.5 | [arm/cycloid.py:388](arm/cycloid.py#L388) f |
| J1_INPUT | Cycloid_Eccentric_J1 | PRINT | custom: PETG print, flange down: D15 and D20 journals 1 off axis, 180 deg apart | 4.3 | [arm/cycloid.py:423](arm/cycloid.py#L423) f |
| J1_INPUT | Motor_Coupler_J1 | PRINT | custom: PETG print, flat: 4x M3 to the bell, 3 drive dogs | 2.7 | [arm/cycloid.py:426](arm/cycloid.py#L426) f |
| J1_INPUT | Magnet_Holder_J1 | PRINT | custom: PETG print, press on the shaft tail | 0.2 | [arm/cycloid.py:428](arm/cycloid.py#L428) f |
| J1_INPUT | J1_Motor_5010_rotor | CAT | BLDC-5010-360KV | 45.0 | [arm/cycloid.py:427](arm/cycloid.py#L427) f |
| J1_INPUT | Magnet_D6x2.5_J1 | CAT | MAG-D6x2.5 | 0.5 | [arm/cycloid.py:429](arm/cycloid.py#L429) f |
| J1_INPUT | BHCS_M3x8_coupler_J (x4) | CAT | BHCS | 4.0 | [arm/cycloid.py:415](arm/cycloid.py#L415) f |
| J2_DISC_A | Cycloid_Disc_A_J2 | PRINT | custom: PETG / nylon print, flat: 30 lobes, 6 output holes | 10.0 | [arm/cycloid.py:386](arm/cycloid.py#L386) f |
| J2_DISC_A | Brg_6704_discA_J2 | CAT | 6704ZZ | 6.0 | [arm/cycloid.py:388](arm/cycloid.py#L388) f |
| J2_DISC_B | Cycloid_Disc_B_J2 | PRINT | custom: PETG / nylon print, flat: 30 lobes, 6 output holes | 10.8 | [arm/cycloid.py:386](arm/cycloid.py#L386) f |
| J2_DISC_B | Brg_6702_discB_J2 | CAT | 6702ZZ | 3.5 | [arm/cycloid.py:388](arm/cycloid.py#L388) f |
| J2_INPUT | Cycloid_Eccentric_J2 | PRINT | custom: PETG print, flange down: D15 and D20 journals 1 off axis, 180 deg apart | 4.3 | [arm/cycloid.py:423](arm/cycloid.py#L423) f |
| J2_INPUT | Motor_Coupler_J2 | PRINT | custom: PETG print, flat: 4x M3 to the bell, 3 drive dogs | 2.7 | [arm/cycloid.py:426](arm/cycloid.py#L426) f |
| J2_INPUT | Magnet_Holder_J2 | PRINT | custom: PETG print, press on the shaft tail | 0.2 | [arm/cycloid.py:428](arm/cycloid.py#L428) f |
| J2_INPUT | J2_Motor_5010_rotor | CAT | BLDC-5010-360KV | 45.0 | [arm/cycloid.py:427](arm/cycloid.py#L427) f |
| J2_INPUT | Magnet_D6x2.5_J2 | CAT | MAG-D6x2.5 | 0.5 | [arm/cycloid.py:429](arm/cycloid.py#L429) f |
| J2_INPUT | BHCS_M3x8_coupler_J (x4) | CAT | BHCS | 4.0 | [arm/cycloid.py:415](arm/cycloid.py#L415) f |
| HEAD | Roll_Hub | AL | custom: 6061 turned, D20 journal in 6704 | 17.3 | [arm/wrist.py:126](arm/wrist.py#L126) roll_hub_parts |
| HEAD | Gripper_Palm | PRINT | custom: PETG-CF print (concept) | 61.6 | [arm/grippers/fourbar.py:169](arm/grippers/fourbar.py#L169) body_fb_palm |
| HEAD | Servo_Horn_25T_roll | CAT | HORN-25T | 3.0 | [arm/wrist.py:112](arm/wrist.py#L112) roll_hub_parts |
| HEAD | SET_M3x5_rollhorn (x4) | CAT | SET | 1.2 | [arm/wrist.py:130](arm/wrist.py#L130) roll_hub_parts |
| HEAD | BHCS_M3x10_rollhub (x5) | CAT | BHCS | 5.0 | [arm/wrist.py:99](arm/wrist.py#L99) _xscrew |
| HEAD | Grip_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/grippers/fourbar.py:87](arm/grippers/fourbar.py#L87) body_fb_palm |
| HEAD | PAN_M2x12_grip (x4) | CAT | PAN-M2x12 | 1.2 | [arm/grippers/fourbar.py:166](arm/grippers/fourbar.py#L166) body_fb_palm |
| HEAD | Pin_D4x14_ground_LI (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:179](arm/grippers/fourbar.py#L179) body_fb_palm |
| HEAD | Pin_D4x30_ground_RD | CAT | PIN-D4x30 | 3.0 | [arm/grippers/fourbar.py:179](arm/grippers/fourbar.py#L179) body_fb_palm |
| HEAD | Pin_D4x8_ground_bot_LD (x4) | CAT | PIN-D4x8 | 3.2 | [arm/grippers/fourbar.py:183](arm/grippers/fourbar.py#L183) body_fb_palm |
| HEAD | Torsion_Spring_Open | CAT | 9271K56 | 3.5 | [arm/grippers/fourbar.py:186](arm/grippers/fourbar.py#L186) body_fb_palm |
| JAW_L | Jaw_Block_L | PRINT | custom: PETG-CF print (concept) | 52.4 | [arm/grippers/fourbar.py:393](arm/grippers/fourbar.py#L393) body_fb_jaw |
| JAW_L | Grip_Rubber_L | RUBBER | custom: 1.6 mm solid neoprene sheet (40-60A), bonded (transfer tape or CA) on the jaw bloc | 4.8 | [arm/grippers/fourbar.py:398](arm/grippers/fourbar.py#L398) body_fb_jaw |
| JAW_L | Pin_D4x14_coupler_L (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:404](arm/grippers/fourbar.py#L404) body_fb_jaw |
| JAW_L | Pin_D4x14_coupler_bot_L (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:407](arm/grippers/fourbar.py#L407) body_fb_jaw |
| JAW_R | Jaw_Block_R | PRINT | custom: PETG-CF print (concept) | 52.4 | [arm/grippers/fourbar.py:393](arm/grippers/fourbar.py#L393) body_fb_jaw |
| JAW_R | Grip_Rubber_R | RUBBER | custom: 1.6 mm solid neoprene sheet (40-60A), bonded (transfer tape or CA) on the jaw bloc | 4.8 | [arm/grippers/fourbar.py:398](arm/grippers/fourbar.py#L398) body_fb_jaw |
| JAW_R | Pin_D4x14_coupler_R (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:404](arm/grippers/fourbar.py#L404) body_fb_jaw |
| JAW_R | Pin_D4x14_coupler_bot_R (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:407](arm/grippers/fourbar.py#L407) body_fb_jaw |
| LK_LD | Link_LD_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.6 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Link_LD_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Link_LD_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Sector_m1_77T_L | PRINT | custom: POM/PA12 sector gear m1 77T, 5 thick (concept) | 3.4 | [arm/grippers/fourbar.py:232](arm/grippers/fourbar.py#L232) body_fb_link |
| LK_LD | CSK_M3x6_grip_horn (x2) | CAT | CSK | 2.0 | [arm/grippers/fourbar.py:212](arm/grippers/fourbar.py#L212) body_fb_link |
| LK_LD | Washer_LD | CAT | WASHER-D4 | 0.3 | [arm/grippers/fourbar.py:235](arm/grippers/fourbar.py#L235) body_fb_link |
| LK_LD | Servo_Horn_STS_disc | CAT | HORN-25T | 3.0 | [arm/grippers/fourbar.py:244](arm/grippers/fourbar.py#L244) body_fb_link |
| LK_LD | BHCS_M3x6_grip_spline | CAT | BHCS | 1.0 | [arm/grippers/fourbar.py:245](arm/grippers/fourbar.py#L245) body_fb_link |
| LK_LD | Pin_D4x17_ground_LD | CAT | PIN-D4x17 | 1.7 | [arm/grippers/fourbar.py:248](arm/grippers/fourbar.py#L248) body_fb_link |
| LK_LI | Link_LI_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LI | Link_LI_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LI | Link_LI_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Sector_m1_77T_R | PRINT | custom: POM/PA12 sector gear m1 77T, 5 thick (concept) | 3.4 | [arm/grippers/fourbar.py:232](arm/grippers/fourbar.py#L232) body_fb_link |
| LK_RD | Washer_RD | CAT | WASHER-D4 | 0.3 | [arm/grippers/fourbar.py:235](arm/grippers/fourbar.py#L235) body_fb_link |
| LK_RI | Link_RI_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RI | Link_RI_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RI | Link_RI_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |

### Parts - variant FOURBAR_DIRECT (269 parts)

| Body | Part | Kind | Source / note | Mass g | Built at |
|---|---|---|---|---|---|
| GROUND | Base_Plate_AL5 | AL | custom: 5 mm 6061, waterjet + tap | 269.5 | [arm/base.py:71](arm/base.py#L71) body_ground |
| GROUND | Tower_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 49.9 | [arm/base.py:118](arm/base.py#L118) _tower |
| GROUND | Tower_Bracket_L0 | PRINT | custom: PETG-CF print | 1.6 | [arm/base.py:86](arm/base.py#L86) body_ground |
| GROUND | Tower_Bracket_L1 | PRINT | custom: PETG-CF print | 1.6 | [arm/base.py:86](arm/base.py#L86) body_ground |
| GROUND | Tower_R_CF3 | CF | custom: 3 mm CF plate (DXF) | 39.5 | [arm/base.py:118](arm/base.py#L118) _tower |
| GROUND | Tower_Bracket_R0 | PRINT | custom: PETG-CF print | 1.6 | [arm/base.py:86](arm/base.py#L86) body_ground |
| GROUND | Tower_Bracket_R1 | PRINT | custom: PETG-CF print | 1.6 | [arm/base.py:86](arm/base.py#L86) body_ground |
| GROUND | Spacer_G1 | AL | custom: D9/D5.2 x 6 alu | 0.7 | [arm/base.py:95](arm/base.py#L95) body_ground |
| GROUND | SHCS_M4x12_base (x4) | CAT | SHCS | 4.0 | [arm/base.py:74](arm/base.py#L74) body_ground |
| GROUND | J1_Motor_DM-J4340_stator (x2) | CAT | DM-J4340-2EC | 462.0 | [arm/base.py:295](arm/base.py#L295) _dm_tower_side |
| GROUND | BHCS_M3x6_motorL (x12) | CAT | BHCS | 12.0 | [arm/base.py:298](arm/base.py#L298) _dm_tower_side |
| GROUND | Dowel_3x7_motorL (x4) | CAT | DOWEL | 4.0 | [arm/base.py:301](arm/base.py#L301) _dm_tower_side |
| GROUND | BHCS_M3x12_bracket_L (x4) | CAT | BHCS | 4.0 | [arm/base.py:88](arm/base.py#L88) body_ground |
| GROUND | Nyloc_M3_bracket_L (x4) | CAT | NYLOC | 2.0 | [arm/base.py:90](arm/base.py#L90) body_ground |
| GROUND | BHCS_M3x8_bracketbase_L (x4) | CAT | BHCS | 4.0 | [arm/base.py:92](arm/base.py#L92) body_ground |
| GROUND | SB5x10_G1 | CAT | SB5 | 4.0 | [arm/base.py:96](arm/base.py#L96) body_ground |
| GROUND | Nyloc_M4_G1 | CAT | NYLOC | 0.5 | [arm/base.py:97](arm/base.py#L97) body_ground |
| GROUND | Cable_Clip_Base (x2) | CAT | CLIP | 2.0 | [arm/base.py:99](arm/base.py#L99) body_ground |
| UPPER | Upper_Arm_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 32.0 | [arm/upper_arm.py:27](arm/upper_arm.py#L27) body_upper |
| UPPER | Upper_Arm_R_CF3 | CF | custom: 3 mm CF plate (DXF) | 31.4 | [arm/upper_arm.py:27](arm/upper_arm.py#L27) body_upper |
| UPPER | J1_Output_Hub | AL | custom: 6061 turned + drilled | 13.0 | [arm/base.py:323](arm/base.py#L323) dm_hub |
| UPPER | UA_Standoff_D8_0 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 10.7 | [arm/upper_arm.py:37](arm/upper_arm.py#L37) body_upper |
| UPPER | UA_Standoff_D8_1 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 10.7 | [arm/upper_arm.py:37](arm/upper_arm.py#L37) body_upper |
| UPPER | Brg_6700_Elbow_UA_L | CAT | 6700ZZ | 2.0 | [arm/upper_arm.py:28](arm/upper_arm.py#L28) body_upper |
| UPPER | Brg_6700_Elbow_UA_R | CAT | 6700ZZ | 2.0 | [arm/upper_arm.py:29](arm/upper_arm.py#L29) body_upper |
| UPPER | Brg_6701_Shoulder_UA_R | CAT | 6701ZZ | 3.0 | [arm/upper_arm.py:30](arm/upper_arm.py#L30) body_upper |
| UPPER | J1_Motor_DM-J4340_rotor | CAT | DM-J4340-2EC | 99.0 | [arm/base.py:342](arm/base.py#L342) dm_output_parts |
| UPPER | SHCS_M3x6_hub_J (x6) | CAT | SHCS | 6.0 | [arm/base.py:347](arm/base.py#L347) dm_output_parts |
| UPPER | Dowel_4x5_hub_J (x3) | CAT | DOWEL | 3.0 | [arm/base.py:351](arm/base.py#L351) dm_output_parts |
| UPPER | BHCS_M3x6_UA_hub (x3) | CAT | BHCS | 3.0 | [arm/upper_arm.py:35](arm/upper_arm.py#L35) body_upper |
| UPPER | PClip_UA (x2) | CAT | PCLIP | 2.0 | [arm/upper_arm.py:41](arm/upper_arm.py#L41) body_upper |
| UPPER | BHCS_M3x8_UA_st_0L (x4) | CAT | BHCS | 4.0 | [arm/upper_arm.py:44](arm/upper_arm.py#L44) body_upper |
| CRANK | Crank_CF3 | CF | custom: 3 mm CF plate (DXF), D-bore on journal flat | 7.6 | [arm/upper_arm.py:56](arm/upper_arm.py#L56) body_crank |
| CRANK | J2_Output_Hub_Journal | AL | custom: 6061 turned + drilled | 16.5 | [arm/base.py:323](arm/base.py#L323) dm_hub |
| CRANK | Shim_A | SHIM | custom: 301 SS shim stock 1.5, laser cut | 0.4 | [arm/upper_arm.py:62](arm/upper_arm.py#L62) body_crank |
| CRANK | J2_Motor_DM-J4340_rotor | CAT | DM-J4340-2EC | 99.0 | [arm/base.py:342](arm/base.py#L342) dm_output_parts |
| CRANK | SHCS_M3x6_hub_J (x6) | CAT | SHCS | 6.0 | [arm/base.py:347](arm/base.py#L347) dm_output_parts |
| CRANK | Dowel_4x5_hub_J (x3) | CAT | DOWEL | 3.0 | [arm/base.py:351](arm/base.py#L351) dm_output_parts |
| CRANK | Washer_M4_crank | CAT | WASHER | 0.3 | [arm/upper_arm.py:59](arm/upper_arm.py#L59) body_crank |
| CRANK | SHCS_M4x8_crank | CAT | SHCS | 1.0 | [arm/upper_arm.py:60](arm/upper_arm.py#L60) body_crank |
| CRANK | SB5x8_A | CAT | SB5 | 4.0 | [arm/upper_arm.py:64](arm/upper_arm.py#L64) body_crank |
| CRANK | Nyloc_M4_A | CAT | NYLOC | 0.5 | [arm/upper_arm.py:65](arm/upper_arm.py#L65) body_crank |
| ROD_AB | Rod_AB_CF3 | CF | custom: 3 mm CF plate (DXF) | 17.3 | [arm/upper_arm.py:73](arm/upper_arm.py#L73) body_rod |
| ROD_AB | Brg_MR105_Rod_AB (x2) | CAT | MR105ZZ | 2.4 | [arm/upper_arm.py:75](arm/upper_arm.py#L75) body_rod |
| ROD1 | Rod_1_CF3 | CF | custom: 3 mm CF plate (DXF) | 17.3 | [arm/upper_arm.py:73](arm/upper_arm.py#L73) body_rod |
| ROD1 | Brg_MR105_Rod (x2) | CAT | MR105ZZ | 2.4 | [arm/upper_arm.py:75](arm/upper_arm.py#L75) body_rod |
| FOREARM | Forearm_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 37.8 | [arm/forearm.py:77](arm/forearm.py#L77) body_forearm |
| FOREARM | Forearm_R_CF3 | CF | custom: 3 mm CF plate (DXF) | 37.8 | [arm/forearm.py:77](arm/forearm.py#L77) body_forearm |
| FOREARM | Elbow_Shaft_D10x101 | STEEL | custom: cut from McMaster 6112K47 D10 h6 rod, ground e-clip grooves | 61.7 | [arm/forearm.py:83](arm/forearm.py#L83) body_forearm |
| FOREARM | FA_Standoff_D8_0 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 4.0 | [arm/forearm.py:92](arm/forearm.py#L92) body_forearm |
| FOREARM | FA_Standoff_D8_1 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 4.0 | [arm/forearm.py:92](arm/forearm.py#L92) body_forearm |
| FOREARM | Spacer_B | AL | custom: D9/D5.2 x 8 alu | 0.9 | [arm/forearm.py:97](arm/forearm.py#L97) body_forearm |
| FOREARM | Brg_6700_Wrist_FA_L | CAT | 6700ZZ | 2.0 | [arm/forearm.py:78](arm/forearm.py#L78) body_forearm |
| FOREARM | Brg_6700_Wrist_FA_R | CAT | 6700ZZ | 2.0 | [arm/forearm.py:79](arm/forearm.py#L79) body_forearm |
| FOREARM | Elbow_Clamp_Collar_L (x2) | CAT | COLLAR10 | 50.0 | [arm/forearm.py:89](arm/forearm.py#L89) body_forearm |
| FOREARM | Eclip_D10_elbow_L (x2) | CAT | ECLIP | 0.6 | [arm/forearm.py:90](arm/forearm.py#L90) body_forearm |
| FOREARM | BHCS_M3x6_FA_st_0L (x4) | CAT | BHCS | 4.0 | [arm/forearm.py:94](arm/forearm.py#L94) body_forearm |
| FOREARM | SB5x12_B | CAT | SB5 | 4.0 | [arm/forearm.py:98](arm/forearm.py#L98) body_forearm |
| FOREARM | Nyloc_M4_B | CAT | NYLOC | 0.5 | [arm/forearm.py:99](arm/forearm.py#L99) body_forearm |
| ROCKER | Level_Rocker_CF3 | CF | custom: 3 mm CF plate (DXF), hex af19 | 16.0 | [arm/forearm.py:112](arm/forearm.py#L112) body_rocker |
| ROCKER | Level_Hub_Elbow | AL | custom: 6061 turned hub, hex key af19, 6700 seat | 3.6 | [arm/forearm.py:31](arm/forearm.py#L31) level_hub |
| ROCKER | Washer_Ev2_head | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:41](arm/forearm.py#L41) v2_pin |
| ROCKER | Washer_PTFE_Ev2 | PTFE | custom: PTFE sheet 1.0, laser cut | 0.1 | [arm/forearm.py:43](arm/forearm.py#L43) v2_pin |
| ROCKER | Sleeve_E_outer | AL | custom: D13/D10 sleeve | 0.7 | [arm/forearm.py:115](arm/forearm.py#L115) body_rocker |
| ROCKER | Washer_PTFE_E | PTFE | custom: PTFE rod D13, turned thrust sleeve | 0.7 | [arm/forearm.py:117](arm/forearm.py#L117) body_rocker |
| ROCKER | Shim_Ev1 | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:118](arm/forearm.py#L118) body_rocker |
| ROCKER | Level_Hub_Elbow_Brg_6700 | CAT | 6700ZZ | 2.0 | [arm/forearm.py:32](arm/forearm.py#L32) level_hub |
| ROCKER | SB5x8_Ev2 | CAT | SB5 | 4.0 | [arm/forearm.py:49](arm/forearm.py#L49) v2_pin |
| ROCKER | Nyloc_M4_Ev2 | CAT | NYLOC | 0.5 | [arm/forearm.py:50](arm/forearm.py#L50) v2_pin |
| ROCKER | SB5x4_Ev1 | CAT | SB5 | 4.0 | [arm/forearm.py:120](arm/forearm.py#L120) body_rocker |
| ROCKER | Nyloc_M4_Ev1 | CAT | NYLOC | 0.5 | [arm/forearm.py:121](arm/forearm.py#L121) body_rocker |
| ROD2 | Rod_2_CF4 | CF | custom: 4 mm CF plate (DXF) | 33.1 | [arm/forearm.py:62](arm/forearm.py#L62) body_rod2 |
| ROD2 | Brg_MR105_Rod (x2) | CAT | MR105ZZ | 2.4 | [arm/forearm.py:64](arm/forearm.py#L64) body_rod2 |
| LEVEL | Wrist_Level_Member_CF3 | CF | custom: 3 mm CF plate (DXF), hex af19 | 13.3 | [arm/wrist.py:55](arm/wrist.py#L55) body_level |
| LEVEL | Level_Hub_Wrist | AL | custom: 6061 turned hub, hex key af19, 6700 seat | 3.6 | [arm/forearm.py:31](arm/forearm.py#L31) level_hub |
| LEVEL | Washer_Dv2_head | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:41](arm/forearm.py#L41) v2_pin |
| LEVEL | Washer_PTFE_Dv2 | PTFE | custom: PTFE sheet 1.0, laser cut | 0.1 | [arm/forearm.py:43](arm/forearm.py#L43) v2_pin |
| LEVEL | Wrist_Servo_Cradle | PRINT | custom: PETG-CF print, 4x M3 heat-set inserts | 17.5 | [arm/wrist.py:62](arm/wrist.py#L62) body_level |
| LEVEL | Level_Hub_Wrist_Brg_6700 | CAT | 6700ZZ | 2.0 | [arm/forearm.py:32](arm/forearm.py#L32) level_hub |
| LEVEL | SB5x8_Dv2 | CAT | SB5 | 4.0 | [arm/forearm.py:49](arm/forearm.py#L49) v2_pin |
| LEVEL | Nyloc_M4_Dv2 | CAT | NYLOC | 0.5 | [arm/forearm.py:50](arm/forearm.py#L50) v2_pin |
| LEVEL | J3_Wrist_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/wrist.py:59](arm/wrist.py#L59) body_level |
| LEVEL | PAN_M2x12_J (x4) | CAT | PAN-M2x12 | 1.2 | [arm/core.py:325](arm/core.py#L325) sts_case_screws |
| LEVEL | Insert_M3_j3cradle (x4) | CAT | INSERT | 1.2 | [arm/wrist.py:67](arm/wrist.py#L67) body_level |
| LEVEL | CSK_M3x6_level (x4) | CAT | CSK | 4.0 | [arm/wrist.py:69](arm/wrist.py#L69) body_level |
| GRIPPER | Wrist_Shaft_D10x70 | STEEL | custom: cut from McMaster 6112K47 D10 h6 rod, D6x4 ground step, D-flats, e-clip groove | 41.2 | [arm/wrist.py:146](arm/wrist.py#L146) body_gripper |
| GRIPPER | Wrist_Shaft_Coupler | AL | custom: 6061, D6 D-bore on the shaft step, 4x M3 clearance (horn) | 2.1 | [arm/wrist.py:155](arm/wrist.py#L155) body_gripper |
| GRIPPER | Clevis_L_CF3 | CF | custom: 3 mm CF plate (DXF), D-bore, 4x csk | 18.0 | [arm/wrist.py:169](arm/wrist.py#L169) body_gripper |
| GRIPPER | Clevis_R_CF3 | CF | custom: 3 mm CF plate (DXF), D-bore | 18.1 | [arm/wrist.py:169](arm/wrist.py#L169) body_gripper |
| GRIPPER | Roll_Housing | PRINT | custom: PETG-CF print, M3 inserts | 28.6 | [arm/wrist.py:206](arm/wrist.py#L206) body_gripper |
| GRIPPER | Eclip_D10_wrist | CAT | ECLIP | 0.3 | [arm/wrist.py:148](arm/wrist.py#L148) body_gripper |
| GRIPPER | Servo_Horn_25T_pitch | CAT | HORN-25T | 3.0 | [arm/wrist.py:149](arm/wrist.py#L149) body_gripper |
| GRIPPER | BHCS_M3x5_horn (x4) | CAT | BHCS | 4.0 | [arm/wrist.py:158](arm/wrist.py#L158) body_gripper |
| GRIPPER | CSK_M3x6_clevis_L (x4) | CAT | CSK | 4.0 | [arm/wrist.py:173](arm/wrist.py#L173) body_gripper |
| GRIPPER | Insert_M3_clevis_L (x8) | CAT | INSERT | 2.4 | [arm/wrist.py:177](arm/wrist.py#L177) body_gripper |
| GRIPPER | BHCS_M3x6_clevis_R (x4) | CAT | BHCS | 4.0 | [arm/wrist.py:175](arm/wrist.py#L175) body_gripper |
| GRIPPER | J4_Roll_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/wrist.py:209](arm/wrist.py#L209) body_gripper |
| GRIPPER | PAN_M2x12_J (x4) | CAT | PAN-M2x12 | 1.2 | [arm/wrist.py:212](arm/wrist.py#L212) body_gripper |
| GRIPPER | Brg_Roll_6704 | CAT | 6704ZZ | 6.0 | [arm/wrist.py:217](arm/wrist.py#L217) body_gripper |
| HEAD | Roll_Hub | AL | custom: 6061 turned, D20 journal in 6704 | 17.3 | [arm/wrist.py:126](arm/wrist.py#L126) roll_hub_parts |
| HEAD | Gripper_Palm | PRINT | custom: PETG-CF print (concept) | 61.6 | [arm/grippers/fourbar.py:169](arm/grippers/fourbar.py#L169) body_fb_palm |
| HEAD | Servo_Horn_25T_roll | CAT | HORN-25T | 3.0 | [arm/wrist.py:112](arm/wrist.py#L112) roll_hub_parts |
| HEAD | SET_M3x5_rollhorn (x4) | CAT | SET | 1.2 | [arm/wrist.py:130](arm/wrist.py#L130) roll_hub_parts |
| HEAD | BHCS_M3x10_rollhub (x5) | CAT | BHCS | 5.0 | [arm/wrist.py:99](arm/wrist.py#L99) _xscrew |
| HEAD | Grip_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/grippers/fourbar.py:87](arm/grippers/fourbar.py#L87) body_fb_palm |
| HEAD | PAN_M2x12_grip (x4) | CAT | PAN-M2x12 | 1.2 | [arm/grippers/fourbar.py:166](arm/grippers/fourbar.py#L166) body_fb_palm |
| HEAD | Pin_D4x14_ground_LI (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:179](arm/grippers/fourbar.py#L179) body_fb_palm |
| HEAD | Pin_D4x30_ground_RD | CAT | PIN-D4x30 | 3.0 | [arm/grippers/fourbar.py:179](arm/grippers/fourbar.py#L179) body_fb_palm |
| HEAD | Pin_D4x8_ground_bot_LD (x4) | CAT | PIN-D4x8 | 3.2 | [arm/grippers/fourbar.py:183](arm/grippers/fourbar.py#L183) body_fb_palm |
| HEAD | Torsion_Spring_Open | CAT | 9271K56 | 3.5 | [arm/grippers/fourbar.py:186](arm/grippers/fourbar.py#L186) body_fb_palm |
| JAW_L | Jaw_Block_L | PRINT | custom: PETG-CF print (concept) | 30.6 | [arm/grippers/fourbar.py:381](arm/grippers/fourbar.py#L381) body_fb_jaw |
| JAW_L | Finger_L_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 6.9 | [arm/grippers/fourbar.py:390](arm/grippers/fourbar.py#L390) body_fb_jaw |
| JAW_L | Pad_L | PRINT | custom: PLA/PETG print, R50 arc + 90 deg V, faces 1.6 mm under the rubber | 13.6 | [arm/grippers/fourbar.py:401](arm/grippers/fourbar.py#L401) body_fb_jaw |
| JAW_L | Grip_Rubber_L | RUBBER | custom: 1.6 mm solid neoprene sheet (40-60A), bonded (transfer tape or CA), strips on the  | 4.8 | [arm/grippers/fourbar.py:404](arm/grippers/fourbar.py#L404) body_fb_jaw |
| JAW_L | Standoff_D6_L0 | AL | custom: 6061 D6 standoff, M3 both ends | 2.9 | [arm/grippers/fourbar.py:409](arm/grippers/fourbar.py#L409) body_fb_jaw |
| JAW_L | Standoff_D6_L1 | AL | custom: 6061 D6 standoff, M3 both ends | 2.9 | [arm/grippers/fourbar.py:409](arm/grippers/fourbar.py#L409) body_fb_jaw |
| JAW_L | Insert_M3_wall_L (x3) | CAT | INSERT | 0.9 | [arm/grippers/fourbar.py:392](arm/grippers/fourbar.py#L392) body_fb_jaw |
| JAW_L | BHCS_M3x6_wall_L (x3) | CAT | BHCS | 3.0 | [arm/grippers/fourbar.py:394](arm/grippers/fourbar.py#L394) body_fb_jaw |
| JAW_L | BHCS_M3x6_fingtopL (x2) | CAT | BHCS | 2.0 | [arm/grippers/fourbar.py:411](arm/grippers/fourbar.py#L411) body_fb_jaw |
| JAW_L | BHCS_M3x6_fingbotL (x2) | CAT | BHCS | 2.0 | [arm/grippers/fourbar.py:412](arm/grippers/fourbar.py#L412) body_fb_jaw |
| JAW_L | Pin_D4x14_coupler_L (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:416](arm/grippers/fourbar.py#L416) body_fb_jaw |
| JAW_L | Pin_D4x14_coupler_bot_L (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:419](arm/grippers/fourbar.py#L419) body_fb_jaw |
| JAW_R | Jaw_Block_R | PRINT | custom: PETG-CF print (concept) | 30.6 | [arm/grippers/fourbar.py:381](arm/grippers/fourbar.py#L381) body_fb_jaw |
| JAW_R | Finger_R_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 6.9 | [arm/grippers/fourbar.py:390](arm/grippers/fourbar.py#L390) body_fb_jaw |
| JAW_R | Pad_R | PRINT | custom: PLA/PETG print, R50 arc + 90 deg V, faces 1.6 mm under the rubber | 13.6 | [arm/grippers/fourbar.py:401](arm/grippers/fourbar.py#L401) body_fb_jaw |
| JAW_R | Grip_Rubber_R | RUBBER | custom: 1.6 mm solid neoprene sheet (40-60A), bonded (transfer tape or CA), strips on the  | 4.8 | [arm/grippers/fourbar.py:404](arm/grippers/fourbar.py#L404) body_fb_jaw |
| JAW_R | Standoff_D6_R0 | AL | custom: 6061 D6 standoff, M3 both ends | 2.9 | [arm/grippers/fourbar.py:409](arm/grippers/fourbar.py#L409) body_fb_jaw |
| JAW_R | Standoff_D6_R1 | AL | custom: 6061 D6 standoff, M3 both ends | 2.9 | [arm/grippers/fourbar.py:409](arm/grippers/fourbar.py#L409) body_fb_jaw |
| JAW_R | Insert_M3_wall_R (x3) | CAT | INSERT | 0.9 | [arm/grippers/fourbar.py:392](arm/grippers/fourbar.py#L392) body_fb_jaw |
| JAW_R | BHCS_M3x6_wall_R (x3) | CAT | BHCS | 3.0 | [arm/grippers/fourbar.py:394](arm/grippers/fourbar.py#L394) body_fb_jaw |
| JAW_R | BHCS_M3x6_fingtopR (x2) | CAT | BHCS | 2.0 | [arm/grippers/fourbar.py:411](arm/grippers/fourbar.py#L411) body_fb_jaw |
| JAW_R | BHCS_M3x6_fingbotR (x2) | CAT | BHCS | 2.0 | [arm/grippers/fourbar.py:412](arm/grippers/fourbar.py#L412) body_fb_jaw |
| JAW_R | Pin_D4x14_coupler_R (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:416](arm/grippers/fourbar.py#L416) body_fb_jaw |
| JAW_R | Pin_D4x14_coupler_bot_R (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:419](arm/grippers/fourbar.py#L419) body_fb_jaw |
| LK_LD | Link_LD_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.6 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Link_LD_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Link_LD_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Sector_m1_77T_L | PRINT | custom: POM/PA12 sector gear m1 77T, 5 thick (concept) | 3.4 | [arm/grippers/fourbar.py:232](arm/grippers/fourbar.py#L232) body_fb_link |
| LK_LD | CSK_M3x6_grip_horn (x2) | CAT | CSK | 2.0 | [arm/grippers/fourbar.py:212](arm/grippers/fourbar.py#L212) body_fb_link |
| LK_LD | Washer_LD | CAT | WASHER-D4 | 0.3 | [arm/grippers/fourbar.py:235](arm/grippers/fourbar.py#L235) body_fb_link |
| LK_LD | Servo_Horn_STS_disc | CAT | HORN-25T | 3.0 | [arm/grippers/fourbar.py:244](arm/grippers/fourbar.py#L244) body_fb_link |
| LK_LD | BHCS_M3x6_grip_spline | CAT | BHCS | 1.0 | [arm/grippers/fourbar.py:245](arm/grippers/fourbar.py#L245) body_fb_link |
| LK_LD | Pin_D4x17_ground_LD | CAT | PIN-D4x17 | 1.7 | [arm/grippers/fourbar.py:248](arm/grippers/fourbar.py#L248) body_fb_link |
| LK_LI | Link_LI_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LI | Link_LI_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LI | Link_LI_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Sector_m1_77T_R | PRINT | custom: POM/PA12 sector gear m1 77T, 5 thick (concept) | 3.4 | [arm/grippers/fourbar.py:232](arm/grippers/fourbar.py#L232) body_fb_link |
| LK_RD | Washer_RD | CAT | WASHER-D4 | 0.3 | [arm/grippers/fourbar.py:235](arm/grippers/fourbar.py#L235) body_fb_link |
| LK_RI | Link_RI_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RI | Link_RI_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RI | Link_RI_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |

### Parts - variant FOURBAR_PRINTED (236 parts)

| Body | Part | Kind | Source / note | Mass g | Built at |
|---|---|---|---|---|---|
| GROUND | Base_Plate | PRINT | custom: PETG print, 5 mm, 6x M3 heat-set inserts | 74.7 | [arm/base.py:112](arm/base.py#L112) body_ground |
| GROUND | Shoulder_Frame_L | PRINT | custom: PETG print, stands on the base plate (bearing wall + servo pocket + foot) | 155.2 | [arm/base.py:87](arm/base.py#L87) shoulder_frame |
| GROUND | Pinion_m2_18T_J1 | PRINT | custom: PA12 / PETG-CF print, m2 18T, 4x M3 cbore | 4.6 | [arm/base.py:220](arm/base.py#L220) _geared_tower_side |
| GROUND | Shoulder_Frame_R | PRINT | custom: PETG print, stands on the base plate (bearing wall + servo pocket + foot) | 149.2 | [arm/base.py:87](arm/base.py#L87) shoulder_frame |
| GROUND | Pinion_m2_18T_J2 | PRINT | custom: PA12 / PETG-CF print, m2 18T, 4x M3 cbore | 4.6 | [arm/base.py:220](arm/base.py#L220) _geared_tower_side |
| GROUND | Spacer_G1 | AL | custom: D9/D5.2 x 6 alu | 0.7 | [arm/base.py:142](arm/base.py#L142) body_ground |
| GROUND | SHCS_M4x12_base (x4) | CAT | SHCS | 4.0 | [arm/base.py:121](arm/base.py#L121) body_ground |
| GROUND | BHCS_M3x12_foot_L (x6) | CAT | BHCS | 6.0 | [arm/base.py:184](arm/base.py#L184) _geared_tower_side |
| GROUND | Insert_M3_base_L (x6) | CAT | INSERT | 1.8 | [arm/base.py:186](arm/base.py#L186) _geared_tower_side |
| GROUND | Brg_6804_J (x2) | CAT | 6804ZZ | 38.0 | [arm/base.py:203](arm/base.py#L203) _geared_tower_side |
| GROUND | J1_Servo_STS (x2) | CAT | STS3215 | 120.0 | [arm/base.py:206](arm/base.py#L206) _geared_tower_side |
| GROUND | Servo_Horn_STS_J (x2) | CAT | HORN-25T | 6.0 | [arm/base.py:209](arm/base.py#L209) _geared_tower_side |
| GROUND | PAN_M2x12_J (x8) | CAT | PAN-M2x12 | 2.4 | [arm/core.py:328](arm/core.py#L328) sts_case_screws |
| GROUND | BHCS_M3x8_pinion_J (x8) | CAT | BHCS | 8.0 | [arm/base.py:223](arm/base.py#L223) _geared_tower_side |
| GROUND | SB5x10_G1 | CAT | SB5 | 4.0 | [arm/base.py:143](arm/base.py#L143) body_ground |
| GROUND | Nyloc_M4_G1 | CAT | NYLOC | 0.5 | [arm/base.py:144](arm/base.py#L144) body_ground |
| GROUND | Cable_Clip_Base (x2) | CAT | CLIP | 2.0 | [arm/base.py:146](arm/base.py#L146) body_ground |
| UPPER | Upper_Arm_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 31.9 | [arm/upper_arm.py:29](arm/upper_arm.py#L29) body_upper |
| UPPER | Upper_Arm_R_CF3 | CF | custom: 3 mm CF plate (DXF) | 31.4 | [arm/upper_arm.py:29](arm/upper_arm.py#L29) body_upper |
| UPPER | J1_Output_Hub | PRINT | custom: PETG print, 12 AF hex pilot in UA-L, D12 seat for crank L's 6701 | 11.5 | [arm/base.py:248](arm/base.py#L248) motor_hub |
| UPPER | Drive_Gear_m2_54T_J1 | PRINT | custom: PA12 / PETG-CF print, m2 54T, 22.7 AF hex bore | 42.9 | [arm/base.py:316](arm/base.py#L316) drive_gear_parts |
| UPPER | Spacer_6804_J1 | AL | custom: 6061 inner-race retainer | 3.0 | [arm/base.py:321](arm/base.py#L321) drive_gear_parts |
| UPPER | UA_Standoff_D8_0 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 10.7 | [arm/upper_arm.py:44](arm/upper_arm.py#L44) body_upper |
| UPPER | UA_Standoff_D8_1 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 10.7 | [arm/upper_arm.py:44](arm/upper_arm.py#L44) body_upper |
| UPPER | Brg_6700_Elbow_UA_L | CAT | 6700ZZ | 2.0 | [arm/upper_arm.py:30](arm/upper_arm.py#L30) body_upper |
| UPPER | Brg_6700_Elbow_UA_R | CAT | 6700ZZ | 2.0 | [arm/upper_arm.py:31](arm/upper_arm.py#L31) body_upper |
| UPPER | Brg_6701_Shoulder_UA_R | CAT | 6701ZZ | 3.0 | [arm/upper_arm.py:32](arm/upper_arm.py#L32) body_upper |
| UPPER | SHCS_M4x8_hub_J1 | CAT | SHCS | 1.0 | [arm/base.py:322](arm/base.py#L322) drive_gear_parts |
| UPPER | Washer_M4_crankL | CAT | WASHER | 0.3 | [arm/upper_arm.py:37](arm/upper_arm.py#L37) body_upper |
| UPPER | SHCS_M4x8_crankL | CAT | SHCS | 1.0 | [arm/upper_arm.py:38](arm/upper_arm.py#L38) body_upper |
| UPPER | BHCS_M3x6_UA_hub (x3) | CAT | BHCS | 3.0 | [arm/upper_arm.py:42](arm/upper_arm.py#L42) body_upper |
| UPPER | PClip_UA (x2) | CAT | PCLIP | 2.0 | [arm/upper_arm.py:48](arm/upper_arm.py#L48) body_upper |
| UPPER | BHCS_M3x8_UA_st_0L (x4) | CAT | BHCS | 4.0 | [arm/upper_arm.py:51](arm/upper_arm.py#L51) body_upper |
| CRANK | Crank_R | PRINT | custom: PETG print, 4 mm, 10 AF hex on the J2 hub | 5.6 | [arm/upper_arm.py:76](arm/upper_arm.py#L76) _printed_crank |
| CRANK | Crank_L | PRINT | custom: PETG print, 4 mm, 6701 on the J1 hub, driven through the A bolt | 4.8 | [arm/upper_arm.py:76](arm/upper_arm.py#L76) _printed_crank |
| CRANK | J2_Output_Hub_Journal | PRINT | custom: PETG print, 10 AF hex drives crank R | 11.3 | [arm/base.py:248](arm/base.py#L248) motor_hub |
| CRANK | Drive_Gear_m2_54T_J2 | PRINT | custom: PA12 / PETG-CF print, m2 54T, 22.7 AF hex bore | 42.9 | [arm/base.py:316](arm/base.py#L316) drive_gear_parts |
| CRANK | Spacer_6804_J2 | AL | custom: 6061 inner-race retainer | 3.0 | [arm/base.py:321](arm/base.py#L321) drive_gear_parts |
| CRANK | Tube_A | PRINT | custom: PETG print, D8/D5.2 x 55 | 1.2 | [arm/upper_arm.py:98](arm/upper_arm.py#L98) body_crank |
| CRANK | SHCS_M4x8_hub_J2 | CAT | SHCS | 1.0 | [arm/base.py:322](arm/base.py#L322) drive_gear_parts |
| CRANK | Brg_6701_Crank_L | CAT | 6701ZZ | 3.0 | [arm/upper_arm.py:89](arm/upper_arm.py#L89) body_crank |
| CRANK | Washer_M4_crank | CAT | WASHER | 0.3 | [arm/upper_arm.py:91](arm/upper_arm.py#L91) body_crank |
| CRANK | SHCS_M4x8_crank | CAT | SHCS | 1.0 | [arm/upper_arm.py:92](arm/upper_arm.py#L92) body_crank |
| CRANK | BHCS_M5x80_A | CAT | BHCS | 1.0 | [arm/upper_arm.py:100](arm/upper_arm.py#L100) body_crank |
| CRANK | Nyloc_M5_A | CAT | NYLOC | 0.5 | [arm/upper_arm.py:101](arm/upper_arm.py#L101) body_crank |
| ROD_AB | Rod_AB_CF3 | CF | custom: 3 mm CF plate (DXF) | 17.3 | [arm/upper_arm.py:123](arm/upper_arm.py#L123) body_rod |
| ROD_AB | Rod_AB_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 17.3 | [arm/upper_arm.py:123](arm/upper_arm.py#L123) body_rod |
| ROD_AB | Brg_MR105_Rod_AB (x4) | CAT | MR105ZZ | 4.8 | [arm/upper_arm.py:125](arm/upper_arm.py#L125) body_rod |
| ROD1 | Rod_1_CF3 | CF | custom: 3 mm CF plate (DXF) | 17.3 | [arm/upper_arm.py:123](arm/upper_arm.py#L123) body_rod |
| ROD1 | Brg_MR105_Rod (x2) | CAT | MR105ZZ | 2.4 | [arm/upper_arm.py:125](arm/upper_arm.py#L125) body_rod |
| FOREARM | Forearm_L_CF3 | CF | custom: 3 mm CF plate (DXF) | 38.3 | [arm/forearm.py:87](arm/forearm.py#L87) body_forearm |
| FOREARM | Forearm_R_CF3 | CF | custom: 3 mm CF plate (DXF) | 38.3 | [arm/forearm.py:87](arm/forearm.py#L87) body_forearm |
| FOREARM | Elbow_Shaft_D10x101 | STEEL | custom: cut from McMaster 6112K47 D10 h6 rod, ground e-clip grooves | 61.7 | [arm/forearm.py:93](arm/forearm.py#L93) body_forearm |
| FOREARM | FA_Standoff_D8_0 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 4.0 | [arm/forearm.py:102](arm/forearm.py#L102) body_forearm |
| FOREARM | FA_Standoff_D8_1 | AL | custom: 6061 D8/D6 rod, cut to length, D2.5 thru, M3 tapped both ends (spacer) | 4.0 | [arm/forearm.py:102](arm/forearm.py#L102) body_forearm |
| FOREARM | Tube_B | PRINT | custom: PETG print, D8/D5.2 x 33 | 0.7 | [arm/forearm.py:114](arm/forearm.py#L114) body_forearm |
| FOREARM | Brg_6700_Wrist_FA_L | CAT | 6700ZZ | 2.0 | [arm/forearm.py:88](arm/forearm.py#L88) body_forearm |
| FOREARM | Brg_6700_Wrist_FA_R | CAT | 6700ZZ | 2.0 | [arm/forearm.py:89](arm/forearm.py#L89) body_forearm |
| FOREARM | Elbow_Clamp_Collar_L (x2) | CAT | COLLAR10 | 50.0 | [arm/forearm.py:99](arm/forearm.py#L99) body_forearm |
| FOREARM | Eclip_D10_elbow_L (x2) | CAT | ECLIP | 0.6 | [arm/forearm.py:100](arm/forearm.py#L100) body_forearm |
| FOREARM | BHCS_M3x6_FA_st_0L (x4) | CAT | BHCS | 4.0 | [arm/forearm.py:104](arm/forearm.py#L104) body_forearm |
| FOREARM | BHCS_M5x70_B | CAT | BHCS | 1.0 | [arm/forearm.py:116](arm/forearm.py#L116) body_forearm |
| FOREARM | Nyloc_M5_B | CAT | NYLOC | 0.5 | [arm/forearm.py:117](arm/forearm.py#L117) body_forearm |
| ROCKER | Level_Rocker_CF3 | CF | custom: 3 mm CF plate (DXF), hex af19 | 16.0 | [arm/forearm.py:135](arm/forearm.py#L135) body_rocker |
| ROCKER | Level_Hub_Elbow | AL | custom: 6061 turned hub, hex key af19, 6700 seat | 3.6 | [arm/forearm.py:31](arm/forearm.py#L31) level_hub |
| ROCKER | Washer_Ev2_head | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:41](arm/forearm.py#L41) v2_pin |
| ROCKER | Washer_PTFE_Ev2 | PTFE | custom: PTFE sheet 1.0, laser cut | 0.1 | [arm/forearm.py:43](arm/forearm.py#L43) v2_pin |
| ROCKER | Sleeve_E_outer | AL | custom: D13/D10 x 4 sleeve | 0.6 | [arm/forearm.py:139](arm/forearm.py#L139) body_rocker |
| ROCKER | Washer_PTFE_E | PTFE | custom: PTFE rod D13, turned thrust sleeve | 0.7 | [arm/forearm.py:141](arm/forearm.py#L141) body_rocker |
| ROCKER | Shim_Ev1 | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:142](arm/forearm.py#L142) body_rocker |
| ROCKER | Level_Hub_Elbow_Brg_6700 | CAT | 6700ZZ | 2.0 | [arm/forearm.py:32](arm/forearm.py#L32) level_hub |
| ROCKER | SB5x8_Ev2 | CAT | SB5 | 4.0 | [arm/forearm.py:49](arm/forearm.py#L49) v2_pin |
| ROCKER | Nyloc_M4_Ev2 | CAT | NYLOC | 0.5 | [arm/forearm.py:50](arm/forearm.py#L50) v2_pin |
| ROCKER | SB5x4_Ev1 | CAT | SB5 | 4.0 | [arm/forearm.py:144](arm/forearm.py#L144) body_rocker |
| ROCKER | Nyloc_M4_Ev1 | CAT | NYLOC | 0.5 | [arm/forearm.py:145](arm/forearm.py#L145) body_rocker |
| ROD2 | Rod_2_CF4 | CF | custom: 4 mm CF plate (DXF) | 33.1 | [arm/forearm.py:62](arm/forearm.py#L62) body_rod2 |
| ROD2 | Brg_MR105_Rod (x2) | CAT | MR105ZZ | 2.4 | [arm/forearm.py:64](arm/forearm.py#L64) body_rod2 |
| LEVEL | Wrist_Level_Member_CF3 | CF | custom: 3 mm CF plate (DXF), hex af19 | 13.3 | [arm/wrist.py:55](arm/wrist.py#L55) body_level |
| LEVEL | Level_Hub_Wrist | AL | custom: 6061 turned hub, hex key af19, 6700 seat | 3.6 | [arm/forearm.py:31](arm/forearm.py#L31) level_hub |
| LEVEL | Washer_Dv2_head | SHIM | custom: 301 SS shim stock 0.5, laser cut | 0.1 | [arm/forearm.py:41](arm/forearm.py#L41) v2_pin |
| LEVEL | Washer_PTFE_Dv2 | PTFE | custom: PTFE sheet 1.0, laser cut | 0.1 | [arm/forearm.py:43](arm/forearm.py#L43) v2_pin |
| LEVEL | Wrist_Servo_Cradle | PRINT | custom: PETG-CF print, 4x M3 heat-set inserts | 17.6 | [arm/wrist.py:62](arm/wrist.py#L62) body_level |
| LEVEL | Level_Hub_Wrist_Brg_6700 | CAT | 6700ZZ | 2.0 | [arm/forearm.py:32](arm/forearm.py#L32) level_hub |
| LEVEL | SB5x8_Dv2 | CAT | SB5 | 4.0 | [arm/forearm.py:49](arm/forearm.py#L49) v2_pin |
| LEVEL | Nyloc_M4_Dv2 | CAT | NYLOC | 0.5 | [arm/forearm.py:50](arm/forearm.py#L50) v2_pin |
| LEVEL | J3_Wrist_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/wrist.py:59](arm/wrist.py#L59) body_level |
| LEVEL | PAN_M2x12_J (x4) | CAT | PAN-M2x12 | 1.2 | [arm/core.py:328](arm/core.py#L328) sts_case_screws |
| LEVEL | Insert_M3_j3cradle (x4) | CAT | INSERT | 1.2 | [arm/wrist.py:67](arm/wrist.py#L67) body_level |
| LEVEL | CSK_M3x6_level (x4) | CAT | CSK | 4.0 | [arm/wrist.py:69](arm/wrist.py#L69) body_level |
| GRIPPER | Wrist_Shaft_D10x71 | STEEL | custom: cut from McMaster 6112K47 D10 h6 rod, D6x4 ground step, D-flats, e-clip groove | 40.7 | [arm/wrist.py:154](arm/wrist.py#L154) body_gripper |
| GRIPPER | Wrist_Shaft_Coupler | AL | custom: 6061, D6 D-bore on the shaft step, 4x M3 clearance (horn) | 2.1 | [arm/wrist.py:164](arm/wrist.py#L164) body_gripper |
| GRIPPER | Clevis_L_CF3 | CF | custom: 3 mm CF plate (DXF), D-bore, 4x csk | 18.1 | [arm/wrist.py:179](arm/wrist.py#L179) body_gripper |
| GRIPPER | Clevis_R_CF3 | CF | custom: 3 mm CF plate (DXF), plain D10.15 bore | 18.1 | [arm/wrist.py:179](arm/wrist.py#L179) body_gripper |
| GRIPPER | Roll_Housing | PRINT | custom: PETG-CF print, M3 inserts | 27.5 | [arm/wrist.py:221](arm/wrist.py#L221) body_gripper |
| GRIPPER | Eclip_D10_wrist | CAT | ECLIP | 0.3 | [arm/wrist.py:156](arm/wrist.py#L156) body_gripper |
| GRIPPER | Servo_Horn_25T_pitch | CAT | HORN-25T | 3.0 | [arm/wrist.py:157](arm/wrist.py#L157) body_gripper |
| GRIPPER | BHCS_M3x5_horn (x4) | CAT | BHCS | 4.0 | [arm/wrist.py:167](arm/wrist.py#L167) body_gripper |
| GRIPPER | CSK_M3x6_clevis_L (x4) | CAT | CSK | 4.0 | [arm/wrist.py:183](arm/wrist.py#L183) body_gripper |
| GRIPPER | Insert_M3_clevis_L (x8) | CAT | INSERT | 2.4 | [arm/wrist.py:187](arm/wrist.py#L187) body_gripper |
| GRIPPER | BHCS_M3x6_clevis_R (x4) | CAT | BHCS | 4.0 | [arm/wrist.py:185](arm/wrist.py#L185) body_gripper |
| GRIPPER | J4_Roll_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/wrist.py:224](arm/wrist.py#L224) body_gripper |
| GRIPPER | PAN_M2x12_J (x4) | CAT | PAN-M2x12 | 1.2 | [arm/wrist.py:227](arm/wrist.py#L227) body_gripper |
| GRIPPER | Brg_Roll_6704 | CAT | 6704ZZ | 6.0 | [arm/wrist.py:232](arm/wrist.py#L232) body_gripper |
| HEAD | Roll_Hub | AL | custom: 6061 turned, D20 journal in 6704 | 17.3 | [arm/wrist.py:126](arm/wrist.py#L126) roll_hub_parts |
| HEAD | Gripper_Palm | PRINT | custom: PETG-CF print (concept) | 61.6 | [arm/grippers/fourbar.py:169](arm/grippers/fourbar.py#L169) body_fb_palm |
| HEAD | Servo_Horn_25T_roll | CAT | HORN-25T | 3.0 | [arm/wrist.py:112](arm/wrist.py#L112) roll_hub_parts |
| HEAD | SET_M3x5_rollhorn (x4) | CAT | SET | 1.2 | [arm/wrist.py:130](arm/wrist.py#L130) roll_hub_parts |
| HEAD | BHCS_M3x10_rollhub (x5) | CAT | BHCS | 5.0 | [arm/wrist.py:99](arm/wrist.py#L99) _xscrew |
| HEAD | Grip_Servo_STS3215 | CAT | STS3215 | 60.0 | [arm/grippers/fourbar.py:87](arm/grippers/fourbar.py#L87) body_fb_palm |
| HEAD | PAN_M2x12_grip (x4) | CAT | PAN-M2x12 | 1.2 | [arm/grippers/fourbar.py:166](arm/grippers/fourbar.py#L166) body_fb_palm |
| HEAD | Pin_D4x14_ground_LI (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:179](arm/grippers/fourbar.py#L179) body_fb_palm |
| HEAD | Pin_D4x30_ground_RD | CAT | PIN-D4x30 | 3.0 | [arm/grippers/fourbar.py:179](arm/grippers/fourbar.py#L179) body_fb_palm |
| HEAD | Pin_D4x8_ground_bot_LD (x4) | CAT | PIN-D4x8 | 3.2 | [arm/grippers/fourbar.py:183](arm/grippers/fourbar.py#L183) body_fb_palm |
| HEAD | Torsion_Spring_Open | CAT | 9271K56 | 3.5 | [arm/grippers/fourbar.py:186](arm/grippers/fourbar.py#L186) body_fb_palm |
| JAW_L | Jaw_Block_L | PRINT | custom: PETG-CF print (concept) | 52.4 | [arm/grippers/fourbar.py:393](arm/grippers/fourbar.py#L393) body_fb_jaw |
| JAW_L | Grip_Rubber_L | RUBBER | custom: 1.6 mm solid neoprene sheet (40-60A), bonded (transfer tape or CA) on the jaw bloc | 4.8 | [arm/grippers/fourbar.py:398](arm/grippers/fourbar.py#L398) body_fb_jaw |
| JAW_L | Pin_D4x14_coupler_L (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:404](arm/grippers/fourbar.py#L404) body_fb_jaw |
| JAW_L | Pin_D4x14_coupler_bot_L (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:407](arm/grippers/fourbar.py#L407) body_fb_jaw |
| JAW_R | Jaw_Block_R | PRINT | custom: PETG-CF print (concept) | 52.4 | [arm/grippers/fourbar.py:393](arm/grippers/fourbar.py#L393) body_fb_jaw |
| JAW_R | Grip_Rubber_R | RUBBER | custom: 1.6 mm solid neoprene sheet (40-60A), bonded (transfer tape or CA) on the jaw bloc | 4.8 | [arm/grippers/fourbar.py:398](arm/grippers/fourbar.py#L398) body_fb_jaw |
| JAW_R | Pin_D4x14_coupler_R (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:404](arm/grippers/fourbar.py#L404) body_fb_jaw |
| JAW_R | Pin_D4x14_coupler_bot_R (x2) | CAT | PIN-D4x14 | 2.8 | [arm/grippers/fourbar.py:407](arm/grippers/fourbar.py#L407) body_fb_jaw |
| LK_LD | Link_LD_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.6 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Link_LD_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Link_LD_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LD | Sector_m1_77T_L | PRINT | custom: POM/PA12 sector gear m1 77T, 5 thick (concept) | 3.4 | [arm/grippers/fourbar.py:232](arm/grippers/fourbar.py#L232) body_fb_link |
| LK_LD | CSK_M3x6_grip_horn (x2) | CAT | CSK | 2.0 | [arm/grippers/fourbar.py:212](arm/grippers/fourbar.py#L212) body_fb_link |
| LK_LD | Washer_LD | CAT | WASHER-D4 | 0.3 | [arm/grippers/fourbar.py:235](arm/grippers/fourbar.py#L235) body_fb_link |
| LK_LD | Servo_Horn_STS_disc | CAT | HORN-25T | 3.0 | [arm/grippers/fourbar.py:244](arm/grippers/fourbar.py#L244) body_fb_link |
| LK_LD | BHCS_M3x6_grip_spline | CAT | BHCS | 1.0 | [arm/grippers/fourbar.py:245](arm/grippers/fourbar.py#L245) body_fb_link |
| LK_LD | Pin_D4x17_ground_LD | CAT | PIN-D4x17 | 1.7 | [arm/grippers/fourbar.py:248](arm/grippers/fourbar.py#L248) body_fb_link |
| LK_LI | Link_LI_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LI | Link_LI_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_LI | Link_LI_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Link_RD_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RD | Sector_m1_77T_R | PRINT | custom: POM/PA12 sector gear m1 77T, 5 thick (concept) | 3.4 | [arm/grippers/fourbar.py:232](arm/grippers/fourbar.py#L232) body_fb_link |
| LK_RD | Washer_RD | CAT | WASHER-D4 | 0.3 | [arm/grippers/fourbar.py:235](arm/grippers/fourbar.py#L235) body_fb_link |
| LK_RI | Link_RI_lo_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RI | Link_RI_hi_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |
| LK_RI | Link_RI_bot_CF3 | CF | custom: 3 mm CF plate (concept) | 2.4 | [arm/grippers/fourbar.py:215](arm/grippers/fourbar.py#L215) body_fb_link |

