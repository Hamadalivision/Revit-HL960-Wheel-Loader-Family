# -*- coding: utf-8 -*-
"""Stage 3 of the ANSORI HL960 build: the host family ANSORI_HL960_Wheel_Loader.rfa and its QA.

Host layout (origin = articulation axis at ground level, +X forward, +Y left, Z up):
  WL_RearChassis       at the origin (reference frame: rear axle + wheels, cab, engine compartment, counterweight)
  WL_ArticulationJoint at the origin (upper / lower hinge pins, caps, hydraulic swivel)
  articulation line    plan reference line through the origin, its angle to the Y axis labelled ArtDim = 90 deg - ArtEff
  WL_FrontChassis      hosted on the articulation line (front frame + front axle + wheels + complete Z-bar loader rig)
  2 x WL_SteeringCylinder on plan reference lines (sketched on the SteerZH plane), both ends pinned to formula planes:
                       base pin fixed on the rear frame, rod pin on the front frame rotated by ArtEff
Exec'd by wl_build.py inside Revit."""
import json

ARTIC_DEFAULT = 0.0
PRESETS = [  # number, name, lift, bucket (absolute floor angle), articulation
    (1, "Arms lowered, bucket on the ground", LIFT_MIN, 0.0, 0.0),
    (2, "Arms partly raised", 0.0, 10.0, 0.0),
    (3, "Arms fully raised", LIFT_MAX, 40.0, 0.0),
    (4, "Bucket carry", LIFT_CARRY, ROLLBACK_CARRY, 0.0),
    (5, "Bucket dump (max lift)", LIFT_MAX, -25.0, 0.0),
    (6, "Bucket rolled back (at ground)", LIFT_MIN, ROLLBACK_GROUND, 0.0),
    (7, "Bucket fully dumped (max lift)", LIFT_MAX, -DUMP_MAX_LIFT, 0.0),
    (8, "Articulation straight (carry)", LIFT_CARRY, ROLLBACK_CARRY, 0.0),
    (9, "Articulated left 40 deg (carry)", LIFT_CARRY, ROLLBACK_CARRY, ARTIC_MAX),
    (10, "Articulated right 40 deg (carry)", LIFT_CARRY, ROLLBACK_CARRY, -ARTIC_MAX)]
BUCKET_TYPES = [  # type name, width, depth (pin -> cutting edge line), height (floor -> top plate)
    ("ANSORI HL960 - 3.0 m3 GP bucket", BUCKET_W, 1.31, 0.733 + 0.43),
    ("ANSORI HL960 - 3.3 m3 GP bucket", BUCKET_W, BK_TIP, BK_TOP + 0.43),
    ("ANSORI HL960 - 3.6 m3 GP bucket", BUCKET_W, 1.41, 0.822 + 0.43)]
DEFAULT_TYPE = BUCKET_TYPES[1][0]
K1 = 5.0 / (LIFT_CARRY - LIFT_MIN)
K2 = 7.5 / (-16.0 - LIFT_CARRY)
SIDEWALL = 0.007                      # sidewall rib beyond the nominal section width (each side)
WL_ID = {"EZ_MakeModel": "ANSORI HL960 articulated wheel loader, 18.9 t, 3.3 m3 GP bucket (original HL960 variant, not HL960A)",
         "EZ_SourceRef": "OEM brochure values for the original HL960 (Tier 3); see the dimensional specification",
         "EZ_HasAntiDropDevice": 0, "EZ_TurningRadius": 5.725}
QA = {}


def _reset_qa():
    QA.clear()
    QA.update({"nested": {}, "flex": [], "states": [], "front": [], "rear": [], "bucket": [], "materials": {},
               "lod": {}, "types": [], "reopen": {}})


def _int(f, name, value, group=None):
    p = f.fm.AddParameter(name, group or DB.GroupTypeId.Constraints, DB.SpecTypeId.Int.Integer, True)
    f.fm.Set(p, value)
    return p


def _tlen(f, name, value):
    p = f.fm.AddParameter(name, DB.GroupTypeId.Geometry, DB.SpecTypeId.Length, False)
    f.fm.Set(p, M(value))
    return p


def _vol(f, name, formula):
    p = f.fm.AddParameter(name, DB.GroupTypeId.Data, DB.SpecTypeId.Volume, True)
    f.fm.SetFormula(p, formula)
    return p


def _maxchain(f, prefix, items, group):
    """Parameters prefix1..prefixN with prefixN = max(items); returns the name of the last one."""
    cur = items[0]
    for k, it in enumerate(items[1:]):
        nm = "%s%d" % (prefix, k + 1)
        lenp(f, nm, formula="if(%s > %s, %s, %s)" % (cur, it, cur, it), group=group)
        cur = nm
    return cur


def _ang(f, name, deg=None, formula=None, group=None):
    return angle(f, name, deg, formula, group)


def _clamp(x, lo, hi):
    return "if(%s > %s, %s, if(%s < %s, %s, %s))" % (x, hi, hi, x, lo, lo, x)


def _preset_sel(kind, manual):
    fo = manual
    for n, name, li, bk, ar in reversed(PRESETS):
        fo = "if(Configuration_Preset = %d, Preset%d_%s, %s)" % (n, n, kind, fo)
    return fo


def plan_line(f, plane, p0, p1):
    """Reference line on the sketch plane of a horizontal reference plane (moves with it)."""
    sp = DB.SketchPlane.Create(f.doc, plane.Id)
    mc = f.fc.NewModelCurve(DB.Line.CreateBound(p0, p1), sp)
    mc.ChangeToReferenceLine()
    f.doc.Regenerate()
    return mc


HOST_MATS = [("BodyMaterial", Y_), ("FrameMaterial", Y_), ("ArmMaterial", Y_), ("CounterweightMaterial", Y_),
             ("RimMaterial", Y_), ("HandrailMaterial", Y_), ("TrimMaterial", CH), ("GrilleMaterial", CH),
             ("CabFrameMaterial", CH), ("BucketMaterial", CH), ("HubMaterial", CH), ("AxleMaterial", "WL_Axle_Charcoal"),
             ("GlassMaterial", GL), ("TyreMaterial", TY), ("HoseMaterial", HS), ("CylinderMaterial", CS),
             ("RodMaterial", CR), ("PinMaterial", PN), ("StudMaterial", PN), ("HandleMaterial", PN),
             ("ExhaustMaterial", EX), ("BrandMaterial", BR), ("LightMaterial", LN), ("AmberMaterial", AM),
             ("RedMaterial", RD), ("MirrorMaterial", MI), ("SeatMaterial", SE), ("StepMaterial", AS),
             ("EdgeMaterial", WS), ("EngineMaterial", EG), ("RadiatorMaterial", RC), ("SealMaterial", SL),
             ("CapacityMaterial", "EZ_Zone_Equipment")]


def _assoc_mats(f, inst, m):
    n = 0
    for pn in m:
        p = inst.LookupParameter(pn)
        if p is not None:
            assoc(f, inst, pn, m[pn])
            n += 1
    return n


