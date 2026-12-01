"""Mashina tormozi: pedal -> master cylinder pushes brake fluid (golden beads in a glass line) -> caliper piston
clamps pads onto the spinning drilled disc -> friction heats the disc orange and it slows; shot 6 worn pads: the
metal wear tab touches the disc and squeals (expanding yellow rings); pull back. 7 shots."""
import math, os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import b3d, bpy
from mathutils import Vector

cfg, OUT, S = b3d.args(); N = S[-1]; sc = b3d.setup(N, sky=(.05, .06, .1), preview=cfg.get('preview'))
(s1, e1), (s2, e2), (s3, e3), (s4, e4), (s5, e5), (s6, e6), (s7, e7) = list(zip(S[:-1], S[1:]))
random.seed(3)

def blend(m, a):
    b3d.bsdf(m).inputs['Alpha'].default_value = a
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m

floor_m = b3d.mat('Floor', (.16, .17, .2), .8, bump=.02)
disc_m = b3d.mat('Disc', (.55, .56, .58), .35, metal=.9, emit=(1, .22, .03), estr=0)
hole_m = b3d.mat('Hole', (.03, .03, .03), .6)
hub_m = b3d.mat('Hub', (.25, .26, .28), .4, metal=.8)
cal_m = b3d.mat('Caliper', (.85, .12, .1), .35, metal=.3)
pad_m = b3d.mat('Friction', (.18, .13, .1), .9, bump=.05)
back_m = b3d.mat('Backing', (.6, .6, .62), .3, metal=.9)
pist_m = b3d.mat('Piston', (.8, .8, .82), .2, metal=1)
tab_m = b3d.mat('Tab', (1, .75, .2), .2, metal=.8, emit=(1, .7, .2), estr=1.5)
glass_m = blend(b3d.mat('Glass', (.85, .92, 1), .05), .22)
fluid_m = b3d.mat('Fluid', (1, .65, .1), .2, emit=(1, .6, .1), estr=1.1)
pedal_m = b3d.mat('Pedal', (.12, .12, .13), .5, metal=.5)
arrow_m = b3d.mat('Arrow', (.3, .8, 1), .2, emit=(.3, .8, 1), estr=3)
ring_m = b3d.mat('Ring', (1, .8, .1), .2, emit=(1, .75, .1), estr=1.6)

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
        b3d.smooth(b3d.prim('uv_sphere', [m], radius=r, segments=12, ring_count=8, location=b[:]))

b3d.prim('plane', [floor_m], size=30, location=(0, 0, 0))

# ---------- disc (axis = Y) ----------
C = Vector((0, 0, .8)); R = .6; T = .05
XY = (math.pi / 2, 0, 0)
droot = b3d.empty('DiscRoot', C[:])
def dchild(ob, loc):
    ob.parent = droot; ob.location = loc; return ob
dchild(cyl(disc_m, R, T, (0, 0, 0), XY, 96), (0, 0, 0))
dchild(cyl(hub_m, .22, .07, (0, 0, 0), XY, 48), (0, -.06, 0))
for k in range(5):
    a = k * 2 * math.pi / 5
    dchild(cyl(pist_m, .022, .05, (0, 0, 0), XY, 12), (.13 * math.cos(a), -.1, .13 * math.sin(a)))
for k in range(12):
    a = k * 2 * math.pi / 12 + .1
    for rr in (.42, .5):
        aa = a + (.13 if rr > .45 else 0)
        dchild(cyl(hole_m, .02, T + .004, (0, 0, 0), XY, 12), (rr * math.cos(aa), 0, rr * math.sin(aa)))
cyl(hub_m, .06, 1.2, (0, .6, .8), XY)  # axle to the car

# disc speed (rad / frame)
def sp(f):
    if f < s4 + 8: return .12
    if f < e5: return .12 * max(0, 1 - (f - s4 - 8) / max(1, e5 - 8 - s4 - 8))
    return .05
ang = 0
for f in range(0, e7 + 1):
    droot.rotation_euler = (0, ang, 0)
    if f % 2 == 0 or f == e7: droot.keyframe_insert('rotation_euler', frame=f)
    ang += sp(f)
# heat glow
b3d.key_input(disc_m, 'Emission Strength', [(0, 0), (s4 + 15, 0), (e5 - 5, 1.3), (s6, 0)])
heatL = b3d.light('POINT', 'HeatL', (.3, -.5, 1.2), 0, (1, .4, .1), .2)
for f, v in ((0, 0), (s4 + 15, 0), (e5 - 5, 60), (s6, 0)): heatL.data.energy = v; heatL.data.keyframe_insert('energy', frame=f)

