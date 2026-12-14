# ANSORI HL960 Wheel Loader: validation report

All checks below were run **inside Revit 2025 on the saved family** (`ANSORI_HL960_Wheel_Loader.rfa`, release v04) by `wl_main.py` (QA functions). Raw results: `wl_qa.json`.

## Summary

| Check | Result |
|---|---|
| Parameter flex (Revit geometry delta vs expected) | 24 / 24 pass |
| Host configuration states (angles, reported values, strokes, wheels, steering pins, height, length, clashes) | 29 / 29 pass |
| Front-frame kinematic poses (joint closure + clashes) | 26 / 26 pass, max joint error 0.0000 m / 0.000 deg |
| Rear-frame variants (clashes) | 4 / 4 pass |
| Part clashes, host states | 0 in every state (675 solids, pairwise solid intersection) |
| Bucket capacity: Revit solid = formula = Python | 3 / 3 types match to 0.0001 m3 |
| Materials | 21, all WL_; no solid outside the set |
| LOD | Coarse 249 / Medium 518 / Fine 675 solids |
| Close and reopen | 239 parameters, none missing; 3 types; articulation still flexes after reopen (40 deg) |
| Branding | No Hyundai text in any string parameter or type name after reopen (0 found) |
| Geometry source (main + 22 nested files) | 0 import instances, DirectShapes, free-form elements or CAD links |
| Text in all 23 files | Model text is only ANSORI and HL960; no element string parameter contains Hyundai |

Additional check (outside the automated set): Rim_Diameter 0.635 -> 0.70 m and Tread_Depth 0.045 -> 0.06 m both change the tyre and rim solids in the host.

## Parameter flex

| Parameter | Test value | Measured | Expected delta | Revit delta | Pass |
|---|---|---|---|---|---|
| Front_Track_Width | 2.3 | front WL_Tyre_Rubber ymax | +0.0700 | +0.0700 | yes |
| Rear_Track_Width | 2.3 | rear WL_Tyre_Rubber ymax | +0.0700 | +0.0700 | yes |
| Tyre_Width | 0.65 | front WL_Tyre_Rubber ymax | +0.0265 | +0.0265 | yes |
| Tyre_Width | 0.65 | rear WL_Tyre_Rubber ymin | -0.0265 | -0.0265 | yes |
| Front_Tyre_Diameter | 1.7 | front WL_Tyre_Rubber zmax | +0.0850 | +0.0846 | yes |
| Front_Tyre_Diameter | 1.7 | front WL_Tyre_Rubber zmin | +0.0000 | +0.0004 | yes |
| Rear_Tyre_Diameter | 1.7 | rear WL_Tyre_Rubber zmax | +0.0850 | +0.0846 | yes |
| Front_Axle_Position | 1.8 | front WL_Tyre_Rubber xcen | +0.1500 | +0.1500 | yes |
| Rear_Axle_Position | 1.8 | rear WL_Tyre_Rubber xcen | -0.1500 | -0.1500 | yes |
| Ground_Clearance | 0.45 | front WL_Axle_Charcoal zmin | +0.0400 | +0.0414 | yes |
| Ground_Clearance | 0.45 | rear WL_Axle_Charcoal zmin | +0.0400 | +0.0414 | yes |
| Articulation_Pivot_Height | 1.0 | joint all zmax | +0.0400 | +0.0400 | yes |
| Articulation_Pivot_Height | 1.0 | joint all zmin | +0.0400 | +0.0400 | yes |
| Cabin_Height | 1.85 | rear WL_Glass_Tinted zmax | +0.1000 | +0.1000 | yes |
| Cabin_Width | 1.6 | rear WL_Glass_Tinted ymax | +0.0500 | +0.0500 | yes |
| Cabin_Length | 1.7 | rear WL_Glass_Tinted xmin | -0.1000 | -0.1000 | yes |
| Cabin_Length | 1.7 | rear all xmin | -0.1000 | -0.1000 | yes |
| Engine_Compartment_Length | 1.3 | rear all xmin | -0.1300 | -0.1300 | yes |
| Engine_Compartment_Length | 1.3 | rear WL_Radiator_Core xmin | -0.1300 | -0.1300 | yes |
| Rear_Counterweight_Length | 0.55 | rear all xmin | -0.1000 | -0.1000 | yes |
| Bucket_Width | 3.0 | front WL_Wear_Steel ymax | +0.0500 | +0.0500 | yes |
| Bucket_Depth | 1.46 | front WL_Wear_Steel xmax | +0.0682 | +0.0682 | yes |
| Bucket_Height | 1.29 | front WL_Charcoal zmax | +0.0546 | +0.0546 | yes |
| Loader_Arm_Length | 2.95 | front WL_Wear_Steel xmax | +0.0953 | +0.0953 | yes |

