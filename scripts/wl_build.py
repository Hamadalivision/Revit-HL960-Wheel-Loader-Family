# -*- coding: utf-8 -*-
"""ANSORI HL960 articulated wheel loader: parametric Revit 2025 family ANSORI_HL960_Wheel_Loader.rfa.

Original HL960 (not HL960A). Every solid is a native Revit extrusion, model text or nested family instance;
there is no mesh, OBJ, IFC import or DirectShape anywhere in the family.

Architecture (all nested families work-plane based, "Always vertical" off):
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

Run inside Revit 2025 via run_wl.py.
"""
import os
import math
import clr
from Autodesk.Revit import DB

MC = r"D:\BIM TWIN RESEARCH\PAPER_LLM_EXCLUSION_ZONES_AutCon2027\05_code\partC\build_ez_mobilecrane_v3.py"
exec(compile(open(MC).read(), MC, "exec"), globals())
CODE = os.path.join(ROOT, r"05_code\partE")
for _f in ("wl_design.py", "wl_common.py"):
    _p = os.path.join(CODE, _f)
    exec(compile(open(_p).read(), _p, "exec"), globals())

NESTED = os.path.join(OUT, "wl_nested")
LOGFILE = os.path.join(CODE, "wl_build_log.txt")
MAIN_NAME = "ANSORI_HL960_Wheel_Loader"


def log(*a):
    import System
    line = " ".join([str(x) for x in a])
    LOG.append(line)
    try:
        System.IO.File.AppendAllText(LOGFILE, line + "\n")
    except Exception:
        pass


MATERIALS.clear()
MATERIALS.update({
    "WL_Ansori_Yellow": (245, 180, 0, 0), "WL_Charcoal": (45, 47, 51, 0), "WL_Glass_Tinted": (38, 52, 62, 45),
    "WL_Tyre_Rubber": (26, 26, 28, 0), "WL_Hose_Rubber": (16, 16, 17, 0), "WL_Cylinder_Steel": (128, 132, 138, 0),
    "WL_Chrome": (214, 218, 224, 0), "WL_Pin_Steel": (98, 101, 106, 0), "WL_Exhaust_DarkSteel": (58, 56, 54, 0),
    "WL_Brand_Charcoal": (24, 25, 27, 0), "WL_Light_Lens": (245, 245, 235, 0), "WL_Light_Amber": (255, 150, 0, 0),
    "WL_Light_Red": (200, 20, 20, 0), "WL_Mirror": (190, 200, 210, 0), "WL_Seat_Fabric": (32, 33, 36, 0),
    "WL_Antislip": (72, 74, 78, 0), "WL_Wear_Steel": (82, 84, 88, 0), "WL_Engine_Grey": (92, 96, 102, 0),
    "WL_Radiator_Core": (60, 62, 64, 0), "WL_Rubber_Seal": (14, 14, 15, 0), "WL_Axle_Charcoal": (52, 53, 56, 0),
    "EZ_Zone_Equipment": (245, 166, 35, 60), "EZ_Zone_Vehicle": (247, 225, 90, 55),
})
SHINY = {"WL_Chrome": (128, 95), "WL_Glass_Tinted": (120, 90), "WL_Cylinder_Steel": (90, 60),
         "WL_Ansori_Yellow": (64, 45), "WL_Mirror": (128, 95), "WL_Tyre_Rubber": (8, 10)}
Y_, CH, GL, TY, HS, CS, CR, PN, EX, BR, LN, AM, RD, MI, SE, AS, WS, EG, RC, SL = (
    "WL_Ansori_Yellow", "WL_Charcoal", "WL_Glass_Tinted", "WL_Tyre_Rubber", "WL_Hose_Rubber", "WL_Cylinder_Steel",
    "WL_Chrome", "WL_Pin_Steel", "WL_Exhaust_DarkSteel", "WL_Brand_Charcoal", "WL_Light_Lens", "WL_Light_Amber",
    "WL_Light_Red", "WL_Mirror", "WL_Seat_Fabric", "WL_Antislip", "WL_Wear_Steel", "WL_Engine_Grey",
    "WL_Radiator_Core", "WL_Rubber_Seal")


def P(name):
    return os.path.join(NESTED, name + ".rfa")


def _lock_closest(self, label, normal, plane):
    """Fam.lock, but aligning the face (with that normal) that lies ON the plane, not the first such face."""
    self.doc.Regenerate()
    ext = self.solids[label]
    view = self.front if abs(normal.Z) > 0.5 else self.plan
    opt = DB.Options()
    opt.ComputeReferences = True
    po = plane.BubbleEnd
    best = None
    for g_ in ext.get_Geometry(opt):
        if isinstance(g_, DB.Solid):
            for fc in g_.Faces:
                if isinstance(fc, DB.PlanarFace) and fc.FaceNormal.IsAlmostEqualTo(normal):
                    dist = abs((fc.Origin - po).DotProduct(normal))
                    if best is None or dist < best[0]:
                        best = (dist, fc)
    if best is None:
        raise Exception("%s: no face with normal %s" % (label, normal))
    if best[0] > M(0.0005):
        log("  WARNING lock %s: nearest face %.4f m from the plane" % (label, ft(best[0])))
    a = self.fc.NewAlignment(view, plane.GetReference(), best[1].Reference)
    a.IsLocked = True


Fam.lock = _lock_closest


_rp_orig = rp


def rp(f, axis, name, base=None, sign=1):
    """rp() from the crane framework, plus a unique name for planes measured backwards from a base plane."""
    if base is not None and sign < 0:
        if f.fm.get_Parameter(name + "_n") is None:
            lenp(f, name + "_n", formula=name)
        name = name + "_n"
    return _rp_orig(f, axis, name, base, sign)


# ====================================================================== LOD (detail level visibility)
# LOD 200 = Coarse (main masses), LOD 300 = Medium (+ tread lugs, grilles, lights, hoses, handrails, steps),
# LOD 350 = Fine (+ bolts, studs, handles, wiper, interior, engine internals). "C" = coarse-only stand-ins.
def lod(e, level):
    v = DB.FamilyElementVisibility(DB.FamilyElementVisibilityType.Model)
    if level == "M":
        v.IsShownInCoarse = False
    elif level == "F":
        v.IsShownInCoarse = False
        v.IsShownInMedium = False
    elif level == "C":
        v.IsShownInMedium = False
        v.IsShownInFine = False
    e.SetVisibility(v)
    return e


def L(level, *elems):
    for e in elems:
        lod(e, level)
    return elems[0] if len(elems) == 1 else elems


# ====================================================================== formula helpers
def _t(v, expr):
    return " %s %.4f m * %s" % ("-" if v < 0 else "+", abs(v), expr)


def _rotf(bx, bz, px, py, a):
    """Revit formulas for base + rot((px, py), a)."""
    fx = bx + _t(px, "cos(%s)" % a) + _t(-py, "sin(%s)" % a)
    fz = bz + _t(px, "sin(%s)" % a) + _t(py, "cos(%s)" % a)
    return fx, fz


def hull(pts):
    pts = sorted(set([(round(x, 5), round(y, 5)) for x, y in pts]))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def circ(cx, cy, r, n=16):
    return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def stadium(x0, x1, r, n=8):
    """Plate outline around two eyes on the x axis (x0, 0) and (x1, 0), radius r."""
    return arc(x1, 0, r, -90, 90, n) + arc(x0, 0, r, 90, 270, n)


def ycyl_r(f, label, cx, cz, rparam, y0, y1, mat):
    """Cylinder along Y through (cx, cz) whose radius is labelled with rparam (radial dimension in the Front view)."""
    r = f.val(rparam)
    ext = ycyl(f, label, cx, cz, r, y0, y1, mat)
    f.doc.Regenerate()
    for i in ext.Sketch.GetAllElements():
        c = f.doc.GetElement(i)
        if isinstance(c, DB.CurveElement) and isinstance(c.GeometryCurve, DB.Arc):
            cen = c.GeometryCurve.Center
            d = f.fc.NewRadialDimension(f.front, c.GeometryCurve.Reference, cen + V(r * 0.7, 0, r * 0.7))
            d.FamilyLabel = f.fm.get_Parameter(rparam)
            break
    return ext


def text_type(f, size, font="Arial Black"):
    name = "WL_%s_%dmm" % (font.replace(" ", ""), int(round(size * 1000)))
    found = [t for t in DB.FilteredElementCollector(f.doc).OfClass(DB.ModelTextType).ToElements()
             if DB.Element.Name.GetValue(t) == name]
    if found:
        return found[0]
    tt = list(DB.FilteredElementCollector(f.doc).OfClass(DB.ModelTextType).ToElements())[0].Duplicate(name)
    tt.LookupParameter("Text Size").Set(M(size))
    tt.LookupParameter("Text Font").Set(font)
    tt.LookupParameter("Bold").Set(1)
    return tt


def mtext(f, text, origin, xdir, ydir, size, depth, mat, align=None):
    tt = text_type(f, size)
    pl = DB.Plane.CreateByOriginAndBasis(origin, xdir.Normalize(), ydir.Normalize())
    sp = DB.SketchPlane.Create(f.doc, pl)
    mt = f.fc.NewModelText(text, tt, sp, origin, align or DB.HorizontalAlign.Left, M(depth))
    mp = mt.get_Parameter(DB.BuiltInParameter.MATERIAL_ID_PARAM)
    if mat in f.mats:
        mp.Set(f.mats[mat])
    else:
        f.fm.AssociateElementParameterToFamilyParameter(mp, f.fm.get_Parameter(mat))
    f.doc.Regenerate()
    return mt


def yesno_p(f, name, value=1, group=None):
    p = f.fm.get_Parameter(name)
    if p is None:
        p = f.fm.AddParameter(name, group or DB.GroupTypeId.Visibility, DB.SpecTypeId.Boolean.YesNo, True)
    f.fm.Set(p, value)
    return p


def vis_to(f, e, pname):
    f.fm.AssociateElementParameterToFamilyParameter(e.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM),
                                                    f.fm.get_Parameter(pname))


def flipped_plane(f, axis, name, sign):
    """Reference plane like rp(), but guaranteed to face +axis (sign > 0) or -axis (sign < 0), so that an instance
    hosted on it gets its local Z pointing outboard."""
    pl = rp(f, axis, name, None, sign)
    f.doc.Regenerate()
    comp = {"x": pl.Normal.X, "y": pl.Normal.Y, "z": pl.Normal.Z}[axis]
    if comp * sign < 0:
        pl.Flip()
        f.doc.Regenerate()
    return pl


# ====================================================================== WL_PinBoss: boss ring + pin (axis Z)
def pinboss_family():
    f = nested("WL_PinBoss")
    m = matlist(f, [("BossMaterial", Y_), ("PinMaterial", PN)])
    lenp(f, "BossRadius", 0.17)
    lenp(f, "PinRadius", 0.055)
    lenp(f, "BossHalfWidth", 0.075)
    lenp(f, "PinHalfLength", 0.13)
    lenp(f, "BossZn", formula="0 m - BossHalfWidth")
    lenp(f, "PinZn", formula="0 m - PinHalfLength")
    lenp(f, "CapZ0", formula="PinHalfLength - 0.015 m")
    lenp(f, "CapZn0", formula="0.015 m - PinHalfLength")
    lenp(f, "CapRadius", formula="PinRadius + 0.02 m")
    ring_disc(f, "boss", ["BossRadius", "PinRadius"], "BossZn", "BossHalfWidth", m["BossMaterial"])
    yesno_p(f, "ShowPin", 1)
    for e in (ring_disc(f, "pin", ["PinRadius"], "PinZn", "PinHalfLength", m["PinMaterial"]),):
        vis_to(f, e, "ShowPin")
    for e in (ring_disc(f, "pin_cap_a", ["CapRadius", "PinRadius"], "CapZ0", "PinHalfLength", m["PinMaterial"]),
              ring_disc(f, "pin_cap_b", ["CapRadius", "PinRadius"], "PinZn", "CapZn0", m["PinMaterial"])):
        vis_to(f, e, "ShowPin")
        lod(e, "F")
    return f


# ====================================================================== tyre tread lug (one half of an L3 chevron)
LUGS = 22                      # chevron pitches per tyre (estimate for 23.5R25 L3)


