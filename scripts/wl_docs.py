import json, re, csv, os, io
U = "/mnt/user-data/uploads/BIM TWIN RESEARCH/PAPER_LLM_EXCLUSION_ZONES_AutCon2027/"
OUTD = "/mnt/project-files/partD/product/ANSORI_HL960_Wheel_Loader_Revit_Family/docs/"
P = json.load(open(U + "06_product/ANSORI_HL960_Wheel_Loader_Revit_Family/family_parameters.json"))
Q = json.load(open(U + "05_code/partE/wl_qa.json"))
src = open("/mnt/project-files/partD/scripts/wl/wl_main.py").read()
i = src.index("REQUIRED = ["); REQ = re.findall(r'"(\w+)"', src[i:src.index("]", i)])
TYPES = ["ANSORI HL960 - 3.0 m3 GP bucket", "ANSORI HL960 - 3.3 m3 GP bucket", "ANSORI HL960 - 3.6 m3 GP bucket"]
T = P["types"]; D = T[TYPES[1]]
PB = {p["name"]: p for p in P["params"]}
UNIT = {"length": "m", "angle": "deg", "volume": "m3", "mass": "kg", "spec.int64": "-", "": "-"}

INFO = {  # role, meaning, geometric effect
 "Overall_Length": ("reported", "Front-most point (bucket edge, bucket top, linkage, fender) + rear-most point (counterweight)", "Read-out of the posed geometry; valid for a straight machine"),
 "Overall_Width": ("reported", "max(width over tyres, bucket width)", "Read-out"),
 "Overall_Height": ("reported", "Highest of beacon (3.58 m), exhaust (3.34 m), arm, linkage and bucket tops", "Read-out; includes the beacon (cab roof is Cab_Roof_Height = 3.45 m)"),
 "Operating_Weight_Reference": ("reference", "Operating weight of the reference machine", "None: a mass value for schedules (the only non-geometric value requested by the brief)"),
 "Ground_Clearance": ("driving", "Underside of the axle housings above ground", "Moves both axle housings and their underside"),
 "Wheelbase": ("reported", "Front_Axle_Position + Rear_Axle_Position", "Read-out"),
 "Front_Tyre_Diameter": ("driving", "Outside diameter of the front tyres (23.5R25)", "Scales tyre, tread lugs and wheel centre height; tyre stays on the ground"),
 "Rear_Tyre_Diameter": ("driving", "Outside diameter of the rear tyres", "Scales rear tyres and tread"),
 "Tyre_Width": ("driving", "Tyre section width", "Moves both tyre side walls and the lug ends"),
 "Rim_Diameter": ("driving", "Rim diameter (25 in)", "Rim, bead seat and hub ring"),
 "Front_Track_Width": ("driving", "Tyre centre-to-centre distance, front", "Moves both front wheels and the axle ends"),
 "Rear_Track_Width": ("driving", "Tyre centre-to-centre distance, rear", "Moves both rear wheels and the axle ends"),
 "Front_Axle_Position": ("driving", "Articulation axis to front axle", "Moves the front axle and wheels"),
 "Rear_Axle_Position": ("driving", "Articulation axis to rear axle", "Moves the rear axle and wheels"),
 "Articulation_Angle": ("driving", "Front frame steer angle, + = left (clamped to +-40 deg; presets 9/10 override)", "Rotates the whole front frame, arms, linkage and bucket about the hinge; both steering cylinders follow"),
 "Articulation_Pivot_Height": ("driving", "Height of the articulation hinge centre", "Moves the hinge pins, ears and steering cylinder plane"),
 "Steering_Cylinder_Extension": ("reported", "Left steering cylinder pin-to-pin - closed length 1.1236 m", "Read-out; cylinder stretches with it"),
 "Loader_Arm_Length": ("driving", "Arm pivot pin to bucket hinge pin", "Stretches both arms; moves cross tube, linkage, bucket"),
 "Loader_Arm_Height": ("reported", "Bucket hinge pin height above ground", "Read-out"),
 "Loader_Arm_Position": ("reported", "Bucket hinge pin distance in front of the articulation axis", "Read-out"),
 "Lift_Angle": ("driving", "Arm line (pivot to hinge pin) above horizontal (clamped to -35.59..46.46 deg)", "Rotates arms; lift cylinders, bell crank, link and bucket follow"),
 "Lift_Cylinder_Extension": ("reported", "Lift cylinder pin-to-pin - closed length 1.4506 m", "Read-out; both lift cylinders stretch"),
 "Bucket_Width": ("type, driving", "Overall bucket width including side cutting edges", "Moves bucket side plates, edge, wear strips"),
 "Bucket_Height": ("type, driving", "Bucket outer floor to spill plate top", "Moves top plate, back plate, spill guard; changes capacity"),
 "Bucket_Depth": ("type, driving", "Hinge pin to cutting edge line (along the floor)", "Moves cutting edge, floor, top plate front edge; changes capacity"),
 "Bucket_Capacity": ("reported", "SAE heaped capacity (2:1 heap) from struck area x inner width", "Read-out; checked against the Revit solid of the capacity body"),
 "Bucket_Tilt_Angle": ("driving", "Bucket floor angle to horizontal, + = rolled back (clamped by lift-dependent rollback / dump limits and the ground)", "Rotates the bucket; tilt link, bell crank and tilt cylinder close the Z-bar"),
 "Bucket_Position": ("reported", "Cutting edge height above ground", "Read-out"),
 "Left_Lift_Cylinder_Extension": ("reported", "= Lift_Cylinder_Extension", "Read-out"),
 "Right_Lift_Cylinder_Extension": ("reported", "= Lift_Cylinder_Extension", "Read-out"),
 "Tilt_Cylinder_Extension": ("reported", "Tilt cylinder pin-to-pin - closed length 1.1831 m", "Read-out; cylinder stretches"),
 "Cabin_Width": ("driving", "ROPS cab width", "Moves both cab sides, glass, door, mirrors"),
 "Cabin_Height": ("driving", "Cab floor to roof", "Moves roof, glass top, beacon, lights"),
 "Cabin_Length": ("driving", "Cab front to back", "Moves cab back; pushes engine compartment and counterweight rearwards"),
 "Rear_Counterweight_Length": ("driving", "Counterweight length", "Moves the rear end, lights, hitch"),
 "Engine_Compartment_Length": ("driving", "Cab back to rear grille", "Moves the hood rear end, grille, radiator, counterweight"),
 "Configuration_Preset": ("driving", "0 = manual; 1..10 = presets below", "Overrides Lift_Angle, Bucket_Tilt_Angle and Articulation_Angle"),
}
def fmt(name):
    vs = []
    for t in TYPES:
        v = T[t].get(name)
        if v not in vs: vs.append(v)
    return " / ".join(str(v) for v in vs)

