# ANSORI HL960 Wheel Loader: parametric Revit family

Native, parametric Revit 2025 family of an 18.9 t articulated wheel loader with a 3.3 m3 general-purpose bucket and ANSORI branding. It is modelled on the **original HL960** (not the HL960A) and built from 22 nested families (no meshes, DirectShapes or imports).

| Folder | Contents |
|---|---|
| `family/ANSORI_HL960_Wheel_Loader.rfa` | Main family (release = v04) |
| `family/nested/` | The 22 nested WL_* families as standalone files |
| `family/versions/` | Incremental versions v01 to v04 |
| `docs/` | Parameter schedule (md and csv), dimensional spec with brochure comparison, material schedule (md and csv), architecture, validation report, raw QA results |
| `renders/` | 26 Blender renders of the family geometry: 4 elevations, top, isometric, fully raised, dumping, articulated, 8 configurations, linkage, joint, brand, tyre and cab details |
| `obj/` | Per-state OBJ export of the family geometry used for the renders (device copy only) |
| `scripts/` | Build, QA, export, render and documentation scripts |
| `family_parameters.json` | All 239 parameters with formulas and per-type values |

**Quick start.** Load the family into a project and place it on a level. Set `Configuration_Preset` (1 to 10) to pose it, or set it to 0 and use `Lift_Angle`, `Bucket_Tilt_Angle` and `Articulation_Angle` (all clamped to the machine's real limits). Switch the type to change the bucket (3.0, 3.3 or 3.6 m3).

**QA (v04), run in Revit on the saved file.** All of these pass:
- 24/24 parameter flex checks.
- 29/29 host configuration states match the independent kinematics, with 0 clashes over 675 solids.
- 26/26 linkage poses close exactly (0.0000 m, 0.000 deg).
- 4/4 rear-frame variants have 0 clashes.
- Bucket capacity: the Revit solid, the family formula and Python agree for all 3 types (3.3025 m3 heaped for the default).
- 3 LOD levels; 21 WL_ materials; close and reopen.

See `docs/ANSORI_HL960_Validation_Report.md`, including its Limitations section (notably dump clearance and reach at max lift are 145 mm and 200 mm short of the brochure).

Branding: "ANSORI" is native Revit model text on both lift arms (dark on yellow), on both hood sides with "HL960", and on the counterweight. No other brand name or logo is used anywhere in the family or the renders.