def lug_family(name, sign):
    """X = radial (extrusion from LugR0 to LugR1), Y = tangential, Z = axial. One half of a chevron, from the crown
    centre line to the shoulder; the outer face is locked to the LugHalfW plane so the lug follows Tyre_Width."""
    f = nested(name)
    m = matlist(f, [("TyreMaterial", TY)])
    lenp(f, "LugR0", WHEEL_Z - TREAD_DEPTH - 0.012)
    lenp(f, "LugR1", WHEEL_Z - 0.004)
    lenp(f, "LugHalfW", TYRE_W / 2.0 - 0.03)
    H = f.val("LugHalfW")
    w, sh = 0.048, 0.090
    pts = [(-w - sh / 2.0, 0.012), (w - sh / 2.0, 0.012), (w + sh / 2.0, H), (-w + sh / 2.0, H)]
    pts = [(y, sign * z) for y, z in pts]
    e = axial(f, "lug", "x", [pts], "LugR0", "LugR1", m["TyreMaterial"])
    f.lock("lug", DB.XYZ(0, 0, sign), rp(f, "z", "LugHalfW", None, sign))
    lod(e, "M")
    return f


# ====================================================================== WL_Wheel (local Z = axle axis, +Z outboard)
def wheel_family():
    f = nested("WL_Wheel")
    m = matlist(f, [("TyreMaterial", TY), ("RimMaterial", Y_), ("HubMaterial", CH), ("StudMaterial", PN)])
    T, R_ = m["TyreMaterial"], m["RimMaterial"]
    lenp(f, "Tyre_Diameter", TYRE_D)
    lenp(f, "Tyre_Width", TYRE_W)
    lenp(f, "Rim_Diameter", RIM_D)
    lenp(f, "Tread_Depth", TREAD_DEPTH)
    lenp(f, "Wheel_Offset", 0.0)                       # rim disc offset (dish) from the tyre centre plane
    for nm, fo in (("TyreRadius", "Tyre_Diameter / 2"), ("TreadBaseR", "TyreRadius - Tread_Depth"),
                   ("ShoulderR", "TreadBaseR - 0.06 m"), ("RimRadius", "Rim_Diameter / 2"),
                   ("MidR", "RimRadius + 0.55 * (ShoulderR - RimRadius)"), ("BeadR", "RimRadius + 0.07 m"),
                   ("FlangeR", "RimRadius + 0.045 m"), ("RimInR", "RimRadius - 0.025 m"),
                   ("LockR", "RimRadius + 0.012 m"), ("LockInR", "RimRadius - 0.006 m"),
                   ("CoarseR", "TyreRadius - 0.004 m"),
                   ("TyreHalfW", "Tyre_Width / 2"), ("TyreHalfWn", "0 m - TyreHalfW"),
                   ("CrownHalfW", "TyreHalfW - 0.035 m"), ("CrownHalfWn", "0 m - CrownHalfW"),
                   ("LowerHalfW", "TyreHalfW - 0.022 m"), ("LowerHalfWn", "0 m - LowerHalfW"),
                   ("BeadHalfW", "TyreHalfW - 0.06 m"), ("BeadHalfWn", "0 m - BeadHalfW"),
                   ("FlangeZ1", "BeadHalfW + 0.025 m"), ("FlangeZ1n", "0 m - FlangeZ1"),
                   ("LockZ1", "FlangeZ1 + 0.016 m"),
                   ("RibR0", "MidR + 0.03 m"), ("RibR1", "MidR + 0.055 m"), ("RibZ", "TyreHalfW + 0.007 m"),
                   ("RibZn", "0 m - RibZ"),
                   ("DiscZ0", "Wheel_Offset - 0.10 m"), ("DiscZ1", "Wheel_Offset - 0.065 m"),
                   ("LugR0", "TreadBaseR - 0.012 m"), ("LugR1", "TyreRadius - 0.004 m"), ("LugHalfW", "TyreHalfW - 0.03 m")):
        lenp(f, nm, formula=fo)
    # tyre carcass: crown, upper sidewall (maximum section width), lower sidewall, bead, sidewall rib
    ring_disc(f, "tyre_crown", ["TreadBaseR", "ShoulderR"], "CrownHalfWn", "CrownHalfW", T)
    ring_disc(f, "tyre_side_upper", ["ShoulderR", "MidR"], "TyreHalfWn", "TyreHalfW", T)
    ring_disc(f, "tyre_side_lower", ["MidR", "BeadR"], "LowerHalfWn", "LowerHalfW", T)
    ring_disc(f, "tyre_bead", ["BeadR", "RimRadius"], "BeadHalfWn", "BeadHalfW", T)
    L("M", ring_disc(f, "tyre_rib_o", ["RibR1", "RibR0"], "TyreHalfW", "RibZ", T),
      ring_disc(f, "tyre_rib_i", ["RibR1", "RibR0"], "RibZn", "TyreHalfWn", T))
    L("C", ring_disc(f, "tread_coarse", ["CoarseR", "TreadBaseR"], "CrownHalfWn", "CrownHalfW", T))
    # rim: barrel, flanges, lock ring, disc
    ring_disc(f, "rim_barrel", ["RimRadius", "RimInR"], "BeadHalfWn", "BeadHalfW", R_)
    ring_disc(f, "rim_flange_o", ["FlangeR", "RimInR"], "BeadHalfW", "FlangeZ1", R_)
    ring_disc(f, "rim_flange_i", ["FlangeR", "RimInR"], "FlangeZ1n", "BeadHalfWn", R_)
    L("M", ring_disc(f, "lock_ring", ["LockR", "LockInR"], "FlangeZ1", "LockZ1", R_))
    lenp(f, "HubR", 0.215)
    ring_disc(f, "rim_disc", ["RimInR", "HubR"], "DiscZ0", "DiscZ1", R_)
    # planetary hub, cap, studs (fixed sizes)
    zring(f, "hub", 0, 0, 0.215, None, -0.30, 0.10, m["HubMaterial"])
    zring(f, "hub_cap", 0, 0, 0.15, None, 0.10, 0.145, m["HubMaterial"])
    for i in range(6):
        a = math.radians(30 + 60 * i)
        L("F", zring(f, "cap_bolt%d" % i, 0.11 * math.cos(a), 0.11 * math.sin(a), 0.013, None, 0.145, 0.16, m["StudMaterial"]))
    for i in range(16):
        a = math.radians(11.25 + 22.5 * i)
        L("F", zring(f, "stud%d" % i, 0.252 * math.cos(a), 0.252 * math.sin(a), 0.016, None, -0.065, -0.02, m["StudMaterial"]))
    # tread lugs: 22 chevrons, the two halves offset by half a pitch
    lvl = DB.FilteredElementCollector(f.doc).OfClass(DB.Level).FirstElement()
    for key, path, a0 in (("A", P("WL_TreadLug_A"), 0.0), ("B", P("WL_TreadLug_B"), 180.0 / LUGS)):
        sym = load_nested(f, path)
        for k in range(LUGS):
            a = math.radians(a0 + 360.0 * k / LUGS)
            inst = f.fc.NewFamilyInstance(lvl.GetPlaneReference(), DB.XYZ.Zero, DB.XYZ(math.cos(a), math.sin(a), 0), sym)
            for p_ in ("LugR0", "LugR1", "LugHalfW"):
                assoc(f, inst, p_, p_)
            assoc(f, inst, "TyreMaterial", T)
            f.solids["lug_%s%d" % (key, k)] = inst
    f.doc.Regenerate()
    return f


# ====================================================================== hydraulic cylinders (X along the axis)
CYLS = {  # name: (closed pin-to-pin, barrel radius, rod radius, base eye (r, pin r, half width), rod eye (...), rod pin shown)
    "WL_LiftCylinder": (LIFT_CLOSED, 0.085, 0.040, (0.10, 0.045, 0.045), (0.10, 0.045, 0.045), True),
    "WL_TiltCylinder": (TILT_CLOSED, 0.095, 0.045, (0.11, 0.05, 0.06), (0.11, 0.05, 0.06), False),
    "WL_SteeringCylinder": (STEER_CLOSED, 0.05, 0.025, (0.06, 0.028, 0.035), (0.06, 0.028, 0.035), True),
}


def cylinder_family(name):
    closed, br, rr, (be, bp, bw), (re_, rp_, rw), rodpin = CYLS[name]
    f = nested(name)
    m = matlist(f, [("BarrelMaterial", CS), ("RodMaterial", CR), ("HoseMaterial", HS), ("PinMaterial", PN)])
    bl = closed - 0.25
    lenp(f, "CylinderLength", closed + 0.2)
    lenp(f, "BarrelLength", bl)
    lenp(f, "RodRadius", rr)
    lenp(f, "BarrelRadius", br)
    lenp(f, "CapRadius", formula="BarrelRadius + 0.008 m")
    lenp(f, "RodStart", formula="BarrelLength")
    lenp(f, "RodEnd", formula="CylinderLength - %.3f m" % (re_ * 0.9))
    lenp(f, "GlandStart", formula="BarrelLength - 0.12 m")
    lenp(f, "CylinderExtension", formula="CylinderLength - BarrelLength - 0.25 m", group=DB.GroupTypeId.Data)
    x0 = be + 0.06
    xcyl(f, "barrel", 0, 0, br, x0 + 0.08, "GlandStart", m["BarrelMaterial"], rparam="BarrelRadius")
    xcyl(f, "base_cap", 0, 0, br + 0.008, x0, x0 + 0.08, m["BarrelMaterial"], rparam="CapRadius")
    xy_prism(f, "base_neck", [(be * 0.6, -br * 0.7), (x0, -br * 0.7), (x0, br * 0.7), (be * 0.6, br * 0.7)], -bw, bw,
             m["BarrelMaterial"])
    xcyl(f, "gland", 0, 0, br + 0.008, "GlandStart", "BarrelLength", m["BarrelMaterial"])
    xcyl(f, "rod", 0, 0, rr, "RodStart", "RodEnd", m["RodMaterial"], rparam="RodRadius")
    zring(f, "base_eye", 0, 0, be, bp, -bw, bw, m["BarrelMaterial"])
    if name == "WL_SteeringCylinder":
        zring(f, "base_pin", 0, 0, bp, None, -(bw + 0.05), bw + 0.05, m["PinMaterial"])
    # ports and hoses along the barrel
    # hose side: lift / steering below the barrel (away from the arm), tilt above (away from the crank's link pin)
    hy = 1 if name == "WL_TiltCylinder" else -1
    for i, x in enumerate([x0 + 0.14, bl - 0.22]):
        ya, yb = sorted([hy * (br - 0.003), hy * (br + 0.04)])
        L("M", ycyl(f, "port%d" % i, x, 0, 0.022, ya, yb, m["BarrelMaterial"]))
    hs = 0.72 if name == "WL_LiftCylinder" else x0 + 0.12   # lift cylinder: hose clear of the loader-tower shelf when lowered
    ya, yb = sorted([hy * (br + 0.04), hy * (br + 0.068)])
    L("M", xy_prism(f, "hose_a", [(hs, ya), (bl - 0.20, ya), (bl - 0.20, yb), (hs, yb)], -0.014, 0.014, m["HoseMaterial"]))
    # rod eye: nested boss locked to the CylinderLength plane
    pe = rp(f, "x", "CylinderLength")
    eye = place_at(f, P("WL_PinBoss"), f.val("CylinderLength"), 0, None, pe)
    for a_, b_ in (("BossMaterial", m["BarrelMaterial"]), ("PinMaterial", m["PinMaterial"])):
        assoc(f, eye, a_, b_)
    eye.LookupParameter("BossRadius").Set(M(re_))
    eye.LookupParameter("PinRadius").Set(M(rp_))
    eye.LookupParameter("BossHalfWidth").Set(M(rw))
    eye.LookupParameter("PinHalfLength").Set(M(rw + 0.05))
    eye.LookupParameter("ShowPin").Set(1 if rodpin else 0)
    f.solids["rod_eye"] = eye
    return f


DIFF_DROP = 0.0975              # differential housing centre below the axle axis (its bottom = Ground_Clearance)


