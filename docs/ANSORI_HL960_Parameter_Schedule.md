# ANSORI HL960 Wheel Loader: parameter schedule

Family: `ANSORI_HL960_Wheel_Loader.rfa` (Revit 2025, Generic Model, 239 parameters, 3 types). Release = v04.

Every parameter requested in the brief is listed. **Driving** parameters change geometry directly. **Reported** parameters are formula read-outs of the posed geometry. They cannot be typed in, because driving both an angle and the matching cylinder extension (or a position) would over-constrain the mechanism. Values are the family defaults; where the three bucket types differ they are shown as 3.0 / 3.3 / 3.6 m3.

| Parameter | Role | Unit | Default | Meaning | Geometric effect |
|---|---|---|---|---|---|
| Overall_Length | reported | m | 7.9867 / 8.0208 / 8.0549 | Front-most point (bucket edge, bucket top, linkage, fender) + rear-most point (counterweight) | Read-out of the posed geometry; valid for a straight machine |
| Overall_Width | reported | m | 2.9 | max(width over tyres, bucket width) | Read-out |
| Overall_Height | reported | m | 3.58 | Highest of beacon (3.58 m), exhaust (3.34 m), arm, linkage and bucket tops | Read-out; includes the beacon (cab roof is Cab_Roof_Height = 3.45 m) |
| Operating_Weight_Reference | type, reference | kg | 18900.0 | Operating weight of the reference machine | None: a mass value for schedules (the only non-geometric value requested by the brief) |
| Ground_Clearance | driving | m | 0.41 | Underside of the axle housings above ground | Moves both axle housings and their underside |
| Wheelbase | reported | m | 3.3 | Front_Axle_Position + Rear_Axle_Position | Read-out |
| Front_Tyre_Diameter | driving | m | 1.615 | Outside diameter of the front tyres (23.5R25) | Scales tyre, tread lugs and wheel centre height; tyre stays on the ground |
| Rear_Tyre_Diameter | driving | m | 1.615 | Outside diameter of the rear tyres | Scales rear tyres and tread |
| Tyre_Width | driving | m | 0.597 | Tyre section width | Moves both tyre side walls and the lug ends |
| Rim_Diameter | driving | m | 0.635 | Rim diameter (25 in) | Rim, bead seat and hub ring |
| Front_Track_Width | driving | m | 2.16 | Tyre centre-to-centre distance, front | Moves both front wheels and the axle ends |
| Rear_Track_Width | driving | m | 2.16 | Tyre centre-to-centre distance, rear | Moves both rear wheels and the axle ends |
| Front_Axle_Position | driving | m | 1.65 | Articulation axis to front axle | Moves the front axle and wheels |
| Rear_Axle_Position | driving | m | 1.65 | Articulation axis to rear axle | Moves the rear axle and wheels |
| Articulation_Angle | driving | deg | 0.0 | Front frame steer angle, + = left (clamped to +-40 deg; presets 9/10 override) | Rotates the whole front frame, arms, linkage and bucket about the hinge; both steering cylinders follow |
| Articulation_Pivot_Height | driving | m | 0.96 | Height of the articulation hinge centre | Moves the hinge pins, ears and steering cylinder plane |
| Steering_Cylinder_Extension | reported | m | 0.3341 | Left steering cylinder pin-to-pin - closed length 1.1236 m | Read-out; cylinder stretches with it |
| Loader_Arm_Length | driving | m | 2.835 | Arm pivot pin to bucket hinge pin | Stretches both arms; moves cross tube, linkage, bucket |
| Loader_Arm_Height | reported | m | 0.465 | Bucket hinge pin height above ground | Read-out |
| Loader_Arm_Position | reported | m | 3.2005 | Bucket hinge pin distance in front of the articulation axis | Read-out |
| Lift_Angle | driving | deg | -33.9924 | Arm line (pivot to hinge pin) above horizontal (clamped to -35.59..46.46 deg) | Rotates arms; lift cylinders, bell crank, link and bucket follow |
| Lift_Cylinder_Extension | reported | m | 0.0209 | Lift cylinder pin-to-pin - closed length 1.4506 m | Read-out; both lift cylinders stretch |
| Bucket_Width | type, driving | m | 2.9 | Overall bucket width including side cutting edges | Moves bucket side plates, edge, wear strips |
| Bucket_Height | type, driving | m | 1.163 / 1.21 / 1.252 | Bucket outer floor to spill plate top | Moves top plate, back plate, spill guard; changes capacity |
| Bucket_Depth | type, driving | m | 1.31 / 1.36 / 1.41 | Hinge pin to cutting edge line (along the floor) | Moves cutting edge, floor, top plate front edge; changes capacity |
| Bucket_Capacity | reported | m3 | 3.002 / 3.3025 / 3.6013 | SAE heaped capacity (2:1 heap) from struck area x inner width | Read-out; checked against the Revit solid of the capacity body |
| Bucket_Tilt_Angle | driving | deg | 47.0 | Bucket floor angle to horizontal, + = rolled back (clamped by lift-dependent rollback / dump limits and the ground) | Rotates the bucket; tilt link, bell crank and tilt cylinder close the Z-bar |
| Bucket_Position | reported | m | 1.2234 / 1.26 / 1.2965 | Cutting edge height above ground | Read-out |
| Left_Lift_Cylinder_Extension | reported | m | 0.0209 | = Lift_Cylinder_Extension | Read-out |
| Right_Lift_Cylinder_Extension | reported | m | 0.0209 | = Lift_Cylinder_Extension | Read-out |
| Tilt_Cylinder_Extension | reported | m | 0.4943 | Tilt cylinder pin-to-pin - closed length 1.1831 m | Read-out; cylinder stretches |
| Cabin_Width | driving | m | 1.5 | ROPS cab width | Moves both cab sides, glass, door, mirrors |
| Cabin_Height | driving | m | 1.75 | Cab floor to roof | Moves roof, glass top, beacon, lights |
| Cabin_Length | driving | m | 1.6 | Cab front to back | Moves cab back; pushes engine compartment and counterweight rearwards |
| Rear_Counterweight_Length | driving | m | 0.45 | Counterweight length | Moves the rear end, lights, hitch |
| Engine_Compartment_Length | driving | m | 1.17 | Cab back to rear grille | Moves the hood rear end, grille, radiator, counterweight |
| Configuration_Preset | driving | - | 0 | 0 = manual; 1..10 = presets below | Overrides Lift_Angle, Bucket_Tilt_Angle and Articulation_Angle |

