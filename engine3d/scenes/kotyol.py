"""Isitish kotyoli: wall boiler (front panel cut away) -> gas flames heat a finned copper coil -> pump pushes hot water
(orange beads) along the supply pipe to a radiator, the radiator warms (heat arrows rise), cooled water (blue beads)
returns to the boiler. Shot 6: air bubbles trapped at the radiator top, the bleed valve opens and lets them out.
7 shots, last one pulls back to the opening wide shot (loop)."""
import math, os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import b3d, bpy
from mathutils import Vector

cfg, OUT, S = b3d.args(); N = S[-1]; sc = b3d.setup(N, sky=(.05, .06, .1), preview=cfg.get('preview'))
(s1, e1), (s2, e2), (s3, e3), (s4, e4), (s5, e5), (s6, e6), (s7, e7) = list(zip(S[:-1], S[1:]))
random.seed(5)

def blend(m, a):
    b3d.bsdf(m).inputs['Alpha'].default_value = a
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m

floor_m = b3d.mat('Floor', (.35, .26, .2), .8, bump=.02)
wall_m = b3d.mat('Wall', (.22, .27, .36), .9, bump=.01)
case_m = b3d.mat('Case', (.92, .92, .9), .35)
inner_m = b3d.mat('Inner', (.2, .21, .24), .6)
copper_m = b3d.mat('Copper', (.85, .45, .25), .3, metal=.9, emit=(1, .35, .08), estr=0)
burner_m = b3d.mat('Burner', (.3, .3, .32), .4, metal=.8)
flame_m = b3d.mat('Flame', (.3, .6, 1), .3, emit=(.25, .55, 1), estr=2)
flamet_m = b3d.mat('FlameTip', (1, .6, .2), .3, emit=(1, .55, .15), estr=2.2)
pump_m = b3d.mat('Pump', (.15, .35, .85), .35, metal=.3)
imp_m = b3d.mat('Impeller', (.85, .85, .88), .25, metal=1)
rad_m = b3d.mat('Radiator', (.9, .9, .88), .4, emit=(1, .4, .1), estr=0)
glass_m = blend(b3d.mat('Glass', (.85, .92, 1), .05), .2)
hot_m = b3d.mat('Hot', (1, .45, .08), .2, emit=(1, .4, .06), estr=1.6)
cold_m = b3d.mat('Cold', (.2, .55, 1), .2, emit=(.2, .5, 1), estr=1.4)
heat_m = b3d.mat('Heat', (1, .5, .15), .2, emit=(1, .45, .1), estr=2.5)
air_m = blend(b3d.mat('Air', (1, 1, 1), .05, emit=(1, 1, 1), estr=.6), .55)
brass_m = b3d.mat('Brass', (.85, .65, .25), .3, metal=1)
ring_m = b3d.mat('Ring', (1, .85, .3), .2, emit=(1, .8, .2), estr=1.6)

def box(name, m, loc, dims, bev=0):
    ob = b3d.prim('cube', [m], size=1, location=loc); ob.scale = dims; ob.name = name
    if bev: ob.modifiers.new('bev', 'BEVEL').width = bev
    return ob

def cyl(m, r, d, loc, rot=(0, 0, 0), v=32, sm=False):
    ob = b3d.prim('cylinder', [m], vertices=v, radius=r, depth=d, location=loc); ob.rotation_euler = rot
    if sm: b3d.smooth(ob)
    return ob

def keys(ob, attr, fv):
    for f, v in fv: setattr(ob, attr, v); ob.keyframe_insert(attr, frame=f)

def tube(m, pts, r):
    for a, b in zip(pts[:-1], pts[1:]):
        v = b - a; cyl(m, r, v.length, ((a + b) / 2)[:], v.to_track_quat('Z', 'Y').to_euler(), 16)
    for p in pts: b3d.smooth(b3d.prim('uv_sphere', [m], radius=r, segments=12, ring_count=8, location=p[:]))