# ====================================================================== WL_Axle_Front / WL_Axle_Rear
def axle_family(name, front):
    """Origin = axle centre (= wheel centre); placed by the chassis at Tyre_Diameter / 2 above ground. Y = axle axis.
    Housing, differential (its bottom = Ground_Clearance), carrier, brake housings, mounting pads, fenders, and the
    two WL_Wheel instances hosted on the track planes (local Z outboard)."""
    f = nested(name)
    m = matlist(f, [("AxleMaterial", "WL_Axle_Charcoal"), ("FenderMaterial", Y_), ("TyreMaterial", TY), ("RimMaterial", Y_),
                    ("HubMaterial", CH), ("StudMaterial", PN), ("LightMaterial", AM), ("SealMaterial", SL)])
    Ax, Fd = m["AxleMaterial"], m["FenderMaterial"]
    for nm, v in (("Track_Width", TREAD), ("Tyre_Diameter", TYRE_D), ("Tyre_Width", TYRE_W), ("Rim_Diameter", RIM_D),
                  ("Tread_Depth", TREAD_DEPTH), ("Ground_Clearance", GROUND_CLEAR)):
        lenp(f, nm, v)
    for nm, fo in (("AxleZ", "Tyre_Diameter / 2"), ("TrackHalf", "Track_Width / 2"),
                   ("DiffR", "AxleZ - Ground_Clearance - %.4f m" % DIFF_DROP), ("HousingEnd", "TrackHalf - 0.36 m"),
                   ("HousingEndN", "0 m - HousingEnd"), ("BrakeEnd", "TrackHalf - 0.30 m"), ("BrakeEndN", "0 m - BrakeEnd"),
                   ("FenderIn", "TrackHalf - Tyre_Width / 2 - 0.02 m"), ("FenderOut", "TrackHalf + Tyre_Width / 2 + 0.02 m"),
                   ("FenderInN", "0 m - FenderIn"), ("FenderOutN", "0 m - FenderOut")):
        lenp(f, nm, formula=fo)
    ycyl(f, "housing", 0, 0, 0.15, "HousingEndN", "HousingEnd", Ax)
    for s_, nm in ((1, "l"), (-1, "r")):
        y0, y1 = ("HousingEnd", "BrakeEnd") if s_ > 0 else ("BrakeEndN", "HousingEndN")
        ycyl(f, "brake_" + nm, 0, 0, 0.24, y0, y1, Ax)
    ycyl_r(f, "differential", 0, -DIFF_DROP, "DiffR", -0.24, 0.24, Ax)
    ycyl(f, "diff_cover", 0, -DIFF_DROP, 0.24, 0.24, 0.30, Ax)
    sx = -1 if front else 1                       # input pinion towards the articulation
    xcyl(f, "carrier", 0, 0, 0.17, min(0, sx * 0.62), max(0, sx * 0.62), Ax)
    xcyl(f, "pinion_flange", 0, 0, 0.12, min(sx * 0.62, sx * 0.70), max(sx * 0.62, sx * 0.70), Ax)
    for s_ in (1, -1):
        pbox(f, "pad_%d" % s_, (-0.22, 0.22), (min(s_ * 0.30, s_ * 0.50), max(s_ * 0.30, s_ * 0.50)), (0.12, 0.20), Ax)
        L("F", *[zring(f, "pad_nut_%d_%d" % (s_, k), x_, s_ * y_, 0.022, None, 0.095, 0.12, m["StudMaterial"])
                 for k, (x_, y_) in enumerate([(-0.17, 0.35), (0.17, 0.35), (-0.17, 0.45), (0.17, 0.45)])])
    # fenders (yellow): front = short arc over the front / top, rear = long arc with a flat walkway top
    R0, R1 = TYRE_D / 2.0 + 0.075, TYRE_D / 2.0 + 0.087
    if front:
        a0, a1 = 15.0, 150.0
    else:
        a0, a1 = 25.0, 170.0
    prof = arc(0, 0, R1, a0, a1, 18) + arc(0, 0, R0, a1, a0, 18)
    for s_, nm in ((1, "l"), (-1, "r")):
        ys = ("FenderIn", "FenderOut") if s_ > 0 else ("FenderOutN", "FenderInN")
        yprism(f, "fender_" + nm, prof, ys[0], ys[1], Fd)
        lenp(f, "FenderBr", formula="FenderIn - 0.012 m")
        lenp(f, "FenderBrN", formula="0 m - FenderBr")
        yb = ("FenderBr", "FenderIn") if s_ > 0 else ("FenderInN", "FenderBrN")
        yprism(f, "fender_bracket_" + nm, [(-0.06, 0.22), (0.06, 0.22), (0.06, R0 + 0.006), (-0.06, R0 + 0.006)],
               yb[0], yb[1], Fd)
        if front:
            L("M", yprism(f, "indicator_" + nm, [(0.70, 0.53), (0.78, 0.45), (0.80, 0.47), (0.72, 0.55)],
                          ys[0], ys[1], m["LightMaterial"]))
        else:
            L("M", yprism(f, "mudflap_" + nm, [(-R1 * math.cos(math.radians(10)), R1 * math.sin(math.radians(a1)) - 0.02),
                                               (-R1 + 0.0, R1 * math.sin(math.radians(a1)) - 0.02),
                                               (-R1 + 0.0, -0.25), (-R1 + 0.012, -0.25),
                                               (-R1 + 0.012, R1 * math.sin(math.radians(a1)) - 0.04)],
                          ys[0], ys[1], m["SealMaterial"]))
    # wheels on the track planes
    sym = load_nested(f, P("WL_Wheel"))
    for s_, nm in ((1, "l"), (-1, "r")):
        pl = flipped_plane(f, "y", "TrackHalf", s_)
        w = f.fc.NewFamilyInstance(pl.GetReference(), V(0, s_ * f.val("TrackHalf"), 0), DB.XYZ.BasisX, sym)
        f.doc.Regenerate()
        lock_ref(f, w, LR, f.cLR, f.plan)
        lock_ref(f, w, FB, f.cZ, f.front)
        for a_ in ("Tyre_Diameter", "Tyre_Width", "Rim_Diameter", "Tread_Depth"):
            assoc(f, w, a_, a_)
        for a_ in ("TyreMaterial", "RimMaterial", "HubMaterial", "StudMaterial"):
            assoc(f, w, a_, m[a_])
        f.solids["wheel_" + nm] = w
    return f


# ====================================================================== loader arms (X: pivot A -> bucket pin B; Z = host -Y)
ARM_TOP = [(0.10, 0.205), (0.40, 0.38), (0.85, 0.76), (1.55, 0.79), (1.92, 0.36), (2.45, 0.235)]
ARM_BOT = [(2.40, -0.205), (1.72, -0.22), (1.70, -0.025), (1.30, -0.025), (1.28, -0.11), (0.10, -0.11)]
# lower edge from x 0.10 to 1.28 at y -0.11: the lift cylinder (cap / barrel / gland r <= 0.093) reaches y -0.127 at
# most over the full lift range (checked on 101 lift angles), so 17 mm clearance; pivot boss r 0.13 (cylinder at
# max lift passes 0.237 m from the pivot axis)


def arm_family(name, outboard):
    """outboard: local z sign of the outer face (left arm -1, right arm +1)."""
    f = nested(name)
    m = matlist(f, [("ArmMaterial", Y_), ("PinMaterial", PN), ("BrandMaterial", BR)])
    S = m["ArmMaterial"]
    lenp(f, "Loader_Arm_Length", ARM_L)
    lenp(f, "ArmPlateEnd", formula="Loader_Arm_Length - 0.10 m")
    lenp(f, "ArmPlateStart", 0.10)
    pEnd, pSt0 = rp(f, "x", "ArmPlateEnd"), rp(f, "x", "ArmPlateStart")
    pB = rp(f, "x", "Loader_Arm_Length")
    La = ARM_L
    plate = ARM_TOP + [(La - 0.10, 0.17), (La - 0.10, -0.17)] + ARM_BOT
    xy_prism(f, "arm_plate", plate, -ARM_T / 2, ARM_T / 2, S, locks=[(XP, pEnd), (XN, pSt0)])
    # pivot boss and pin (the pin runs through both loader-tower plates)
    zring(f, "pivot_boss", 0, 0, 0.13, 0.065, -0.075, 0.075, S)
    zring(f, "pivot_pin", 0, 0, 0.065, None, -0.135, 0.135, m["PinMaterial"])
    L("F", zring(f, "pivot_cap_a", 0, 0, 0.09, 0.065, 0.12, 0.135, m["PinMaterial"]),
      zring(f, "pivot_cap_b", 0, 0, 0.09, 0.065, -0.135, -0.12, m["PinMaterial"]))
    # outer doubler (reinforcement) plates: pivot zone and the cross-tube hump
    o = outboard
    z0, z1 = sorted([o * ARM_T / 2, o * (ARM_T / 2 + 0.016)])
    xy_prism(f, "doubler_pivot", [(0.14, -0.10), (0.75, -0.10), (0.95, 0.66), (0.42, 0.34), (0.14, 0.18)], z0, z1, S)
    xy_prism(f, "doubler_hump", [(0.98, 0.70), (1.52, 0.72), (1.62, 0.50), (1.00, 0.44)], z0, z1, S)
    # lift cylinder rod clevis under the arm (the rod eye sits between the plates, pin in this family)
    lx, ly = LIFT_EYE
    clev = [(lx - 0.24, 0.0), (lx + 0.24, 0.0)] + arc(lx, ly, 0.115, -15, -165, 12)
    for s_ in (1, -1):
        za, zb = sorted([s_ * 0.047, s_ * 0.080])
        xy_prism(f, "clevis_%d" % s_, clev, za, zb, S, holes=[(lx, ly, 0.045)])
    # the clevis pin is the lift cylinder's rod-eye pin (WL_LiftCylinder, ShowPin), so it always sits on the eye
    # bucket pin boss (nested, follows Loader_Arm_Length); its pin runs through the bucket ears
    b = place_at(f, P("WL_PinBoss"), La, 0, None, pB)
    for a_, v in (("BossRadius", 0.17), ("PinRadius", 0.055), ("BossHalfWidth", 0.075), ("PinHalfLength", 0.13)):
        b.LookupParameter(a_).Set(M(v))
    assoc(f, b, "BossMaterial", S)
    assoc(f, b, "PinMaterial", m["PinMaterial"])
    f.solids["bucket_boss"] = b
    # ANSORI on the outer face, along the arm, dark on yellow
    size, x0, x1 = 0.20, 1.10, 2.31
    zt = o * ARM_T / 2
    if o > 0:
        t = mtext(f, "ANSORI", V(x0, -0.015, zt), DB.XYZ.BasisX, DB.XYZ.BasisY, size, 0.006, m["BrandMaterial"])
    else:
        t = mtext(f, "ANSORI", V(x1, -0.015, zt), DB.XYZ.BasisX.Negate(), DB.XYZ.BasisY, size, 0.006, m["BrandMaterial"])
    # NewModelText offsets the text by the sketch-plane origin: move it so that it spans x0.. and is centred on the arm
    bb = t.get_BoundingBox(None)
    dx = M(x0 + (x1 - x0 - ft(bb.Max.X - bb.Min.X)) / 2) - bb.Min.X
    dy = M(0.02) - bb.Min.Y                     # above the lift-cylinder clevis plates (top y 0.0)
    dz = (M(ARM_T / 2) - bb.Min.Z) if o > 0 else (M(-ARM_T / 2) - bb.Max.Z)
    DB.ElementTransformUtils.MoveElement(f.doc, t.Id, DB.XYZ(dx, dy, dz))
    f.doc.Regenerate()
    bb = t.get_BoundingBox(None)
    log("  arm text x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % tuple(ft(v) for v in (bb.Min.X, bb.Max.X, bb.Min.Y, bb.Max.Y,
                                                                               bb.Min.Z, bb.Max.Z)))
    return f


def cross_tube_family():
    """Cross tube between the arms (same local frame as the arms, origin at A on the machine centre line)."""
    f = nested("WL_CrossTube")
    m = matlist(f, [("ArmMaterial", Y_)])
    rx, ry = LINK["R"]
    zring(f, "cross_tube", rx, ry, 0.105, 0.075, -(ARM_Y - ARM_T / 2), ARM_Y - ARM_T / 2, m["ArmMaterial"])
    for s_ in (1, -1):
        za, zb = sorted([s_ * (ARM_Y - ARM_T / 2 - 0.10), s_ * (ARM_Y - ARM_T / 2)])
        xy_prism(f, "tube_gusset_%d" % s_, [(rx - 0.22, ry - 0.06), (rx + 0.22, ry - 0.06), (rx + 0.10, ry + 0.10),
                                            (rx - 0.10, ry + 0.10)], za, zb, m["ArmMaterial"], holes=[])
    return f


def bell_crank_family():
    """Origin = crank pivot R on the cross tube, X towards the link pin E; K (tilt cylinder rod pin) at rK, beta."""
    f = nested("WL_BellCrank")
    m = matlist(f, [("CrankMaterial", Y_), ("PinMaterial", PN)])
    rE, rK, b = LINK["rE"], LINK["rK"], math.radians(LINK["beta"])
    K = (rK * math.cos(b), rK * math.sin(b))
    out = hull(circ(0, 0, 0.15, 24) + circ(rE, 0, 0.10, 16) + circ(K[0], K[1], 0.11, 16))
    # plates 0.22 m apart: the tilt cylinder (gland / cap r 0.103) passes between them
    for s_ in (1, -1):
        za, zb = sorted([s_ * 0.11, s_ * 0.14])
        xy_prism(f, "crank_plate_%d" % s_, out, za, zb, m["CrankMaterial"],
                 holes=[(0, 0, 0.105), (rE, 0, 0.045), (K[0], K[1], 0.05)])
    zring(f, "pin_e", rE, 0, 0.044, None, -0.19, 0.19, m["PinMaterial"])
    zring(f, "pin_k", K[0], K[1], 0.049, None, -0.16, 0.16, m["PinMaterial"])
    for s_ in (1, -1):
        za, zb = sorted([s_ * 0.061, s_ * 0.109])
        L("M", zring(f, "spacer_k_%d" % s_, K[0], K[1], 0.075, 0.05, za, zb, m["CrankMaterial"]))
    L("F", zring(f, "pin_e_cap", rE, 0, 0.06, 0.045, 0.175, 0.19, m["PinMaterial"]),
      zring(f, "pin_k_cap", K[0], K[1], 0.07, 0.05, 0.14, 0.16, m["PinMaterial"]))
    return f


