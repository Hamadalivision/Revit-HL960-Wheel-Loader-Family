# -*- coding: utf-8 -*-
"""ANSORI HL960 wheel loader: design data and kinematics (pure Python, runs in CPython and Revit IronPython).

Frame: origin = articulation pivot axis at ground level, +X = forward (bucket end), +Y = machine left, Z up.
The rear frame is the reference frame; the front frame turns about the vertical articulation axis by the
articulation angle (positive = front frame turned to the left, counter-clockwise seen from above).

Source variant: original HL960 (T3 brochures HL960 / HL960XT), NOT the HL960A. Values marked V are verified
brochure values, E are engineering estimates, D are derived by calculation here.
"""
import math

# ---------------------------------------------------------------- brochure values (V)
OPERATING_WEIGHT = 18900.0     # kg (V)
BUCKET_HEAPED = 3.30           # m3 (V) general purpose bucket, bolt-on edge
BUCKET_STRUCK = 2.90           # m3 (V)
BUCKET_W = 2.90                # m (V) bucket width with bolt-on edge
WHEELBASE = 3.30               # m (V) F
TREAD = 2.16                   # m (V) S (front and rear)
WIDTH_TYRES = 2.77             # m (V) R
EXHAUST_TOP = 3.34             # m (V) A
CAB_TOP = 3.45                 # m (V) B
GROUND_CLEAR = 0.41            # m (V) E
HINGE_CARRY = 0.465            # m (V) I, bucket hinge pin height at carry
HINGE_MAX = 4.105              # m (V) J, bucket hinge pin height at max lift
DUMP_MAX_LIFT = 50.0           # deg (V) N
ROLLBACK_GROUND = 42.0         # deg (V) O at ground
ROLLBACK_CARRY = 47.0          # deg (V) O at carry
ARTIC_MAX = 40.0               # deg (V) each side
LIFT_CYL = (0.140, 0.765)      # bore, stroke (V) x 2
TILT_CYL = (0.160, 0.530)      # bore, stroke (V) x 1
LEN_NO_BUCKET = 6.87           # m (V) overall length without bucket
LEN_BUCKET_GROUND = 8.14       # m (V) overall length, bucket on the ground

# ---------------------------------------------------------------- layout (E unless noted)
TYRE_D = 1.615                 # m (E) 23.5R25 L3 radial, unloaded
TYRE_W = 0.597                 # m (V) 23.5 in nominal section width; + 2 x 7 mm sidewall ribs -> 2.771 m over tyres (R 2.77 V)
RIM_D = 0.635                  # m (V) 25 inch rim
TREAD_DEPTH = 0.045            # m (E) L3 lug height
AXLE_X = WHEELBASE / 2.0       # m (E) articulation midway between the axles
WHEEL_Z = TYRE_D / 2.0         # m (E) no tyre deflection modelled
TRACK_HALF = TREAD / 2.0
REAR_END = -3.52               # m (D) 6.87 - front-most point without bucket (3.35)
ARM_Y = 0.60                   # m (E) lift arm centre planes at +-0.60
ARM_T = 0.09                   # m (E) arm plate thickness
CAB_W = 1.50                   # m (E)
CAB_L = 1.60                   # m (E)
CAB_H = 1.75                   # m (E) roof top 3.45 (V) - cab floor 1.70
CAB_FLOOR = CAB_TOP - CAB_H    # 1.70
CAB_FRONT = -0.30              # m (E) cab front face (clear of the loader towers at 40 deg articulation)
ENGINE_L = 1.17                # m (E) engine compartment length (cab back -> rear grille)
CW_L = 0.45                    # m (E) rear counterweight length
HINGE_PIN_Z = (0.62, 1.30)     # m (E) lower / upper articulation pin heights
STEER_Z = 0.95                 # m (E) steering cylinder axis height

