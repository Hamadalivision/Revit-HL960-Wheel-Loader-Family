# -*- coding: utf-8 -*-
"""Generic helpers for the ANSORI HL960 build, extracted verbatim from the excavator build (build_ansori_excavator.py,
exa_body.py, exa_main.py) so the wheel loader does not load the excavator families or materials."""
import json

class _Quiet(DB.IFailuresPreprocessor):
    """Deletes warnings (e.g. 'line slightly off axis') at commit so no modal dialog blocks the batch;
    errors still roll back. Every deleted warning is logged."""
    def PreprocessFailures(self, fa):
        for m in fa.GetFailureMessages():
            if m.GetSeverity() == DB.FailureSeverity.Warning:
                try:
                    log("  warning deleted:", m.GetDescriptionText())
                except Exception:
                    pass
                fa.DeleteWarning(m)
        errs = [m for m in fa.GetFailureMessages() if m.GetSeverity() != DB.FailureSeverity.Warning]
        for m in errs:
            try:
                ids = [i.IntegerValue for i in m.GetFailingElementIds()]
                log("  ERROR at commit:", m.GetDescriptionText(), ids[:12])
            except Exception:
                pass
        if errs:
            return DB.FailureProcessingResult.ProceedWithRollBack
        return DB.FailureProcessingResult.Continue


def quiet_commit(t):
    fo = t.GetFailureHandlingOptions()
    fo.SetFailuresPreprocessor(_Quiet())
    fo.SetForcedModalHandling(False)
    t.SetFailureHandlingOptions(fo)
    return t.Commit()


def load_nested(f, path):
    """Load (or reuse, when already loaded) a nested family and return its first, activated type."""
    ref = clr.Reference[DB.Family]()
    f.doc.LoadFamily(path, ref)
    fam = ref.Value
    if fam is None:
        nm = os.path.splitext(os.path.basename(path))[0]
        for fm_ in DB.FilteredElementCollector(f.doc).OfClass(DB.Family):
            if fm_.Name == nm:
                fam = fm_
                break
    sym = f.doc.GetElement(list(fam.GetFamilySymbolIds())[0])
    if not sym.IsActive:
        sym.Activate()
    f.doc.Regenerate()
    return sym


def lenp(f, name, value=None, formula=None, group=None):
    return f.own(name, formula, value, None, group)


def xy_prism(f, label, pts, z0, z1, mat, locks=(), holes=()):
    """Polygon in the XY plane extruded along Z. z0 / z1: numbers or parameter names (extrusion start / end).
    locks: (normal, plane) pairs for axis-aligned faces of the polygon. holes: (cx, cy, r) pin holes."""
    sp = f.sketch_plane(DB.XYZ.BasisZ, DB.XYZ.Zero)
    caa = DB.CurveArrArray()
    caa.Append(_loop([V(x, y, 0) for x, y in pts]))
    for cx, cy, r in holes:
        caa.Append(f._circle(V(cx, cy, 0), r, DB.XYZ.BasisX, DB.XYZ.BasisY))
    ext = f.fc.NewExtrusion(True, caa, sp, M(1.0))
    s0 = f.val(z0) if isinstance(z0, str) else float(z0)
    s1 = f.val(z1) if isinstance(z1, str) else float(z1)
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_END_PARAM).Set(M(s1))
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_START_PARAM).Set(M(s0))
    f._finish_solid(ext, label, mat, z0 if isinstance(z0, str) else None, z1 if isinstance(z1, str) else None)
    for n, pl in locks:
        f.lock(label, n, pl)
    return f.solids[label]