def tilt_link_family():
    """Origin = E, X towards the bucket pin D (length Ll)."""
    f = nested("WL_TiltLink")
    m = matlist(f, [("LinkMaterial", Y_), ("PinMaterial", PN)])
    Ll = LINK["Ll"]
    # forked link: two bars outside the bell-crank plates (z 0.145..0.175), so between the plates only pin E remains
    # and the tilt cylinder can pass below the crank hub; at D the bars straddle the bucket ears (z 0.065..0.100)
    for s_ in (1, -1):
        za, zb = sorted([s_ * 0.145, s_ * 0.175])
        xy_prism(f, "link_bar_%d" % s_, [(0.06, -0.075), (Ll - 0.06, -0.075), (Ll - 0.06, 0.075), (0.06, 0.075)], za, zb,
                 m["LinkMaterial"])
        zring(f, "eye_e_%d" % s_, 0, 0, 0.10, 0.045, za, zb, m["LinkMaterial"])
        zring(f, "eye_d_%d" % s_, Ll, 0, 0.10, 0.045, za, zb, m["LinkMaterial"])
    zring(f, "pin_d", Ll, 0, 0.044, None, -0.19, 0.19, m["PinMaterial"])
    return f


# ====================================================================== WL_Bucket (X: hinge pin B -> along the floor)
FLI = BK_FLOOR + BK_T
# struck area of the capacity_ref polygon as Revit stretches it (exact: bilinear in Bucket_Depth and BkTopIn, fitted on
# 4 points and checked on others): A = D * T + 0.375 D - 0.52 T - 0.160205 (m, m2)
STRUCK_F = ("(Bucket_Depth * BkTopIn + 0.375 * 1 m * Bucket_Depth - 0.52 * 1 m * BkTopIn - 0.160205 * 1 m * 1 m) * BkInnerW")


def bucket_family():
    f = nested("WL_Bucket")
    m = matlist(f, [("BucketMaterial", CH), ("EdgeMaterial", WS), ("PinMaterial", PN), ("CapacityMaterial", "EZ_Zone_Equipment")])
    K, W = m["BucketMaterial"], m["EdgeMaterial"]
    T, BX, BR = BK_T, BK_BX, BK_BR
    lenp(f, "Bucket_Width", BUCKET_W)
    lenp(f, "Bucket_Depth", BK_TIP)
    lenp(f, "Bucket_Height", BK_TOP + 0.03 - BK_FLOOR)
    for nm, fo in (("BkHalfW", "Bucket_Width / 2"), ("BkHalfWn", "0 m - BkHalfW"), ("BkHalfWi", "BkHalfW - %.3f m" % T),
                   ("BkHalfWin", "0 m - BkHalfWi"), ("BkInnerW", "2 * BkHalfWi"),
                   ("BkLipX", "Bucket_Depth - 0.20 m"), ("BkTipX", "Bucket_Depth + 0.10 m"),
                   ("BkTopOut", "Bucket_Height + %.3f m" % BK_FLOOR), ("BkTopIn", "BkTopOut - 0.03 m"),
                   ("BkStiff", "BkTopOut + 0.06 m"), ("BkTFX", "Bucket_Depth - %.3f m" % (BK_TIP - BK_TF)),
                   ("BkStfX", "BkTFX - 0.02 m")):
        lenp(f, nm, formula=fo)
    p = f.fm.AddParameter("Bucket_Struck_Capacity", DB.GroupTypeId.Data, DB.SpecTypeId.Volume, True)
    f.fm.SetFormula(p, STRUCK_F)
    lenp(f, "BkStrike", formula="sqrt(%.3f m * %.3f m + (BkTopIn + %.3f m) * (BkTopIn + %.3f m))"
         % (BK_TIP - BK_TF, BK_TIP - BK_TF, -FLI, -FLI), group=DB.GroupTypeId.Data)
    p = f.fm.AddParameter("Bucket_Capacity", DB.GroupTypeId.Data, DB.SpecTypeId.Volume, True)
    f.fm.SetFormula(p, "Bucket_Struck_Capacity + BkInnerW * BkStrike * BkStrike / 8 - BkStrike * BkStrike * BkStrike / 24")
    f.doc.Regenerate()
    pLip, pD, pTip = rp(f, "x", "BkLipX"), rp(f, "x", "Bucket_Depth"), rp(f, "x", "BkTipX")
    pTo, pTi, pSt = rp(f, "y", "BkTopOut"), rp(f, "y", "BkTopIn"), rp(f, "y", "BkStiff")
    # fixed anchor planes: without them a face locked to a moving plane makes Revit translate the profile instead of
    # stretching it (seen in QA: the capacity solid moved bodily for the 3.0 / 3.6 m3 sizes)
    for nm, v in (("BkBackOutX", BK_BX - BK_T), ("BkBackInX", BK_BX), ("BkFloorOutN", -BK_FLOOR), ("BkFloorInN", -FLI),
                  ("BkWallY", BK_WALL)):
        lenp(f, nm, v)
    lenp(f, "BkStfBackX", BK_BX + 0.20)
    pBo, pBi, pW = rp(f, "x", "BkBackOutX"), rp(f, "x", "BkBackInX"), rp(f, "y", "BkWallY")
    pTF, pSF, pSB = rp(f, "x", "BkTFX"), rp(f, "x", "BkStfX"), rp(f, "x", "BkStfBackX")
    pFo, pFi = rp(f, "y", "BkFloorOutN", None, -1), rp(f, "y", "BkFloorInN", None, -1)
    D, TOP = BK_TIP, BK_TOP
    YN = DB.XYZ.BasisY
    hc = (BX + BR, FLI + BR)
    # shell: floor, heel, back wall (up to y 0.50)
    outer = [(D - 0.20, BK_FLOOR), (hc[0], BK_FLOOR)] + arc(hc[0], hc[1], BR + T, 270, 180, 12)[1:] + [(BX - T, BK_WALL)]
    inner = [(BX, BK_WALL)] + arc(hc[0], hc[1], BR, 180, 270, 12) + [(D - 0.20, FLI)]
    xy_prism(f, "shell", outer + inner, "BkHalfWin", "BkHalfWi", K, locks=[(XP, pLip), (XN, pBo), (YN.Negate(), pFo)])
    # back slope and top (spill) plate, top stiffener
    xy_prism(f, "top_plate", [(BX - T, BK_WALL), (BX, BK_WALL), (BX + 0.18, TOP), (BK_TF, TOP), (BK_TF, TOP + 0.03),
                              (BX + 0.16, TOP + 0.03), (BX - T, BK_WALL + 0.03)], "BkHalfWin", "BkHalfWi", K,
             locks=[(YN, pTo), (YN.Negate(), pTi), (XN, pBo), (YN.Negate(), pW), (XP, pTF)])
    xy_prism(f, "top_stiffener", [(BX + 0.20, TOP + 0.03), (BK_TF - 0.02, TOP + 0.03), (BK_TF - 0.02, TOP + 0.09),
                                  (BX + 0.20, TOP + 0.09)], "BkHalfWin", "BkHalfWi", K,
             locks=[(YN, pSt), (YN.Negate(), pTo), (XP, pSF), (XN, pSB)])
    # side plates (outline of the whole bucket, front edge sloping down to the cutting edge)
    side = ([(D, BK_FLOOR + 0.05), (D, BK_FLOOR), (hc[0], BK_FLOOR)] + arc(hc[0], hc[1], BR + T, 270, 180, 12)[1:]
            + [(BX - T, BK_WALL + 0.03), (BX + 0.16, TOP + 0.03), (BK_TF + 0.06, TOP + 0.03)])
    for s_, nm in ((1, "l"), (-1, "r")):
        zs = ("BkHalfWi", "BkHalfW") if s_ > 0 else ("BkHalfWn", "BkHalfWin")
        xy_prism(f, "side_" + nm, side, zs[0], zs[1], K, locks=[(XP, pD), (YN, pTo), (XN, pBo), (YN.Negate(), pFo)])
    # cutting edge (base edge) and three bolt-on edge segments
    xy_prism(f, "cutting_edge", [(D - 0.20, BK_FLOOR), (D, BK_FLOOR), (D, BK_FLOOR + 0.03), (D - 0.20, FLI + 0.02)],
             "BkHalfWin", "BkHalfWi", W, locks=[(XN, pLip), (XP, pD)])
    for k in range(3):
        lenp(f, "Boe%da" % k, formula="BkHalfWi * %.4f + 0.006 m" % (-1 + 2.0 * k / 3))
        lenp(f, "Boe%db" % k, formula="BkHalfWi * %.4f - 0.006 m" % (-1 + 2.0 * (k + 1) / 3))
        xy_prism(f, "boe%d" % k, [(D, BK_FLOOR), (D + 0.10, BK_FLOOR + 0.004), (D + 0.10, BK_FLOOR + 0.014), (D, BK_FLOOR + 0.03)],
                 "Boe%da" % k, "Boe%db" % k, W, locks=[(XN, pD), (XP, pTip)])
    for k, z in enumerate([-1.2, -0.75, -0.25, 0.25, 0.75, 1.2]):
        L("F", ycyl(f, "boe_bolt%d" % k, D + 0.05, z, 0.018, BK_FLOOR + 0.03, BK_FLOOR + 0.045, PN))
    # heel wear strips and back ribs
    for k, z in enumerate([-0.95, 0.0, 0.95]):
        xy_prism(f, "heel_wear%d" % k, arc(hc[0], hc[1], BR + T + 0.016, 250, 190, 8) + arc(hc[0], hc[1], BR + T, 190, 250, 8),
                 z - 0.07, z + 0.07, W)
    # hinge ears (both sides of each arm boss) and the tilt-link ears
    ear_b = [(BX - T + 0.005, -0.32), (BX - T + 0.005, 0.24)] + arc(0, 0, 0.15, 110, 250, 10)
    for zc in (ARM_Y, -ARM_Y):
        for s_ in (1, -1):
            za, zb = sorted([zc + s_ * 0.080, zc + s_ * 0.115])
            xy_prism(f, "ear_b_%.2f_%d" % (zc, s_), ear_b, za, zb, K, holes=[(0, 0, 0.055)])
    dx, dy = LINK["D"]
    ear_d = [(BX - T + 0.005, 0.30), (BX - T + 0.005, BK_WALL), (BX - T + 0.04, 0.56)] + arc(dx, dy, 0.12, 30, 250, 12)
    for s_ in (1, -1):
        za, zb = sorted([s_ * 0.065, s_ * 0.100])
        xy_prism(f, "ear_d_%d" % s_, ear_d, za, zb, K, holes=[(dx, dy, 0.045)])
    # struck-capacity reference solid (hidden; QA switches it on and compares its volume with Bucket_Struck_Capacity)
    capf = ([(D, FLI), (D, FLI + 0.001), (BK_TF, TOP), (BX + 0.18, TOP), (BX, BK_WALL)]
            + arc(hc[0], hc[1], BR, 180, 270, 10)[:-1] + [(hc[0], FLI)])
    cap = xy_prism(f, "capacity_ref", capf, "BkHalfWin", "BkHalfWi", m["CapacityMaterial"],
                   locks=[(XP, pD), (YN, pTi), (XN, pBi), (YN.Negate(), pFi)])
    yesno_p(f, "Show_Capacity_Volume", 0)
    vis_to(f, cap, "Show_Capacity_Volume")
    return f