def path_fn(L):
    seg = [(L[k + 1] - L[k]).length for k in range(len(L) - 1)]; tot = sum(seg)
    def at(d):
        d = d % tot
        for k, s in enumerate(seg):
            if d <= s: return L[k].lerp(L[k + 1], d / s)
            d -= s
        return L[-1]
    return at, tot

# ---------- room ----------
b3d.prim('plane', [floor_m], size=30, location=(0, 0, 0))
box('Wall', wall_m, (0, 1.05, 2.5), (12, .1, 5))

# ---------- boiler (wall mounted, open front) ----------
BX, BY, BZ = -1.6, .72, 1.45   # centre
W, D, H = .8, .5, 1.1
box('BBack', case_m, (BX, BY + D / 2 - .02, BZ), (W, .04, H), .01)
box('BLeft', case_m, (BX - W / 2 + .02, BY, BZ), (.04, D, H), .01)
box('BRight', case_m, (BX + W / 2 - .02, BY, BZ), (.04, D, H), .01)
box('BTop', case_m, (BX, BY, BZ + H / 2 - .02), (W, D, .04), .01)
box('BBot', case_m, (BX, BY, BZ - H / 2 + .02), (W, D, .04), .01)
box('BInner', inner_m, (BX, BY + D / 2 - .05, BZ), (W - .1, .02, H - .1))
front = box('BFront', case_m, (BX, BY - D / 2 + .02, BZ), (W, .04, H), .01)
b3d.visible(front, [(0, s2), (e3, e7 + 1)])
disp = box('Display', b3d.mat('Disp', (.1, .3, .4), .3, emit=(.3, .9, 1), estr=2), (BX, BY - D / 2 - .005, BZ + .3), (.22, .01, .08))
b3d.visible(disp, [(0, s2), (e3, e7 + 1)])

# burner + flames
FZ = BZ - .2
box('Burner', burner_m, (BX, BY, FZ - .05), (.56, .16, .06), .01)
FIGN = s2 + 4
for k in range(7):
    x = BX - .24 + k * .08
    for m, h, r, dz in ((flame_m, .12, .028, 0), (flamet_m, .07, .018, .07)):
        fl = b3d.prim('cone', [m], vertices=16, radius1=r, depth=h, location=(x, BY, FZ + h / 2 + dz))
        b3d.smooth(fl)
        b3d.visible(fl, [(FIGN, e7 + 1)])
        b3d.flicker(fl, 'scale', FIGN, e7 + 1, .8, 1.15, every=3, seed=k * 3 + (1 if m is flamet_m else 0))
fireL = b3d.light('POINT', 'FireL', (BX, BY - .1, FZ + .1), 0, (.5, .65, 1), .1)
for f, v in ((0, 0), (FIGN - 1, 0), (FIGN, 45), (e7, 45)): fireL.data.energy = v; fireL.data.keyframe_insert('energy', frame=f)

# finned copper heat exchanger
CZ = BZ + .08
for k in range(3):
    z = CZ + k * .1
    cyl(copper_m, .028, .58, (BX, BY - .02, z), (0, math.pi / 2, 0), 20, True)
for k in range(13):
    box('Fin', copper_m, (BX - .26 + k * .043, BY - .02, CZ + .1), (.008, .14, .3))
b3d.key_input(copper_m, 'Emission Strength', [(0, 0), (FIGN, 0), (FIGN + 40, 1.2), (e7, 1.2)])

# pump under the boiler (on the return line)
PX, PZ = BX - .2, BZ - H / 2 - .2
cyl(pump_m, .12, .2, (PX, BY - .02, PZ), (math.pi / 2, 0, 0), 32, True)
imp = b3d.empty('Imp', (PX, BY - .13, PZ)); imp.rotation_mode = 'XYZ'
for k in range(4):
    bl = box('Blade', imp_m, (0, 0, 0), (.16, .012, .03)); bl.parent = imp; bl.rotation_euler = (0, k * math.pi / 4, 0)
