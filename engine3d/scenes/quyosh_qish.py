"""Quyosh paneli qishda: tilted panel on snowy ground; light beads hit the cells and electron beads run down a
wire to a small house whose window glows (brightness = output); shot 3 a thermometer drops and the flow gets a
bit faster (cold = higher voltage); shots 4-5 from behind the panel: a low winter sun runs a short arc, then
clouds cover it and only a few scattered beads arrive; shot 6 snow falls and covers the panel, flow stops;
pull back. 7 shots."""
import math, os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import b3d, bpy
from mathutils import Vector, Matrix

cfg, OUT, S = b3d.args(); N = S[-1]; sc = b3d.setup(N, sky=(.22, .28, .4), preview=cfg.get('preview'))
(s1, e1), (s2, e2), (s3, e3), (s4, e4), (s5, e5), (s6, e6), (s7, e7) = list(zip(S[:-1], S[1:]))
random.seed(7)

def blend(m, a):
    b3d.bsdf(m).inputs['Alpha'].default_value = a
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m

snow_m = b3d.mat('Snow', (.88, .9, .95), .7, bump=.03)
cell_m = b3d.mat('Cell', (.04, .08, .25), .15, metal=.4)
back_m = b3d.mat('Backsheet', (.85, .86, .9), .5)
frame_m = b3d.mat('Frame', (.7, .72, .75), .3, metal=.9)
leg_m = b3d.mat('Leg', (.3, .3, .32), .5, metal=.6)
photon_m = b3d.mat('Photon', (1, .85, .3), .2, emit=(1, .85, .3), estr=2.5)
elec_m = b3d.mat('Electron', (.3, .7, 1), .2, emit=(.3, .7, 1), estr=2.5)
wire_m = b3d.mat('Wire', (.08, .08, .08), .5)
house_m = b3d.mat('House', (.55, .35, .25), .7)
roof_m = b3d.mat('Roof', (.3, .15, .12), .6)
win_m = b3d.mat('Window', (1, .8, .4), .3, emit=(1, .75, .35), estr=0)
sun_m = b3d.mat('Sun', (1, .9, .6), .2, emit=(1, .85, .5), estr=25)
cloud_m = b3d.mat('Cloud', (.6, .62, .68), .9)
glass_m = blend(b3d.mat('Glass', (.85, .92, 1), .05), .2)
therm_m = b3d.mat('Therm', (.9, .15, .1), .3, emit=(.9, .15, .1), estr=2)

def box(name, m, loc, dims, bev=0):
    ob = b3d.prim('cube', [m], size=1, location=loc); ob.scale = dims; ob.name = name
    if bev: ob.modifiers.new('bev', 'BEVEL').width = bev
    return ob

def cyl(m, r, d, loc, rot=(0, 0, 0), v=32):
    ob = b3d.smooth(b3d.prim('cylinder', [m], vertices=v, radius=r, depth=d, location=loc)); ob.rotation_euler = rot; return ob

def keys(ob, attr, fv):
    for f, v in fv: setattr(ob, attr, v); ob.keyframe_insert(attr, frame=f)

# ---------- ground ----------
b3d.prim('plane', [snow_m], size=40, location=(0, 0, 0))

# ---------- panel (root tilted 35 deg, faces -Y and up) ----------
TILT = math.radians(35); PC = Vector((0, 0, 1.0))
R = Matrix.Rotation(TILT, 4, 'X')
def W(lx, ly, lz=0): return PC + (R @ Vector((lx, ly, lz)))
root = b3d.empty('PanelRoot', PC[:]); root.rotation_euler = (TILT, 0, 0)
def child(ob, lx, ly, lz):
    ob.parent = root; ob.location = (lx, ly, lz); return ob
child(box('Back', back_m, (0, 0, 0), (1.62, 1.02, .03)), 0, 0, 0)
for x in (-.82, .82): child(box('FrX', frame_m, (0, 0, 0), (.03, 1.06, .06)), x, 0, .01)
for y in (-.52, .52): child(box('FrY', frame_m, (0, 0, 0), (1.66, .03, .06)), 0, y, .01)
for i in range(6):
    for j in range(4):
        child(box('Cell', cell_m, (0, 0, 0), (.25, .23, .01)), -.66 + i * .264, -.375 + j * .25, .02)
# legs
for x in (-.65, .65):
    for ly in (-.45, .45):
        p = W(x, ly, -.02); cyl(leg_m, .02, p.z, (p.x, p.y, p.z / 2))