# ---------------------------------------------------------------- loader arm (D, see design notes)
ARM_A = (0.85, 2.05)           # arm pivot on the front frame tower (x, z)
ARM_L = 2.835                  # pivot to bucket hinge pin
LIFT_C0 = (0.55, 1.35)         # lift cylinder base pin on the front frame
LIFT_EYE = (1.50, -0.18)       # lift cylinder rod pin, arm-local
LIFT_CLOSED = 1.4506           # lift cylinder pin-to-pin, fully retracted (D: pin distance at LIFT_MIN, rounded up)


def _asin(v):
    return math.degrees(math.asin(v))


LIFT_MIN = _asin((0.40 - ARM_A[1]) / ARM_L)        # bucket on the ground, floor flat: hinge pin 0.40 m
LIFT_CARRY = _asin((HINGE_CARRY - ARM_A[1]) / ARM_L)
LIFT_MAX = _asin((HINGE_MAX - ARM_A[1]) / ARM_L)

# ---------------------------------------------------------------- Z-bar tilt linkage (D, optimiser result)
# Found by differential evolution (scipy) over 30 required poses (10 lift angles x dump / mid / rollback) with
# penalties for stroke span > 0.530 m, transmission angles outside 30..150 deg, leverage < 2.5 mm/deg, closed length
# outside 1.40..2.15 m and link / crank clearance to the front axle (z >= 1.17 m between x 1.0 and 2.5 m).
LINK = {"R": (1.2106, 0.6000),     # bell-crank pivot on the cross tube, arm-local (x along A->B, y up)
        "D": (0.0000, 0.5785),     # tilt-link pin on the bucket, bucket-local
        "rE": 0.7682,              # crank: pivot -> link pin E
        "Ll": 1.6000,              # tilt link E -> D
        "beta": 222.3715,          # crank angle from R->E to R->K (deg, counter-clockwise in the side view)
        "rK": 0.5141,              # crank: pivot -> tilt cylinder rod pin K
        "T0": (0.9250, 1.7000),    # tilt cylinder base pin on the front frame (moved from (0.7695, 1.547) after the Revit
                                   # clash check: the cylinder now passes above the crank's link pin E with >= 2.6 mm
                                   # clearance to the gland over the whole clamped envelope; stroke span 0.5294 m)
        "s": -1}                   # circle-intersection branch
TILT_CLOSED = 1.1831               # tilt cylinder pin-to-pin, fully retracted; extended = 1.7131 (stroke 0.530 V)

# bucket angle limits (absolute floor angle, deg) as functions of the lift angle; inside the 0.530 m tilt stroke
# (checked on a 0.25 deg grid) and at or within the brochure values
def bucket_max(lift):
    if lift < LIFT_CARRY:
        return 42.0 + (lift - LIFT_MIN) * 5.0 / (LIFT_CARRY - LIFT_MIN)
    if lift < -16.0:
        return 47.0 - (lift - LIFT_CARRY) * 7.5 / (-16.0 - LIFT_CARRY)
    if lift < -4.0:
        return 39.5
    return min(60.0, 39.5 + (lift + 4.0) * 0.5)


def bucket_min(lift):
    return max(-50.0, -43.0 - (lift - LIFT_MIN) * 0.17)


STEER_REAR = (-1.35, 0.65)     # steering cylinder base pin on the rear frame (x, |y|) (D: grid search, cylinders stay
STEER_FRONT = (0.10, 0.50)     # rod pin on the front frame (front-frame local x, |y|)   outside |y| 0.33 m at the hinge)
STEER_CLOSED = 1.1236           # pin-to-pin at full articulation towards that side (D)
STEER_STROKE = 0.6555           # (D) closed at +40 deg on that side, extended at -40 deg