cyl(imp_m, .03, .03, (PX, BY - .13, PZ), (math.pi / 2, 0, 0), 16)
keys(imp, 'rotation_euler', [(0, (0, 0, 0)), (s3, (0, 0, 0)), (e7, (0, (e7 - s3) * .35, 0))])
for fc in imp.animation_data.action.fcurves if hasattr(imp.animation_data.action, 'fcurves') else []:
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ---------- radiator ----------
RX, RY, RZ = .35, .82, .72
RW, RH = 1.1, .6
rad = b3d.empty('Radiator', (RX, RY, RZ))
for k in range(10):
    s = box('Sec', rad_m, (0, 0, 0), (.09, .14, RH), .02); s.parent = rad; s.location = (-RW / 2 + .055 + k * .11, 0, 0)
for dz in (RH / 2 - .04, -RH / 2 + .04):
    c = cyl(rad_m, .035, RW + .04, (0, 0, 0), (0, math.pi / 2, 0), 20, True); c.parent = rad; c.location = (0, -.01, dz)
for x in (-RW / 3, RW / 3):
    box('Leg', burner_m, (RX + x, RY + .1, RZ - RH / 2 - .1), (.04, .04, .2))
b3d.key_input(rad_m, 'Emission Strength', [(0, 0), (s3 + 30, 0), (s4 + 25, .55), (e7, .55)])

# heat arrows rising (shots 4-5)
for k in range(4):
    x = RX - .4 + k * .27
    a = b3d.arrow(f'Heat{k}', (x, RY - .1, RZ + RH / 2 + .05), (x, RY - .1, RZ + RH / 2 + .35), heat_m, .015)
    z0 = RZ + RH / 2 + .05
    fv = []
    for c in range(12):
        f0 = s4 + 6 + c * 30 + k * 7
        if f0 > e5: break
        fv += [(f0, (x, RY - .1, z0)), (f0 + 29, (x, RY - .1, z0 + .3))]
    keys(a, 'location', fv)
    b3d.visible(a, [(s4 + 6, e5)])
radL = b3d.light('POINT', 'RadL', (RX, RY - .4, RZ + .3), 0, (1, .5, .2), .3)
for f, v in ((0, 0), (s3 + 30, 0), (s4 + 25, 40), (e7, 40)): radL.data.energy = v; radL.data.keyframe_insert('energy', frame=f)

# ---------- pipes with water beads ----------
PY = .78
SUP = [Vector((BX + .2, BY, BZ + H / 2)), Vector((BX + .2, PY, 2.25)), Vector((RX - RW / 2 - .15, PY, 2.25)),
       Vector((RX - RW / 2 - .15, PY, RZ + RH / 2 - .04)), Vector((RX - RW / 2, PY, RZ + RH / 2 - .04))]
RET = [Vector((RX + RW / 2, PY, RZ - RH / 2 + .04)), Vector((RX + RW / 2 + .2, PY, RZ - RH / 2 + .04)),
       Vector((RX + RW / 2 + .2, PY, .12)), Vector((PX, PY, .12)), Vector((PX, PY, PZ - .12))]
tube(glass_m, SUP, .035)
tube(glass_m, RET, .035)
cyl(glass_m, .035, (PZ + .12) - (BZ - H / 2), (PX, BY, (PZ + .12 + BZ - H / 2) / 2), (0, 0, 0), 16)
supf, supT = path_fn(SUP)
retf, retT = path_fn(RET)
FLOW0 = s3 + 4
V = .022  # m per frame
for fn, tot, m, n in ((supf, supT, hot_m, 34), (retf, retT, cold_m, 30)):
    for k in range(n):
        bd = b3d.prim('uv_sphere', [m], radius=.022, segments=10, ring_count=6, location=(0, 0, 0))
        d0 = k * tot / n
        for f in range(0, e7 + 1, 2):
            d = d0 + max(0, f - FLOW0) * V
            bd.location = fn(d); bd.keyframe_insert('location', frame=f)
        b3d.visible(bd, [(s2, e7 + 1)])