def main_family(f, defs, pa):
    identity_and_machine(f, defs, "wheel_loader", WL_ID)
    setup_mats(f)
    m = matlist(f, HOST_MATS)
    g, gd = DB.GroupTypeId.Constraints, DB.GroupTypeId.Data
    # ---------------- driving dimensions (instance)
    for nm, v in (("Front_Axle_Position", AXLE_X), ("Rear_Axle_Position", AXLE_X), ("Front_Track_Width", TREAD),
                  ("Rear_Track_Width", TREAD), ("Front_Tyre_Diameter", TYRE_D), ("Rear_Tyre_Diameter", TYRE_D),
                  ("Tyre_Width", TYRE_W), ("Rim_Diameter", RIM_D), ("Tread_Depth", TREAD_DEPTH),
                  ("Ground_Clearance", GROUND_CLEAR), ("Articulation_Pivot_Height", (HINGE_PIN_Z[0] + HINGE_PIN_Z[1]) / 2.0),
                  ("Loader_Arm_Length", ARM_L), ("Cabin_Width", CAB_W), ("Cabin_Length", CAB_L), ("Cabin_Height", CAB_H),
                  ("Engine_Compartment_Length", ENGINE_L), ("Rear_Counterweight_Length", CW_L)):
        lenp(f, nm, v, group=g)
    # bucket size: type parameters (family types = bucket options)
    for nm, v in (("Bucket_Width", BUCKET_W), ("Bucket_Depth", BK_TIP), ("Bucket_Height", BK_TOP + 0.43)):
        _tlen(f, nm, v)
    p = f.fm.AddParameter("Operating_Weight_Reference", DB.GroupTypeId.Data, DB.SpecTypeId.Mass, False)
    f.fm.Set(p, DB.UnitUtils.ConvertToInternalUnits(OPERATING_WEIGHT, DB.UnitTypeId.Kilograms))
    yesno_p(f, "Show_Capacity_Volume", 0, gd)
    # ---------------- motion inputs, limits, presets
    _int(f, "Configuration_Preset", 0)
    _ang(f, "Lift_Angle", LIFT_CARRY, group=g)
    _ang(f, "Bucket_Tilt_Angle", ROLLBACK_CARRY, group=g)
    _ang(f, "Articulation_Angle", ARTIC_DEFAULT, group=g)
    _ang(f, "Lift_Angle_Min", formula="asin((0.4 m - %.4f m) / Loader_Arm_Length)" % ARM_A[1], group=gd)
    for nm, v in (("BkLift0", LIFT_MIN), ("Lift_Angle_Max", LIFT_MAX), ("Lift_Angle_Carry", LIFT_CARRY),
                  ("Rollback_At_Ground", ROLLBACK_GROUND), ("Rollback_At_Carry", ROLLBACK_CARRY), ("Rollback_Mid", 39.5),
                  ("Rollback_Max_Raised", 60.0), ("BkKnee1", -16.0), ("BkKnee2", -4.0), ("Dump_Angle_Low", -43.0),
                  ("Dump_Angle_Max", -DUMP_MAX_LIFT), ("Articulation_Angle_Max", ARTIC_MAX), ("Angle90", 90.0)):
        _ang(f, nm, v, group=gd)
    _ang(f, "Articulation_Angle_Min", formula="Articulation_Angle_Max * (0 - 1)", group=gd)
    for n, name, li, bk, ar in PRESETS:
        _ang(f, "Preset%d_Lift" % n, li, group=gd)
        _ang(f, "Preset%d_Bucket" % n, bk, group=gd)
        _ang(f, "Preset%d_Artic" % n, ar, group=gd)
    _ang(f, "LiftSel", formula=_preset_sel("Lift", "Lift_Angle"), group=gd)
    _ang(f, "LiftAng", formula=_clamp("LiftSel", "Lift_Angle_Min", "Lift_Angle_Max"), group=gd)
    _ang(f, "ArtSel", formula=_preset_sel("Artic", "Articulation_Angle"), group=gd)
    _ang(f, "ArtEff", formula=_clamp("ArtSel", "Articulation_Angle_Min", "Articulation_Angle_Max"), group=gd)
    _ang(f, "ArtDim", formula="Angle90 - ArtEff", group=gd)
    _ang(f, "BkMaxA", formula=("if(LiftAng < Lift_Angle_Carry, Rollback_At_Ground + (LiftAng - BkLift0) * %.6f, "
                               "if(LiftAng < BkKnee1, Rollback_At_Carry - (LiftAng - Lift_Angle_Carry) * %.6f, "
                               "if(LiftAng < BkKnee2, Rollback_Mid, "
                               "if(Rollback_Mid + (LiftAng - BkKnee2) * 0.5 > Rollback_Max_Raised, Rollback_Max_Raised, "
                               "Rollback_Mid + (LiftAng - BkKnee2) * 0.5))))") % (K1, K2), group=gd)
    _ang(f, "BkMinA", formula=("if(Dump_Angle_Low - (LiftAng - BkLift0) * 0.17 < Dump_Angle_Max, Dump_Angle_Max, "
                               "Dump_Angle_Low - (LiftAng - BkLift0) * 0.17)"), group=gd)
    # ground limit for dumping near the ground: cutting edge stays at or above the ground
    lenp(f, "BkRho", formula="sqrt((Bucket_Depth + 0.1 m) * (Bucket_Depth + 0.1 m) + 0.16 m * 1 m)", group=gd)
    lenp(f, "BkPinZ", formula="%.4f m + Loader_Arm_Length * sin(LiftAng)" % ARM_A[1], group=gd)
    _ang(f, "BkGround", formula="atan(0.4 m / (Bucket_Depth + 0.1 m)) - asin(if(BkPinZ / BkRho > 1, 1, BkPinZ / BkRho))", group=gd)
    _ang(f, "BkLo", formula="if(BkGround > BkMinA, BkGround, BkMinA)", group=gd)
    _ang(f, "BkSel", formula=_preset_sel("Bucket", "Bucket_Tilt_Angle"), group=gd)
    _ang(f, "BkAng", formula=_clamp("BkSel", "BkLo", "BkMaxA"), group=gd)
    # rig formulas (same mathematics as the front chassis): KB.., KTip.., LiftCylL, TiltCylL
    add_rig_formulas(f)
    f.doc.Regenerate()
    log("  main: motion parameters")
    # ---------------- steering geometry (host frame)
    sx, sy = STEER_REAR
    fx, fy = STEER_FRONT
    lenp(f, "RigDatum", RIG_DATUM)
    for nm, v in (("SteerRX", -sx), ("SteerRY", sy)):
        lenp(f, nm, v)
    lenp(f, "SteerZH", formula="Articulation_Pivot_Height - 0.01 m")
    for side, s_ in (("L", 1), ("R", -1)):
        lenp(f, "SF%sx" % side, formula="%.4f m * cos(ArtEff) %s %.4f m * sin(ArtEff)" % (fx, "-" if s_ > 0 else "+", fy), group=gd)
        lenp(f, "SF%sy" % side, formula="%.4f m * sin(ArtEff) %s %.4f m * cos(ArtEff)" % (fx, "+" if s_ > 0 else "-", fy), group=gd)
        dy = "(SF%sy %s SteerRY)" % (side, "-" if s_ > 0 else "+")
        lenp(f, "SteerLen%s" % side, formula="sqrt((SF%sx + SteerRX) * (SF%sx + SteerRX) + %s * %s)" % (side, side, dy, dy), group=gd)
        lenp(f, "JS%sx" % side, formula="RigDatum + SF%sx" % side)
        lenp(f, "JS%sy" % side, formula="RigDatum + SF%sy" % side)
    # ---------------- reported values
    tf = BK_TF + 0.06
    rep = [("Wheelbase", "Front_Axle_Position + Rear_Axle_Position"),
           ("Width_Over_Tyres", "if(Front_Track_Width > Rear_Track_Width, Front_Track_Width, Rear_Track_Width) + Tyre_Width + %.3f m" % (2 * SIDEWALL)),
           ("Overall_Width", "if(Width_Over_Tyres > Bucket_Width, Width_Over_Tyres, Bucket_Width)"),
           ("BkTopOut", "Bucket_Height - 0.4 m"),
           ("BkInnerW", "Bucket_Width - %.3f m" % (2 * BK_T)), ("BkTopIn", "BkTopOut - 0.03 m"),
           ("BkStrike", "sqrt(%.3f m * %.3f m + (BkTopIn + %.3f m) * (BkTopIn + %.3f m))"
            % (BK_TIP - BK_TF, BK_TIP - BK_TF, -FLI, -FLI)),
           ("Loader_Arm_Position", "KBx"), ("Loader_Arm_Height", "KBz"), ("Bucket_Position", "KTipz"),
           ("Bucket_Reach_From_Pivot", "KTipx"),
           ("Lift_Cylinder_Extension", "LiftCylL - %.4f m" % LIFT_CLOSED),
           ("Left_Lift_Cylinder_Extension", "Lift_Cylinder_Extension"),
           ("Right_Lift_Cylinder_Extension", "Lift_Cylinder_Extension"),
           ("Tilt_Cylinder_Extension", "TiltCylL - %.4f m" % TILT_CLOSED),
           ("Steering_Cylinder_Extension", "SteerLenL - %.4f m" % STEER_CLOSED),
           ("Steering_Cylinder_Extension_Right", "SteerLenR - %.4f m" % STEER_CLOSED),
           ("Cab_Roof_Height", "%.2f m + Cabin_Height" % CAB_FLOOR),
           # front-most point (front frame, straight machine): bucket tip / top corner / stiffener / tilt link ear,
           # front fenders, front step
           ("FrBkTop", "KBx + (Bucket_Depth - %.3f m) * cos(BkAng) - BkTopOut * sin(BkAng)" % (BK_TIP - tf)),
           ("FrBkSt", "KBx + (Bucket_Depth - %.3f m) * cos(BkAng) - (BkTopOut + 0.06 m) * sin(BkAng)" % (BK_TIP - BK_TF + 0.02)),
           ("FrFender", "Front_Axle_Position + %.4f m" % (TYRE_D / 2 + 0.087 + 0.0)),
           ("RearMostX", "%.3f m + Cabin_Length + Engine_Compartment_Length + Rear_Counterweight_Length + 0.012 m" % (-CAB_FRONT)),
           # top-most point: cab beacon, exhaust stack, loader rig (arm top, crank, bucket corners)
           ("TopBeacon", "%.2f m + Cabin_Height + 0.13 m" % CAB_FLOOR),
           ("TopBkBack", "KBz + %.4f m * sin(BkAng) + 0.53 m * cos(BkAng)" % (BK_BX - BK_T)),
           ("TopBkFront", "KBz + (Bucket_Depth - %.3f m) * sin(BkAng) + BkTopOut * cos(BkAng)" % (BK_TIP - tf)),
           ("TopBkSt", "KBz + (Bucket_Depth - %.3f m) * sin(BkAng) + (BkTopOut + 0.06 m) * cos(BkAng)" % (BK_TIP - BK_TF + 0.02)),
           ("TopArm1", "%.4f m + %.4f m * sin(LiftAng) + %.4f m * cos(LiftAng)" % (ARM_A[1], ARM_TOP[3][0], ARM_TOP[3][1])),
           ("TopArm2", "%.4f m + %.4f m * sin(LiftAng) + %.4f m * cos(LiftAng)" % (ARM_A[1], ARM_TOP[2][0], ARM_TOP[2][1])),
           ("TopCrankR", "KRz + 0.15 m"), ("TopCrankE", "KEz + 0.10 m"), ("TopCrankK", "KKz + 0.11 m"),
           ("TopEarD", "KDz + 0.12 m"), ("TopEarB", "KBz + 0.24 m")]
    for nm, fo in rep:
        lenp(f, nm, formula=fo, group=gd)
    front = _maxchain(f, "FrontMost", ["KTipx", "FrBkTop", "FrBkSt", "(KDx + 0.12 m)", "FrFender", "2.46 m"], gd)
    lenp(f, "FrontMostX", formula=front, group=gd)
    lenp(f, "Overall_Length", formula="FrontMostX + RearMostX", group=gd)
    top = _maxchain(f, "TopMost", ["TopBeacon", "%.2f m" % EXHAUST_TOP, "TopBkBack", "TopBkFront", "TopBkSt", "TopArm1", "TopArm2",
                                   "TopCrankR", "TopCrankE", "TopCrankK", "TopEarD", "TopEarB"], gd)
    lenp(f, "Overall_Height", formula=top, group=gd)
    _vol(f, "Bucket_Struck_Capacity", STRUCK_F)
    _vol(f, "Bucket_Capacity", "Bucket_Struck_Capacity + BkInnerW * BkStrike * BkStrike / 8 - BkStrike * BkStrike * BkStrike / 24")
    lenp(f, "Envelope_Radius", formula="if(FrontMostX > RearMostX, FrontMostX, RearMostX)", group=gd)
    for k, fo in (("EZ_BoomLength", "Loader_Arm_Length"), ("EZ_MaxReach", "FrontMostX"), ("EZ_TailSwingRadius", "RearMostX"),
                  ("EZ_MaxHeight", "Overall_Height"), ("EZ_MachineWidth", "Overall_Width"),
                  ("EZ_MachineLength", "Overall_Length"), ("EZ_MachineHeight", "Cab_Roof_Height"),
                  ("EZ_CabEyeHeight", "%.2f m + 1.15 m" % CAB_FLOOR)):
        f.fm.SetFormula(f.fm.get_Parameter(k), fo)
    f.doc.Regenerate()
    log("  main: reported parameters")
    # ---------------- rear chassis and articulation joint at the origin
    rear = place_at(f, pa["rear"], 0.0, 0.0, None, f.cLR, f.cFB)
    for a_ in ("Rear_Axle_Position", "Rear_Track_Width", "Rear_Tyre_Diameter", "Tyre_Width", "Rim_Diameter", "Tread_Depth",
               "Ground_Clearance", "Articulation_Pivot_Height", "Cabin_Width", "Cabin_Length", "Cabin_Height",
               "Engine_Compartment_Length", "Rear_Counterweight_Length"):
        assoc(f, rear, a_, a_)
    _assoc_mats(f, rear, m)
    f.solids["rear"] = rear
    jt = place_at(f, pa["joint"], 0.0, 0.0, None, f.cLR, f.cFB)
    assoc(f, jt, "Articulation_Pivot_Height", "Articulation_Pivot_Height")
    for a_, b_ in (("PinMaterial", m["PinMaterial"]), ("CapMaterial", m["TrimMaterial"]), ("HoseMaterial", m["HoseMaterial"])):
        assoc(f, jt, a_, b_)
    f.solids["joint"] = jt
    log("  main: rear chassis and joint")
    # ---------------- articulation line + front chassis
    a0 = math.radians(10.0)
    art = ref_line(f, DB.XYZ.Zero, V(3 * math.cos(a0), 3 * math.sin(a0), 0), DB.XYZ.BasisZ)
    pin(f, f.plan, f.cLR.GetReference(), art, 0)
    pin(f, f.plan, f.cFB.GetReference(), art, 0)
    arc_ = DB.Arc.Create(DB.XYZ.Zero, M(2), a0, math.pi / 2, DB.XYZ.BasisX, DB.XYZ.BasisY)
    d = f.fc.NewAngularDimension(f.plan, arc_, lref(f, art.UniqueId), f.cLR.GetReference())
    ad = f.fm.get_Parameter("ArtDim")
    fo_ad = ad.Formula
    f.fm.SetFormula(ad, None)
    f.fm.Set(ad, math.pi / 2 - a0)
    f.doc.Regenerate()
    d.FamilyLabel = ad
    f.fm.SetFormula(ad, fo_ad)
    f.doc.Regenerate()
    f.solids["art_line"] = art
    fsym = load_nested(f, pa["front"])
    fr = f.fc.NewFamilyInstance(sref(f, art.UniqueId, 2), DB.XYZ.Zero, art.GeometryCurve.Direction, fsym)
    f.doc.Regenerate()
    for a_ in ("Front_Axle_Position", "Front_Track_Width", "Front_Tyre_Diameter", "Tyre_Width", "Rim_Diameter", "Tread_Depth",
               "Ground_Clearance", "Articulation_Pivot_Height", "Loader_Arm_Length", "Bucket_Width", "Bucket_Depth",
               "Bucket_Height", "LiftAng", "BkAng", "Show_Capacity_Volume"):
        assoc(f, fr, a_, a_)
    _assoc_mats(f, fr, m)
    f.solids["front"] = fr
    log("  main: front chassis on the articulation line")
    # ---------------- steering cylinders
    pDX, pDY = rp(f, "x", "RigDatum", None, -1), rp(f, "y", "RigDatum", None, -1)
    pSZ = rp(f, "z", "SteerZH")
    pRX = rp(f, "x", "SteerRX", None, -1)
    pRY = {"L": rp(f, "y", "SteerRY"), "R": rp(f, "y", "SteerRY", None, -1)}
    ssym = load_nested(f, pa["steer_cyl"])
    z = f.val("SteerZH")
    for side in ("L", "R"):
        px, py = rp(f, "x", "JS%sx" % side, pDX, 1), rp(f, "y", "JS%sy" % side, pDY, 1)
        P0 = V(_c(pRX, "x"), _c(pRY[side], "y"), z)
        P1 = V(_c(px, "x"), _c(py, "y"), z)
        ln = plan_line(f, pSZ, P0, P1)
        pin(f, f.plan, pRX.GetReference(), ln, 0)
        pin(f, f.plan, pRY[side].GetReference(), ln, 0)
        pin(f, f.plan, px.GetReference(), ln, 1)
        pin(f, f.plan, py.GetReference(), ln, 1)
        f.doc.Regenerate()
        inst = f.fc.NewFamilyInstance(sref(f, ln.UniqueId, 2), P0, ln.GeometryCurve.Direction, ssym)
        f.doc.Regenerate()
        assoc(f, inst, "CylinderLength", "SteerLen%s" % side)
        for a_, b_ in (("BarrelMaterial", m["CylinderMaterial"]), ("RodMaterial", m["RodMaterial"]),
                       ("HoseMaterial", m["HoseMaterial"]), ("PinMaterial", m["PinMaterial"])):
            assoc(f, inst, a_, b_)
        f.solids["steer_" + side.lower()] = inst
        f.solids["steer_line_" + side.lower()] = ln
    log("  main: steering cylinders")
    # ---------------- envelope ring (EZ_Envelope_Visual subcategory: excluded from QA solids and from the render export)
    f.ring("envelope_ring", "Envelope_Radius", 0.3, "EZ_Zone_Vehicle")
    # ---------------- family types = bucket options
    fm = f.fm
    fm.RenameCurrentType(BUCKET_TYPES[0][0])
    first = True
    for nm, w, dpt, h in BUCKET_TYPES:
        if not first:
            fm.NewType(nm)
        first = False
        fm.Set(fm.get_Parameter("Bucket_Width"), M(w))
        fm.Set(fm.get_Parameter("Bucket_Depth"), M(dpt))
        fm.Set(fm.get_Parameter("Bucket_Height"), M(h))
        fm.Set(fm.get_Parameter("Operating_Weight_Reference"),
               DB.UnitUtils.ConvertToInternalUnits(OPERATING_WEIGHT, DB.UnitTypeId.Kilograms))
    for t_ in fm.Types:
        if t_.Name == DEFAULT_TYPE:
            fm.CurrentType = t_
    f.doc.Regenerate()
    log("  main: types")