def zring(f, label, cx, cy, ro, ri, z0, z1, mat):
    """Ring (ri > 0) or disc around an axis parallel to Z through (cx, cy); z0 / z1 numbers or parameter names."""
    sp = f.sketch_plane(DB.XYZ.BasisZ, DB.XYZ.Zero)
    caa = DB.CurveArrArray()
    caa.Append(f._circle(V(cx, cy, 0), ro, DB.XYZ.BasisX, DB.XYZ.BasisY))
    if ri:
        caa.Append(f._circle(V(cx, cy, 0), ri, DB.XYZ.BasisX, DB.XYZ.BasisY))
    ext = f.fc.NewExtrusion(True, caa, sp, M(1.0))
    s0 = f.val(z0) if isinstance(z0, str) else float(z0)
    s1 = f.val(z1) if isinstance(z1, str) else float(z1)
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_END_PARAM).Set(M(s1))
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_START_PARAM).Set(M(s0))
    return f._finish_solid(ext, label, mat, z0 if isinstance(z0, str) else None, z1 if isinstance(z1, str) else None)


def ycyl(f, label, cx, cz, r, y0, y1, mat, ri=None):
    """Cylinder (or tube) along Y through (cx, cz)."""
    sp = f.sketch_plane(DB.XYZ.BasisY, DB.XYZ.Zero)
    caa = DB.CurveArrArray()
    caa.Append(f._circle(V(cx, 0, cz), r, DB.XYZ.BasisX, DB.XYZ.BasisZ))
    if ri:
        caa.Append(f._circle(V(cx, 0, cz), ri, DB.XYZ.BasisX, DB.XYZ.BasisZ))
    ext = f.fc.NewExtrusion(True, caa, sp, M(1.0))
    s0 = f.val(y0) if isinstance(y0, str) else float(y0)
    s1 = f.val(y1) if isinstance(y1, str) else float(y1)
    # a sketch plane with normal +Y extrudes towards -Y in world terms for some templates: set both ends explicitly
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_END_PARAM).Set(M(s1))
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_START_PARAM).Set(M(s0))
    return f._finish_solid(ext, label, mat, y0 if isinstance(y0, str) else None, y1 if isinstance(y1, str) else None)


def xcyl(f, label, cy, cz, r, x0, x1, mat, ri=None, rparam=None):
    """Cylinder (or tube) along X through (cy, cz); x0 / x1 numbers or parameter names.
    rparam: label the outer radius with this parameter (radial dimension in the Right elevation)."""
    sp = f.sketch_plane(DB.XYZ.BasisX, DB.XYZ.Zero)
    caa = DB.CurveArrArray()
    caa.Append(f._circle(V(0, cy, cz), r, DB.XYZ.BasisY, DB.XYZ.BasisZ))
    if ri:
        caa.Append(f._circle(V(0, cy, cz), ri, DB.XYZ.BasisY, DB.XYZ.BasisZ))
    ext = f.fc.NewExtrusion(True, caa, sp, M(1.0))
    s0 = f.val(x0) if isinstance(x0, str) else float(x0)
    s1 = f.val(x1) if isinstance(x1, str) else float(x1)
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_END_PARAM).Set(M(s1))
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_START_PARAM).Set(M(s0))
    ext = f._finish_solid(ext, label, mat, x0 if isinstance(x0, str) else None, x1 if isinstance(x1, str) else None)
    if rparam:
        label_radius(f, ext, r, rparam)
    return ext


def side_view(f):
    vs = [v for v in DB.FilteredElementCollector(f.doc).OfClass(DB.View).ToElements()
          if v.ViewType == DB.ViewType.Elevation and v.Name in ("Right", "Left")]
    return vs[0]


def label_radius(f, ext, r, pname):
    """Radial dimension on the circle of radius r in the extrusion's sketch, labelled with pname."""
    f.doc.Regenerate()
    view = side_view(f)
    curves = [f.doc.GetElement(i) for i in ext.Sketch.GetAllElements()]
    for c in curves:
        if isinstance(c, DB.CurveElement) and isinstance(c.GeometryCurve, DB.Arc) and abs(ft(c.GeometryCurve.Radius) - r) < 0.001:
            cen = c.GeometryCurve.Center
            d = f.fc.NewRadialDimension(view, c.GeometryCurve.Reference, cen + V(0, r * 0.7, r * 0.7))
            d.FamilyLabel = f.fm.get_Parameter(pname)
            return d
    raise Exception("no arc of radius %s to label" % r)