## Additional parameters

| Parameter | Role | Default | Meaning |
|---|---|---|---|
| Steering_Cylinder_Extension_Right | reported | 0.3341 | Right steering cylinder extension |
| Tread_Depth | driving | 0.045 | Tyre lug height (L3 tread) |
| Cab_Roof_Height | reported | 3.45 | Cab roof above ground (3.45 m brochure) |
| Bucket_Struck_Capacity | reported | 2.5938 / 2.8642 / 3.1354 | Struck capacity (SAE J742 struck area x inner width) |
| Bucket_Reach_From_Pivot | reported | 4.4547 / 4.4888 / 4.5229 | Cutting edge distance in front of the articulation axis |
| Width_Over_Tyres | reported | 2.771 | max(track) + tyre width + 2 x 7 mm side ribs |
| Lift_Angle_Min | formula | -35.5921 | Lowest arm angle: hinge pin at 0.40 m |
| Lift_Angle_Max | fixed | 46.4578 | Hinge pin at 4.105 m |
| Lift_Angle_Carry | fixed | -33.9924 | Carry position: hinge pin at 0.465 m |
| Articulation_Angle_Max | fixed | 40.0 | 40 deg each side |
| Dump_Angle_Max | fixed | -50.0 | -50 deg (dump at max lift) |
| Rollback_At_Ground | fixed | 42.0 | 42 deg |
| Rollback_At_Carry | fixed | 47.0 | 47 deg |
| Rollback_Max_Raised | fixed | 60.0 | 60 deg |
| Show_Capacity_Volume | switch | 0 | Shows the bucket capacity solid (used by the capacity check) |
| Envelope_Radius | reported | 4.4547 / 4.4888 / 4.5229 | Plan radius of the machine envelope (EZ exclusion-zone ring) |

Material parameters (33, instance, *Material*): Body, Frame, Arm, Bucket, Edge, Cylinder, Rod, Pin, Hose, Tyre, Rim, Hub, Axle, Glass, CabFrame, Seat, Handrail, Step, Grille, Radiator, Engine, Exhaust, Counterweight, Light, Amber, Red, Mirror, Handle, Seal, Stud, Trim, Brand, Capacity.

EZ_ exclusion-zone parameters (17): EZ_ID, EZ_Class, EZ_EquipmentType, EZ_Role, EZ_AssignedTo, EZ_MakeModel, EZ_SourceRef, EZ_MachineLength / Width / Height, EZ_MaxHeight, EZ_MaxReach, EZ_TailSwingRadius, EZ_TurningRadius, EZ_BoomLength, EZ_CabEyeHeight, EZ_HasAntiDropDevice. Formula-linked to the reported values above.

The remaining parameters (Data group: K*, Top*, FrontMost*, Preset*_*, Steer*, JS*, Bk*) are internal kinematic formulas that solve the Z-bar linkage, the steering cylinders and the envelope. All formulas are in `family_parameters.json` and `ANSORI_HL960_Parameter_Schedule.csv`.

## Configuration presets

| Preset | Name | Lift (deg) | Bucket floor (deg) | Articulation (deg) |
|---|---|---|---|---|
| 1 | Arms lowered, bucket on the ground | -35.5921 | 0.0 | 0.0 |
| 2 | Arms partly raised | 0.0 | 10.0 | 0.0 |
| 3 | Arms fully raised | 46.4578 | 40.0 | 0.0 |
| 4 | Bucket carry | -33.9924 | 47.0 | 0.0 |
| 5 | Bucket dump (max lift) | 46.4578 | -25.0 | 0.0 |
| 6 | Bucket rolled back (at ground) | -35.5921 | 42.0 | 0.0 |
| 7 | Bucket fully dumped (max lift) | 46.4578 | -50.0 | 0.0 |
| 8 | Articulation straight (carry) | -33.9924 | 47.0 | 0.0 |
| 9 | Articulated left 40 deg (carry) | -33.9924 | 47.0 | 40.0 |
| 10 | Articulated right 40 deg (carry) | -33.9924 | 47.0 | -40.0 |

Every value passes through the same clamps as manual input, so a preset can never put the machine into an impossible pose.