# ====================================================================== WL_Cabin (origin: front face centre at floor level)
def cabin_family():
    f = nested("WL_Cabin")
    m = matlist(f, [("CabFrameMaterial", CH), ("RoofMaterial", Y_), ("GlassMaterial", GL), ("SealMaterial", SL),
                    ("HandleMaterial", PN), ("MirrorMaterial", MI), ("LightMaterial", LN), ("AmberMaterial", AM),
                    ("SeatMaterial", SE), ("InteriorMaterial", CH), ("StepMaterial", AS)])
    Fr, G, Ro = m["CabFrameMaterial"], m["GlassMaterial"], m["RoofMaterial"]
    lenp(f, "Cabin_Width", CAB_W)
    lenp(f, "Cabin_Length", CAB_L)
    lenp(f, "Cabin_Height", CAB_H)
    for nm, fo in (("CabHalfW", "Cabin_Width / 2"), ("CabPostIn", "CabHalfW - 0.07 m"), ("CabGlassO", "CabHalfW - 0.025 m"),
                   ("CabGlassI", "CabHalfW - 0.045 m"), ("CabRoofW", "CabHalfW + 0.045 m"),
                   ("CabBackPost", "Cabin_Length - 0.07 m"), ("CabBackGlassO", "Cabin_Length - 0.025 m"),
                   ("CabBackGlassI", "Cabin_Length - 0.045 m"), ("CabRoofBack", "Cabin_Length + 0.045 m"),
                   ("RoofZ0", "Cabin_Height - 0.15 m"), ("RoofBand", "RoofZ0 - 0.05 m"), ("GlassTop", "RoofBand - 0.01 m"),
                   ("CabTopZ", "Cabin_Height"), ("BeaconTop", "Cabin_Height + 0.13 m"), ("AntennaTop", "Cabin_Height + 0.055 m"),
                   ("RoofLightZ0", "Cabin_Height - 0.12 m"), ("RoofLightZ1", "Cabin_Height - 0.03 m"),
                   ("MirrorY0", "CabHalfW"), ("MirrorY1", "CabHalfW + 0.30 m"), ("MirrorH0", "CabHalfW + 0.24 m"),
                   ("MirrorH1", "CabHalfW + 0.32 m")):
        lenp(f, nm, formula=fo)
    pL, pR = rp(f, "y", "CabHalfW"), rp(f, "y", "CabHalfW", None, -1)
    pLi, pRi = rp(f, "y", "CabPostIn"), rp(f, "y", "CabPostIn", None, -1)
    pLgo, pRgo = rp(f, "y", "CabGlassO"), rp(f, "y", "CabGlassO", None, -1)
    pLgi, pRgi = rp(f, "y", "CabGlassI"), rp(f, "y", "CabGlassI", None, -1)
    pLr, pRr = rp(f, "y", "CabRoofW"), rp(f, "y", "CabRoofW", None, -1)
    pB, pBp = rp(f, "x", "Cabin_Length", None, -1), rp(f, "x", "CabBackPost", None, -1)
    pBgo, pBgi = rp(f, "x", "CabBackGlassO", None, -1), rp(f, "x", "CabBackGlassI", None, -1)
    pBr = rp(f, "x", "CabRoofBack", None, -1)
    pML0, pML1 = rp(f, "y", "MirrorY0"), rp(f, "y", "MirrorY1")
    pMR0, pMR1 = rp(f, "y", "MirrorY0", None, -1), rp(f, "y", "MirrorY1", None, -1)
    pMLh0, pMLh1 = rp(f, "y", "MirrorH0"), rp(f, "y", "MirrorH1")
    pMRh0, pMRh1 = rp(f, "y", "MirrorH0", None, -1), rp(f, "y", "MirrorH1", None, -1)
    # floor, corner posts, door posts, sills, roof band and roof
    pbox(f, "cab_floor", (pB, 0.0), (pR, pL), (0.0, 0.06), Fr)
    for nm, xs, ys in (("post_fl", (-0.07, 0.0), (pLi, pL)), ("post_fr", (-0.07, 0.0), (pR, pRi)),
                       ("post_rl", (pB, pBp), (pLi, pL)), ("post_rr", (pB, pBp), (pR, pRi)),
                       ("post_door_l", (-0.88, -0.82), (pLi, pL)), ("post_mid_r", (-0.88, -0.82), (pR, pRi))):
        pbox(f, nm, xs, ys, (0.06, "RoofBand"), Fr)
    pbox(f, "sill_l", (pBp, -0.07), (pLi, pL), (0.06, 0.42), Fr)
    pbox(f, "sill_r", (pBp, -0.07), (pR, pRi), (0.06, 0.42), Fr)
    pbox(f, "rear_panel", (pB, pBp), (pRi, pLi), (0.06, 0.85), Fr)
    pbox(f, "front_bar", (-0.07, 0.0), (pRi, pLi), (0.56, 0.60), Fr)
    pbox(f, "front_bottom", (-0.07, 0.0), (pRi, pLi), (0.06, 0.12), Fr)
    pbox(f, "roof_band", (pB, 0.0), (pR, pL), ("RoofBand", "RoofZ0"), Fr)
    pbox(f, "roof", (pBr, 0.045), (pRr, pLr), ("RoofZ0", "CabTopZ"), Ro)
    # glazing (tinted): windscreen upper and lower, sides, door, rear
    pbox(f, "glass_front_upper", (-0.045, -0.025), (pRi, pLi), (0.60, "GlassTop"), G)
    pbox(f, "glass_front_lower", (-0.045, -0.025), (pRi, pLi), (0.12, 0.56), G)
    pbox(f, "glass_door_l", (-0.82, -0.07), (pLgi, pLgo), (0.42, "GlassTop"), G)
    pbox(f, "glass_side_l", (pBp, -0.88), (pLgi, pLgo), (0.42, "GlassTop"), G)
    pbox(f, "glass_side_rf", (-0.82, -0.07), (pRgo, pRgi), (0.42, "GlassTop"), G)
    pbox(f, "glass_side_rr", (pBp, -0.88), (pRgo, pRgi), (0.42, "GlassTop"), G)
    pbox(f, "glass_rear", (pBgo, pBgi), (pRi, pLi), (0.85, "GlassTop"), G)
    # door frame details, handle, seals
    L("M", pbox(f, "door_seal_l", (-0.82, -0.80), (pLgo, pL), (0.42, "GlassTop"), m["SealMaterial"]))
    lenp(f, "HandleOut", formula="CabHalfW + 0.03 m")
    L("F", pbox(f, "door_handle", (-0.26, -0.18), (pL, rp(f, "y", "HandleOut")), (0.98, 1.02), m["HandleMaterial"]))
    # mirrors (arms on the front posts) and front wiper
    for nm, ys, hs in (("l", (pML0, pML1), (pMLh0, pMLh1)), ("r", (pMR1, pMR0), (pMRh1, pMRh0))):
        L("M", pbox(f, "mirror_arm_" + nm, (-0.05, -0.02), ys, (1.40, 1.425), m["HandleMaterial"]),
          pbox(f, "mirror_head_" + nm, (-0.06, -0.02), hs, (1.15, 1.45), Fr),
          pbox(f, "mirror_glass_" + nm, (-0.066, -0.06), hs, (1.16, 1.44), m["MirrorMaterial"]))
    L("F", axial(f, "wiper", "x", [[(-0.02, 0.64), (0.0, 0.64), (0.34, 1.22), (0.32, 1.23)]], -0.025, -0.012, Fr))
    # roof lights, beacon (top 3.58 m in the machine), antenna (3.505 m)
    for nm, xs in (("front", (0.0, 0.06)), ("rear", (pBr, pB))):
        for k, (y0, y1) in enumerate([(0.42, 0.62), (-0.62, -0.42)]):
            L("M", pbox(f, "roof_light_%s%d" % (nm, k), xs, (y0, y1), ("RoofLightZ0", "RoofLightZ1"), m["LightMaterial"]))
    L("M", zring(f, "beacon", -0.80, 0.45, 0.07, None, "CabTopZ", "BeaconTop", m["AmberMaterial"]))
    L("M", zring(f, "antenna", -1.30, -0.50, 0.008, None, "CabTopZ", "AntennaTop", Fr))
    # grab handles beside the door
    lenp(f, "GrabOut", formula="CabHalfW + 0.06 m")
    L("M", pbox(f, "grab_rail_l", (-0.95, -0.92), (rp(f, "y", "HandleOut"), rp(f, "y", "GrabOut")), (0.20, 1.20), m["HandleMaterial"]))
    # interior (LOD 350): seat, steering column and wheel, dashboard, joystick console, pedals
    In = m["InteriorMaterial"]
    L("F", pbox(f, "seat_base", (-1.12, -0.62), (-0.26, 0.26), (0.06, 0.48), m["SeatMaterial"]),
      pbox(f, "seat_cushion", (-1.12, -0.62), (-0.25, 0.25), (0.48, 0.58), m["SeatMaterial"]),
      pbox(f, "seat_back", (-1.20, -1.08), (-0.25, 0.25), (0.58, 1.25), m["SeatMaterial"]),
      pbox(f, "dashboard", (-0.30, -0.07), (-0.40, 0.40), (0.06, 0.70), In),
      pbox(f, "display", (-0.32, -0.30), (0.10, 0.32), (0.70, 0.86), In),
      zring(f, "steering_column", -0.33, 0.0, 0.04, None, 0.70, 0.98, In),
      zring(f, "steering_wheel", -0.36, 0.0, 0.19, 0.165, 0.98, 1.01, In),
      zring(f, "steering_hub", -0.36, 0.0, 0.05, None, 0.98, 1.02, In),
      pbox(f, "console_r", (-1.02, -0.58), (-0.52, -0.30), (0.06, 0.62), In),
      zring(f, "joystick", -0.70, -0.42, 0.018, None, 0.62, 0.80, In),
      zring(f, "joystick_grip", -0.70, -0.42, 0.03, None, 0.80, 0.88, In),
      zring(f, "lever_1", -0.80, -0.36, 0.012, None, 0.62, 0.74, In),
      zring(f, "lever_2", -0.80, -0.46, 0.012, None, 0.62, 0.74, In),
      pbox(f, "pedal_l", (-0.28, -0.16), (0.08, 0.20), (0.06, 0.24), In),
      pbox(f, "pedal_r", (-0.28, -0.16), (-0.20, -0.08), (0.06, 0.24), In))
    return f


# ====================================================================== articulation joint (on the articulation axis)
def joint_family():
    f = nested("WL_ArticulationJoint")
    m = matlist(f, [("PinMaterial", PN), ("CapMaterial", CH), ("HoseMaterial", HS)])
    lenp(f, "Articulation_Pivot_Height", (HINGE_PIN_Z[0] + HINGE_PIN_Z[1]) / 2.0)
    for nm, fo in (("UpZ", "Articulation_Pivot_Height + 0.34 m"), ("LoZ", "Articulation_Pivot_Height - 0.34 m"),
                   ("UpPin0", "UpZ - 0.15 m"), ("UpPin1", "UpZ + 0.15 m"), ("LoPin0", "LoZ - 0.15 m"), ("LoPin1", "LoZ + 0.15 m"),
                   ("UpCap1", "UpPin1 + 0.025 m"), ("LoCap0", "LoPin0 - 0.025 m"),
                   ("Swivel0", "LoZ + 0.16 m"), ("Swivel1", "UpZ - 0.16 m")):
        lenp(f, nm, formula=fo)
    zring(f, "upper_pin", 0, 0, 0.06, None, "UpPin0", "UpPin1", m["PinMaterial"])
    zring(f, "lower_pin", 0, 0, 0.06, None, "LoPin0", "LoPin1", m["PinMaterial"])
    zring(f, "upper_cap", 0, 0, 0.10, None, "UpPin1", "UpCap1", m["CapMaterial"])
    zring(f, "lower_cap", 0, 0, 0.10, None, "LoCap0", "LoPin0", m["CapMaterial"])
    lenp(f, "UpBolt1", formula="UpCap1 + 0.015 m")
    for i in range(4):
        a = math.radians(45 + 90 * i)
        L("F", zring(f, "cap_bolt%d" % i, 0.075 * math.cos(a), 0.075 * math.sin(a), 0.012, None, "UpCap1", "UpBolt1", m["PinMaterial"]))
    # hydraulic swivel (rotary manifold) on the articulation axis: hydraulic supply from the rear to the front frame
    zring(f, "hydraulic_swivel", 0, 0, 0.07, None, "Swivel0", "Swivel1", m["CapMaterial"])
    for k, a in enumerate((150, 180, 210)):
        x0, y0 = 0.07 * math.cos(math.radians(a)), 0.07 * math.sin(math.radians(a))
        L("M", zring(f, "swivel_port%d" % k, x0, y0, 0.025, None, 0.90 + 0.06 * k, 0.94 + 0.06 * k, m["HoseMaterial"]))
    return f


# ====================================================================== text families (model text, origin = start of the baseline)
TEXTS = {"WL_Text_HL960": ("HL960", 0.15), "WL_Text_ANSORI": ("ANSORI", 0.15), "WL_Text_ANSORI_L": ("ANSORI", 0.20)}
TEXT_LEN = {"WL_Text_HL960": 5.2 * 0.15, "WL_Text_ANSORI": 6.25 * 0.15, "WL_Text_ANSORI_L": 6.25 * 0.20}   # Arial Black, approx.
def text_family(name, text, size):
    f = nested(name)
    m = matlist(f, [("BrandMaterial", BR)])
    mtext(f, text, V(0, 0, 0), DB.XYZ.BasisX, DB.XYZ.BasisY, size, 0.006, m["BrandMaterial"])
    return f