def model_text(f, text, origin, xdir, ydir, size, depth, mat, align=None):
    """Native Revit model text on a plane through origin spanned by xdir (baseline) and ydir (up)."""
    tt = None
    for t in DB.FilteredElementCollector(f.doc).OfClass(DB.ModelTextType).ToElements():
        tt = t
        break
    name = "ANSORI_%dmm" % int(round(size * 1000))
    found = [t for t in DB.FilteredElementCollector(f.doc).OfClass(DB.ModelTextType).ToElements()
             if DB.Element.Name.GetValue(t) == name]
    if found:
        tt = found[0]
    else:
        tt = tt.Duplicate(name)
        tt.LookupParameter("Text Size").Set(M(size))
        tt.LookupParameter("Text Font").Set("Arial Black")
        tt.LookupParameter("Bold").Set(1)
    pl = DB.Plane.CreateByOriginAndBasis(origin, xdir.Normalize(), ydir.Normalize())
    sp = DB.SketchPlane.Create(f.doc, pl)
    mt = f.fc.NewModelText(text, tt, sp, origin, align or DB.HorizontalAlign.Center, M(depth))
    mp = mt.get_Parameter(DB.BuiltInParameter.MATERIAL_ID_PARAM)
    if mat in f.mats:
        mp.Set(f.mats[mat])
    else:
        f.fm.AssociateElementParameterToFamilyParameter(mp, f.fm.get_Parameter(mat))
    f.doc.Regenerate()
    return mt


def place_at(f, path, x, y=0.0, z=None, xplane=None, yplane=None, facing=None):
    """Nested work-plane based instance on the level at (x, y); optional offset z (number or parameter name);
    centre references locked to the given planes."""
    sym = load_nested(f, path)
    lvl = DB.FilteredElementCollector(f.doc).OfClass(DB.Level).FirstElement()
    inst = f.fc.NewFamilyInstance(lvl.GetPlaneReference(), V(x, y, 0), facing or DB.XYZ.BasisX, sym)
    f.doc.Regenerate()
    if z is not None:
        op = inst.get_Parameter(DB.BuiltInParameter.INSTANCE_FREE_HOST_OFFSET_PARAM)
        if isinstance(z, str):
            f.fm.AssociateElementParameterToFamilyParameter(op, f.fm.get_Parameter(z))
        else:
            op.Set(M(z))
    if xplane is not None:
        lock_ref(f, inst, LR, xplane, f.plan)
    if yplane is not None:
        lock_ref(f, inst, FB, yplane, f.plan)
    return inst


def matlist(f, pairs):
    out = {}
    for pname, default in pairs:
        out[pname] = matp(f, pname, default)
    return out


def nested(name):
    f = Fam(name)
    wpb(f)
    setup_mats(f)
    return f


def save_nested(f):
    if not os.path.isdir(NESTED):
        os.makedirs(NESTED)
    f.doc.Regenerate()
    st = quiet_commit(f.t)
    if st != DB.TransactionStatus.Committed:
        log("  commit status:", st, f.t.GetStatus())
        log("  ids:", ", ".join("%s=%d" % (k, v.Id.IntegerValue) for k, v in f.solids.items())[:3000])
        if f.t.GetStatus() == DB.TransactionStatus.Started:
            f.t.RollBack()
        raise Exception("commit failed: %s" % st)
    path = os.path.join(NESTED, f.name + ".rfa")
    so = DB.SaveAsOptions()
    so.OverwriteExistingFile = True
    so.MaximumBackups = 1
    f.doc.SaveAs(path, so)
    f.doc.Close(False)
    CURRENT[0] = None
    log("saved nested", path, "elements:", len(f.solids))
    return path