# snow cover (shot 6)
snowc = child(box('SnowCover', snow_m, (0, 0, 0), (1.66, 1.06, .07), .02), 0, 0, .06)
b3d.visible(snowc, [(s6 + 30, e7 + 1)])
keys(snowc, 'scale', [(s6 + 30, (1.66, 1.06, .005)), (s6 + 60, (1.66, 1.06, .07))])

# ---------- house + wire ----------
HX, HY = 1.5, .7
box('House', house_m, (HX, HY, .35), (.7, .6, .7), .01)
roof = b3d.prim('cylinder', [roof_m], vertices=3, radius=.45, depth=.72, location=(HX, HY, .82))
roof.rotation_euler = (0, math.pi / 2, math.pi / 2); roof.scale = (1, .9, 1)
win = box('Win', win_m, (HX - .1, HY - .305, .4), (.22, .01, .2))
b3d.light('POINT', 'WinGlow', (HX - .1, HY - .5, .45), 0, (1, .75, .4), .1)
glow = bpy.data.objects['WinGlow'] if 'WinGlow' in bpy.data.objects else None
jb = W(.6, -.5, -.05)
wire_pts = [jb, Vector((jb.x, jb.y, .03)), Vector((HX - .25, HY - .32, .03)), Vector((HX - .25, HY - .32, .25))]
for a, b in zip(wire_pts[:-1], wire_pts[1:]):
    v = b - a; cyl(wire_m, .012, v.length, ((a + b) / 2)[:], v.to_track_quat('Z', 'Y').to_euler(), 12)
box('JBox', leg_m, jb[:], (.1, .06, .08), .01)

# output level per frame (electron speed + window glow)
def out(f):
    if f < s3: return .6
    if f < s4: return .8   # cold: a bit higher
    if f < s5: return .45  # short low sun
    if f < s6: return .15  # clouds
    if f < s6 + 45: return .1
    return 0.
seg = [(wire_pts[k + 1] - wire_pts[k]).length for k in range(len(wire_pts) - 1)]; TOT = sum(seg)
def at(d):
    d %= TOT
    for k, s in enumerate(seg):
        if d <= s: return wire_pts[k].lerp(wire_pts[k + 1], d / s)
        d -= s
    return wire_pts[-1]
for k in range(14):
    bd = b3d.prim('uv_sphere', [elec_m], radius=.022, segments=10, ring_count=6, location=(0, 0, 0))
    d = k * TOT / 14
    for f in range(0, e7 + 1, 2):
        d += .05 * out(f); bd.location = at(d); bd.keyframe_insert('location', frame=f)
    b3d.visible(bd, [(0, s6 + 50)])
b3d.key_input(win_m, 'Emission Strength', [(f, 6 * out(f)) for f in (0, s3, s3 + 8, s4, s4 + 8, s5, s5 + 10, s6 + 30, s6 + 50)])

# ---------- sun: low winter arc ----------
SUNC = Vector((-2.5, -9, 0))
def sunpos(u): return Vector((-6 + 12 * u, -9, .6 + 3.2 * math.sin(math.pi * u)))
sun = b3d.smooth(b3d.prim('uv_sphere', [sun_m], radius=.45, segments=24, ring_count=12, location=sunpos(.35)[:]))
sunL = b3d.light('SUN', 'SunL', (0, 0, 5), 3.5, (1, .92, .8), .02)
def aim(u):
    d = PC - sunpos(u); return d.to_track_quat('-Z', 'Y').to_euler()
for f in range(0, e7 + 1, 4):
    if f < s4: u = .35
    elif f < s5: u = .1 + .8 * (f - s4) / max(1, e4 - s4)
    else: u = .55
    sun.location = sunpos(u); sun.keyframe_insert('location', frame=f)
    sunL.rotation_euler = aim(u); sunL.keyframe_insert('rotation_euler', frame=f)
sunL.data.energy = 3.5; sunL.data.keyframe_insert('energy', frame=s5)
sunL.data.energy = .8; sunL.data.keyframe_insert('energy', frame=s5 + 15)
b3d.key_input(sun_m, 'Emission Strength', [(s5, 25), (s5 + 15, 4)])