# ====================================================================== loader rig formulas (front-frame local)
RIG_DATUM = 14.0
RIG_JOINTS = ["KB", "KR", "KLE", "KD", "KE", "KK", "KF", "KTip"]


def rig_formulas():
    """(name, formula, kind) for every joint of the Z-bar loader linkage; same mathematics as wl_design.pose()."""
    ax, az = ARM_A
    F = []
    F.append(("KBx", "%.4f m + Loader_Arm_Length * cos(LiftAng)" % ax, "l"))
    F.append(("KBz", "%.4f m + Loader_Arm_Length * sin(LiftAng)" % az, "l"))
    for nm, (px, py) in (("KR", LINK["R"]), ("KLE", LIFT_EYE)):
        x, z = _rotf("%.4f m" % ax, "%.4f m" % az, px, py, "LiftAng")
        F.append((nm + "x", x, "l"))
        F.append((nm + "z", z, "l"))
    x, z = _rotf("KBx", "KBz", LINK["D"][0], LINK["D"][1], "BkAng")
    F.append(("KDx", x, "l"))
    F.append(("KDz", z, "l"))
    F.append(("KFx", "KBx + 1 m * cos(BkAng)", "l"))
    F.append(("KFz", "KBz + 1 m * sin(BkAng)", "l"))
    x, z = _rotf("KBx", "KBz", BK_TIP + 0.10, BK_FLOOR, "BkAng")
    F.append(("KTipx", x.replace("%.4f m" % (BK_TIP + 0.10), "(Bucket_Depth + 0.1 m)"), "l"))
    F.append(("KTipz", z.replace("%.4f m" % (BK_TIP + 0.10), "(Bucket_Depth + 0.1 m)"), "l"))
    rE, Ll, s = LINK["rE"], LINK["Ll"], LINK["s"]
    F.append(("KRDx", "KDx - KRx", "l"))
    F.append(("KRDz", "KDz - KRz", "l"))
    F.append(("KRDd", "sqrt(KRDx * KRDx + KRDz * KRDz)", "l"))
    F.append(("KEa", "(%.4f m * %.4f m - %.4f m * %.4f m + KRDd * KRDd) / (2 * KRDd)" % (rE, rE, Ll, Ll), "l"))
    F.append(("KEh", "sqrt(abs(%.4f m * %.4f m - KEa * KEa))" % (rE, rE), "l"))
    sg = "-" if s > 0 else "+"
    sg2 = "+" if s > 0 else "-"
    F.append(("KEx", "KRx + KEa * KRDx / KRDd %s KEh * KRDz / KRDd" % sg, "l"))
    F.append(("KEz", "KRz + KEa * KRDz / KRDd %s KEh * KRDx / KRDd" % sg2, "l"))
    k = LINK["rK"] / rE
    cb, sb = math.cos(math.radians(LINK["beta"])), math.sin(math.radians(LINK["beta"]))
    F.append(("KKx", "KRx + %.6f * (KEx - KRx) - %.6f * (KEz - KRz)" % (k * cb, k * sb), "l"))
    F.append(("KKz", "KRz + %.6f * (KEx - KRx) + %.6f * (KEz - KRz)" % (k * sb, k * cb), "l"))
    c0x, c0z = LIFT_C0
    t0x, t0z = LINK["T0"]
    F.append(("LiftCylL", "sqrt((KLEx - %.4f m) * (KLEx - %.4f m) + (KLEz - %.4f m) * (KLEz - %.4f m))" % (c0x, c0x, c0z, c0z), "l"))
    F.append(("TiltCylL", "sqrt((KKx - %.4f m) * (KKx - %.4f m) + (KKz - %.4f m) * (KKz - %.4f m))" % (t0x, t0x, t0z, t0z), "l"))
    return F


def add_rig_formulas(f, group=None):
    for nm, fo, kind in rig_formulas():
        lenp(f, nm, formula=fo, group=group or DB.GroupTypeId.Data)


# ====================================================================== WL_FrontChassis (front-frame local; origin on the articulation axis)
RAIL_F = [(0.22, 0.78), (0.22, 1.42), (0.32, 1.48), (1.18, 1.48), (1.30, 1.42), (2.30, 1.42), (2.40, 1.32), (2.40, 1.04),
          (2.05, 1.0075), (1.25, 1.0075), (1.10, 0.85), (0.40, 0.78)]
TOWER = [(0.30, 1.10), (1.15, 1.10), (1.12, 1.62)] + arc(ARM_A[0], ARM_A[1], 0.23, -35, 200, 14) + [(0.36, 1.60), (0.30, 1.45)]


def front_family(pa):
    f = nested("WL_FrontChassis")
    m = matlist(f, [("FrameMaterial", Y_), ("ArmMaterial", Y_), ("AxleMaterial", "WL_Axle_Charcoal"), ("TyreMaterial", TY),
                    ("RimMaterial", Y_), ("HubMaterial", CH), ("StudMaterial", PN), ("BucketMaterial", CH),
                    ("EdgeMaterial", WS), ("CylinderMaterial", CS), ("RodMaterial", CR), ("HoseMaterial", HS),
                    ("PinMaterial", PN), ("BrandMaterial", BR), ("LightMaterial", LN), ("AmberMaterial", AM),
                    ("StepMaterial", AS), ("SealMaterial", SL), ("CapacityMaterial", "EZ_Zone_Equipment")])
    Fr, Pn_ = m["FrameMaterial"], m["PinMaterial"]
    g = DB.GroupTypeId.Constraints
    for nm, v in (("Front_Axle_Position", AXLE_X), ("Front_Track_Width", TREAD), ("Front_Tyre_Diameter", TYRE_D),
                  ("Tyre_Width", TYRE_W), ("Rim_Diameter", RIM_D), ("Tread_Depth", TREAD_DEPTH),
                  ("Ground_Clearance", GROUND_CLEAR), ("Articulation_Pivot_Height", (HINGE_PIN_Z[0] + HINGE_PIN_Z[1]) / 2.0),
                  ("Loader_Arm_Length", ARM_L), ("Bucket_Width", BUCKET_W), ("Bucket_Depth", BK_TIP),
                  ("Bucket_Height", BK_TOP + 0.03 - BK_FLOOR)):
        lenp(f, nm, v, group=g)
    angle(f, "LiftAng", LIFT_CARRY)
    angle(f, "BkAng", ROLLBACK_CARRY)
    yesno_p(f, "Show_Capacity_Volume", 0)
    for nm, fo in (("FrontAxleZ", "Front_Tyre_Diameter / 2"), ("UpZ", "Articulation_Pivot_Height + 0.34 m"),
                   ("LoZ", "Articulation_Pivot_Height - 0.34 m"), ("FUp0", "UpZ - 0.07 m"), ("FUp1", "UpZ + 0.07 m"),
                   ("FLo0", "LoZ - 0.07 m"), ("FLo1", "LoZ + 0.07 m"), ("SteerZ", "Articulation_Pivot_Height - 0.01 m"),
                   ("SBa0", "SteerZ + 0.037 m"), ("SBa1", "SteerZ + 0.06 m"), ("SBb0", "SteerZ - 0.06 m"),
                   ("SBb1", "SteerZ - 0.037 m")):
        lenp(f, nm, formula=fo)
    log("  front: parameters")
    # ---------------- frame: rails, cross members, loader towers, shelves, nose
    for s_, nm in ((1, "l"), (-1, "r")):
        y0, y1 = sorted([s_ * 0.28, s_ * 0.34])
        yprism(f, "rail_" + nm, RAIL_F, y0, y1, Fr)
        for k, (a, b) in enumerate([(0.48, 0.505), (0.695, 0.72)]):
            ya, yb = sorted([s_ * a, s_ * b])
            yprism(f, "tower_%s%d" % (nm, k), TOWER, ya, yb, Fr,
                   holes=[("c", ARM_A[0], ARM_A[1], 0.065), ("c", LIFT_C0[0], LIFT_C0[1], 0.045)])
        ya, yb = sorted([s_ * 0.34, s_ * 0.72])
        pbox(f, "tower_shelf_" + nm, (0.30, 1.15), (ya, yb), (1.04, 1.10), Fr)
        ya, yb = sorted([s_ * 0.505, s_ * 0.695])
        pbox(f, "tower_web_" + nm, (0.30, 0.40), (ya, yb), (1.10, 1.45), Fr)
        # lift cylinder base pin through the tower plates
        ycyl(f, "c0_pin_" + nm, LIFT_C0[0], LIFT_C0[1], 0.045, min(s_ * 0.465, s_ * 0.735), max(s_ * 0.465, s_ * 0.735), Pn_)
        # work lights on the tower tops
        ya, yb = sorted([s_ * 0.73, s_ * 0.86])
        L("M", pbox(f, "tower_light_" + nm, (0.98, 1.10), (ya, yb), (1.72, 1.84), m["SealMaterial"]),
          pbox(f, "tower_lens_" + nm, (1.10, 1.115), (ya + 0.01, yb - 0.01), (1.73, 1.83), m["LightMaterial"]))
        ya, yb = sorted([s_ * 0.72, s_ * 0.73])
        L("M", pbox(f, "light_bracket_" + nm, (1.00, 1.08), (ya, yb), (1.60, 1.80), Fr))
        # hydraulic steel lines along the rail tops (static), LOD 300
        ya, yb = sorted([s_ * 0.345, s_ * 0.37])
        L("M", pbox(f, "steel_line_" + nm, (0.32, 1.15), (ya, yb), (1.44, 1.465), m["HoseMaterial"]))
    pbox(f, "rear_cross", (0.22, 0.30), (-0.28, 0.28), (0.78, 1.42), Fr)
    pbox(f, "t0_beam", (0.78, 1.07), (-0.28, 0.28), (1.36, 1.48), Fr)
    pbox(f, "nose_block", (2.28, 2.44), (-0.34, 0.34), (0.82, 0.93), Fr)
    L("M", pbox(f, "front_step", (2.40, 2.46), (0.12, 0.30), (0.93, 0.95), m["StepMaterial"]))
    # tilt cylinder base bracket (clevis plates) and pin
    t0x, t0z = LINK["T0"]
    br = [(0.80, 1.48), (1.05, 1.48)] + arc(t0x, t0z, 0.11, 0, 180, 10)
    for s_ in (1, -1):
        ya, yb = sorted([s_ * 0.064, s_ * 0.094])
        yprism(f, "t0_lug_%d" % s_, br, ya, yb, Fr, holes=[("c", t0x, t0z, 0.05)])
    ycyl(f, "t0_pin", t0x, t0z, 0.049, -0.115, 0.115, Pn_)
    # hinge lugs (front frame side of the articulation joint; heights follow Articulation_Pivot_Height)
    lug = arc(0, 0, 0.14, 90, 270, 10) + [(0.30, -0.14), (0.30, 0.14)]
    xy_prism(f, "hinge_lug_upper", lug, "FUp0", "FUp1", Fr, holes=[(0, 0, 0.06)])
    xy_prism(f, "hinge_lug_lower", lug, "FLo0", "FLo1", Fr, holes=[(0, 0, 0.06)])
    # steering cylinder rod brackets
    sx, sy = STEER_FRONT
    for s_, nm in ((1, "l"), (-1, "r")):
        pts = [(0.04, s_ * 0.34), (0.30, s_ * 0.34), (0.20, s_ * sy)] + [(x, s_ * y) for x, y in arc(sx, sy, 0.065, 0, 180, 8)]
        if s_ < 0:
            pts = list(reversed(pts))
        xy_prism(f, "steer_br_a_" + nm, pts, "SBa0", "SBa1", Fr, holes=[(sx, s_ * sy, 0.028)])
        xy_prism(f, "steer_br_b_" + nm, pts, "SBb0", "SBb1", Fr, holes=[(sx, s_ * sy, 0.028)])
    log("  front: frame")
    # ---------------- axle with wheels and fenders
    pAx = rp(f, "x", "Front_Axle_Position")
    ax_ = place_at(f, pa["axle_f"], AXLE_X, 0, "FrontAxleZ", pAx, f.cFB)
    for a_, b_ in (("Track_Width", "Front_Track_Width"), ("Tyre_Diameter", "Front_Tyre_Diameter"), ("Tyre_Width", "Tyre_Width"),
                   ("Rim_Diameter", "Rim_Diameter"), ("Tread_Depth", "Tread_Depth"), ("Ground_Clearance", "Ground_Clearance")):
        assoc(f, ax_, a_, b_)
    for a_, b_ in (("AxleMaterial", m["AxleMaterial"]), ("FenderMaterial", Fr), ("TyreMaterial", m["TyreMaterial"]),
                   ("RimMaterial", m["RimMaterial"]), ("HubMaterial", m["HubMaterial"]), ("StudMaterial", m["StudMaterial"]),
                   ("LightMaterial", m["AmberMaterial"]), ("SealMaterial", m["SealMaterial"])):
        assoc(f, ax_, a_, b_)
    f.solids["axle"] = ax_
    log("  front: axle")
    # ---------------- loader rig
    add_rig_formulas(f)
    lenp(f, "RigDatum", RIG_DATUM)
    for nm, v in (("ArmAX", ARM_A[0]), ("ArmAZ", ARM_A[1]), ("C0X", LIFT_C0[0]), ("C0Z", LIFT_C0[1]),
                  ("T0X", t0x), ("T0Z", t0z)):
        lenp(f, nm, v)
    pDX, pDZ = rp(f, "x", "RigDatum", None, -1), rp(f, "z", "RigDatum", None, -1)
    J = {"A": (rp(f, "x", "ArmAX"), rp(f, "z", "ArmAZ")), "C0": (rp(f, "x", "C0X"), rp(f, "z", "C0Z")),
         "T0": (rp(f, "x", "T0X"), rp(f, "z", "T0Z"))}
    for jn in RIG_JOINTS:
        if jn == "KTip":
            continue
        lenp(f, "J%sx" % jn, formula="RigDatum + %sx" % jn)
        lenp(f, "J%sz" % jn, formula="RigDatum + %sz" % jn)
        J[jn] = (rp(f, "x", "J%sx" % jn, pDX, 1), rp(f, "z", "J%sz" % jn, pDZ, 1))
    log("  front: rig planes")

    def member(key, j0, j1, y, path, assocs, sets=()):
        (x0, z0), (x1, z1) = J[j0], J[j1]
        P0 = V(_c(x0, "x"), y, _c(z0, "z"))
        P1 = V(_c(x1, "x"), y, _c(z1, "z"))
        ln = ref_line(f, P0, P1, DB.XYZ.BasisY.Negate())
        pin(f, f.front, x0.GetReference(), ln, 0)
        pin(f, f.front, z0.GetReference(), ln, 0)
        pin(f, f.front, x1.GetReference(), ln, 1)
        pin(f, f.front, z1.GetReference(), ln, 1)
        f.doc.Regenerate()
        sym = load_nested(f, path)
        inst = f.fc.NewFamilyInstance(sref(f, ln.UniqueId, 2), P0, ln.GeometryCurve.Direction, sym)
        f.doc.Regenerate()
        for a_, b_ in assocs:
            assoc(f, inst, a_, b_)
        for a_, v in sets:
            inst.LookupParameter(a_).Set(v)
        f.solids[key] = inst
        f.solids[key + "_line"] = ln
        log("  front: placed", key)
        return inst

    A_, BS = m["ArmMaterial"], m["ArmMaterial"]
    cyl_as = lambda L_: [("CylinderLength", L_), ("BarrelMaterial", m["CylinderMaterial"]), ("RodMaterial", m["RodMaterial"]),
                         ("HoseMaterial", m["HoseMaterial"]), ("PinMaterial", Pn_)]
    member("arm_l", "A", "KB", ARM_Y, pa["arm_l"], [("Loader_Arm_Length", "Loader_Arm_Length"), ("ArmMaterial", A_),
                                                    ("PinMaterial", Pn_), ("BrandMaterial", m["BrandMaterial"])])
    member("arm_r", "A", "KB", -ARM_Y, pa["arm_r"], [("Loader_Arm_Length", "Loader_Arm_Length"), ("ArmMaterial", A_),
                                                     ("PinMaterial", Pn_), ("BrandMaterial", m["BrandMaterial"])])
    member("cross_tube", "A", "KB", 0.0, pa["cross_tube"], [("ArmMaterial", A_)])
    member("bell_crank", "KR", "KE", 0.0, pa["crank"], [("CrankMaterial", A_), ("PinMaterial", Pn_)])
    member("tilt_link", "KE", "KD", 0.0, pa["link"], [("LinkMaterial", A_), ("PinMaterial", Pn_)])
    member("bucket", "KB", "KF", 0.0, pa["bucket"],
           [("Bucket_Width", "Bucket_Width"), ("Bucket_Depth", "Bucket_Depth"), ("Bucket_Height", "Bucket_Height"),
            ("BucketMaterial", m["BucketMaterial"]), ("EdgeMaterial", m["EdgeMaterial"]), ("PinMaterial", Pn_),
            ("CapacityMaterial", m["CapacityMaterial"]), ("Show_Capacity_Volume", "Show_Capacity_Volume")])
    member("lift_cylinder_l", "C0", "KLE", ARM_Y, pa["lift_cyl"], cyl_as("LiftCylL"))
    member("lift_cylinder_r", "C0", "KLE", -ARM_Y, pa["lift_cyl"], cyl_as("LiftCylL"))
    member("tilt_cylinder", "T0", "KK", 0.0, pa["tilt_cyl"], cyl_as("TiltCylL"))
    return f


