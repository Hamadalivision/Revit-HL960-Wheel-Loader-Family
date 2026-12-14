# ANSORI HL960 Wheel Loader: material schedule

21 Revit materials on the machine, all created by the build scripts with the `WL_` prefix, plus `EZ_Zone_Vehicle` / `EZ_Zone_Equipment` for the exclusion-zone ring and the hidden bucket capacity body. Every material is mapped through a family material parameter (Materials and Finishes group, 33 parameters), so a project can override it per instance. QA confirmed that no visible solid uses a material outside the WL_ set.

| Material | Colour (RGB) | Parts | Family parameter(s) | Solids (default state, Fine) |
|---|---|---|---|---|
| WL_Ansori_Yellow | 245,180,0 | Front and rear frames, loader towers, lift arms, bell crank, tilt link, hood, fenders, rims, counterweight, handrails, cab roof | BodyMaterial, FrameMaterial, ArmMaterial, CounterweightMaterial, RimMaterial, HandrailMaterial | 107 |
| WL_Charcoal | 45,47,51 | Bucket shell, side plates and top plate, cab ROPS frame, grilles, trims, hubs | BucketMaterial, CabFrameMaterial, TrimMaterial, GrilleMaterial, HubMaterial | 79 |
| WL_Axle_Charcoal | 52,53,56 | Axle housings, differentials, brake housings, axle pads | AxleMaterial | 18 |
| WL_Brand_Charcoal | 24,25,27 | ANSORI text on both lift arms, ANSORI and HL960 on both hood sides, ANSORI on the counterweight | BrandMaterial | 7 |
| WL_Tyre_Rubber | 26,26,28 | Tyre carcass, shoulders, sidewalls and the L3 tread lugs | TyreMaterial | 200 |
| WL_Glass_Tinted | 38,52,62 (45 % transparent) | Cab glass and door glass | GlassMaterial | 7 |
| WL_Cylinder_Steel | 128,132,138 | Lift, tilt and steering cylinder barrels, caps, glands, eyes | CylinderMaterial | 40 |
| WL_Chrome | 214,218,224 | Piston rods | RodMaterial | 5 |
| WL_Pin_Steel | 98,101,106 | All joint pins, pin caps, wheel studs, handles | PinMaterial, StudMaterial, HandleMaterial | 156 |
| WL_Hose_Rubber | 16,16,17 | Hydraulic hoses on lift and tilt cylinders, swivel hoses at the hinge | HoseMaterial | 10 |
| WL_Rubber_Seal | 14,14,15 | Cab door and window seals | SealMaterial | 9 |
| WL_Wear_Steel | 82,84,88 | Bolt-on cutting edge, wear strips, heel plates | EdgeMaterial | 7 |
| WL_Exhaust_DarkSteel | 58,56,54 | Exhaust stack and flange | ExhaustMaterial | 2 |
| WL_Engine_Grey | 92,96,102 | Engine block and head (inside the hood) | EngineMaterial | 2 |
| WL_Radiator_Core | 60,62,64 | Radiator core and fan shroud | RadiatorMaterial | 2 |
| WL_Antislip | 72,74,78 | Steps and cab platform tread plates | StepMaterial | 6 |
| WL_Light_Lens | 245,245,235 | Work lights and head lights | LightMaterial | 6 |
| WL_Light_Amber | 255,150,0 | Beacon, side markers, indicators | AmberMaterial | 5 |
| WL_Light_Red | 200,20,20 | Tail lights | RedMaterial | 2 |
| WL_Mirror | 190,200,210 | Mirror glass | MirrorMaterial | 2 |
| WL_Seat_Fabric | 32,33,36 | Operator seat | SeatMaterial | 3 |

Total: 675 solids at Fine (LOD 350). Solid counts include the nested instances: for example the 200 tyre-rubber solids are 4 tyres x 50 (crown, shoulders, sidewalls, bead and 44 tread lugs).

Shading: WL_Ansori_Yellow, WL_Chrome, WL_Glass_Tinted, WL_Mirror and WL_Cylinder_Steel carry shininess / smoothness values for realistic views; WL_Tyre_Rubber is matt.
