"""Konditsioner qishda: wall cut (x = 0) between snowy outside (x < 0) and a warm room (x > 0). See-through outdoor unit
(compressor, 4-way valve, coil, fan) and indoor unit, refrigerant loop through the wall: hot beads go in, cold beads come
back out. Shot 2 the 4-way valve flips, 3 cold air is pulled through the outdoor coil, 4 compressor -> hot gas -> indoor
unit blows warm air, 5 '1 kW -> 3 kW', 6 outdoor coil frosts, fan stops, steam (defrost), 7 pull back (A end-card)."""
import math, os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import b3d, bpy
from mathutils import Vector

cfg, OUT, S = b3d.args(); N = S[-1]; sc = b3d.setup(N, sky=(.04, .05, .1), preview=cfg.get('preview'))
(s1, e1), (s2, e2), (s3, e3), (s4, e4), (s5, e5), (s6, e6), (s7, e7) = list(zip(S[:-1], S[1:]))
random.seed(11)

def blend(m, a):
    b3d.bsdf(m).inputs['Alpha'].default_value = a
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m

snow_m = b3d.mat('Snow', (.85, .9, 1), .7, bump=.02)
floor_m = b3d.mat('Floor', (.42, .28, .18), .7, bump=.02)
wall_m = b3d.mat('Wall', (.78, .74, .68), .9, bump=.01)
wallc_m = b3d.mat('WallCut', (.55, .38, .3), .9, bump=.03)
case_m = blend(b3d.mat('CaseGlass', (.9, .92, .95), .2), .22)
casef_m = b3d.mat('Case', (.9, .9, .88), .35)
comp_m = b3d.mat('Comp', (.15, .15, .17), .4, metal=.6)
coil_m = b3d.mat('Coil', (.85, .45, .25), .3, metal=.9)
fan_m = b3d.mat('Fan', (.2, .22, .26), .4)
brass_m = b3d.mat('Brass', (.85, .65, .25), .3, metal=1)
pipe_m = b3d.mat('Pipe', (.75, .76, .8), .3, metal=.6)
hot_m = b3d.mat('Hot', (1, .45, .08), .2, emit=(1, .4, .06), estr=1.6)
cold_m = b3d.mat('Cold', (.2, .55, 1), .2, emit=(.2, .5, 1), estr=1.4)
heat_m = b3d.mat('Heat', (1, .5, .15), .2, emit=(1, .45, .1), estr=2.5)
air_m = b3d.mat('AirC', (.4, .7, 1), .2, emit=(.4, .7, 1), estr=2)
ring_m = b3d.mat('Ring', (1, .85, .3), .2, emit=(1, .8, .2), estr=1.6)
steam_m = blend(b3d.mat('Steam', (1, 1, 1), .5, emit=(1, 1, 1), estr=.4), .35)
flake_m = b3d.mat('Flake', (1, 1, 1), .4, emit=(.9, .95, 1), estr=.8)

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

def text(body, loc, size, m, rot=(math.pi / 2, 0, 0)):
    bpy.ops.object.text_add(location=loc)
    t = bpy.context.active_object; t.data.body = body; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'
    t.data.size = size; t.rotation_euler = rot; t.data.extrude = .005; t.data.materials.append(m)
    return t

# ---------- ground, wall cut ----------
b3d.prim('plane', [snow_m], size=30, location=(-15, 0, 0))
box('Floor', floor_m, (2.5, 0, .02), (5, 6, .04))
box('Wall', wall_m, (0, .45, 1.5), (.26, 2.3, 3))
box('WallCut', wallc_m, (0, -.701, 1.5), (.26, .004, 3))
for k in range(9):  # snow drift along the outside of the wall
    sd = b3d.prim('uv_sphere', [snow_m], radius=.22 + .08 * random.random(), location=(-.25 - .2 * random.random(), -.6 + k * .25, 0)); sd.scale = (1, 1, .35); b3d.smooth(sd)

# ---------- outdoor unit (see-through) ----------
OX, OZ = -.95, .55
OW, OD, OH = .42, 1.0, .72
box('OCase', case_m, (OX, 0, OZ), (OW, OD, OH), .02)
for x in (-.12, .12):
    box('OLeg', casef_m, (OX + x, 0, .1), (.06, .9, .06))
comp = cyl(comp_m, .11, .32, (OX + .05, .25, OZ - .1), (0, 0, 0), 32, True)
b3d.smooth(b3d.prim('uv_sphere', [comp_m], radius=.11, location=(OX + .05, .25, OZ + .06)))
# coil: fins on the outer (-x) side
coil = []
for k in range(14):
    f = box('Fin', coil_m, (OX - .14, -.4 + k * .045, OZ), (.06, .008, .58)); coil.append(f)
for z in (-.2, 0, .2):
    cyl(coil_m, .015, .62, (OX - .14, -.1, OZ + z), (math.pi / 2, 0, 0), 12)