L = ["# ANSORI HL960 Wheel Loader: parameter schedule", "",
 "Family: `ANSORI_HL960_Wheel_Loader.rfa` (Revit 2025, Generic Model, %d parameters, 3 types). Release = v04." % len(P["params"]), "",
 "Every parameter requested in the brief is listed. **Driving** parameters change geometry directly. **Reported** parameters are formula read-outs of the posed geometry. They cannot be typed in, because driving both an angle and the matching cylinder extension (or a position) would over-constrain the mechanism. Values are the family defaults; where the three bucket types differ they are shown as 3.0 / 3.3 / 3.6 m3.", "",
 "| Parameter | Role | Unit | Default | Meaning | Geometric effect |", "|---|---|---|---|---|---|"]
for r in REQ:
    p = PB[r]; role, mean, eff = INFO[r]
    if not p["instance"] and "type" not in role: role = "type, " + role
    L.append("| %s | %s | %s | %s | %s | %s |" % (r, role, UNIT.get(p["spec"], p["spec"]), fmt(r), mean, eff))
L += ["", "## Additional parameters", "",
 "| Parameter | Role | Default | Meaning |", "|---|---|---|---|"]
EXTRA = [("Steering_Cylinder_Extension_Right", "reported", "Right steering cylinder extension"),
 ("Tread_Depth", "driving", "Tyre lug height (L3 tread)"),
 ("Cab_Roof_Height", "reported", "Cab roof above ground (3.45 m brochure)"),
 ("Bucket_Struck_Capacity", "reported", "Struck capacity (SAE J742 struck area x inner width)"),
 ("Bucket_Reach_From_Pivot", "reported", "Cutting edge distance in front of the articulation axis"),
 ("Width_Over_Tyres", "reported", "max(track) + tyre width + 2 x 7 mm side ribs"),
 ("Lift_Angle_Min", "formula", "Lowest arm angle: hinge pin at 0.40 m"), ("Lift_Angle_Max", "fixed", "Hinge pin at 4.105 m"),
 ("Lift_Angle_Carry", "fixed", "Carry position: hinge pin at 0.465 m"),
 ("Articulation_Angle_Max", "fixed", "40 deg each side"),
 ("Dump_Angle_Max", "fixed", "-50 deg (dump at max lift)"),
 ("Rollback_At_Ground", "fixed", "42 deg"), ("Rollback_At_Carry", "fixed", "47 deg"), ("Rollback_Max_Raised", "fixed", "60 deg"),
 ("Show_Capacity_Volume", "switch", "Shows the bucket capacity solid (used by the capacity check)"),
 ("Envelope_Radius", "reported", "Plan radius of the machine envelope (EZ exclusion-zone ring)")]