# ====================================================================== expected values (pure Python)
def py_state(lift_in, bk_in, art_in, depth=BK_TIP, arm_l=ARM_L, preset=0):
    if preset:
        n, name, lift_in, bk_in, art_in = PRESETS[preset - 1]
    lmin = math.degrees(math.asin((0.4 - ARM_A[1]) / arm_l))
    lift = max(lmin, min(LIFT_MAX, lift_in))
    art = max(-ARTIC_MAX, min(ARTIC_MAX, art_in))
    bz = ARM_A[1] + arm_l * math.sin(math.radians(lift))
    lt = depth + 0.1
    rho = math.hypot(lt, 0.4)
    gl = math.degrees(math.atan(0.4 / lt)) - math.degrees(math.asin(min(1.0, bz / rho)))
    lo, hi = max(bucket_min(lift), gl), bucket_max(lift)
    bk = max(lo, min(hi, bk_in))
    return lift, bk, art


def py_steer(art):
    a = math.radians(art)
    out = {}
    for side, s_ in (("L", 1), ("R", -1)):
        fx, fy = STEER_FRONT[0], s_ * STEER_FRONT[1]
        F = (fx * math.cos(a) - fy * math.sin(a), fx * math.sin(a) + fy * math.cos(a))
        R = (STEER_REAR[0], s_ * STEER_REAR[1])
        out[side] = (R, F, math.hypot(F[0] - R[0], F[1] - R[1]))
    return out


