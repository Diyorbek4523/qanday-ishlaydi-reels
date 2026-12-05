"""Issiq pol: room floor slab (tiles / screed with a serpentine pipe / insulation / concrete). Shot 2 lifts the front tiles
to show the layers and the pipe loop, shot 3 the wall manifold (collector) feeding the loop, shot 4 hot beads run the
serpentine and come back blue, shot 5 heat rises evenly from the whole floor, shot 6 thermostat + pipe glowing like an
electric cable, shot 7 tiles drop back and the camera pulls back to the opening wide shot (loop)."""
import math, os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import b3d, bpy
from mathutils import Vector

cfg, OUT, S = b3d.args(); N = S[-1]; sc = b3d.setup(N, sky=(.05, .06, .1), preview=cfg.get('preview'))
(s1, e1), (s2, e2), (s3, e3), (s4, e4), (s5, e5), (s6, e6), (s7, e7) = list(zip(S[:-1], S[1:]))
random.seed(7)

def blend(m, a):
    b3d.bsdf(m).inputs['Alpha'].default_value = a
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m

base_m = b3d.mat('Base', (.16, .16, .18), .9)
conc_m = b3d.mat('Concrete', (.45, .45, .47), .9, bump=.02)
ins_m = b3d.mat('Insul', (.95, .8, .3), .7)
foil_m = b3d.mat('Foil', (.8, .82, .85), .25, metal=.9)
screed_m = blend(b3d.mat('Screed', (.62, .6, .58), .8), .45)
tile_m = b3d.mat('Tile', (.86, .76, .6), .35)
wall_m = b3d.mat('Wall', (.22, .27, .36), .9, bump=.01)
wall2_m = b3d.mat('Wall2', (.26, .3, .4), .9, bump=.01)
pipe_m = b3d.mat('Pipe', (.85, .22, .15), .3, emit=(1, .25, .05), estr=0)
brass_m = b3d.mat('Brass', (.85, .65, .25), .3, metal=1)
red_m = b3d.mat('RedCap', (.85, .12, .1), .4)
blue_m = b3d.mat('BlueCap', (.12, .3, .85), .4)
hot_m = b3d.mat('Hot', (1, .45, .08), .2, emit=(1, .4, .06), estr=1.6)
cold_m = b3d.mat('Cold', (.2, .55, 1), .2, emit=(.2, .5, 1), estr=1.4)
heat_m = b3d.mat('Heat', (1, .5, .15), .2, emit=(1, .45, .1), estr=2.5)
case_m = b3d.mat('Case', (.92, .92, .9), .35)
disp_m = b3d.mat('Disp', (.1, .3, .4), .3, emit=(.3, .9, 1), estr=2)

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

# ---------- slab layers (room 3 x 2.1, top of tiles at z = 0) ----------
X0, X1, Y0, Y1 = -1.5, 1.5, -1.05, 1.05
CX, CY, W, D = 0, 0, X1 - X0, Y1 - Y0
b3d.prim('plane', [base_m], size=30, location=(0, 0, -.42))
box('Concrete', conc_m, (CX, CY, -.33), (W, D, .18))
box('Insul', ins_m, (CX, CY, -.19), (W, D, .1))
box('Foil', foil_m, (CX, CY, -.137), (W, D, .006))
box('Screed', screed_m, (CX, CY, -.075), (W, D, .12))
PZ = -.08   # pipe centre height inside the screed

# walls (back + left), so the room reads as a room
box('WallB', wall_m, (0, Y1 + .05, 1.2), (W + .2, .1, 3.2))
box('WallL', wall2_m, (X0 - .05, 0, 1.2), (.1, D, 3.2))