Tolerance 2 mm (the 0.4 mm diameter residues come from tread lug faceting).

## Host configuration states

Each state sets the parameters, regenerates, then measures the actual Revit geometry: effective angles vs the clamp model, reported values vs `pose()` in Python, cylinder strokes within the brochure strokes, wheel centroids on their axles and touching the ground, steering cylinder pins on the frame pins, lowest point, measured height and length vs the formulas, and pairwise clashes between all solids.

| State | Type | Lift / bucket / artic (deg) | Height (m) | Overall_Length (m) | Edge height (m) | Clashes | Pass |
|---|---|---|---|---|---|---|---|
| default (manual carry) | 3.3 m3 GP bucket | -33.99 / 47.00 / 0.0 | 3.580 | 8.0208 | 1.26 | 0 | yes |
| manual lift 10, bucket 20, artic 20 | 3.3 m3 GP bucket | 10.00 / 20.00 / 20.0 | 3.712 | 8.6827 | 2.6658 | 0 | yes |
| clamp lift 60 | 3.3 m3 GP bucket | 46.46 / 47.00 / 0.0 | 5.469 | 7.6233 | 4.9 | 0 | yes |
| clamp bucket -70 at lift 0 | 3.3 m3 GP bucket | 0.00 / -49.05 / 0.0 | 3.580 | 8.5563 | 0.6851 | 0 | yes |
| clamp bucket 70 at lift 0 | 3.3 m3 GP bucket | 0.00 / 41.50 / 0.0 | 3.580 | 8.5755 | 2.7178 | 0 | yes |
| ground limit: lowered, bucket -30 | 3.3 m3 GP bucket | -35.59 / 0.00 / 0.0 | 3.580 | 8.1474 | 0.0 | 0 | yes |
| clamp artic 55 | 3.3 m3 GP bucket | -33.99 / 47.00 / 40.0 | 3.580 | 8.0208 | 1.26 | 0 | yes |
| clamp artic -55 | 3.3 m3 GP bucket | -33.99 / 47.00 / -40.0 | 3.580 | 8.0208 | 1.26 | 0 | yes |
| Loader_Arm_Length 2.95, lowered | 3.3 m3 GP bucket | -34.01 / 0.00 / 0.0 | 3.580 | 8.2874 | 0.0 | 0 | yes |
| articulated left + fully raised | 3.3 m3 GP bucket | 46.46 / 60.00 / 40.0 | 5.471 | 7.4114 | 5.1694 | 0 | yes |
| articulated right + lowered dump | 3.3 m3 GP bucket | -35.59 / 0.00 / -40.0 | 3.580 | 8.1474 | 0.0 | 0 | yes |
| preset 1 Arms lowered, bucket on the ground | 3.3 m3 GP bucket | -35.59 / 0.00 / 0.0 | 3.580 | 8.1474 | -0.0 | 0 | yes |
| preset 2 Arms partly raised | 3.3 m3 GP bucket | 0.00 / 10.00 / 0.0 | 3.580 | 8.7243 | 1.9096 | 0 | yes |
| preset 3 Arms fully raised | 3.3 m3 GP bucket | 46.46 / 40.00 / 0.0 | 5.439 | 7.7105 | 4.7371 | 0 | yes |
| preset 4 Bucket carry | 3.3 m3 GP bucket | -33.99 / 47.00 / 0.0 | 3.580 | 8.0208 | 1.26 | 0 | yes |
| preset 5 Bucket dump (max lift) | 3.3 m3 GP bucket | 46.46 / -25.00 / 0.0 | 4.748 | 7.6833 | 3.1255 | 0 | yes |
| preset 6 Bucket rolled back (at ground) | 3.3 m3 GP bucket | -35.59 / 42.00 / 0.0 | 3.580 | 8.04 | 1.0797 | 0 | yes |
| preset 7 Bucket fully dumped (max lift) | 3.3 m3 GP bucket | 46.46 / -50.00 / 0.0 | 4.597 | 7.669 | 2.7295 | 0 | yes |
| preset 8 Articulation straight (carry) | 3.3 m3 GP bucket | -33.99 / 47.00 / 0.0 | 3.580 | 8.0208 | 1.26 | 0 | yes |
| preset 9 Articulated left 40 deg (carry) | 3.3 m3 GP bucket | -33.99 / 47.00 / 40.0 | 3.580 | 8.0208 | 1.26 | 0 | yes |
| preset 10 Articulated right 40 deg (carry) | 3.3 m3 GP bucket | -33.99 / 47.00 / -40.0 | 3.580 | 8.0208 | 1.26 | 0 | yes |
| preset 1 | 3.0 m3 GP bucket | -35.59 / 0.00 / 0.0 | 3.580 | 8.0974 | -0.0 | 0 | yes |
| preset 3 | 3.0 m3 GP bucket | 46.46 / 40.00 / 0.0 | 5.371 | 7.6722 | 4.7049 | 0 | yes |
| preset 6 | 3.0 m3 GP bucket | -35.59 / 42.00 / 0.0 | 3.580 | 8.0029 | 1.0462 | 0 | yes |
| preset 7 | 3.0 m3 GP bucket | 46.46 / -50.00 / 0.0 | 4.597 | 7.6008 | 2.7678 | 0 | yes |
| preset 1 | 3.6 m3 GP bucket | -35.59 / 0.00 / 0.0 | 3.580 | 8.1974 | -0.0 | 0 | yes |
| preset 3 | 3.6 m3 GP bucket | 46.46 / 40.00 / 0.0 | 5.503 | 7.7488 | 4.7692 | 0 | yes |
| preset 6 | 3.6 m3 GP bucket | -35.59 / 42.00 / 0.0 | 3.580 | 8.0772 | 1.1131 | 0 | yes |
| preset 7 | 3.6 m3 GP bucket | 46.46 / -50.00 / 0.0 | 4.597 | 7.7333 | 2.6912 | 0 | yes |