# ====================================================================== measurement helpers
def wl_sol(doc, labels=None):
    return doc_solids(doc, labels or {})


def _sel(sol, body=None, mat=None):
    return [s for (b, p, mm, s) in sol if (body is None or b == body) and (mat is None or mm == mat)]


def _centroid(sols):
    v, cx, cy, cz = 0.0, 0.0, 0.0, 0.0
    for s in sols:
        c = s.ComputeCentroid()
        cx += c.X * s.Volume
        cy += c.Y * s.Volume
        cz += c.Z * s.Volume
        v += s.Volume
    return (ft(cx / v), ft(cy / v), ft(cz / v)) if v > 0 else (float("nan"),) * 3


def host_labels(doc):
    out = {}
    for e in DB.FilteredElementCollector(doc).OfClass(DB.FamilyInstance).ToElements():
        fn = e.Symbol.FamilyName
        if fn == "WL_RearChassis":
            out["rear"] = e
        elif fn == "WL_FrontChassis":
            out["front"] = e
        elif fn == "WL_ArticulationJoint":
            out["joint"] = e
        elif fn == "WL_SteeringCylinder":
            out["steer_l" if e.GetTransform().Origin.Y > 0 else "steer_r"] = e
    return out


def lod_counts(doc):
    out = {}
    for nm, lv in (("coarse_LOD200", DB.ViewDetailLevel.Coarse), ("medium_LOD300", DB.ViewDetailLevel.Medium),
                   ("fine_LOD350", DB.ViewDetailLevel.Fine)):
        opt = DB.Options()
        opt.DetailLevel = lv
        sol = []
        for e in DB.FilteredElementCollector(doc).OfClass(DB.FamilyInstance).ToElements():
            geo = e.get_Geometry(opt)
            if geo is not None:
                _walk_solids(doc, geo, DB.Transform.Identity, sol, "x", "x")
        out[nm] = len(sol)
    return out