# ---------------------------------------------------------------- bucket (bucket-local: B = (0,0), +x along the floor, +y up)
BK_FLOOR = -0.40               # outer floor (ground contact when the floor is flat and the pin is at 0.40)
BK_T = 0.025                   # plate thickness
BK_TIP = 1.36                  # inner floor length from the pin to the cutting edge line = Bucket_Depth (D)
BK_TOP = 0.78                  # inner top (spill plate underside) = Bucket_Height - 0.43 (D)
BK_TF = 1.05                   # top plate front edge x
BK_BX = 0.275                  # back wall inner face x (outer face 0.25 m in front of the hinge pin: arm-nose clearance at full rollback)
BK_WALL = 0.50                 # back wall top (start of the sloping back plate)
BK_BR = 0.45                   # heel radius (inner)


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / float(n))),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / float(n)))) for i in range(n + 1)]


def bucket_inner(tip=BK_TIP, top=BK_TOP, tf=None):
    """Inner (struck) profile. The top-plate front edge follows the cutting edge: tf = tip - (BK_TIP - BK_TF), which is
    how the Revit bucket stretches (the sloping side-plate front keeps its angle when Bucket_Depth changes)."""
    tf = tip - (BK_TIP - BK_TF) if tf is None else tf
    fl = BK_FLOOR + BK_T
    return ([(tip, fl), (BK_BX + BK_BR, fl)] + arc(BK_BX + BK_BR, fl + BK_BR, BK_BR, -90, -180, 10)[1:]
            + [(BK_BX, BK_WALL), (BK_BX + 0.18, top), (tf, top), (tip, fl + 0.001)])


def poly_area(p):
    a = 0.0
    for i in range(len(p)):
        x0, y0 = p[i]
        x1, y1 = p[(i + 1) % len(p)]
        a += x0 * y1 - x1 * y0
    return abs(a) / 2.0


def bucket_capacity(width=BUCKET_W, tip=BK_TIP, top=BK_TOP, tf=None):
    """(struck, heaped) in m3. Struck = inner profile area x inner width; heaped adds the SAE J742 / ISO 7546 heap
    (2:1 repose slopes): Wi * L^2 / 8 - L^3 / 24, L = strike-plane length from the cutting edge to the top plate edge."""
    tf = tip - (BK_TIP - BK_TF) if tf is None else tf
    wi = width - 2 * BK_T
    a = poly_area(bucket_inner(tip, top, tf))
    L = math.hypot(tf - tip, top - (BK_FLOOR + BK_T))
    struck = a * wi
    return struck, struck + wi * L * L / 8.0 - L ** 3 / 24.0


# ---------------------------------------------------------------- kinematics
def rot(p, a):
    c, s = math.cos(a), math.sin(a)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def nrm(a):
    return math.hypot(a[0], a[1])


def pose(lift, bucket, arm_l=ARM_L, link=None):
    """Side-view joint positions (x, z) in the front-frame for lift angle (deg, arm A->B above horizontal) and
    absolute bucket floor angle (deg, positive = rolled back / tip up)."""
    P = link or LINK
    t, a = math.radians(lift), math.radians(bucket)
    A = ARM_A
    B = add(A, rot((arm_l, 0.0), t))
    R = add(A, rot(P["R"], t))
    LE = add(A, rot(LIFT_EYE, t))
    D = add(B, rot(P["D"], a))
    d = sub(D, R)
    dd = nrm(d)
    aa = (P["rE"] ** 2 - P["Ll"] ** 2 + dd * dd) / (2 * dd)
    h = math.sqrt(max(0.0, P["rE"] ** 2 - aa * aa))
    s = P["s"]
    E = (R[0] + aa * d[0] / dd - s * h * d[1] / dd, R[1] + aa * d[1] / dd + s * h * d[0] / dd)
    u = sub(E, R)
    K = add(R, tuple(c * P["rK"] / P["rE"] for c in rot(u, math.radians(P["beta"]))))
    tip = add(B, rot((BK_TIP + 0.10, BK_FLOOR + 0.0), a))
    return {"A": A, "B": B, "R": R, "E": E, "K": K, "D": D, "LE": LE, "C0": LIFT_C0, "T0": P["T0"], "tip": tip,
            "lift_cyl": nrm(sub(LE, LIFT_C0)), "tilt_cyl": nrm(sub(K, P["T0"])), "closed": h > 0}