Steering pin error 0.0000 m and front-frame transform error 0.0000 in all states; height formula error <= 0.001 m; length formula error <= 0.003 m (straight machine).

## Front frame kinematics

| Pose | Lift stroke (m) | Tilt stroke (m) | Joint error | Clashes | Pass |
|---|---|---|---|---|---|
| preset 1 Arms lowered, bucket on the ground | 0.0000 | 0.2903 | 0.0000 m / 0.000 deg | 0 | yes |
| preset 2 Arms partly raised | 0.4230 | 0.2975 | 0.0000 m / 0.000 deg | 0 | yes |
| preset 3 Arms fully raised | 0.7651 | 0.3088 | 0.0000 m / 0.000 deg | 0 | yes |
| preset 4 Bucket carry | 0.0209 | 0.4943 | 0.0000 m / 0.000 deg | 0 | yes |
| preset 5 Bucket dump (max lift) | 0.7651 | 0.0798 | 0.0000 m / 0.000 deg | 0 | yes |
| preset 6 Bucket rolled back (at ground) | 0.0000 | 0.4804 | 0.0000 m / 0.000 deg | 0 | yes |
| preset 7 Bucket fully dumped (max lift) | 0.7651 | 0.0547 | 0.0000 m / 0.000 deg | 0 | yes |
| lift -35.6 bucket min 0.0 | 0.0000 | 0.2903 | 0.0000 m / 0.000 deg | 0 | yes |
| lift -35.6 bucket max 42.0 | 0.0000 | 0.4804 | 0.0000 m / 0.000 deg | 0 | yes |
| lift -20.0 bucket min -30.2 | 0.1975 | 0.0778 | 0.0000 m / 0.000 deg | 0 | yes |
| lift -20.0 bucket max 41.2 | 0.1975 | 0.5295 | 0.0000 m / 0.000 deg | 0 | yes |
| lift 0.0 bucket min -49.1 | 0.4230 | 0.0053 | 0.0000 m / 0.000 deg | 0 | yes |
| lift 0.0 bucket max 41.5 | 0.4230 | 0.5221 | 0.0000 m / 0.000 deg | 0 | yes |
| lift 20.0 bucket min -50.0 | 0.6052 | 0.0248 | 0.0000 m / 0.000 deg | 0 | yes |
| lift 20.0 bucket max 51.5 | 0.6052 | 0.5238 | 0.0000 m / 0.000 deg | 0 | yes |
| lift 46.5 bucket min -50.0 | 0.7651 | 0.0547 | 0.0000 m / 0.000 deg | 0 | yes |
| lift 46.5 bucket max 60.0 | 0.7651 | 0.4364 | 0.0000 m / 0.000 deg | 0 | yes |
| arm 2.95 carry | 0.0209 | 0.4315 | 0.0000 m / 0.000 deg | 0 | yes |
| 3.0 m3 GP bucket lift -35.6 bucket 42.0 | 0.0000 | 0.4804 | 0.0000 m / 0.000 deg | 0 | yes |
| 3.0 m3 GP bucket lift -35.6 bucket 0.0 | 0.0000 | 0.2903 | 0.0000 m / 0.000 deg | 0 | yes |
| 3.0 m3 GP bucket lift 46.5 bucket -50.0 | 0.7651 | 0.0547 | 0.0000 m / 0.000 deg | 0 | yes |
| 3.0 m3 GP bucket lift -34.0 bucket 47.0 | 0.0209 | 0.4943 | 0.0000 m / 0.000 deg | 0 | yes |
| 3.6 m3 GP bucket lift -35.6 bucket 42.0 | 0.0000 | 0.4804 | 0.0000 m / 0.000 deg | 0 | yes |
| 3.6 m3 GP bucket lift -35.6 bucket 0.0 | 0.0000 | 0.2903 | 0.0000 m / 0.000 deg | 0 | yes |
| 3.6 m3 GP bucket lift 46.5 bucket -50.0 | 0.7651 | 0.0547 | 0.0000 m / 0.000 deg | 0 | yes |
| 3.6 m3 GP bucket lift -34.0 bucket 47.0 | 0.0209 | 0.4943 | 0.0000 m / 0.000 deg | 0 | yes |