# ====================================================================== flex tests (delta measurements in the host)
def flex_list():
    tw2 = TYRE_W / 2 + SIDEWALL
    return [
        # parameter, value, body, material, measure, expected delta
        ("Front_Track_Width", 2.30, "front", TY, "ymax", 0.07),
        ("Rear_Track_Width", 2.30, "rear", TY, "ymax", 0.07),
        ("Tyre_Width", 0.65, "front", TY, "ymax", (0.65 - TYRE_W) / 2),
        ("Tyre_Width", 0.65, "rear", TY, "ymin", -(0.65 - TYRE_W) / 2),
        ("Front_Tyre_Diameter", 1.70, "front", TY, "zmax", 1.70 - TYRE_D),
        ("Front_Tyre_Diameter", 1.70, "front", TY, "zmin", 0.0),
        ("Rear_Tyre_Diameter", 1.70, "rear", TY, "zmax", 1.70 - TYRE_D),
        ("Front_Axle_Position", 1.80, "front", TY, "xcen", 0.15),
        ("Rear_Axle_Position", 1.80, "rear", TY, "xcen", -0.15),
        ("Ground_Clearance", 0.45, "front", "WL_Axle_Charcoal", "zmin", 0.04),
        ("Ground_Clearance", 0.45, "rear", "WL_Axle_Charcoal", "zmin", 0.04),
        ("Articulation_Pivot_Height", 1.00, "joint", None, "zmax", 0.04),
        ("Articulation_Pivot_Height", 1.00, "joint", None, "zmin", 0.04),
        ("Cabin_Height", 1.85, "rear", GL, "zmax", 0.10),
        ("Cabin_Width", 1.60, "rear", GL, "ymax", 0.05),
        ("Cabin_Length", 1.70, "rear", GL, "xmin", -0.10),
        ("Cabin_Length", 1.70, "rear", None, "xmin", -0.10),
        ("Engine_Compartment_Length", 1.30, "rear", None, "xmin", -0.13),
        ("Engine_Compartment_Length", 1.30, "rear", RC, "xmin", -0.13),
        ("Rear_Counterweight_Length", 0.55, "rear", None, "xmin", -0.10),
        ("Bucket_Width", 3.00, "front", WS, "ymax", 0.05),
        ("Bucket_Depth", BK_TIP + 0.10, "front", WS, "xmax", 0.10 * math.cos(math.radians(ROLLBACK_CARRY))),
        ("Bucket_Height", BK_TOP + 0.43 + 0.08, "front", CH, "zmax", 0.08 * math.cos(math.radians(ROLLBACK_CARRY))),
        ("Loader_Arm_Length", 2.95, "front", WS, "xmax", 0.115 * math.cos(math.radians(LIFT_CARRY))),
    ]


def _measure(sol, body, mat, what):
    s = _sel(sol, body, mat)
    if what in ("xcen", "ycen", "zcen"):
        return _centroid(s)["xyz".index(what[0])]
    return _extent(s, what)


def run_flex(f):
    bad = 0
    lab = host_labels(f.doc)
    for pname, v, body, mat, what, expect in flex_list():
        g_ = DB.TransactionGroup(f.doc, "flex")
        g_.Start()
        try:
            before = _measure(wl_sol(f.doc, lab), body, mat, what)
            ok, msgs = _apply(f, [(pname, v)])
            got = _measure(wl_sol(f.doc, lab), body, mat, what) - before
        except Exception as e:
            ok, msgs, got = False, ["measure " + str(e)[:100]], float("nan")
        g_.RollBack()
        good = ok and got == got and abs(got - expect) < 0.003
        bad += 0 if good else 1
        QA["flex"].append({"param": pname, "value": v, "check": "%s %s %s" % (body, mat or "all", what),
                           "expected_delta": round(expect, 4), "measured_delta": round(got, 4) if got == got else None,
                           "ok": good, "revit": msgs})
        log("  flex %s=%s: %s %s %s delta %.4f (expected %.4f) %s %s" % (pname, v, body, mat or "all", what, got, expect,
                                                                       "OK" if good else "FAIL", msgs or ""))
    return bad


# ====================================================================== host states
def host_cases():
    c = [("default (manual carry)", [], (LIFT_CARRY, ROLLBACK_CARRY, 0.0), {}),
         ("manual lift 10, bucket 20, artic 20", [("Lift_Angle", 10.0), ("Bucket_Tilt_Angle", 20.0), ("Articulation_Angle", 20.0)],
          (10.0, 20.0, 20.0), {}),
         ("clamp lift 60", [("Lift_Angle", 60.0)], (60.0, ROLLBACK_CARRY, 0.0), {}),
         ("clamp bucket -70 at lift 0", [("Lift_Angle", 0.0), ("Bucket_Tilt_Angle", -70.0)], (0.0, -70.0, 0.0), {}),
         ("clamp bucket 70 at lift 0", [("Lift_Angle", 0.0), ("Bucket_Tilt_Angle", 70.0)], (0.0, 70.0, 0.0), {}),
         ("ground limit: lowered, bucket -30", [("Lift_Angle", -40.0), ("Bucket_Tilt_Angle", -30.0)], (-40.0, -30.0, 0.0), {}),
         ("clamp artic 55", [("Articulation_Angle", 55.0)], (LIFT_CARRY, ROLLBACK_CARRY, 55.0), {}),
         ("clamp artic -55", [("Articulation_Angle", -55.0)], (LIFT_CARRY, ROLLBACK_CARRY, -55.0), {}),
         ("Loader_Arm_Length 2.95, lowered", [("Loader_Arm_Length", 2.95), ("Configuration_Preset", 1)], None,
          {"arm_l": 2.95, "preset": 1}),
         ("articulated left + fully raised", [("Lift_Angle", 60.0), ("Bucket_Tilt_Angle", 60.0), ("Articulation_Angle", 40.0)],
          (60.0, 60.0, 40.0), {}),
         ("articulated right + lowered dump", [("Lift_Angle", -40.0), ("Bucket_Tilt_Angle", -60.0), ("Articulation_Angle", -40.0)],
          (-40.0, -60.0, -40.0), {})]
    for n, name, li, bk, ar in PRESETS:
        c.append(("preset %d %s" % (n, name), [("Configuration_Preset", n)], None, {"preset": n}))
    return c


def _type_by_name(f, name):
    for t_ in f.fm.Types:
        if t_.Name == name:
            return t_