# tiles; front two rows lift off in shot 2 and drop back in shot 7
TS = .5; NX = 6; NY = 4; TY = D / NY
for i in range(NX):
    for j in range(NY):
        x = X0 + TS / 2 + i * TS; y = Y0 + TY / 2 + j * TY
        t = box('Tile', tile_m, (x, y, -.008), (TS - .012, TY - .012, .016), .003)
        if j < 2:
            up = (x, y, .9 + .15 * random.random())
            d0 = s2 + 2 + (i + j * 2) % 7
            keys(t, 'location', [(0, (x, y, -.008)), (d0, (x, y, -.008)), (d0 + 14, up), (s7 + 4 + (i + j) % 5, up), (s7 + 20 + (i + j) % 5, (x, y, -.008))])
            keys(t, 'scale', [(d0, (TS - .012, TY - .012, .016)), (d0 + 14, (.001, .001, .001)), (s7 + 4 + (i + j) % 5, (.001, .001, .001)), (s7 + 20 + (i + j) % 5, (TS - .012, TY - .012, .016))])

# ---------- serpentine pipe ----------
ROWS = 9
LOOP = [Vector((-1.25, 1.0, .45)), Vector((-1.25, 1.0, PZ)), Vector((-1.25, .9, PZ))]
for k in range(ROWS):
    y = .9 - k * .225
    xa, xb = (-1.25, 1.3) if k % 2 == 0 else (1.3, -1.25)
    if k: LOOP.append(Vector((xa, y, PZ)))
    LOOP.append(Vector((xb, y, PZ)))
# last row ends at x = 1.3 (ROWS odd) -> return along the right edge and the back edge
LOOP += [Vector((1.42, -.9, PZ)), Vector((1.42, .97, PZ)), Vector((-1.05, .97, PZ)), Vector((-1.05, .97, .3))]
tube(pipe_m, LOOP, .028)
b3d.key_input(pipe_m, 'Emission Strength', [(0, 0), (s6 + 6, 0), (s6 + 24, 1.4), (e6 - 4, 1.4), (e6 + 8, 0)])

# hot beads on the first part of the loop, cold ones on the rest
cut = len(LOOP) * 6 // 10
HOT, COLD = LOOP[:cut + 1], LOOP[cut:]
FLOW0 = s3 + 10
V = .03
for pts, m, n in ((HOT, hot_m, 70), (COLD, cold_m, 40)):
    fn, tot = path_fn(pts)
    for k in range(n):
        bd = b3d.prim('uv_sphere', [m], radius=.043, segments=10, ring_count=6, location=(0, 0, 0))
        d0 = k * tot / n
        for f in range(0, e7 + 1, 2):
            bd.location = fn(d0 + max(0, f - FLOW0) * V); bd.keyframe_insert('location', frame=f)
        b3d.visible(bd, [(s3, e5 + 1)])

# ---------- manifold (collector) on the back wall ----------
MX, MY = -1.05, 1.0
for z, cap in ((.62, red_m), (.42, blue_m)):
    cyl(brass_m, .04, .62, (MX - .05, MY - .05, z), (0, math.pi / 2, 0), 24, True)
    cyl(cap, .05, .08, (MX - .4, MY - .05, z), (0, math.pi / 2, 0), 24, True)
    for k in range(4):
        x = MX - .25 + k * .14
        cyl(brass_m, .022, .14, (x, MY - .05, z - .09), (0, 0, 0), 16)
        cyl(cap, .03, .05, (x, MY - .05, z + .06), (0, 0, 0), 16)
# feed pipes from the boiler (off screen, up the wall)
cyl(red_m, .035, 1.2, (MX + .3, MY - .05, 1.22), (0, 0, 0), 16)
cyl(blue_m, .035, 1.4, (MX + .42, MY - .05, 1.12), (0, 0, 0), 16)
# decorative stubs of the other loops going into the floor
for k in range(1, 4):
    x = MX - .25 + k * .14
    cyl(pipe_m, .022, .5, (x, MY - .05, .12), (0, 0, 0), 12)
# arrows: hot in, cold out (shot 3)
for nm, a, b, m in (('InA', (MX + .3, MY - .2, 1.2), (MX + .3, MY - .2, .8), hot_m), ('OutA', (MX + .42, MY - .2, .7), (MX + .42, MY - .2, 1.1), cold_m),
                    ('DownA', (-1.25, .82, .4), (-1.25, .82, .05), hot_m)):
    ar = b3d.arrow(nm, a, b, m, .02); b3d.visible(ar, [(s3 + 6, e4)])