# fan
fan = b3d.empty('Fan', (OX - .02, -.15, OZ)); fan.rotation_mode = 'XYZ'
for k in range(3):
    bl = box('Blade', fan_m, (0, 0, 0), (.02, .1, .26)); bl.parent = fan; bl.rotation_euler = (k * 2 * math.pi / 3, 0, 0)
FAN_STOP = s6 + 20
keys(fan, 'rotation_euler', [(0, (0, 0, 0)), (FAN_STOP, ((FAN_STOP) * .45, 0, 0)), (FAN_STOP + 20, ((FAN_STOP) * .45 + 3, 0, 0)), (e6 + 30, ((FAN_STOP) * .45 + 3, 0, 0)), (e7 + 1, ((FAN_STOP) * .45 + 3 + (e7 + 1 - e6 - 30) * .45, 0, 0))])
if fan.animation_data and hasattr(fan.animation_data.action, 'fcurves'):
    for fc in fan.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# 4-way valve with a flipping arrow
VX, VY, VZ = OX + .08, -.02, OZ + .2
box('Valve', brass_m, (VX, VY, VZ), (.1, .16, .08), .01)
varr = b3d.empty('VArrow', (VX - .06, VY, VZ)); varr.rotation_mode = 'XYZ'
va = b3d.arrow('VA', (0, .07, 0), (0, -.07, 0), ring_m, .012); va.parent = varr
FLIP = s2 + 22
keys(varr, 'rotation_euler', [(0, (0, 0, 0)), (FLIP, (0, 0, 0)), (FLIP + 14, (math.pi, 0, 0))])
b3d.visible(varr, [(s2, e2 + 1)])
for k in range(3):
    rg = b3d.prim('torus', [ring_m], major_radius=1, minor_radius=.05, major_segments=40, minor_segments=8, location=(VX - .07, VY, VZ))
    rg.rotation_euler = (0, math.pi / 2, 0)
    fv = []
    for c in range(3):
        f0 = FLIP + 10 + k * 8 + c * 24
        if f0 >= e2: break
        fv += [(f0, (.01, .01, .01)), (f0 + 22, (.14, .14, .14))]
    if fv: keys(rg, 'scale', fv)
    b3d.visible(rg, [(FLIP + 10, e2)])

# ---------- indoor unit on the room side ----------
IX, IZ = .25, 2.15
box('ICase', case_m, (IX + .02, 0, IZ), (.24, 1.0, .32), .03)
for k in range(12):
    box('IFin', coil_m, (IX, -.38 + k * .07, IZ + .02), (.05, .01, .22))
box('IFlap', casef_m, (IX + .13, 0, IZ - .17), (.08, .96, .02))

# ---------- refrigerant loop ----------
P_HOT = [Vector((OX + .05, .25, OZ + .17)), Vector((OX + .05, .25, 1.6)), Vector((OX + .05, .1, 2.2)), Vector((IX - .05, .1, 2.2)), Vector((IX, .1, IZ + .1)), Vector((IX, -.38, IZ + .1))]
P_COLD = [Vector((IX, -.38, IZ - .06)), Vector((IX - .05, -.1, 2.1)), Vector((OX + .05, -.1, 2.1)), Vector((OX - .1, -.1, 1.2)), Vector((OX - .14, -.4, OZ + .3)), Vector((OX - .14, .3, OZ - .2)), Vector((OX + .05, .25, OZ - .26))]
tube(pipe_m, P_HOT[1:4], .03)
tube(pipe_m, P_COLD[1:4], .03)
FLOW0 = s2 + 34
V = .026
for pts, m, n in ((P_HOT, hot_m, 40), (P_COLD, cold_m, 44)):
    fn, tot = path_fn(pts)
    for k in range(n):
        bd = b3d.prim('uv_sphere', [m], radius=.03, segments=10, ring_count=6, location=(0, 0, 0))
        d0 = k * tot / n
        for f in range(0, e7 + 1, 2):
            bd.location = fn(d0 + max(0, f - FLOW0) * V); bd.keyframe_insert('location', frame=f)
        b3d.visible(bd, [(FLOW0, e7 + 1)])

# cold outside air pulled through the outdoor coil (shot 3)
for k in range(5):
    y = -.35 + k * .16
    a = b3d.arrow(f'Air{k}', (OX - .7, y, OZ + .1), (OX - .35, y, OZ + .1), air_m, .016)
    fv = []
    for c in range(10):
        f0 = s3 + 3 + c * 24 + k * 5
        if f0 > e3: break
        fv += [(f0, (OX - .75, y, OZ + .1 - .05 * (k % 2))), (f0 + 23, (OX - .3, y, OZ + .1 - .05 * (k % 2)))]
    keys(a, 'location', fv)
    b3d.visible(a, [(s3 + 3, e3)])