# clouds roll in front of the sun in shot 5 and stay
cl = b3d.empty('Clouds', (0, 0, 0))
for k in range(9):
    c = b3d.smooth(b3d.prim('uv_sphere', [cloud_m], radius=random.uniform(.6, 1.1), segments=16, ring_count=8, location=(0, 0, 0)))
    c.parent = cl; c.location = (random.uniform(-1.6, 1.6), random.uniform(-.3, .3), random.uniform(-.3, .4)); c.scale = (1.4, 1, .7)
up = sunpos(.55) + (PC - sunpos(.55)) * .25
keys(cl, 'location', [(0, (up.x - 9, up.y, up.z)), (s5, (up.x - 6, up.y, up.z)), (s5 + 30, (up.x, up.y, up.z)), (e7, (up.x + .5, up.y, up.z))])

# ---------- light beads (photons) to the cells ----------
def photons(n, f0, f1, spread, u, speed):
    for k in range(n):
        tgt = W(random.uniform(-.7, .7), random.uniform(-.45, .45), .03)
        src = sunpos(u) if spread == 0 else tgt + Vector((random.uniform(-2, 2), random.uniform(-3, -1.5), random.uniform(1.5, 3)))
        dirv = (tgt - src).normalized(); L = 2.6
        bd = b3d.prim('uv_sphere', [photon_m], radius=.018, segments=8, ring_count=6, location=(0, 0, 0))
        ph = random.random()
        for f in range(f0, f1 + 1, 2):
            t = ((f - f0) * speed / L + ph) % 1.0
            bd.location = tgt - dirv * L * (1 - t); bd.keyframe_insert('location', frame=f)
        b3d.visible(bd, [(f0, f1)])
photons(26, 0, s4, 0, .35, .06)
photons(14, s4, s5, 0, .5, .05)
photons(5, s5 + 10, s6 + 30, 1, .55, .04)

# ---------- thermometer (shot 3) ----------
TP = Vector((.95, -.45, 0))
cyl(leg_m, .015, .55, (TP.x, TP.y, .27))
cyl(glass_m, .03, .4, (TP.x, TP.y + .0, .75))
bulb = b3d.smooth(b3d.prim('uv_sphere', [therm_m], radius=.04, segments=16, ring_count=8, location=(TP.x, TP.y, .54)))
liq = b3d.empty('LiqRoot', (TP.x, TP.y, .56))
lq = cyl(therm_m, .014, 1, (0, 0, 0)); lq.parent = liq; lq.location = (0, 0, .5)
keys(liq, 'scale', [(0, (1, 1, .3)), (s3, (1, 1, .3)), (s3 + 40, (1, 1, .05)), (e7, (1, 1, .05))])

# ---------- falling snow (shot 6) ----------
for k in range(60):
    fl = b3d.prim('uv_sphere', [snow_m], radius=.012, segments=6, ring_count=4, location=(0, 0, 0))
    x0, y0 = random.uniform(-1.2, 1.4), random.uniform(-1.6, .6); t0 = s6 + random.randint(0, 50)
    keys(fl, 'location', [(t0, (x0, y0, 2.4)), (t0 + 70, (x0 + .2, y0, .9))])
    b3d.visible(fl, [(t0, t0 + 70)])

b3d.light('AREA', 'Fill', (2.2, -2.5, 2.0), 90, (.7, .8, 1), 3, rot=(55, 0, 40))

# ---------- camera ----------
cam, tgt = b3d.camera(35)
b3d.shot(cam, tgt, s1, e1, (1.3, -2.7, 1.3), (1.15, -2.5, 1.28), (.1, 0, .95), lens=35)
b3d.shot(cam, tgt, s2, e2, (.35, -1.15, 1.45), (.3, -1.05, 1.42), (.1, -.05, 1.0), lens=40)
b3d.shot(cam, tgt, s3, e3, (1.5, -1.4, 1.0), (1.45, -1.3, 1.0), (.75, -.25, .78), lens=38)
b3d.shot(cam, tgt, s4, e4, (.6, 2.4, 2.1), (.4, 2.3, 2.1), (-1.0, -9, 1.9), lens=24)
b3d.shot(cam, tgt, s5, e5, (.4, 2.3, 2.1), (.3, 2.2, 2.15), (.2, -9, 2.4), lens=24)
b3d.shot(cam, tgt, s6, e6, (.7, -1.8, 1.7), (.6, -1.65, 1.65), (0, 0, 1.0), lens=35)
b3d.shot(cam, tgt, s7, e7, (1.4, -3.0, 1.5), (1.8, -4.6, 2.3), (.4, 0, .8), lens=35)

b3d.render(OUT, cfg.get('frames'))