def check_state(f, name, vals, inp, opt, type_name=None):
    lab = host_labels(f.doc)
    g_ = DB.TransactionGroup(f.doc, "state")
    g_.Start()
    if type_name:
        tt = DB.Transaction(f.doc, "type")
        tt.Start()
        f.fm.CurrentType = _type_by_name(f, type_name)
        tt.Commit()
    ok, msgs = _apply(f, vals)
    rep = {"state": name, "applied": ok, "revit": msgs, "type": type_name or DEFAULT_TYPE}
    try:
        depth = _pv(f, "Bucket_Depth")
        arm_l = opt.get("arm_l", ARM_L)
        if opt.get("preset"):
            lift, bk, art = py_state(0, 0, 0, depth, arm_l, opt["preset"])
        else:
            lift, bk, art = py_state(inp[0], inp[1], inp[2], depth, arm_l)
        got = (_pv(f, "LiftAng"), _pv(f, "BkAng"), _pv(f, "ArtEff"))
        rep["effective_angles"] = [round(x, 4) for x in got]
        rep["expected_angles"] = [round(x, 4) for x in (lift, bk, art)]
        rep["angles_ok"] = all(abs(got[i] - (lift, bk, art)[i]) < 1e-4 for i in range(3))
        pz = pose(lift, bk, arm_l)
        tipx = pz["B"][0] + (depth + 0.1) * math.cos(math.radians(bk)) + 0.4 * math.sin(math.radians(bk))
        tipz = pz["B"][1] + (depth + 0.1) * math.sin(math.radians(bk)) - 0.4 * math.cos(math.radians(bk))
        st = py_steer(art)
        r_ = dict((n_, round(_pv(f, n_), 4)) for n_ in (
            "Loader_Arm_Height", "Loader_Arm_Position", "Bucket_Position", "Lift_Cylinder_Extension", "Tilt_Cylinder_Extension",
            "Steering_Cylinder_Extension", "Steering_Cylinder_Extension_Right", "Overall_Length", "Overall_Height",
            "Overall_Width", "Wheelbase"))
        exp = {"Loader_Arm_Height": pz["B"][1], "Loader_Arm_Position": pz["B"][0], "Bucket_Position": tipz,
               "Lift_Cylinder_Extension": pz["lift_cyl"] - LIFT_CLOSED, "Tilt_Cylinder_Extension": pz["tilt_cyl"] - TILT_CLOSED,
               "Steering_Cylinder_Extension": st["L"][2] - STEER_CLOSED,
               "Steering_Cylinder_Extension_Right": st["R"][2] - STEER_CLOSED}
        rep["reported"] = r_
        rep["reported_errors"] = dict((k, round(r_[k] - v, 5)) for k, v in exp.items() if abs(r_[k] - v) > 1e-3)
        rep["strokes_in_range"] = (-1e-4 <= exp["Lift_Cylinder_Extension"] <= LIFT_CYL[1] + 1e-4
                                   and -1e-4 <= exp["Tilt_Cylinder_Extension"] <= TILT_CYL[1] + 1e-4
                                   and -1e-4 <= exp["Steering_Cylinder_Extension"] <= STEER_STROKE + 1e-4
                                   and -1e-4 <= exp["Steering_Cylinder_Extension_Right"] <= STEER_STROKE + 1e-4)
        sol = wl_sol(f.doc, lab)
        # front chassis frame
        t = lab["front"].GetTransform()
        a = math.radians(art)
        rep["front_frame_err"] = round(max(abs(ft(t.Origin.X)), abs(ft(t.Origin.Y)), abs(ft(t.Origin.Z)),
                                           abs(t.BasisX.X - math.cos(a)), abs(t.BasisX.Y - math.sin(a)), abs(t.BasisZ.Z - 1)), 6)
        # wheels: on the ground, centred on their axles
        wr = {}
        for body, ax in (("front", (_pv(f, "Front_Axle_Position") * math.cos(a), _pv(f, "Front_Axle_Position") * math.sin(a))),
                         ("rear", (-_pv(f, "Rear_Axle_Position"), 0.0))):
            ts = _sel(sol, body, TY)
            c = _centroid(ts)
            wr[body] = {"zmin": round(_extent(ts, "zmin"), 4), "centroid": [round(x, 4) for x in c],
                        "axle_err": round(math.hypot(c[0] - ax[0], c[1] - ax[1]), 4)}
        rep["wheels"] = wr
        rep["wheels_ok"] = all(abs(w["zmin"]) < 0.01 and w["axle_err"] < 0.01 for w in wr.values())
        # steering cylinders: base pin on the rear frame, rod pin (origin + dir * length) on the front frame
        se = []
        for side in ("L", "R"):
            e = lab["steer_" + side.lower()]
            tr = e.GetTransform()
            o = (ft(tr.Origin.X), ft(tr.Origin.Y))
            Ln = ft(e.LookupParameter("CylinderLength").AsDouble())
            end = (o[0] + tr.BasisX.X * Ln, o[1] + tr.BasisX.Y * Ln)
            R, F, L_ = st[side]
            se.append(max(math.hypot(o[0] - R[0], o[1] - R[1]), math.hypot(end[0] - F[0], end[1] - F[1]),
                          abs(ft(tr.Origin.Z) - (_pv(f, "Articulation_Pivot_Height") - 0.01))))
        rep["steer_pin_err"] = round(max(se), 5)
        # ground, size, clashes
        zmin = min(_extent([s], "zmin") for s in _sel(sol))
        rep["lowest_point"] = round(zmin, 4)
        hz = _extent(_sel(sol), "zmax")
        rep["measured_height"] = round(hz, 4)
        rep["height_formula_error"] = round(r_["Overall_Height"] - hz, 4)
        if abs(art) < 1e-6:
            lx = _extent(_sel(sol), "xmax") - _extent(_sel(sol), "xmin")
            rep["measured_length"] = round(lx, 4)
            rep["length_formula_error"] = round(r_["Overall_Length"] - lx, 4)
        n, nb, hits = exa_clash(f, sol=sol)
        rep.update({"solids": n, "bodies": nb, "clashes": hits})
        rep["ok"] = (ok and rep["angles_ok"] and not rep["reported_errors"] and rep["strokes_in_range"] and rep["wheels_ok"]
                     and rep["steer_pin_err"] < 0.003 and rep["front_frame_err"] < 1e-4 and zmin > -0.003 and not hits)
    except Exception:
        import traceback
        rep["error"] = traceback.format_exc()[-700:]
        rep["ok"] = False
    g_.RollBack()
    QA["states"].append(rep)
    log("  state %s [%s]: %s angles=%s/%s rep_err=%s strokes=%s wheels=%s steer=%.4f low=%.3f H=%.3f(%+.3f) L=%s clashes=%d/%s %s" % (
        name, rep["type"].split(" - ")[1], "OK" if rep["ok"] else "FAIL", rep.get("effective_angles"), rep.get("angles_ok"),
        rep.get("reported_errors"), rep.get("strokes_in_range"), rep.get("wheels_ok"), rep.get("steer_pin_err", -1),
        rep.get("lowest_point", -9), rep.get("measured_height", -1), rep.get("height_formula_error", 0),
        rep.get("length_formula_error"), len(rep.get("clashes", [])), rep.get("solids"), rep.get("clashes", [])[:6]))
    if rep.get("error"):
        log("    ERROR", rep["error"])
    return rep


def run_states(f):
    for name, vals, inp, opt in host_cases():
        check_state(f, name, vals, inp, opt)
    for tn, w, dpt, h in (BUCKET_TYPES[0], BUCKET_TYPES[2]):
        for n in (1, 3, 6, 7):
            check_state(f, "preset %d" % n, [("Configuration_Preset", n)], None, {"preset": n}, tn)