# ====================================================================== WL_RearChassis (host frame; the reference frame)
def rear_family(pa):
    f = nested("WL_RearChassis")
    m = matlist(f, [("BodyMaterial", Y_), ("FrameMaterial", Y_), ("CounterweightMaterial", Y_), ("TrimMaterial", CH),
                    ("GrilleMaterial", CH), ("AxleMaterial", "WL_Axle_Charcoal"), ("TyreMaterial", TY), ("RimMaterial", Y_),
                    ("HubMaterial", CH), ("StudMaterial", PN), ("ExhaustMaterial", EX), ("EngineMaterial", EG),
                    ("RadiatorMaterial", RC), ("CabFrameMaterial", CH), ("GlassMaterial", GL), ("SealMaterial", SL),
                    ("HandleMaterial", PN), ("MirrorMaterial", MI), ("LightMaterial", LN), ("AmberMaterial", AM),
                    ("RedMaterial", RD), ("SeatMaterial", SE), ("StepMaterial", AS), ("BrandMaterial", BR),
                    ("HandrailMaterial", Y_), ("HoseMaterial", HS), ("PinMaterial", PN)])
    Bd, Fr, Tr, Gr = m["BodyMaterial"], m["FrameMaterial"], m["TrimMaterial"], m["GrilleMaterial"]
    g = DB.GroupTypeId.Constraints
    for nm, v in (("Rear_Axle_Position", AXLE_X), ("Rear_Track_Width", TREAD), ("Rear_Tyre_Diameter", TYRE_D),
                  ("Tyre_Width", TYRE_W), ("Rim_Diameter", RIM_D), ("Tread_Depth", TREAD_DEPTH),
                  ("Ground_Clearance", GROUND_CLEAR), ("Articulation_Pivot_Height", (HINGE_PIN_Z[0] + HINGE_PIN_Z[1]) / 2.0),
                  ("Cabin_Width", CAB_W), ("Cabin_Length", CAB_L), ("Cabin_Height", CAB_H),
                  ("Engine_Compartment_Length", ENGINE_L), ("Rear_Counterweight_Length", CW_L)):
        lenp(f, nm, v, group=g)
    for nm, v in (("CabFrontX", -CAB_FRONT), ("Off003", 0.03), ("Off006", 0.06), ("Off010", 0.10), ("Off015", 0.15),
                  ("Off022", 0.22), ("Off025", 0.25), ("Off032", 0.32), ("Off040", 0.40), ("Off055", 0.55),
                  ("Off080", 0.80), ("Off100", 1.00), ("HoodHalfW", 0.74)):
        lenp(f, nm, v)
    for nm, fo in (("RearAxleZ", "Rear_Tyre_Diameter / 2"), ("UpZ", "Articulation_Pivot_Height + 0.34 m"),
                   ("LoZ", "Articulation_Pivot_Height - 0.34 m"),
                   ("RUa0", "UpZ + 0.072 m"), ("RUa1", "UpZ + 0.12 m"), ("RUb0", "UpZ - 0.12 m"), ("RUb1", "UpZ - 0.072 m"),
                   ("RLa0", "LoZ + 0.072 m"), ("RLa1", "LoZ + 0.12 m"), ("RLb0", "LoZ - 0.12 m"), ("RLb1", "LoZ - 0.072 m"),
                   ("WebZ0", "LoZ - 0.12 m"), ("WebZ1", "UpZ + 0.12 m"), ("SteerZ", "Articulation_Pivot_Height - 0.01 m"),
                   ("SBa0", "SteerZ + 0.037 m"), ("SBa1", "SteerZ + 0.06 m"), ("SBb0", "SteerZ - 0.06 m"), ("SBb1", "SteerZ - 0.037 m"),
                   ("CabBackX", "Cabin_Length + CabFrontX"), ("EngBackX", "CabBackX + Engine_Compartment_Length"),
                   ("RearEndX", "EngBackX + Rear_Counterweight_Length"), ("RearLensX", "RearEndX + 0.012 m"),
                   ("FanX0", "0 m - EngBackX + 0.22 m"), ("FanX1", "0 m - EngBackX + 0.32 m")):
        lenp(f, nm, formula=fo)
    pCabF = rp(f, "x", "CabFrontX", None, -1)
    pCabB, pEngB, pRear = rp(f, "x", "CabBackX", None, -1), rp(f, "x", "EngBackX", None, -1), rp(f, "x", "RearEndX", None, -1)
    pLens = rp(f, "x", "RearLensX", None, -1)
    rel = lambda base, nm, s_: rp(f, "x", nm, base, s_)
    log("  rear: parameters")
    xc, xe, xr = CAB_FRONT - CAB_L, CAB_FRONT - CAB_L - ENGINE_L, CAB_FRONT - CAB_L - ENGINE_L - CW_L
    # ---------------- frame rails, cross members, hinge clevis, steering brackets
    RF = [(-0.40, 0.74), (-0.40, 1.45), (-1.25, 1.45), (-1.25, 0.74)]
    lenp(f, "RailRearFront", 1.25)
    pRRF = rp(f, "x", "RailRearFront", None, -1)          # fixed anchor: the rear rails stretch (not move) with EngBackX
    RR = [(-1.25, 0.74), (-1.25, 1.45), (-1.95, 1.45), (-2.05, 1.30), (xe, 1.30), (xe, 0.82), (-2.05, 0.82),
          (-1.92, 1.0075), (-1.38, 1.0075), (-1.30, 0.74)]
    for s_, nm in ((1, "l"), (-1, "r")):
        y0, y1 = sorted([s_ * 0.32, s_ * 0.38])
        yprism(f, "rail_front_" + nm, RF, y0, y1, Fr)
        y0, y1 = sorted([s_ * 0.34, s_ * 0.42])
        yprism(f, "rail_rear_" + nm, RR, y0, y1, Fr, locks=[(XN, pEngB), (XP, pRRF)])
    pbox(f, "hinge_web", (-0.46, -0.40), (-0.38, 0.38), ("WebZ0", "WebZ1"), Fr)
    pbox(f, "mid_cross", (-1.20, -1.15), (-0.34, 0.34), (1.05, 1.45), Fr)
    cl = [(-0.42, -0.28), (-0.42, 0.28), (-0.10, 0.28)] + arc(0, 0, 0.15, 60, -60, 10) + [(-0.10, -0.28)]
    for nm, (z0, z1) in (("upper_a", ("RUa0", "RUa1")), ("upper_b", ("RUb0", "RUb1")), ("lower_a", ("RLa0", "RLa1")),
                         ("lower_b", ("RLb0", "RLb1"))):
        xy_prism(f, "clevis_" + nm, cl, z0, z1, Fr, holes=[(0, 0, 0.06)])
    sx, sy = STEER_REAR
    for s_, nm in ((1, "l"), (-1, "r")):
        pts = [(sx - 0.07, s_ * 0.42), (sx + 0.20, s_ * 0.42)] + [(x, s_ * y) for x, y in arc(sx, sy, 0.065, -20, 200, 10)]
        if s_ < 0:
            pts = list(reversed(pts))
        xy_prism(f, "steer_br_a_" + nm, pts, "SBa0", "SBa1", Fr, holes=[(sx, s_ * sy, 0.028)])
        xy_prism(f, "steer_br_b_" + nm, pts, "SBb0", "SBb1", Fr, holes=[(sx, s_ * sy, 0.028)])
    log("  rear: frame")
    # ---------------- cab platform, mounts, door platform, ladder, handrails, tanks
    pbox(f, "cab_platform", (pCabB, pCabF), (-0.75, 0.75), (1.62, 1.70), Tr)
    for k, xs in enumerate([(-0.45, -0.35), (rel(pCabB, "Off015", 1), rel(pCabB, "Off025", 1))]):
        for s_ in (1, -1):
            pbox(f, "cab_mount_%d_%d" % (k, s_), xs, (min(s_ * 0.30, s_ * 0.40), max(s_ * 0.30, s_ * 0.40)), (1.45, 1.62), m["SealMaterial"])
    pbox(f, "door_platform", (-1.05, -0.30), (0.75, 1.20), (1.62, 1.70), m["StepMaterial"])
    pbox(f, "door_platform_r", (-1.05, -0.30), (-1.20, -0.75), (1.62, 1.70), m["StepMaterial"])
    for k, x0 in enumerate((-0.80, -0.58)):
        L("M", pbox(f, "ladder_rail%d" % k, (x0, x0 + 0.03), (0.95, 1.14), (0.42, 1.62), Fr))
    for k, h in enumerate((0.48, 0.86, 1.24)):
        L("M", pbox(f, "ladder_step%d" % k, (-0.77, -0.58), (0.95, 1.14), (h, h + 0.03), m["StepMaterial"]))
    for s_, nm in ((1, "l"), (-1, "r")):
        ya, yb = sorted([s_ * 1.17, s_ * 1.20])
        L("M", pbox(f, "rail_post_a_" + nm, (-0.36, -0.33), (ya, yb), (1.70, 2.70), m["HandrailMaterial"]),
          pbox(f, "rail_post_b_" + nm, (-1.05, -1.02), (ya, yb), (1.70, 2.70), m["HandrailMaterial"]),
          pbox(f, "rail_top_" + nm, (-1.05, -0.33), (ya, yb), (2.67, 2.70), m["HandrailMaterial"]),
          pbox(f, "rail_mid_" + nm, (-1.05, -0.33), (ya, yb), (2.18, 2.21), m["HandrailMaterial"]))
    pbox(f, "fuel_tank", (-1.20, -0.55), (0.42, 0.74), (1.05, 1.60), Bd)
    pbox(f, "hydraulic_tank", (-1.20, -0.55), (-0.74, -0.42), (1.05, 1.60), Bd)
    L("F", zring(f, "fuel_cap", -0.70, 0.62, 0.05, None, 1.60, 1.64, Tr))
    log("  rear: platform")
    # ---------------- engine compartment: hood, seams, louvres, grille, radiator, fan, engine, exhaust, intake
    pHL, pHR = rp(f, "y", "HoodHalfW"), rp(f, "y", "HoodHalfW", None, -1)
    hood = [(xe, 1.30), (xc, 1.30), (xc, 2.42), (xc - 0.25, 2.45), (xe + 0.15, 2.30), (xe, 2.25)]
    yprism(f, "hood", hood, -0.74, 0.74, Bd, locks=[(XP, pCabB), (XN, pEngB)])
    for s_, nm in ((1, "l"), (-1, "r")):
        ya, yb = sorted([s_ * 0.74, s_ * 0.746])
        L("M", pbox(f, "seam_h_" + nm, (pEngB, pCabB), (ya, yb), (1.34, 1.355), Tr))
        for j in range(5):
            z = 1.38 + 0.05 * j
            L("M", pbox(f, "louvre%d_%s" % (j, nm), (rel(pEngB, "Off010", 1), rel(pEngB, "Off055", 1)),
                        (min(s_ * 0.74, s_ * 0.755), max(s_ * 0.74, s_ * 0.755)), (z, z + 0.03), Gr))
        L("F", pbox(f, "door_handle_" + nm, (rel(pCabB, "Off032", -1), rel(pCabB, "Off025", -1)),
                    (min(s_ * 0.74, s_ * 0.765), max(s_ * 0.74, s_ * 0.765)), (1.50, 1.54), m["HandleMaterial"]))  # below the ANSORI text (1.74..1.89)
    pbox(f, "rear_grille", (rel(pEngB, "Off003", -1), pEngB), (-0.70, 0.70), (1.55, 2.22), Gr)
    for j in range(9):
        z = 1.60 + 0.068 * j
        L("M", pbox(f, "grille_slat%d" % j, (rel(pEngB, "Off006", -1), rel(pEngB, "Off003", -1)), (-0.66, 0.66), (z, z + 0.025), Tr))
    L("F", pbox(f, "radiator", (rel(pEngB, "Off006", 1), rel(pEngB, "Off022", 1)), (-0.62, 0.62), (1.40, 2.15), m["RadiatorMaterial"]),
      xcyl(f, "fan_shroud", 0, 1.78, 0.47, "FanX0", "FanX1", m["RadiatorMaterial"], ri=0.44),
      pbox(f, "engine_block", (rel(pEngB, "Off040", 1), rel(pCabB, "Off015", -1)), (-0.36, 0.36), (1.32, 2.00), m["EngineMaterial"]),
      pbox(f, "engine_head", (rel(pEngB, "Off040", 1), rel(pCabB, "Off015", -1)), (-0.30, 0.30), (2.00, 2.18), m["EngineMaterial"]))
    zring(f, "exhaust_stack", -2.30, -0.42, 0.075, 0.06, 2.30, EXHAUST_TOP, m["ExhaustMaterial"])
    zring(f, "exhaust_flange", -2.30, -0.42, 0.10, 0.075, 2.38, 2.46, m["ExhaustMaterial"])
    zring(f, "intake_tube", -2.30, 0.42, 0.085, None, 2.30, 2.95, Tr)
    zring(f, "precleaner", -2.30, 0.42, 0.12, None, 2.95, 3.06, Tr)
    log("  rear: engine compartment")
    # ---------------- counterweight, rear lights, hitch
    pbox(f, "counterweight", (pRear, pEngB), (-1.15, 1.15), (0.85, 1.55), m["CounterweightMaterial"])
    pbox(f, "counterweight_bumper", (pRear, pEngB), (-1.15, 1.15), (0.72, 0.85), Tr)
    for s_ in (1, -1):
        L("M", pbox(f, "tail_light_%d" % s_, (pLens, pRear), (min(s_ * 0.86, s_ * 1.04), max(s_ * 0.86, s_ * 1.04)), (1.38, 1.48),
                    m["RedMaterial"]),
          pbox(f, "tail_amber_%d" % s_, (pLens, pRear), (min(s_ * 0.66, s_ * 0.82), max(s_ * 0.66, s_ * 0.82)), (1.38, 1.48),
               m["AmberMaterial"]))
    L("F", pbox(f, "hitch", (pLens, pRear), (-0.12, 0.12), (0.88, 1.00), Tr))
    log("  rear: counterweight")
    # ---------------- branding: HL960 and ANSORI on the hood sides, ANSORI on the counterweight
    for key, txt in (("hl", "WL_Text_HL960"), ("an", "WL_Text_ANSORI")):
        sym = load_nested(f, pa[txt])
        for s_, nm in ((1, "l"), (-1, "r")):
            pl = flipped_plane(f, "y", "HoodHalfW", s_)
            z = 2.10 if key == "hl" else 1.74
            if s_ > 0:
                x0, d = xc - 0.12, DB.XYZ.BasisX.Negate()
            else:
                x0, d = xc - 0.12 - TEXT_LEN[txt], DB.XYZ.BasisX
            ti = f.fc.NewFamilyInstance(pl.GetReference(), V(x0, s_ * 0.74, z), d, sym)
            f.doc.Regenerate()
            assoc(f, ti, "BrandMaterial", m["BrandMaterial"])
            f.solids["text_%s_%s" % (key, nm)] = ti
    plr = flipped_plane(f, "x", "RearEndX", -1)
    ti = f.fc.NewFamilyInstance(plr.GetReference(), V(xr, TEXT_LEN["WL_Text_ANSORI_L"] / 2, 1.06), DB.XYZ.BasisY.Negate(),
                                load_nested(f, pa["WL_Text_ANSORI_L"]))
    f.doc.Regenerate()
    assoc(f, ti, "BrandMaterial", m["BrandMaterial"])
    f.solids["text_rear"] = ti
    log("  rear: branding")
    # ---------------- rear axle and cab
    pAx = rp(f, "x", "Rear_Axle_Position", None, -1)
    ax_ = place_at(f, pa["axle_r"], -AXLE_X, 0, "RearAxleZ", pAx, f.cFB)
    for a_, b_ in (("Track_Width", "Rear_Track_Width"), ("Tyre_Diameter", "Rear_Tyre_Diameter"), ("Tyre_Width", "Tyre_Width"),
                   ("Rim_Diameter", "Rim_Diameter"), ("Tread_Depth", "Tread_Depth"), ("Ground_Clearance", "Ground_Clearance")):
        assoc(f, ax_, a_, b_)
    for a_, b_ in (("AxleMaterial", m["AxleMaterial"]), ("FenderMaterial", Bd), ("TyreMaterial", m["TyreMaterial"]),
                   ("RimMaterial", m["RimMaterial"]), ("HubMaterial", m["HubMaterial"]), ("StudMaterial", m["StudMaterial"]),
                   ("LightMaterial", m["AmberMaterial"]), ("SealMaterial", m["SealMaterial"])):
        assoc(f, ax_, a_, b_)
    f.solids["axle"] = ax_
    cab = place_at(f, pa["cab"], CAB_FRONT, 0, CAB_FLOOR, pCabF, f.cFB)
    for a_ in ("Cabin_Width", "Cabin_Length", "Cabin_Height"):
        assoc(f, cab, a_, a_)
    for a_, b_ in (("CabFrameMaterial", m["CabFrameMaterial"]), ("RoofMaterial", Bd), ("GlassMaterial", m["GlassMaterial"]),
                   ("SealMaterial", m["SealMaterial"]), ("HandleMaterial", m["HandleMaterial"]), ("MirrorMaterial", m["MirrorMaterial"]),
                   ("LightMaterial", m["LightMaterial"]), ("AmberMaterial", m["AmberMaterial"]), ("SeatMaterial", m["SeatMaterial"]),
                   ("InteriorMaterial", m["CabFrameMaterial"]), ("StepMaterial", m["StepMaterial"])):
        assoc(f, cab, a_, b_)
    f.solids["cab"] = cab
    log("  rear: axle and cab")
    return f