# warm air from the indoor unit (shots 4-5)
for k in range(5):
    y = -.36 + k * .18
    a = b3d.arrow(f'Warm{k}', (0, 0, 0), (.32, 0, -.3), heat_m, .018)
    fv = []
    for c in range(14):
        f0 = s4 + 18 + c * 26 + k * 6
        if f0 > e5: break
        fv += [(f0, (IX + .15, y, IZ - .2)), (f0 + 25, (IX + .65, y, IZ - .65))]
    keys(a, 'location', fv)
    b3d.visible(a, [(s4 + 18, e5)])
roomL = b3d.light('POINT', 'RoomL', (1.6, -.4, 1.4), 0, (1, .6, .3), .4)
for f, v in ((0, 30), (s4 + 20, 30), (s5, 140), (e7, 140)): roomL.data.energy = v; roomL.data.keyframe_insert('energy', frame=f)

# '1 kW -> 3 kW' (shot 5)
t1 = text('1 kVt', (-.85, -.9, 1.6), .2, b3d.mat('TxtY', (1, .9, .3), .3, emit=(1, .85, .2), estr=3))
t3 = text('3 kVt', (.45, -.9, 1.6), .26, b3d.mat('TxtO', (1, .5, .15), .3, emit=(1, .45, .1), estr=3))
b3d.visible(t1, [(s5 + 4, e5)]); b3d.visible(t3, [(s5 + 22, e5)])
ar = b3d.arrow('KwA', (-.5, -.9, 1.62), (.08, -.9, 1.62), ring_m, .02); b3d.visible(ar, [(s5 + 14, e5)])

# ---------- frost + defrost (shot 6) ----------
b3d.key_input(coil_m, 'Base Color', [(0, (.85, .45, .25)), (s6, (.85, .45, .25)), (s6 + 18, (.95, .97, 1)), (e6, (.95, .97, 1)), (s7, (.85, .45, .25))])
for k in range(10):
    st = b3d.prim('uv_sphere', [steam_m], radius=.07 + .05 * random.random(), segments=14, ring_count=8, location=(0, 0, 0))
    b3d.smooth(st)
    y = -.4 + .09 * k; f0 = FAN_STOP + 8 + (k * 7) % 30
    keys(st, 'location', [(f0, (OX - .2, y, OZ)), (f0 + 45, (OX - .35 - .1 * random.random(), y, OZ + .8))])
    keys(st, 'scale', [(f0, (.4, .4, .4)), (f0 + 45, (1.6, 1.6, 1.6))])
    b3d.visible(st, [(f0, min(f0 + 46, e6))])

# ---------- snow falling outside ----------
for k in range(70):
    x = -3.2 + 3 * random.random(); y = -2 + 3.5 * random.random(); ph = random.random()
    fl = b3d.prim('uv_sphere', [flake_m], radius=.012 + .008 * random.random(), segments=8, ring_count=5, location=(x, y, 3))
    fv = []
    T = 140 + int(60 * random.random()); f = -int(ph * T)
    while f < e7 + 1:
        fv += [(f, (x, y, 3.2)), (f + T, (x + .2, y, -.05))]; f += T + 1
    keys(fl, 'location', fv)
    if fl.animation_data and hasattr(fl.animation_data.action, 'fcurves'):
        for fc in fl.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ---------- lights ----------
b3d.light('AREA', 'Key', (.5, -3.2, 3.4), 200, (1, .95, .9), 3.5, rot=(50, 0, 10))
b3d.light('AREA', 'Cold', (-3, -1.5, 2.5), 160, (.55, .7, 1), 3, rot=(55, 0, -60))
b3d.light('AREA', 'Warm', (2.6, -1.2, 2.4), 90, (1, .7, .4), 2, rot=(55, 0, 55))

# ---------- camera ----------
cam, tgt = b3d.camera(30)
WIDE_P, WIDE_T = (-.25, -3.5, 1.65), (-.25, 0, 1.2)
b3d.shot(cam, tgt, s1, e1, WIDE_P, (-.15, -4.4, 1.85), WIDE_T, lens=24)
b3d.shot(cam, tgt, s2, e2, (OX + .25, -1.15, OZ + .55), (OX + .3, -1.05, OZ + .5), (VX - .05, VY, VZ - .03), lens=30)
b3d.shot(cam, tgt, s3, e3, (OX - .5, -1.9, OZ + .6), (OX - .3, -1.95, OZ + .55), (OX - .3, 0, OZ + .05), lens=26)
b3d.shot(cam, tgt, s4, e4, (.95, -2.1, 1.75), (.85, -2.0, 1.85), (IX + .3, 0, 1.85), lens=26)
b3d.shot(cam, tgt, s5, e5, (-.2, -3.7, 1.65), (-.2, -3.55, 1.6), (-.2, 0, 1.35), lens=24)
b3d.shot(cam, tgt, s6, e6, (OX - .6, -1.7, OZ + .5), (OX - .7, -1.6, OZ + .55), (OX - .25, 0, OZ + .3), lens=26)
b3d.shot(cam, tgt, s7, e7, (-.2, -2.8, 1.6), WIDE_P, (-.2, 0, 1.2), WIDE_T, lens=24)

b3d.render(OUT, cfg.get('frames'))