# flow arrows on the pipes (shot 3)
for nm, a, b, m in (('SupA', (-.6, PY - .12, 2.38), (-.1, PY - .12, 2.38), hot_m), ('RetA', (.2, PY - .12, .27), (-.3, PY - .12, .27), cold_m)):
    ar = b3d.arrow(nm, a, b, m, .018); b3d.visible(ar, [(s3 + 4, e3)])

# ---------- shot 6: trapped air + bleed valve ----------
VX, VZ = RX + RW / 2 + .03, RZ + RH / 2 - .04
cyl(brass_m, .025, .07, (VX + .03, PY, VZ), (0, math.pi / 2, 0), 16)
key_ = box('ValveKey', brass_m, (VX + .08, PY, VZ), (.015, .015, .06))
keys(key_, 'rotation_euler', [(0, (0, 0, 0)), (s6 + 40, (0, 0, 0)), (s6 + 55, (0, math.radians(90), 0)), (e6, (0, math.radians(90), 0)), (s7, (0, 0, 0))])
bub = []
for k in range(7):
    b = b3d.prim('uv_sphere', [air_m], radius=.03 + .012 * random.random(), segments=14, ring_count=8, location=(0, 0, 0))
    b3d.smooth(b)
    x0 = RX - RW / 2 + .1 + k * .14
    out = s6 + 55 + k * 5
    keys(b, 'location', [(s6, (x0, PY, VZ)), (out, (VX - .02, PY, VZ)), (out + 12, (VX + .25, PY - .05, VZ + .1))])
    keys(b, 'scale', [(out, (1, 1, 1)), (out + 12, (.01, .01, .01))])
    b3d.visible(b, [(s6, min(out + 13, e6))])
    bub.append(b)
for k in range(3):
    rg = b3d.prim('torus', [ring_m], major_radius=1, minor_radius=.05, major_segments=40, minor_segments=8, location=(VX + .12, PY, VZ))
    rg.rotation_euler = (0, math.pi / 2, 0)
    fv = []
    for c in range(4):
        f0 = s6 + 56 + k * 8 + c * 26
        if f0 >= e6: break
        fv += [(f0, (.01, .01, .01)), (f0 + 24, (.09, .09, .09))]
    if fv: keys(rg, 'scale', fv)
    b3d.visible(rg, [(s6 + 56, e6)])

# ---------- lights ----------
b3d.light('AREA', 'Key', (1.0, -3, 3.2), 220, (1, .95, .88), 3.5, rot=(50, 0, 25))
b3d.light('AREA', 'Fill', (-3, -2.2, 2.2), 130, (.7, .8, 1), 3, rot=(55, 0, -40))


# ---------- camera ----------
cam, tgt = b3d.camera(30)
WIDE_P, WIDE_T = (-.55, -4.0, 1.8), (-.55, .7, 1.2)
b3d.shot(cam, tgt, s1, e1, WIDE_P, (-.5, -3.8, 1.75), WIDE_T, lens=24)
b3d.shot(cam, tgt, s2, e2, (-1.55, -1.25, 1.55), (-1.6, -1.1, 1.5), (BX, BY, BZ - .02), lens=30)
b3d.shot(cam, tgt, s3, e3, (-1.5, -2.2, .9), (-.7, -2.3, 1.6), (-1.6, .7, .75), (-.6, .7, 1.6), lens=28)
b3d.shot(cam, tgt, s4, e4, (.3, -1.7, 1.05), (.35, -1.55, 1.1), (RX, RY, RZ + .2), lens=30)
b3d.shot(cam, tgt, s5, e5, (-1.4, -3.4, 2.5), (.2, -3.3, 2.3), (-.5, .7, 1.15), lens=24)
b3d.shot(cam, tgt, s6, e6, (RX + .55, -.85, 1.15), (RX + .6, -.75, 1.12), (RX + .55, PY, VZ - .05), lens=32)
b3d.shot(cam, tgt, s7, e7, (.2, -2.2, 1.5), WIDE_P, (-.2, .7, 1.0), WIDE_T, lens=24)

b3d.render(OUT, cfg.get('frames'))