## Rear frame variants

| Variant | Solids | Clashes | Pass |
|---|---|---|---|
| default | 315 | 0 | yes |
| long cab + engine | 315 | 0 | yes |
| wide cab, high cab | 315 | 0 | yes |
| wide track, wide tyres | 315 | 0 | yes |

## Bucket capacity

| Type | Revit solid struck (m3) | Formula struck | Python struck | Formula heaped | Python heaped |
|---|---|---|---|---|---|
| ANSORI HL960 - 3.0 m3 GP bucket | 2.5938 | 2.5938 | 2.5938 | 3.0020 | 3.0020 |
| ANSORI HL960 - 3.3 m3 GP bucket | 2.8642 | 2.8642 | 2.8642 | 3.3025 | 3.3025 |
| ANSORI HL960 - 3.6 m3 GP bucket | 3.1354 | 3.1354 | 3.1354 | 3.6013 | 3.6013 |

The capacity solid is a hidden extrusion of the struck cross-section (inner profile closed by the strike line from the cutting edge to the top-plate front edge) over the inner width. The heap uses SAE J742: 2:1 heap over the strike length.

## Limitations (honest list)

1. **Dump clearance and reach at max lift are short of the brochure**: 2.790 m vs 2.935 m and 1.095 m vs 1.295 m at 45 deg dump. The hinge pin height (4.105 m) and dump angle match; the difference comes from the estimated bucket geometry (cutting edge 1.46 m from the hinge pin, below the pin line) and the unknown OEM arm geometry.
2. **Struck capacity 2.864 m3** vs 2.90 m3 brochure (-1.2 %); heaped 3.3025 m3 matches.
3. **Operating weight**: the family stores 18,900 kg; the HL960 brochure checked for this report gives 18,800 kg. It is a reference value only.
4. **Tilt linkage near its dead point** at full dump with the arms fully raised (tilt stroke 0.055 m of 0.530 m); it closes correctly but with little mechanical advantage.
5. **Lift cylinder extension at max lift is 0.7651 m**, 0.1 mm over the 0.765 m brochure stroke (rounding of the derived closed length).
6. **Pin E clearance to the tilt cylinder gland is 2.6 mm** in the tightest pose: no clash, but tight.
7. **Steering cylinder stroke (0.6555 m) and pin positions are derived**, not published.
8. **Rear axle oscillation is not modelled** (the rear axle is fixed to the frame).
9. **Fenders and exhaust are fixed geometry**, not driven by their own parameters.
10. **Rear track cannot shrink below the default 2.16 m** with default tyres: the rear fender then hits the cab platform. Widening is validated.
11. **Overall_Length is valid for a straight machine**; when articulated it still reports the straight value (use Envelope_Radius for the plan envelope).
12. **Overall_Height includes the beacon** (3.58 m); the brochure cab height 3.45 m is in Cab_Roof_Height.
13. **Tilt cylinder base T0 was moved** from the first optimiser result to (0.925, 1.70) to clear the bell crank; strokes and clashes were re-verified after the move.
14. **Bucket back wall was moved** 0.25 m in front of the hinge pin to clear the arm nose at full rollback, and the bucket profile retuned (depth 1.36, top 0.78, top-plate edge 1.05) to keep 3.30 m3 heaped.
15. **Tyre deflection is not modelled**: tyres touch the ground at the unloaded radius.
16. Renders are Blender (EEVEE) images of the OBJ geometry exported from the Revit family per state; they show exactly the family geometry and materials, with lighting and colour handled in Blender.
