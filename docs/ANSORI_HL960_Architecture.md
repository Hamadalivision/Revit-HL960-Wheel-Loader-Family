# ANSORI HL960 Wheel Loader: family architecture

Revit 2025 Generic Model family, built entirely by script (`scripts/`). Every solid is a native Revit extrusion or model text, or a nested family instance. There is no mesh, OBJ, IFC import, DirectShape or image anywhere in the family.

## Coordinate system

Origin = articulation (hinge) axis at ground level. +X = forward (bucket end), +Y = machine left, Z up. The rear frame is the reference frame; the front frame turns about the vertical hinge axis by Articulation_Angle (positive = left, counter-clockwise from above).

## Nesting tree

```
  ANSORI_HL960_Wheel_Loader (host; origin = articulation axis at ground, +X = forward, rear frame = reference)
    WL_RearChassis           rear frame, hinge clevis, steering brackets, engine compartment, radiator, grilles,
                             exhaust, intake, counterweight, lights, steps, handrails, tanks, HL960 / ANSORI text
      WL_Axle_Rear           axle housing, differential, brakes, hubs, rear fenders
        WL_Wheel x 2         tyre (crown, shoulders, sidewalls, bead), 44 tread lugs, rim, lock ring, disc, hub, studs
          WL_TreadLug_A / _B
      WL_Cabin               ROPS frame, roof, glass, door, handle, mirrors, wiper, lights, beacon, seat, steering
                             wheel, levers, dashboard, pedals
    WL_ArticulationJoint     upper / lower hinge pins, bearing caps, swivel hoses (on the articulation axis)
    articulation reference line (angle = Articulation_Angle, clamped +-40 deg)
      WL_FrontChassis        front frame, loader towers, hinge lugs, cylinder brackets, bumper, lights, steps
        WL_Axle_Front        axle housing, differential, brakes, hubs, front fenders
          WL_Wheel x 2
        loader rig (reference lines pinned to formula-driven planes, Z-bar kinematics):
          WL_LiftArm_L / _R  (ANSORI text)      A -> B
          WL_CrossTube                           A -> B
          WL_BellCrank                           R -> E   (E from the four-bar closure)
          WL_TiltLink                            E -> D
          WL_Bucket                              B -> floor direction
          WL_LiftCylinder x 2                    C0 -> LE
          WL_TiltCylinder                        T0 -> K
    WL_SteeringCylinder x 2  plan reference lines from the rear-frame pins to the rotating front-frame pins
```

22 nested families are delivered in `family/nested/` (WL_LiftArm_L / _R are mirror builds; WL_Text_* are model-text families so the brand can be edited in one place).

## How articulation works

* A plan reference line through the origin carries WL_FrontChassis (hosted on the line's reference). An angular dimension to the centre-left/right plane is labelled `ArtDim = Angle90 - ArtEff`, so the dimension never goes negative.
* `ArtEff` is the clamped articulation: `Configuration_Preset` selects a preset value or the manual Articulation_Angle (`ArtSel`), and the clamp limits it to +-Articulation_Angle_Max.
* The two steering cylinders are plan reference lines on the sketch plane of the horizontal reference plane `SteerZH` (= Articulation_Pivot_Height - 10 mm). Their rear ends sit on fixed planes (`SteerRX`, `SteerRY`); their front ends sit on formula planes `JSLx/JSLy/JSRx/JSRy` that place the front-frame pin at the rotated position (offset by `RigDatum` = 14 m so the plane offsets stay positive). The cylinder families stretch to `SteerLenL/R`, so the cylinders always connect the actual pins.

## How the loader linkage works (Z-bar)

* The lift angle `LiftAng` (clamped) rotates both arms about pivot A. Bucket hinge pin B = A + Loader_Arm_Length at LiftAng.
* The bucket floor angle `BkAng` (clamped between a lift-dependent dump limit, a ground limit `BkGround` and a lift-dependent rollback limit) rotates the bucket about B; bucket link pin D follows.
* The bell crank pivot R rides on the arm. Its upper pin E is found by closing the four-bar R-E-D (circle intersection, `KEa`, `KEh` formulas), and its lower pin K by rotating R-E by the crank angle. The tilt link (E-D), the bell crank (R-E-K) and the tilt cylinder (T0-K) are reference-line hosted families whose ends sit on these formula points.
* Lift cylinders run from the frame pin C0 to the arm eye LE; their extensions are reported as `Lift_Cylinder_Extension` (left = right).
* `wl_design.py` contains the same kinematics in plain Python; QA compares every posed Revit state against it.

## Parameter families

* Driving: dimensions and angles listed in the parameter schedule.
* Reported: formula read-outs (positions, cylinder extensions, overall sizes, capacity). Driving them as well would over-constrain the mechanism.
* Internal: `K*` joint coordinates, `Top*` / `FrontMost*` max-chains for the envelope, `Preset*` tables, `Bk*` bucket limits, steering plane formulas.

## Level of detail

| Revit detail level | LOD | Content | Solids |
|---|---|---|---|
| Coarse | LOD 200 | Main masses: frames, cab, hood, wheels as tyres and rims, arms, bucket, cylinders | 249 |
| Medium | LOD 300 | + tread lugs, grilles, louvres, lights, hoses, handrails, steps, pins | 518 |
| Fine | LOD 350 | + bolts, wheel studs, handles, wiper, cab interior, engine internals | 675 |

## Exclusion-zone data

The family carries the project's `EZ_` parameters (identity, machine size, reach, turning radius) and an `envelope_ring` on the `EZ_Envelope_Visual` subcategory with radius `Envelope_Radius` (the plan envelope of the posed machine). The ring is left out of renders and clash checks.

## Versions

Every build saves an incremental copy (`family/versions/ANSORI_HL960_Wheel_Loader_v01..v04.rfa`) next to the main file. v04 is the release; it moves the hood door handles below the ANSORI hood text.