# ====================================================================== front chassis document: joints + internal clashes
def front_cases():
    c = []
    for n, name, li, bk, ar in PRESETS[:7]:
        c.append(("preset %d %s" % (n, name), li, bk, {}))
    for li in (LIFT_MIN, -20.0, 0.0, 20.0, LIFT_MAX):
        lo = max(bucket_min(li), py_state(li, -90, 0)[1])
        c.append(("lift %.1f bucket min %.1f" % (li, lo), li, lo, {}))
        c.append(("lift %.1f bucket max %.1f" % (li, bucket_max(li)), li, bucket_max(li), {}))
    c.append(("arm 2.95 carry", LIFT_CARRY, ROLLBACK_CARRY, {"Loader_Arm_Length": 2.95}))
    for tn, w, dpt, h in (BUCKET_TYPES[0], BUCKET_TYPES[2]):
        for li, bk in ((LIFT_MIN, ROLLBACK_GROUND), (LIFT_MIN, 0.0), (LIFT_MAX, -DUMP_MAX_LIFT), (LIFT_CARRY, ROLLBACK_CARRY)):
            c.append(("%s lift %.1f bucket %.1f" % (tn.split(" - ")[1], li, bk), li, bk, {"Bucket_Depth": dpt, "Bucket_Height": h}))
    return c


def front_joint_check(doc, lift, bk, arm_l):
    p = pose(lift, bk, arm_l)
    F = (p["B"][0] + math.cos(math.radians(bk)), p["B"][1] + math.sin(math.radians(bk)))
    p["F"] = F
    spec = [("WL_LiftArm_L", "A", "B", ARM_Y, None), ("WL_LiftArm_R", "A", "B", -ARM_Y, None),
            ("WL_CrossTube", "A", "B", 0.0, None), ("WL_BellCrank", "R", "E", 0.0, None), ("WL_TiltLink", "E", "D", 0.0, None),
            ("WL_Bucket", "B", "F", 0.0, None), ("WL_LiftCylinder", "C0", "LE", ARM_Y, "LE"),
            ("WL_LiftCylinder", "C0", "LE", -ARM_Y, "LE"), ("WL_TiltCylinder", "T0", "K", 0.0, "K")]
    fr = {}
    for e in DB.FilteredElementCollector(doc).OfClass(DB.FamilyInstance).ToElements():
        t = e.GetTransform()
        cl = e.LookupParameter("CylinderLength")
        fr.setdefault(e.Symbol.FamilyName, []).append(((ft(t.Origin.X), ft(t.Origin.Y), ft(t.Origin.Z)),
                                                        (t.BasisX.X, t.BasisX.Y, t.BasisX.Z),
                                                        ft(cl.AsDouble()) if cl is not None else None))
    bad, wo, wa = [], 0.0, 0.0
    for fam, j0, j1, y, endj in spec:
        e0 = (p[j0][0], y, p[j0][1])
        e1 = (p[j1][0], y, p[j1][1])
        dv = [e1[i] - e0[i] for i in range(3)]
        n = math.sqrt(sum(c * c for c in dv))
        dv = [c / n for c in dv]
        cands = fr.get(fam, [])
        if not cands:
            bad.append(fam + " missing")
            continue
        best = min(cands, key=lambda c: sum((c[0][i] - e0[i]) ** 2 for i in range(3)))
        do = math.sqrt(sum((best[0][i] - e0[i]) ** 2 for i in range(3)))
        dd = math.degrees(math.acos(max(-1.0, min(1.0, sum(best[1][i] * dv[i] for i in range(3))))))
        if endj and best[2] is not None:
            end = [best[0][i] + best[1][i] * best[2] for i in range(3)]
            do = max(do, math.sqrt(sum((end[i] - e1[i]) ** 2 for i in range(3))))
        wo, wa = max(wo, do), max(wa, dd)
        if do > 0.003 or dd > 0.05:
            bad.append("%s %s->%s origin/end err %.4f m, dir err %.3f deg" % (fam, j0, j1, do, dd))
    return bad, wo, wa, p


def front_qa():
    d = app.OpenDocumentFile(P("WL_FrontChassis"))
    f = _DocF(d)
    try:
        for name, li, bk, L_ in front_cases():
            g_ = DB.TransactionGroup(d, "pose")
            g_.Start()
            ok, msgs = _apply(f, [("LiftAng", li), ("BkAng", bk)] + list(L_.items()))
            rep = {"state": name, "lift": round(li, 3), "bucket": round(bk, 3), "applied": ok, "revit": msgs}
            try:
                jb, wo, wa, p = front_joint_check(d, li, bk, L_.get("Loader_Arm_Length", ARM_L))
                n, nb, hits = exa_clash(f, sol=doc_solids(d))
                rep.update({"joint_failures": jb, "max_joint_err_m": round(wo, 5), "max_dir_err_deg": round(wa, 4),
                            "lift_stroke": round(p["lift_cyl"] - LIFT_CLOSED, 4), "tilt_stroke": round(p["tilt_cyl"] - TILT_CLOSED, 4),
                            "solids": n, "bodies": nb, "clashes": hits})
                rep["ok"] = ok and not jb and not hits
            except Exception:
                import traceback
                rep["error"] = traceback.format_exc()[-600:]
                rep["ok"] = False
            g_.RollBack()
            QA["front"].append(rep)
            log("  front %s: %s joints=%s (max %.4f m / %.3f deg) strokes %s/%s clashes=%d over %s/%s %s" % (
                name, "OK" if rep["ok"] else "FAIL", "OK" if not rep.get("joint_failures") else rep["joint_failures"],
                rep.get("max_joint_err_m", -1), rep.get("max_dir_err_deg", -1), rep.get("lift_stroke"), rep.get("tilt_stroke"),
                len(rep.get("clashes", [])), rep.get("solids"), rep.get("bodies"), rep.get("clashes", [])[:8]))
            if rep.get("error"):
                log("    ERROR", rep["error"])
    finally:
        d.Close(False)


def rear_qa():
    d = app.OpenDocumentFile(P("WL_RearChassis"))
    f = _DocF(d)
    try:
        for name, vals in (("default", []), ("long cab + engine", [("Cabin_Length", 1.70), ("Engine_Compartment_Length", 1.30)]),
                           ("wide cab, high cab", [("Cabin_Width", 1.60), ("Cabin_Height", 1.85)]),
                           ("wide track, wide tyres", [("Rear_Track_Width", 2.30), ("Tyre_Width", 0.65)])):
            g_ = DB.TransactionGroup(d, "rear")
            g_.Start()
            try:
                ok, msgs = _apply(f, vals)
                n, nb, hits = exa_clash(f, sol=doc_solids(d))
            finally:
                g_.RollBack()
            rep = {"state": name, "applied": ok, "revit": msgs, "solids": n, "bodies": nb, "clashes": hits, "ok": ok and not hits}
            QA["rear"].append(rep)
            log("  rear %s: %s clashes=%d over %d/%d %s" % (name, "OK" if rep["ok"] else "FAIL", len(hits), n, nb, hits[:6]))
    finally:
        d.Close(False)


def bucket_qa():
    """Struck capacity: the hidden capacity_ref solid's real Revit volume vs the Bucket_Struck_Capacity formula vs Python."""
    d = app.OpenDocumentFile(P("WL_Bucket"))
    f = _DocF(d)
    try:
        for tn, w, dpt, h in BUCKET_TYPES:
            g_ = DB.TransactionGroup(d, "cap")
            g_.Start()
            ok, msgs = _apply(f, [("Bucket_Width", w), ("Bucket_Depth", dpt), ("Bucket_Height", h), ("Show_Capacity_Volume", 1)])
            sol = doc_solids(d)
            vol = sum(s.Volume for (b, p, mm, s) in sol if mm == "EZ_Zone_Equipment") * 0.0283168
            fs = f.fm.CurrentType.AsDouble(f.fm.get_Parameter("Bucket_Struck_Capacity")) * 0.0283168
            fh = f.fm.CurrentType.AsDouble(f.fm.get_Parameter("Bucket_Capacity")) * 0.0283168
            g_.RollBack()
            ps, ph = bucket_capacity(w, dpt, h - 0.43)
            rep = {"type": tn, "revit_solid_volume_m3": round(vol, 4), "formula_struck_m3": round(fs, 4),
                   "python_struck_m3": round(ps, 4), "formula_heaped_m3": round(fh, 4), "python_heaped_m3": round(ph, 4),
                   "ok": ok and abs(vol - fs) < 0.01 and abs(fs - ps) < 0.005 and abs(fh - ph) < 0.005}
            QA["bucket"].append(rep)
            log("  bucket %s: solid %.4f, formula struck %.4f, python struck %.4f, heaped %.4f / %.4f %s" % (
                tn, vol, fs, ps, fh, ph, "OK" if rep["ok"] else "FAIL"))
    finally:
        d.Close(False)