# ====================================================================== build drivers
def _build(fn, *args):
    try:
        return save_nested(fn(*args))
    except Exception as e:
        import traceback
        log("FAILED", getattr(fn, "__name__", fn), e, traceback.format_exc()[-1800:])
        for c in QUIET:
            log("REVIT:", " | ".join(c.msgs[:10]))
        _cleanup()
        raise


def part_paths():
    d = {"axle_f": P("WL_Axle_Front"), "axle_r": P("WL_Axle_Rear"), "arm_l": P("WL_LiftArm_L"), "arm_r": P("WL_LiftArm_R"),
         "cross_tube": P("WL_CrossTube"), "crank": P("WL_BellCrank"), "link": P("WL_TiltLink"), "bucket": P("WL_Bucket"),
         "lift_cyl": P("WL_LiftCylinder"), "tilt_cyl": P("WL_TiltCylinder"), "steer_cyl": P("WL_SteeringCylinder"),
         "cab": P("WL_Cabin"), "joint": P("WL_ArticulationJoint"), "front": P("WL_FrontChassis"), "rear": P("WL_RearChassis")}
    for k in TEXTS:
        d[k] = P(k)
    return d


STAGES = [("pinboss", lambda: _build(pinboss_family)),
          ("lugs", lambda: (_build(lug_family, "WL_TreadLug_A", 1), _build(lug_family, "WL_TreadLug_B", -1))),
          ("wheel", lambda: _build(wheel_family)),
          ("axles", lambda: (_build(axle_family, "WL_Axle_Front", True), _build(axle_family, "WL_Axle_Rear", False))),
          ("cyls", lambda: [_build(cylinder_family, n) for n in CYLS]),
          ("texts", lambda: [_build(text_family, n, t, s) for n, (t, s) in TEXTS.items()]),
          ("arms", lambda: (_build(arm_family, "WL_LiftArm_L", -1), _build(arm_family, "WL_LiftArm_R", 1))),
          ("links", lambda: (_build(cross_tube_family), _build(bell_crank_family), _build(tilt_link_family))),
          ("bucket", lambda: _build(bucket_family)),
          ("cab", lambda: _build(cabin_family)),
          ("joint", lambda: _build(joint_family)),
          ("front", lambda: _build(front_family, part_paths())),
          ("rear", lambda: _build(rear_family, part_paths()))]


def build_parts(names=None):
    del LOG[:]
    if not os.path.isdir(NESTED):
        os.makedirs(NESTED)
    for key, fn in STAGES:
        if names and key not in names:
            continue
        fn()
        log("stage done:", key)
    return LOG


_pm = os.path.join(CODE, "wl_main.py")
if os.path.exists(_pm):
    exec(compile(open(_pm).read(), _pm, "exec"), globals())
