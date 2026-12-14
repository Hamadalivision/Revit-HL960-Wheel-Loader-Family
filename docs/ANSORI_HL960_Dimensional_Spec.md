# ANSORI HL960 Wheel Loader: dimensional specification

## Variant

The family models the **original HL960** (Tier 3 generation, brochures HL960 / HL960XT), **not the HL960A**. The HL960A has a different engine, cab and partly different dimensions; no HL960A value is used. Where the two HL960 brochure editions differ, the difference is listed below rather than mixed silently.
The XT (high-lift) arm variant is not modelled; its values are listed only for orientation.

Source marks: **V** = verified brochure value, **E** = engineering estimate (not published), **D** = derived by calculation in `wl_design.py`.

## Brochure comparison (3.3 m3 GP bucket type, default dimensions)

| Item | Brochure HL960 | Model | Difference | Note |
|---|---|---|---|---|
| Operating weight | 18,800 kg (HL960 brochure checked for this report) | 18,900 kg (Operating_Weight_Reference) | +100 kg | The design data used 18,900 kg and its source edition could not be re-confirmed; set the type value to 18,800 kg if the checked brochure is the reference. No geometry depends on it |
| Bucket capacity, heaped | 3.30 m3 (V) | 3.3025 m3 | +0.1 % | SAE 2:1 heap, checked against the Revit solid |
| Bucket capacity, struck | 2.90 m3 (V) | 2.8642 m3 | -1.2 % | See limitations |
| Bucket width | 2.90 m (V) | 2.90 m | 0 | |
| Wheelbase | 3.30 m (V) | 3.30 m | 0 | |
| Tread (front and rear) | 2.16 m (V) | 2.16 m | 0 | |
| Width over tyres | 2.77 m (V) | 2.771 m | +1 mm | 0.597 m tyre + 2 x 7 mm sidewall ribs |
| Height to cab roof | 3.45 m (V) | 3.45 m (Cab_Roof_Height) | 0 | Overall_Height 3.58 m includes the beacon |
| Height to exhaust | 3.34 m (V) | 3.34 m | 0 | |
| Ground clearance | 0.41 m (V) | 0.41 m | 0 | |
| Hinge pin height, carry | 0.465 m (V) | 0.465 m | 0 | Lift_Angle_Carry -33.99 deg |
| Hinge pin height, max lift | 4.105 m (V) | 4.105 m | 0 | Lift_Angle_Max 46.46 deg |
| Overall length, bucket on ground | 8.14 m (V) | 8.147 m | +7 mm | Preset 1 |
| Overall length, carry | 8.03 m (V) | 8.021 m | -9 mm | Preset 4 |
| Dump clearance, max lift, 45 deg dump | 2.935 m (V) | 2.790 m | -145 mm | See limitations |
| Reach, max lift, 45 deg dump (from front tyre face) | 1.295 m (V) | 1.095 m | -200 mm | See limitations |
| Reach at 7 ft (2.134 m) edge height, 45 deg dump | 1.825 m (V) | 1.608 m | -217 mm | |
| Dump angle at max lift | 50 deg (V) | 50 deg | 0 | Dump_Angle_Max |
| Rollback at ground / at carry | 42 / 47 deg (V) | 42 / 47 deg | 0 | |
| Articulation angle | 40 deg each side (V) | +-40 deg | 0 | Clamped |
| Lift cylinders | 2 x bore 140, stroke 765 mm (V) | stroke used 0 .. 0.7651 m | +0.1 mm | Closed length 1.4506 m (D) |
| Tilt cylinder | 1 x bore 160, stroke 530 mm (V) | stroke used 0.005 .. 0.5295 m | within | Closed length 1.1831 m (D) |
| Steering cylinders | not published | stroke 0.6555 m (D) | | Closed 1.1236 m at full lock (D) |
| Tyres | 23.5R25 L3 (V) | 1.615 m dia, 0.597 m width, 25 in rim, 45 mm lugs | | Diameter unloaded (E) |

Model values come from the Revit QA run on v04 (`wl_qa.json`) and from `wl_design.py`, which uses the same kinematics as the family formulas.

## Engineering estimates (E)

| Item | Value |
|---|---|
| Arm pivot on the tower (x, z from the articulation axis at ground) | 0.85 m, 2.05 m |
| Loader arm length (pivot to hinge pin) | 2.835 m (D from the brochure hinge heights) |
| Arm centre planes | y = +-0.60 m, plate thickness 0.09 m |
| Articulation hinge pins (lower / upper) | z 0.62 / 1.30 m; pivot height parameter 0.96 m |
| Steering cylinder pins | rear frame (-1.35, +-0.65), front frame (0.10, +-0.50), axis z 0.95 m |
| Cab | 1.60 L x 1.50 W x 1.75 H, front face x = -0.30 m |
| Engine compartment / counterweight | 1.17 m / 0.45 m; rear end 3.532 m behind the articulation axis |
| Z-bar linkage | bell-crank pivot (1.2106, 0.60) arm-local; tilt cylinder base T0 (0.925, 1.70) on the front frame |
| Bucket profile | inner floor 1.36 m, heel radius 0.45 m, back wall at 0.275 m, top 0.78 m, top-plate front edge 1.05 m |

## Bucket types

| Type | Width | Depth | Height | Struck (m3) | Heaped (m3) |
|---|---|---|---|---|---|
| ANSORI HL960 - 3.0 m3 GP bucket | 2.90 | 1.41 | 1.252 | 2.5938 | 3.0020 |
| ANSORI HL960 - 3.3 m3 GP bucket | 2.90 | 1.31 | 1.163 | 2.8642 | 3.3025 |
| ANSORI HL960 - 3.6 m3 GP bucket | 2.90 | 1.36 | 1.210 | 3.1354 | 3.6013 |

The 3.0 and 3.6 m3 types are proportional variants of the modelled 3.3 m3 GP bucket (same width, different depth and height), not catalogue buckets.