def run_types(f):
    lab = host_labels(f.doc)
    for t_ in list(f.fm.Types):
        tt = DB.Transaction(f.doc, "type")
        tt.Start()
        f.fm.CurrentType = t_
        tt.Commit()
        sol = wl_sol(f.doc, lab)
        bx = _extent(_sel(sol, "front", WS), "xmax")
        cap = f.fm.CurrentType.AsDouble(f.fm.get_Parameter("Bucket_Capacity")) * 0.0283168
        QA["types"].append({"type": t_.Name, "Bucket_Depth": _pv(f, "Bucket_Depth"), "Bucket_Height": _pv(f, "Bucket_Height"),
                            "Bucket_Capacity_m3": round(cap, 4), "edge_xmax": round(bx, 4)})
        log("  type %s: depth %.3f height %.3f capacity %.3f m3, edge xmax %.4f" % (t_.Name, _pv(f, "Bucket_Depth"),
                                                                                _pv(f, "Bucket_Height"), cap, bx))
    tt = DB.Transaction(f.doc, "type back")
    tt.Start()
    f.fm.CurrentType = _type_by_name(f, DEFAULT_TYPE)
    tt.Commit()


def run_qa(f):
    fams = sorted(set(x.Name for x in DB.FilteredElementCollector(f.doc).OfClass(DB.Family).ToElements()))
    QA["nested"]["host_families"] = fams
    log("  families in host:", ", ".join(fams))
    bad = run_flex(f)
    run_states(f)
    mats = {}
    for (bd, p, mm, s) in wl_sol(f.doc, host_labels(f.doc)):
        mats[mm] = mats.get(mm, 0) + 1
    QA["materials"] = mats
    log("  materials:", mats, "non-WL:", [k for k in mats if not k.startswith(("WL_", "EZ_"))])
    QA["lod"] = lod_counts(f.doc)
    log("  LOD solid counts:", QA["lod"])
    run_types(f)
    return bad


# ====================================================================== save, reopen
def _next_version(base):
    k = 1
    while os.path.exists(os.path.join(OUT, "%s_v%02d.rfa" % (base, k))):
        k += 1
    return os.path.join(OUT, "%s_v%02d.rfa" % (base, k))


REQUIRED = ["Overall_Length", "Overall_Width", "Overall_Height", "Operating_Weight_Reference", "Ground_Clearance", "Wheelbase",
            "Front_Tyre_Diameter", "Rear_Tyre_Diameter", "Tyre_Width", "Rim_Diameter", "Front_Track_Width", "Rear_Track_Width",
            "Front_Axle_Position", "Rear_Axle_Position", "Articulation_Angle", "Articulation_Pivot_Height",
            "Steering_Cylinder_Extension", "Loader_Arm_Length", "Loader_Arm_Height", "Loader_Arm_Position", "Lift_Angle",
            "Lift_Cylinder_Extension", "Bucket_Width", "Bucket_Height", "Bucket_Depth", "Bucket_Capacity", "Bucket_Tilt_Angle",
            "Bucket_Position", "Left_Lift_Cylinder_Extension", "Right_Lift_Cylinder_Extension", "Tilt_Cylinder_Extension",
            "Cabin_Width", "Cabin_Height", "Cabin_Length", "Rear_Counterweight_Length", "Engine_Compartment_Length",
            "Configuration_Preset"]


def reopen_check(path):
    d = app.OpenDocumentFile(path)
    rep = {"path": path}
    try:
        fm = d.FamilyManager
        names = set(p.Definition.Name for p in fm.Parameters)
        rep["missing_parameters"] = [n for n in REQUIRED if n not in names]
        rep["parameter_count"] = len(names)
        rep["types"] = [t.Name for t in fm.Types]
        rep["families"] = sorted(set(x.Name for x in DB.FilteredElementCollector(d).OfClass(DB.Family).ToElements()))
        rep["hyundai_text_found"] = [p.Definition.Name for p in fm.Parameters
                                     if p.StorageType == DB.StorageType.String
                                     and "hyundai" in (fm.CurrentType.AsString(p) or "").lower()]
        f = _DocF(d)
        ok, msgs = _apply(f, [("Configuration_Preset", 9)])
        rep["flex_after_reopen"] = ok
        rep["artic_after_reopen"] = round(_pv(f, "ArtEff"), 4)
        t = host_labels(d)["front"].GetTransform()
        rep["front_dir_after_reopen"] = [round(t.BasisX.X, 4), round(t.BasisX.Y, 4)]
    finally:
        d.Close(False)
    return rep


def main_paths():
    d = part_paths()
    return d


def build_main():
    del LOG[:]
    _reset_qa()
    try:
        defs = shared_defs()
        f = Fam(MAIN_NAME)
        _quiet(f.t)
        main_family(f, defs, main_paths())
        f.doc.Regenerate()
        st = quiet_commit(f.t)
        log("  main commit:", st)
        if st != DB.TransactionStatus.Committed:
            raise Exception("host commit failed")
        bad = run_qa(f)
        so = DB.SaveAsOptions()
        so.OverwriteExistingFile = True
        so.MaximumBackups = 1
        vpath = _next_version(MAIN_NAME)
        f.doc.SaveAs(vpath, so)
        log("saved version", vpath)
        main_path = os.path.join(OUT, MAIN_NAME + ".rfa")
        f.doc.SaveAs(main_path, so)
        f.doc.Close(False)
        CURRENT[0] = None
        log("saved", main_path, "flex failures:", bad)
        QA["version_file"] = vpath
        QA["reopen"] = reopen_check(main_path)
        log("  reopen:", QA["reopen"])
        front_qa()
        rear_qa()
        bucket_qa()
    except Exception as e:
        import traceback
        log("FAILED main", e, traceback.format_exc()[-1500:])
        for c in QUIET:
            log("REVIT:", " | ".join(c.msgs[:10]))
        _cleanup()
    _dump_qa()
    return LOG


def _dump_qa():
    with open(os.path.join(CODE, "wl_qa.json"), "w") as fh:
        json.dump(QA, fh, indent=1, default=str)


def build_qa(which="front,rear,bucket"):
    del LOG[:]
    _reset_qa()
    try:
        if "host" in which:
            d = app.OpenDocumentFile(os.path.join(OUT, MAIN_NAME + ".rfa"))
            f = _DocF(d)
            try:
                run_qa(f)
            finally:
                d.Close(False)
        if "front" in which:
            front_qa()
        if "rear" in which:
            rear_qa()
        if "bucket" in which:
            bucket_qa()
    except Exception as e:
        import traceback
        log("FAILED qa", e, traceback.format_exc()[-1500:])
    _dump_qa()
    return LOG