for n, role, mean in EXTRA:
    L.append("| %s | %s | %s | %s |" % (n, role, fmt(n), mean))
L += ["", "Material parameters (33, instance, *Material*): Body, Frame, Arm, Bucket, Edge, Cylinder, Rod, Pin, Hose, Tyre, Rim, Hub, Axle, Glass, CabFrame, Seat, Handrail, Step, Grille, Radiator, Engine, Exhaust, Counterweight, Light, Amber, Red, Mirror, Handle, Seal, Stud, Trim, Brand, Capacity.",
 "", "EZ_ exclusion-zone parameters (17): EZ_ID, EZ_Class, EZ_EquipmentType, EZ_Role, EZ_AssignedTo, EZ_MakeModel, EZ_SourceRef, EZ_MachineLength / Width / Height, EZ_MaxHeight, EZ_MaxReach, EZ_TailSwingRadius, EZ_TurningRadius, EZ_BoomLength, EZ_CabEyeHeight, EZ_HasAntiDropDevice. Formula-linked to the reported values above.",
 "", "The remaining parameters (Data group: K*, Top*, FrontMost*, Preset*_*, Steer*, JS*, Bk*) are internal kinematic formulas that solve the Z-bar linkage, the steering cylinders and the envelope. All formulas are in `family_parameters.json` and `ANSORI_HL960_Parameter_Schedule.csv`.",
 "", "## Configuration presets", "", "| Preset | Name | Lift (deg) | Bucket floor (deg) | Articulation (deg) |", "|---|---|---|---|---|"]
for n in range(1, 11):
    nm = re.search(r'\(%d, "([^"]+)"' % n, src).group(1)
    L.append("| %d | %s | %s | %s | %s |" % (n, nm, D["Preset%d_Lift" % n], D["Preset%d_Bucket" % n], D["Preset%d_Artic" % n]))