def yprism(f, label, pts, y0, y1, mat, locks=(), holes=()):
    """Side polygon (x, z) extruded along +Y from y0 to y1 (numbers or parameter names). holes: inner loops."""
    sp = f.sketch_plane(DB.XYZ.BasisY, DB.XYZ.Zero)
    caa = DB.CurveArrArray()
    caa.Append(_loop([V(x, 0, z) for x, z in pts]))
    for h in holes:
        if h[0] == "c":
            caa.Append(f._circle(V(h[1], 0, h[2]), h[3], DB.XYZ.BasisX, DB.XYZ.BasisZ))
        else:
            caa.Append(_loop([V(x, 0, z) for x, z in h]))
    ext = f.fc.NewExtrusion(True, caa, sp, M(1.0))
    s0 = f.val(y0) if isinstance(y0, str) else float(y0)
    s1 = f.val(y1) if isinstance(y1, str) else float(y1)
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_END_PARAM).Set(M(s1))
    ext.get_Parameter(DB.BuiltInParameter.EXTRUSION_START_PARAM).Set(M(s0))
    f._finish_solid(ext, label, mat, y0 if isinstance(y0, str) else None, y1 if isinstance(y1, str) else None)
    for n, pl in locks:
        f.lock(label, n, pl)
    return f.solids[label]


def wedge(cx, cz, r0, r1, a, h):
    """Annular sector (as a 4-point chord polygon) around (cx, cz) between radii r0 / r1, centre angle a, half angle h."""
    out = []
    for r, t in ((r0, a - h), (r1, a - h), (r1, a + h), (r0, a + h)):
        out.append((cx + r * math.cos(math.radians(t)), cz + r * math.sin(math.radians(t))))
    return out


def _walk_solids(doc, geo, tr, out, body, path):
    for g_ in geo:
        if isinstance(g_, DB.GeometryInstance):
            _walk_solids(doc, g_.GetSymbolGeometry(), tr.Multiply(g_.Transform), out, body, path)
        elif isinstance(g_, DB.Solid) and g_.Volume > 1e-9:
            mid = None
            for fc in g_.Faces:
                mid = fc.MaterialElementId
                break
            mm = doc.GetElement(mid) if mid is not None else None
            out.append((body, path, mm.Name if mm is not None else "<none>", DB.SolidUtils.CreateTransformed(g_, tr)))


def doc_solids(doc, labels=None, only=None):
    opt = DB.Options()
    opt.DetailLevel = DB.ViewDetailLevel.Fine
    out = []
    labels = labels or {}
    for e in DB.FilteredElementCollector(doc).OfClass(DB.GenericForm).ToElements():
        if e.Subcategory is not None and e.Subcategory.Name == "EZ_Envelope_Visual":
            continue
        vp = e.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM)
        if vp is not None and vp.AsInteger() == 0:
            continue
        lab = [k for k, v in labels.items() if v.Id == e.Id]
        if only and (not lab or lab[0] != only):
            continue
        geo = e.get_Geometry(opt)
        if geo is not None:
            _walk_solids(doc, geo, DB.Transform.Identity, out, "own", lab[0] if lab else "own")
    for e in DB.FilteredElementCollector(doc).OfClass(DB.FamilyInstance).ToElements():
        vp = e.get_Parameter(DB.BuiltInParameter.IS_VISIBLE_PARAM)
        if vp is not None and vp.AsInteger() == 0:
            continue
        lab = [k for k, v in labels.items() if v.Id == e.Id]
        if only and (not lab or lab[0] != only):
            continue
        geo = e.get_Geometry(opt)
        if geo is not None:
            body = "%s#%d" % (e.Symbol.FamilyName, e.Id.IntegerValue)
            _walk_solids(doc, geo, DB.Transform.Identity, out, lab[0] if lab else body, lab[0] if lab else body)
    return out