# ---------- caliper on top of the disc ----------
PZ = 1.27
box('Bridge', cal_m, (0, 0, 1.47), (.42, .32, .08), .015)
backplate = box('CalBack', cal_m, (0, .13, 1.31), (.42, .06, .32), .015)
front = box('CalFront', cal_m, (0, -.13, 1.31), (.42, .06, .32), .015)
b3d.visible(front, [(0, s4), (s7, e7 + 1)])

GAP_OPEN, GAP_CLOSED = .025, 0.
def pad(side):  # side -1 = front (camera), +1 = back
    g = b3d.empty(f'Pad{side}', (0, 0, PZ))
    fr = box('Fr', pad_m, (0, 0, 0), (.32, .022, .15), .004); fr.parent = g; fr.location = (0, side * .011, 0)
    bk = box('Bk', back_m, (0, 0, 0), (.34, .012, .17), .002); bk.parent = g; bk.location = (0, side * .028, 0)
    return g, fr, bk
pads = []
for side in (-1, 1):
    g, fr, bk = pad(side)
    keys(g, 'location', [(0, (0, side * (T / 2 + GAP_OPEN), PZ)), (s4 + 2, (0, side * (T / 2 + GAP_OPEN), PZ)),
                         (s4 + 12, (0, side * (T / 2), PZ)), (e5, (0, side * (T / 2), PZ))])
    # worn pads in shot 6: friction layer thin, backing close to the disc
    keys(fr, 'scale', [(e5, (.32, .022, .15)), (s6, (.32, .005, .15)), (e6, (.32, .005, .15)), (s7, (.32, .022, .15))])
    keys(fr, 'location', [(e5, (0, side * .011, 0)), (s6, (0, side * .0025, 0)), (e6, (0, side * .0025, 0)), (s7, (0, side * .011, 0))])
    keys(bk, 'location', [(e5, (0, side * .028, 0)), (s6, (0, side * .011, 0)), (e6, (0, side * .011, 0)), (s7, (0, side * .028, 0))])
    pads.append((g, fr, bk))
fg = pads[0][0]
pist = cyl(pist_m, .06, .05, (0, 0, 0), XY); pist.parent = fg; pist.location = (0, -.059, 0)
# wear tab on the front pad: bent metal tongue reaching the disc rim, shown in shot 6
tab = box('Tab', tab_m, (0, 0, 0), (.025, .014, .07)); tab.parent = pads[0][2]; tab.location = (.19, .003, .07)
b3d.visible(tab, [(s6, e6)])

# clamp arrows (shot 4)
for side in (-1, 1):
    a = b3d.arrow(f'Clamp{side}', (.28, side * .22, PZ), (.28, side * .07, PZ), arrow_m, .012)
    b3d.visible(a, [(s4 + 2, e4)])

# squeal rings (shot 6)
CP = Vector((.19, -.05, PZ + .07))
for k in range(4):
    rg = b3d.prim('torus', [ring_m], major_radius=1, minor_radius=.04, major_segments=48, minor_segments=8, location=CP[:])
    rg.rotation_euler = (math.pi / 2, 0, 0)
    t0 = s6 + 6 + k * 9
    fv = []
    for c in range(6):
        f0 = t0 + c * 36
        if f0 >= e6: break
        fv += [(f0, (.01, .01, .01)), (f0 + 34, (.13, .13, .13))]
    keys(rg, 'scale', fv)
    b3d.visible(rg, [(s6 + 6, e6)])

# ---------- pedal + master cylinder ----------
M0, M1, MZ, MY = -2.2, -1.5, 1.3, .3
cyl(glass_m, .07, M1 - M0, ((M0 + M1) / 2, MY, MZ), (0, math.pi / 2, 0))
fluid = cyl(fluid_m, .055, .5, (0, 0, 0), (0, math.pi / 2, 0))
box('Reservoir', glass_m, (-1.75, MY, MZ + .14), (.2, .12, .12), .01)
box('ResFluid', fluid_m, (-1.75, MY, MZ + .12), (.18, .1, .07))
piston = cyl(pist_m, .062, .06, (0, 0, 0), (0, math.pi / 2, 0))
rod = cyl(pist_m, .015, .32, (0, 0, 0), (0, math.pi / 2, 0))
PRESS0, PRESS1 = s2 + 12, s2 + 30
for f, u in ((0, 0), (PRESS0, 0), (PRESS1, 1), (e5, 1), (e5 + 10, 0)):
    px = M0 + .05 + .12 * u
    piston.location = (px, MY, MZ); piston.keyframe_insert('location', frame=f)
    rod.location = (px - .19, MY, MZ); rod.keyframe_insert('location', frame=f)
    fluid.location = ((px + .03 + M1) / 2, MY, MZ); fluid.keyframe_insert('location', frame=f)
    fluid.scale = (1, 1, (M1 - px - .03)); fluid.keyframe_insert('scale', frame=f)