L += ["", "Every value passes through the same clamps as manual input, so a preset can never put the machine into an impossible pose."]
open(OUTD + "ANSORI_HL960_Parameter_Schedule.md", "w").write("\n".join(L) + "\n")
with open(OUTD + "ANSORI_HL960_Parameter_Schedule.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["Parameter", "Instance/Type", "Group", "Spec", "Formula"] + TYPES)
    for p in sorted(P["params"], key=lambda p: (p["name"] not in REQ, p["group"], p["name"])):
        w.writerow([p["name"], "Instance" if p["instance"] else "Type", p["group"], p["spec"], p["formula"] or ""] + [T[t].get(p["name"]) for t in TYPES])
print("params ok")

# ---------------- material schedule
MAT = [  # name, rgb, parts, params
 ("WL_Ansori_Yellow", "245,180,0", "Front and rear frames, loader towers, lift arms, bell crank, tilt link, hood, fenders, rims, counterweight, handrails, cab roof", "BodyMaterial, FrameMaterial, ArmMaterial, CounterweightMaterial, RimMaterial, HandrailMaterial"),
 ("WL_Charcoal", "45,47,51", "Bucket shell, side plates and top plate, cab ROPS frame, grilles, trims, hubs", "BucketMaterial, CabFrameMaterial, TrimMaterial, GrilleMaterial, HubMaterial"),
 ("WL_Axle_Charcoal", "52,53,56", "Axle housings, differentials, brake housings, axle pads", "AxleMaterial"),
 ("WL_Brand_Charcoal", "24,25,27", "ANSORI text on both lift arms, ANSORI and HL960 on both hood sides, ANSORI on the counterweight", "BrandMaterial"),
 ("WL_Tyre_Rubber", "26,26,28", "Tyre carcass, shoulders, sidewalls and the L3 tread lugs", "TyreMaterial"),
 ("WL_Glass_Tinted", "38,52,62 (45 % transparent)", "Cab glass and door glass", "GlassMaterial"),
 ("WL_Cylinder_Steel", "128,132,138", "Lift, tilt and steering cylinder barrels, caps, glands, eyes", "CylinderMaterial"),
 ("WL_Chrome", "214,218,224", "Piston rods", "RodMaterial"),
 ("WL_Pin_Steel", "98,101,106", "All joint pins, pin caps, wheel studs, handles", "PinMaterial, StudMaterial, HandleMaterial"),
 ("WL_Hose_Rubber", "16,16,17", "Hydraulic hoses on lift and tilt cylinders, swivel hoses at the hinge", "HoseMaterial"),
 ("WL_Rubber_Seal", "14,14,15", "Cab door and window seals", "SealMaterial"),
 ("WL_Wear_Steel", "82,84,88", "Bolt-on cutting edge, wear strips, heel plates", "EdgeMaterial"),
 ("WL_Exhaust_DarkSteel", "58,56,54", "Exhaust stack and flange", "ExhaustMaterial"),
 ("WL_Engine_Grey", "92,96,102", "Engine block and head (inside the hood)", "EngineMaterial"),
 ("WL_Radiator_Core", "60,62,64", "Radiator core and fan shroud", "RadiatorMaterial"),
 ("WL_Antislip", "72,74,78", "Steps and cab platform tread plates", "StepMaterial"),
 ("WL_Light_Lens", "245,245,235", "Work lights and head lights", "LightMaterial"),
 ("WL_Light_Amber", "255,150,0", "Beacon, side markers, indicators", "AmberMaterial"),
 ("WL_Light_Red", "200,20,20", "Tail lights", "RedMaterial"),
 ("WL_Mirror", "190,200,210", "Mirror glass", "MirrorMaterial"),
 ("WL_Seat_Fabric", "32,33,36", "Operator seat", "SeatMaterial"),
]
cnt = Q["materials"]
L = ["# ANSORI HL960 Wheel Loader: material schedule", "",
 "21 Revit materials on the machine, all created by the build scripts with the `WL_` prefix, plus `EZ_Zone_Vehicle` / `EZ_Zone_Equipment` for the exclusion-zone ring and the hidden bucket capacity body. Every material is mapped through a family material parameter (Materials and Finishes group, 33 parameters), so a project can override it per instance. QA confirmed that no visible solid uses a material outside the WL_ set.", "",
 "| Material | Colour (RGB) | Parts | Family parameter(s) | Solids (default state, Fine) |", "|---|---|---|---|---|"]
for n, c, parts, prm in MAT:
    L.append("| %s | %s | %s | %s | %s |" % (n, c, parts, prm, cnt.get(n, 0)))
L += ["", "Total: %d solids at Fine (LOD 350). Solid counts include the nested instances: for example the 200 tyre-rubber solids are 4 tyres x 50 (crown, shoulders, sidewalls, bead and 44 tread lugs)." % sum(cnt.values()),
 "", "Shading: WL_Ansori_Yellow, WL_Chrome, WL_Glass_Tinted, WL_Mirror and WL_Cylinder_Steel carry shininess / smoothness values for realistic views; WL_Tyre_Rubber is matt."]
open(OUTD + "ANSORI_HL960_Material_Schedule.md", "w").write("\n".join(L) + "\n")
with open(OUTD + "ANSORI_HL960_Material_Schedule.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["Material", "RGB", "Parts", "Family parameters", "Solids"])
    for n, c, parts, prm in MAT: w.writerow([n, c, parts, prm, cnt.get(n, 0)])
print("mats ok", sum(cnt.values()))

# ---------------- dimensional spec
L = ["# ANSORI HL960 Wheel Loader: dimensional specification", "",
 "## Variant", "",
 "The family models the **original HL960** (Tier 3 generation, brochures HL960 / HL960XT), **not the HL960A**. The HL960A has a different engine, cab and partly different dimensions; no HL960A value is used. Where the two HL960 brochure editions differ, the difference is listed below rather than mixed silently.",
 "The XT (high-lift) arm variant is not modelled; its values are listed only for orientation.", "",
 "Source marks: **V** = verified brochure value, **E** = engineering estimate (not published), **D** = derived by calculation in `wl_design.py`.", "",
 "## Brochure comparison (3.3 m3 GP bucket type, default dimensions)", "",
 "| Item | Brochure HL960 | Model | Difference | Note |", "|---|---|---|---|---|",
 "| Operating weight | 18,800 kg (HL960 brochure checked for this report) | 18,900 kg (Operating_Weight_Reference) | +100 kg | The design data used 18,900 kg and its source edition could not be re-confirmed; set the type value to 18,800 kg if the checked brochure is the reference. No geometry depends on it |",
 "| Bucket capacity, heaped | 3.30 m3 (V) | 3.3025 m3 | +0.1 % | SAE 2:1 heap, checked against the Revit solid |",
 "| Bucket capacity, struck | 2.90 m3 (V) | 2.8642 m3 | -1.2 % | See limitations |",
 "| Bucket width | 2.90 m (V) | 2.90 m | 0 | |",
 "| Wheelbase | 3.30 m (V) | 3.30 m | 0 | |",
 "| Tread (front and rear) | 2.16 m (V) | 2.16 m | 0 | |",
 "| Width over tyres | 2.77 m (V) | 2.771 m | +1 mm | 0.597 m tyre + 2 x 7 mm sidewall ribs |",
 "| Height to cab roof | 3.45 m (V) | 3.45 m (Cab_Roof_Height) | 0 | Overall_Height 3.58 m includes the beacon |",
 "| Height to exhaust | 3.34 m (V) | 3.34 m | 0 | |",
 "| Ground clearance | 0.41 m (V) | 0.41 m | 0 | |",
 "| Hinge pin height, carry | 0.465 m (V) | 0.465 m | 0 | Lift_Angle_Carry -33.99 deg |",
 "| Hinge pin height, max lift | 4.105 m (V) | 4.105 m | 0 | Lift_Angle_Max 46.46 deg |",
 "| Overall length, bucket on ground | 8.14 m (V) | 8.147 m | +7 mm | Preset 1 |",
 "| Overall length, carry | 8.03 m (V) | 8.021 m | -9 mm | Preset 4 |",
 "| Dump clearance, max lift, 45 deg dump | 2.935 m (V) | 2.790 m | -145 mm | See limitations |",
 "| Reach, max lift, 45 deg dump (from front tyre face) | 1.295 m (V) | 1.095 m | -200 mm | See limitations |",
 "| Reach at 7 ft (2.134 m) edge height, 45 deg dump | 1.825 m (V) | 1.608 m | -217 mm | |",
 "| Dump angle at max lift | 50 deg (V) | 50 deg | 0 | Dump_Angle_Max |",
 "| Rollback at ground / at carry | 42 / 47 deg (V) | 42 / 47 deg | 0 | |",
 "| Articulation angle | 40 deg each side (V) | +-40 deg | 0 | Clamped |",
 "| Lift cylinders | 2 x bore 140, stroke 765 mm (V) | stroke used 0 .. 0.7651 m | +0.1 mm | Closed length 1.4506 m (D) |",
 "| Tilt cylinder | 1 x bore 160, stroke 530 mm (V) | stroke used 0.005 .. 0.5295 m | within | Closed length 1.1831 m (D) |",
 "| Steering cylinders | not published | stroke 0.6555 m (D) | | Closed 1.1236 m at full lock (D) |",
 "| Tyres | 23.5R25 L3 (V) | 1.615 m dia, 0.597 m width, 25 in rim, 45 mm lugs | | Diameter unloaded (E) |",
 "", "Model values come from the Revit QA run on v04 (`wl_qa.json`) and from `wl_design.py`, which uses the same kinematics as the family formulas.", "",
 "## Engineering estimates (E)", "",
 "| Item | Value |", "|---|---|",
 "| Arm pivot on the tower (x, z from the articulation axis at ground) | 0.85 m, 2.05 m |",
 "| Loader arm length (pivot to hinge pin) | 2.835 m (D from the brochure hinge heights) |",
 "| Arm centre planes | y = +-0.60 m, plate thickness 0.09 m |",
 "| Articulation hinge pins (lower / upper) | z 0.62 / 1.30 m; pivot height parameter 0.96 m |",
 "| Steering cylinder pins | rear frame (-1.35, +-0.65), front frame (0.10, +-0.50), axis z 0.95 m |",
 "| Cab | 1.60 L x 1.50 W x 1.75 H, front face x = -0.30 m |",
 "| Engine compartment / counterweight | 1.17 m / 0.45 m; rear end 3.532 m behind the articulation axis |",
 "| Z-bar linkage | bell-crank pivot (1.2106, 0.60) arm-local; tilt cylinder base T0 (0.925, 1.70) on the front frame |",
 "| Bucket profile | inner floor 1.36 m, heel radius 0.45 m, back wall at 0.275 m, top 0.78 m, top-plate front edge 1.05 m |",
 "", "## Bucket types", "", "| Type | Width | Depth | Height | Struck (m3) | Heaped (m3) |", "|---|---|---|---|---|---|"]
for b, t in zip(Q["bucket"], Q["types"]):
    L.append("| %s | %.2f | %.2f | %.3f | %.4f | %.4f |" % (b["type"], T[b["type"]]["Bucket_Width"], t["Bucket_Depth"], t["Bucket_Height"], b["formula_struck_m3"], b["formula_heaped_m3"]))
L += ["", "The 3.0 and 3.6 m3 types are proportional variants of the modelled 3.3 m3 GP bucket (same width, different depth and height), not catalogue buckets."]
open(OUTD + "ANSORI_HL960_Dimensional_Spec.md", "w").write("\n".join(L) + "\n")
print("dims ok")

# ---------------- architecture
ARCH = open("/mnt/project-files/partD/scripts/wl/wl_build.py").read().split("Architecture (all nested families work-plane based, \"Always vertical\" off):\n")[1].split("\n\nRun inside")[0]
L = ["# ANSORI HL960 Wheel Loader: family architecture", "",
 "Revit 2025 Generic Model family, built entirely by script (`scripts/`). Every solid is a native Revit extrusion or model text, or a nested family instance. There is no mesh, OBJ, IFC import, DirectShape or image anywhere in the family.", "",
 "## Coordinate system", "",
 "Origin = articulation (hinge) axis at ground level. +X = forward (bucket end), +Y = machine left, Z up. The rear frame is the reference frame; the front frame turns about the vertical hinge axis by Articulation_Angle (positive = left, counter-clockwise from above).", "",
 "## Nesting tree", "", "```", ARCH, "```", "",
 "22 nested families are delivered in `family/nested/` (WL_LiftArm_L / _R are mirror builds; WL_Text_* are model-text families so the brand can be edited in one place).", "",
 "## How articulation works", "",
 "* A plan reference line through the origin carries WL_FrontChassis (hosted on the line's reference). An angular dimension to the centre-left/right plane is labelled `ArtDim = Angle90 - ArtEff`, so the dimension never goes negative.",
 "* `ArtEff` is the clamped articulation: `Configuration_Preset` selects a preset value or the manual Articulation_Angle (`ArtSel`), and the clamp limits it to +-Articulation_Angle_Max.",
 "* The two steering cylinders are plan reference lines on the sketch plane of the horizontal reference plane `SteerZH` (= Articulation_Pivot_Height - 10 mm). Their rear ends sit on fixed planes (`SteerRX`, `SteerRY`); their front ends sit on formula planes `JSLx/JSLy/JSRx/JSRy` that place the front-frame pin at the rotated position (offset by `RigDatum` = 14 m so the plane offsets stay positive). The cylinder families stretch to `SteerLenL/R`, so the cylinders always connect the actual pins.", "",
 "## How the loader linkage works (Z-bar)", "",
 "* The lift angle `LiftAng` (clamped) rotates both arms about pivot A. Bucket hinge pin B = A + Loader_Arm_Length at LiftAng.",
 "* The bucket floor angle `BkAng` (clamped between a lift-dependent dump limit, a ground limit `BkGround` and a lift-dependent rollback limit) rotates the bucket about B; bucket link pin D follows.",
 "* The bell crank pivot R rides on the arm. Its upper pin E is found by closing the four-bar R-E-D (circle intersection, `KEa`, `KEh` formulas), and its lower pin K by rotating R-E by the crank angle. The tilt link (E-D), the bell crank (R-E-K) and the tilt cylinder (T0-K) are reference-line hosted families whose ends sit on these formula points.",
 "* Lift cylinders run from the frame pin C0 to the arm eye LE; their extensions are reported as `Lift_Cylinder_Extension` (left = right).",
 "* `wl_design.py` contains the same kinematics in plain Python; QA compares every posed Revit state against it.", "",
 "## Parameter families", "",
 "* Driving: dimensions and angles listed in the parameter schedule.",
 "* Reported: formula read-outs (positions, cylinder extensions, overall sizes, capacity). Driving them as well would over-constrain the mechanism.",
 "* Internal: `K*` joint coordinates, `Top*` / `FrontMost*` max-chains for the envelope, `Preset*` tables, `Bk*` bucket limits, steering plane formulas.", "",
 "## Level of detail", "",
 "| Revit detail level | LOD | Content | Solids |", "|---|---|---|---|",
 "| Coarse | LOD 200 | Main masses: frames, cab, hood, wheels as tyres and rims, arms, bucket, cylinders | %d |" % Q["lod"]["coarse_LOD200"],
 "| Medium | LOD 300 | + tread lugs, grilles, louvres, lights, hoses, handrails, steps, pins | %d |" % Q["lod"]["medium_LOD300"],
 "| Fine | LOD 350 | + bolts, wheel studs, handles, wiper, cab interior, engine internals | %d |" % Q["lod"]["fine_LOD350"], "",
 "## Exclusion-zone data", "",
 "The family carries the project's `EZ_` parameters (identity, machine size, reach, turning radius) and an `envelope_ring` on the `EZ_Envelope_Visual` subcategory with radius `Envelope_Radius` (the plan envelope of the posed machine). The ring is left out of renders and clash checks.", "",
 "## Versions", "", "Every build saves an incremental copy (`family/versions/ANSORI_HL960_Wheel_Loader_v01..v04.rfa`) next to the main file. v04 is the release; it moves the hood door handles below the ANSORI hood text.", ]
open(OUTD + "ANSORI_HL960_Architecture.md", "w").write("\n".join(L) + "\n")
print("arch ok")

# ---------------- validation report
fl = Q["flex"]; st = Q["states"]; fr = Q["front"]; rr = Q["rear"]; bk = Q["bucket"]; ro = Q["reopen"]
L = ["# ANSORI HL960 Wheel Loader: validation report", "",
 "All checks below were run **inside Revit 2025 on the saved family** (`ANSORI_HL960_Wheel_Loader.rfa`, release v04) by `wl_main.py` (QA functions). Raw results: `wl_qa.json`.", "",
 "## Summary", "",
 "| Check | Result |", "|---|---|",
 "| Parameter flex (Revit geometry delta vs expected) | %d / %d pass |" % (sum(f["ok"] for f in fl), len(fl)),
 "| Host configuration states (angles, reported values, strokes, wheels, steering pins, height, length, clashes) | %d / %d pass |" % (sum(s["ok"] for s in st), len(st)),
 "| Front-frame kinematic poses (joint closure + clashes) | %d / %d pass, max joint error 0.0000 m / 0.000 deg |" % (sum(s["ok"] for s in fr), len(fr)),
 "| Rear-frame variants (clashes) | %d / %d pass |" % (sum(s["ok"] for s in rr), len(rr)),
 "| Part clashes, host states | 0 in every state (675 solids, pairwise solid intersection) |",
 "| Bucket capacity: Revit solid = formula = Python | 3 / 3 types match to 0.0001 m3 |",
 "| Materials | 21, all WL_; no solid outside the set |",
 "| LOD | Coarse %d / Medium %d / Fine %d solids |" % (Q["lod"]["coarse_LOD200"], Q["lod"]["medium_LOD300"], Q["lod"]["fine_LOD350"]),
 "| Close and reopen | %d parameters, none missing; 3 types; articulation still flexes after reopen (40 deg) |" % ro["parameter_count"],
 "| Branding | No Hyundai text in any string parameter or type name after reopen (%s found) |" % (len(ro["hyundai_text_found"])),
 "| Geometry source (main + 22 nested files) | 0 import instances, DirectShapes, free-form elements or CAD links |",
 "| Text in all 23 files | Model text is only ANSORI and HL960; no element string parameter contains Hyundai |", "",
 "Additional manual check (outside the automated set): Rim_Diameter 0.635 -> 0.70 m and Tread_Depth 0.045 -> 0.06 m both change the tyre and rim solids in the host.", "",
 "## Parameter flex", "", "| Parameter | Test value | Measured | Expected delta | Revit delta | Pass |", "|---|---|---|---|---|---|"]
for f in fl:
    L.append("| %s | %s | %s | %+.4f | %+.4f | %s |" % (f["param"], round(f["value"], 3), f["check"], f["expected_delta"], f["measured_delta"], "yes" if f["ok"] else "NO"))
L += ["", "Tolerance 2 mm (the 0.4 mm diameter residues come from tread lug faceting).", "",
 "## Host configuration states", "",
 "Each state sets the parameters, regenerates, then measures the actual Revit geometry: effective angles vs the clamp model, reported values vs `pose()` in Python, cylinder strokes within the brochure strokes, wheel centroids on their axles and touching the ground, steering cylinder pins on the frame pins, lowest point, measured height and length vs the formulas, and pairwise clashes between all solids.", "",
 "| State | Type | Lift / bucket / artic (deg) | Height (m) | Overall_Length (m) | Edge height (m) | Clashes | Pass |", "|---|---|---|---|---|---|---|---|"]
for s in st:
    a = s["effective_angles"]; r = s["reported"]
    L.append("| %s | %s | %.2f / %.2f / %.1f | %.3f | %s | %s | %d | %s |" % (s["state"], s["type"].replace("ANSORI HL960 - ", ""), a[0], a[1], a[2], s["measured_height"], r.get("Overall_Length"), r.get("Bucket_Position"), len(s["clashes"]), "yes" if s["ok"] else "NO"))
L += ["", "Steering pin error 0.0000 m and front-frame transform error 0.0000 in all states; height formula error <= 0.001 m; length formula error <= 0.003 m (straight machine).", "",
 "## Front frame kinematics", "", "| Pose | Lift stroke (m) | Tilt stroke (m) | Joint error | Clashes | Pass |", "|---|---|---|---|---|---|"]
for s in fr:
    L.append("| %s | %.4f | %.4f | %.4f m / %.3f deg | %d | %s |" % (s["state"], s["lift_stroke"], s["tilt_stroke"], s["max_joint_err_m"], s["max_dir_err_deg"], len(s["clashes"]), "yes" if s["ok"] else "NO"))
L += ["", "## Rear frame variants", "", "| Variant | Solids | Clashes | Pass |", "|---|---|---|---|"]
for s in rr:
    L.append("| %s | %d | %d | %s |" % (s["state"], s["solids"], len(s["clashes"]), "yes" if s["ok"] else "NO"))
L += ["", "## Bucket capacity", "", "| Type | Revit solid struck (m3) | Formula struck | Python struck | Formula heaped | Python heaped |", "|---|---|---|---|---|---|"]
for b in bk:
    L.append("| %s | %.4f | %.4f | %.4f | %.4f | %.4f |" % (b["type"], b["revit_solid_volume_m3"], b["formula_struck_m3"], b["python_struck_m3"], b["formula_heaped_m3"], b["python_heaped_m3"]))
L += ["", "The capacity solid is a hidden extrusion of the struck cross-section (inner profile closed by the strike line from the cutting edge to the top-plate front edge) over the inner width. The heap uses SAE J742: 2:1 heap over the strike length.", "",
 "## Limitations (honest list)", "",
 "1. **Dump clearance and reach at max lift are short of the brochure**: 2.790 m vs 2.935 m and 1.095 m vs 1.295 m at 45 deg dump. The hinge pin height (4.105 m) and dump angle match; the difference comes from the estimated bucket geometry (cutting edge 1.46 m from the hinge pin, below the pin line) and the unknown OEM arm geometry.",
 "2. **Struck capacity 2.864 m3** vs 2.90 m3 brochure (-1.2 %); heaped 3.3025 m3 matches.",
 "3. **Operating weight**: the family stores 18,900 kg; the HL960 brochure checked for this report gives 18,800 kg. It is a reference value only.",
 "4. **Tilt linkage near its dead point** at full dump with the arms fully raised (tilt stroke 0.055 m of 0.530 m); it closes correctly but with little mechanical advantage.",
 "5. **Lift cylinder extension at max lift is 0.7651 m**, 0.1 mm over the 0.765 m brochure stroke (rounding of the derived closed length).",
 "6. **Pin E clearance to the tilt cylinder gland is 2.6 mm** in the tightest pose: no clash, but tight.",
 "7. **Steering cylinder stroke (0.6555 m) and pin positions are derived**, not published.",
 "8. **Rear axle oscillation is not modelled** (the rear axle is fixed to the frame).",
 "9. **Fenders and exhaust are fixed geometry**, not driven by their own parameters.",
 "10. **Rear track cannot shrink below the default 2.16 m** with default tyres: the rear fender then hits the cab platform. Widening is validated.",
 "11. **Overall_Length is valid for a straight machine**; when articulated it still reports the straight value (use Envelope_Radius for the plan envelope).",
 "12. **Overall_Height includes the beacon** (3.58 m); the brochure cab height 3.45 m is in Cab_Roof_Height.",
 "13. **Tilt cylinder base T0 was moved** from the first optimiser result to (0.925, 1.70) to clear the bell crank; strokes and clashes were re-verified after the move.",
 "14. **Bucket back wall was moved** 0.25 m in front of the hinge pin to clear the arm nose at full rollback, and the bucket profile retuned (depth 1.36, top 0.78, top-plate edge 1.05) to keep 3.30 m3 heaped.",
 "15. **Tyre deflection is not modelled**: tyres touch the ground at the unloaded radius.",
 "16. Renders are Blender (EEVEE) images of the OBJ geometry exported from the Revit family per state; they show exactly the family geometry and materials, with lighting and colour handled in Blender.",
]
open(OUTD + "ANSORI_HL960_Validation_Report.md", "w").write("\n".join(L) + "\n")
import shutil; shutil.copy(U + "05_code/partE/wl_qa.json", OUTD + "wl_qa.json")
print("val ok")