def _bbox(s):
    bb = s.GetBoundingBox()
    T = bb.Transform
    xs, ys, zs = [], [], []
    for x in (bb.Min.X, bb.Max.X):
        for y in (bb.Min.Y, bb.Max.Y):
            for z in (bb.Min.Z, bb.Max.Z):
                p = T.OfPoint(DB.XYZ(x, y, z))
                xs.append(p.X); ys.append(p.Y); zs.append(p.Z)
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def _extent(sol, what):
    xs, ys, zs = [], [], []
    for s in sol:
        for e in s.Edges:
            for p in e.Tessellate():
                xs.append(p.X); ys.append(p.Y); zs.append(p.Z)
    if not xs:
        return float("nan")
    if what == "rmax":
        return ft(max(math.sqrt(xs[i] ** 2 + ys[i] ** 2) for i in range(len(xs))))
    d = {"xmin": min(xs), "xmax": max(xs), "ymin": min(ys), "ymax": max(ys), "zmin": min(zs), "zmax": max(zs),
         "xcen": (min(xs) + max(xs)) / 2, "ycen": (min(ys) + max(ys)) / 2}
    return ft(d[what])


def exa_clash(f, tol=2e-5, sol=None):
    """Pairwise intersections between solids of DIFFERENT rigid bodies (welded parts of one body may overlap)."""
    sol = sol if sol is not None else exa_solids(f)
    boxes = [_bbox(s) for (b, p, mm, s) in sol]
    hits = []
    tolf = tol / 0.0283168
    n = len(sol)
    for i in range(n):
        a = boxes[i]
        for j in range(i + 1, n):
            if sol[i][0] == sol[j][0]:
                continue
            b = boxes[j]
            if a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2] or a[5] < b[4] or b[5] < a[4]:
                continue
            try:
                x = DB.BooleanOperationsUtils.ExecuteBooleanOperation(sol[i][3], sol[j][3], DB.BooleanOperationsType.Intersect)
                v = x.Volume if x is not None else 0.0
            except Exception:
                v = -1.0
            if v > tolf or v < 0:
                where = ""
                try:
                    c = x.ComputeCentroid()
                    where = " at (%.2f, %.2f, %.2f)" % (ft(c.X), ft(c.Y), ft(c.Z))
                except Exception:
                    pass
                hits.append("%s [%s] x %s [%s]: %s%s" % (sol[i][1], sol[i][2], sol[j][1], sol[j][2],
                                                        "boolean failed" if v < 0 else "%.5f m3" % (v * 0.0283168), where))
    return n, len(set(s[0] for s in sol)), hits


def _set_any(f, pname, v):
    p = f.fm.get_Parameter(pname)
    dt = p.Definition.GetDataType()
    if dt == DB.SpecTypeId.Angle:
        f.fm.Set(p, math.radians(v))
    elif p.StorageType == DB.StorageType.Integer:
        f.fm.Set(p, int(v))
    else:
        f.fm.Set(p, M(v))


def _apply(f, vals):
    t = DB.Transaction(f.doc, "qa values")
    c = _Catch()
    fo = t.GetFailureHandlingOptions()
    fo.SetFailuresPreprocessor(c)
    fo.SetForcedModalHandling(False)
    fo.SetClearAfterRollback(True)
    t.SetFailureHandlingOptions(fo)
    t.Start()
    try:
        for k, v in vals:
            _set_any(f, k, v)
        st = t.Commit()
    except Exception as e:
        c.msgs.append("EXC " + str(e)[:160])
        if t.GetStatus() == DB.TransactionStatus.Started:
            t.RollBack()
        st = None
    return st == DB.TransactionStatus.Committed and not c.msgs, c.msgs


def _pv(f, name):
    p = f.fm.get_Parameter(name)
    if p.StorageType == DB.StorageType.Integer:
        return f.fm.CurrentType.AsInteger(p)
    v = f.fm.CurrentType.AsDouble(p)
    if p.Definition.GetDataType() == DB.SpecTypeId.Angle:
        return math.degrees(v)
    return ft(v)


class _DocF(object):
    """Minimal stand-in for Fam on an opened family document (for _apply / _pv / exa_clash)."""
    def __init__(self, doc):
        self.doc = doc
        self.fm = doc.FamilyManager
        self.solids = {}