pivot = b3d.empty('PedalPivot', (-2.5, MY, 1.6))
arm = box('Arm', pedal_m, (0, 0, 0), (.04, .04, .75), .008); arm.parent = pivot; arm.location = (0, 0, -.375)
pp = box('PedalPad', pedal_m, (0, 0, 0), (.06, .18, .14), .015); pp.parent = pivot; pp.location = (.03, 0, -.75)
keys(pivot, 'rotation_euler', [(0, (0, 0, 0)), (PRESS0, (0, 0, 0)), (PRESS1, (0, math.radians(18), 0)), (e5, (0, math.radians(18), 0)), (e5 + 10, (0, 0, 0))])
box('Bracket', pedal_m, (-2.5, MY + .08, 1.65), (.1, .04, .1))
fa = b3d.arrow('Foot', (-2.95, MY, .9), (-2.66, MY, .9), arrow_m, .02)
b3d.visible(fa, [(s2 + 4, PRESS1 + 10)])

# ---------- brake line with fluid beads ----------
L = [Vector((M1, MY, MZ)), Vector((-1.25, MY, MZ)), Vector((-.8, .1, 1.8)), Vector((.12, -.13, 1.8)), Vector((.12, -.13, 1.48))]
tube(glass_m, L, .03)
seg = [(L[k + 1] - L[k]).length for k in range(len(L) - 1)]; TOT = sum(seg)
def at(d):
    d = max(0, min(d, TOT))
    for k, s in enumerate(seg):
        if d <= s: return L[k].lerp(L[k + 1], d / s)
        d -= s
    return L[-1]
NB = 22
for k in range(NB):
    bd = b3d.prim('uv_sphere', [fluid_m], radius=.02, segments=10, ring_count=6, location=(0, 0, 0))
    d0 = k * TOT / NB
    for f in range(0, e7 + 1, 2):
        if f < PRESS0: d = d0
        elif f < s4 + 10: d = d0 + .18 * (f - PRESS0) / (s4 + 10 - PRESS0)
        else: d = d0 + .18
        bd.location = at(d % TOT if d < TOT else d - TOT); bd.keyframe_insert('location', frame=f)

# ---------- lights ----------
b3d.light('AREA', 'Key', (1.5, -2.5, 3), 260, (1, .95, .88), 3, rot=(50, 0, 30))
b3d.light('AREA', 'Fill', (-2.5, -2, 2), 120, (.7, .8, 1), 3, rot=(55, 0, -40))
b3d.light('POINT', 'Rim', (.5, 1.2, 2.2), 90, (.8, .85, 1), .3)

# ---------- camera ----------
cam, tgt = b3d.camera(30)
WIDE_P, WIDE_T = (.8, -3.0, 1.75), (-.7, 0, 1.1)
b3d.shot(cam, tgt, s1, e1, WIDE_P, (.72, -2.85, 1.72), WIDE_T, lens=24)
b3d.shot(cam, tgt, s2, e2, (-1.55, -1.9, 1.45), (-1.6, -1.75, 1.42), (-2.1, .3, 1.15), lens=32)
b3d.shot(cam, tgt, s3, e3, (-1.0, -1.7, 2.0), (-.2, -1.7, 1.9), (-.9, .1, 1.55), (-.05, 0, 1.45), lens=34)
b3d.shot(cam, tgt, s4, e4, (1.05, -.45, 1.42), (1.0, -.35, 1.4), (0, 0, 1.25), lens=40)
b3d.shot(cam, tgt, s5, e5, (.9, -2.0, .95), (.8, -1.85, 1.0), (0, 0, .95), lens=34)
b3d.shot(cam, tgt, s6, e6, (.75, -.85, 1.5), (.7, -.78, 1.47), (.12, 0, 1.3), lens=38)
b3d.shot(cam, tgt, s7, e7, (.7, -1.9, 1.6), WIDE_P, (-.3, 0, 1.2), WIDE_T, lens=24)

b3d.render(OUT, cfg.get('frames'))