# ---------- heat rising from the floor (shots 5) ----------
for i in range(4):
    for j in range(2):
        x = -1.05 + i * .7; y = -.75 + j * .45
        a = b3d.arrow(f'Heat{i}{j}', (x, y, .05), (x, y, .35), heat_m, .016)
        fv = []
        for c in range(12):
            f0 = s5 + 4 + c * 26 + (i * 5 + j * 11) % 20
            if f0 > e5: break
            fv += [(f0, (x, y, .02)), (f0 + 25, (x, y, .45))]
        keys(a, 'location', fv)
        b3d.visible(a, [(s5 + 4, e5)])
floorL = b3d.light('AREA', 'FloorGlow', (0, -.3, .05), 0, (1, .55, .25), 2.4, rot=(180, 0, 0))
for f, v in ((0, 0), (s4 + 20, 0), (s5 + 15, 60), (e6, 60), (s7 + 10, 0)): floorL.data.energy = v; floorL.data.keyframe_insert('energy', frame=f)

# ---------- thermostat on the left wall ----------
TX, TY_, TZ = X0 + .01, .35, 1.0
box('Thermo', case_m, (TX + .02, TY_, TZ), (.03, .16, .22), .01)
box('ThermoDisp', disp_m, (TX + .04, TY_, TZ + .03), (.005, .12, .07))
bpy.ops.object.text_add(location=(TX + .045, TY_, TZ + .03))
txt = bpy.context.active_object; txt.data.body = '24°'; txt.data.align_x = 'CENTER'; txt.data.align_y = 'CENTER'
txt.data.size = .055; txt.rotation_euler = (math.pi / 2, 0, math.pi / 2)
txt.data.materials.append(b3d.mat('Digits', (1, 1, 1), .3, emit=(1, 1, 1), estr=3))
ring_m = b3d.mat('Ring', (1, .85, .3), .2, emit=(1, .8, .2), estr=1.6)
for k in range(3):
    rg = b3d.prim('torus', [ring_m], major_radius=1, minor_radius=.04, major_segments=40, minor_segments=8, location=(TX + .05, TY_, TZ))
    rg.rotation_euler = (0, math.pi / 2, 0)
    fv = []
    for c in range(4):
        f0 = s6 + 8 + k * 9 + c * 28
        if f0 >= e6: break
        fv += [(f0, (.01, .01, .01)), (f0 + 26, (.2, .2, .2))]
    if fv: keys(rg, 'scale', fv)
    b3d.visible(rg, [(s6 + 8, e6)])

# ---------- lights ----------
b3d.light('AREA', 'Key', (1.2, -3, 3.4), 240, (1, .95, .88), 3.5, rot=(50, 0, 25))
b3d.light('AREA', 'Fill', (-3, -2.2, 2.2), 130, (.7, .8, 1), 3, rot=(55, 0, -40))

# ---------- camera ----------
cam, tgt = b3d.camera(30)
WIDE_P, WIDE_T = (.6, -4.3, 2.7), (-.1, .2, .25)
b3d.shot(cam, tgt, s1, e1, WIDE_P, (.5, -4.1, 2.6), WIDE_T, lens=24)
b3d.shot(cam, tgt, s2, e2, (-.2, -2.3, .55), (.4, -2.25, .6), (-.2, -.5, -.1), lens=26)
b3d.shot(cam, tgt, s3, e3, (-.45, -.55, .95), (-.55, -.45, .9), (-1.0, MY, .45), lens=26)
b3d.shot(cam, tgt, s4, e4, (0, -1.9, 2.9), (.3, -1.7, 2.8), (0, -.2, -.05), lens=24)
b3d.shot(cam, tgt, s5, e5, (2.0, -2.6, 1.0), (1.6, -2.75, 1.15), (0, -.3, .25), lens=26)
b3d.shot(cam, tgt, s6, e6, (-.95, -.3, 1.0), (-.9, -.2, .98), (X0, .32, .78), lens=28)
b3d.shot(cam, tgt, s7, e7, (.3, -2.6, 1.6), WIDE_P, (-.1, 0, .1), WIDE_T, lens=24)

b3d.render(OUT, cfg.get('frames'))
