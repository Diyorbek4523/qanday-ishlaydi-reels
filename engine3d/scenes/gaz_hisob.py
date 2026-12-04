"""Gaz hisoblagich (membranali): yellow meter box on a wall, goes see-through; two chambers, each split by a soft
membrane that swings left-right while orange gas fills one side and empties the other; slide valves on top switch
sides; crank turns the counter drums (last one red); with everything off the red drum creeping = leak; pull back. 7 shots."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import b3d, bpy
from mathutils import Vector

cfg, OUT, S = b3d.args(); N = S[-1]; sc = b3d.setup(N, sky=(.02, .02, .045), preview=cfg.get('preview'))
(s1, e1), (s2, e2), (s3, e3), (s4, e4), (s5, e5), (s6, e6), (s7, e7) = list(zip(S[:-1], S[1:]))

def blend(m, a):
    b3d.bsdf(m).inputs['Alpha'].default_value = a
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m

floor_m = b3d.mat('Tile', (.3, .2, .12), .55)
wall_m = b3d.mat('Wall', (.28, .33, .4), .85, bump=.02)
body_m = b3d.mat('Body', (.95, .72, .12), .35, metal=.3)
pipe_m = b3d.mat('Pipe', (.95, .8, .1), .35, metal=.4)
steel_m = b3d.mat('Steel', (.55, .57, .6), .3, metal=.8)
cham_m = blend(b3d.mat('Chamber', (.8, .9, 1), .1), .18)
memb_m = b3d.mat('Membrane', (.15, .45, 1), .5, emit=(.1, .4, 1), estr=2)
gas_m = blend(b3d.mat('Gas', (1, .35, .05), .3, emit=(1, .3, .03), estr=1.6), .7)
gasb_m = b3d.mat('GasBead', (1, .6, .15), .3, emit=(1, .55, .1), estr=4)
valve_m = b3d.mat('Valve', (.15, .7, .35), .4)
face_m = b3d.mat('Face', (.92, .92, .9), .4)
drum_m = b3d.mat('Drum', (.06, .06, .07), .4)
red_m = b3d.mat('RedDrum', (.8, .05, .04), .4)
band_m = b3d.mat('Band', (.95, .95, .95), .4, emit=(1, 1, 1), estr=.6)
glow_m = b3d.mat('Glow', (1, .85, .3), .3, emit=(1, .8, .2), estr=3)

def box(name, m, loc, dims, bev=0):
    ob = b3d.prim('cube', [m], size=1, location=loc); ob.scale = dims; ob.name = name
    if bev: ob.modifiers.new('bev', 'BEVEL').width = bev
    return ob

def cyl(m, r, d, loc, rot=(0, 0, 0), v=32):
    ob = b3d.smooth(b3d.prim('cylinder', [m], vertices=v, radius=r, depth=d, location=loc)); ob.rotation_euler = rot; return ob

# ---------- room ----------
b3d.prim('plane', [floor_m], size=10, location=(0, 0, 0))
b3d.prim('plane', [wall_m], size=10, location=(0, .32, 3), rotation=(math.radians(90), 0, 0))

# ---------- meter body: x -.42..42, y -.2..2, z .25..1.0 ----------
body = box('Body', body_m, (0, 0, .62), (.84, .4, .74), .03)
b3d.key_input(body_m, 'Alpha', [(0, 1), (s2 - 1, 1), (s2 + 6, .12), (e5 - 4, .12), (e5 + 3, 1)])
try: body_m.surface_render_method = 'BLENDED'
except Exception: pass
box('TopPlate', steel_m, (0, 0, .84), (.78, .34, .015))
for x in (-.3, .3): box('Bracket', steel_m, (x, .26, .3), (.06, .12, .5), .01)

# pipes: inlet left, outlet right, up then into the wall
RX = math.pi / 2
for x in (-.28, .28):
    cyl(pipe_m, .045, .5, (x, 0, 1.24))
    cyl(steel_m, .06, .05, (x, 0, 1.02), v=6)  # union nut
    cyl(pipe_m, .045, .3, (x, .15, 1.49), (RX, 0, 0))
cyl(steel_m, .055, .09, (-.28, 0, 1.33), v=24)  # tap
box('TapLever', b3d.mat('Lever', (.9, .15, .1), .4), (-.28, -.08, 1.33), (.03, .14, .025), .008)

# ---------- two chambers with membranes ----------
def phase(f):  # cycle angle; one cycle = a fixed gas volume
    a = 0.
    for g in range(0, f, 1):
        if s1 <= g < s2: a += .05
        elif s2 <= g < s6: a += .11
        else: a += .012
    return a
PH = [phase(f) for f in range(0, e7 + 2)]

CH = []
for i, cx in enumerate((-.2, .2)):
    box(f'Cham{i}', cham_m, (cx, 0, .52), (.34, .3, .42))
    m = box(f'Memb{i}', memb_m, (cx, 0, .52), (.04, .29, .41), .008)
    gl = box(f'GasL{i}', gas_m, (cx, 0, .52), (.1, .28, .4))
    gr = box(f'GasR{i}', gas_m, (cx, 0, .52), (.1, .28, .4))
    CH.append((cx, m, gl, gr))
    for o in (gl, gr): b3d.visible(o, [(s2, e5)])
for f in range(0, e7 + 1, 2):
    for i, (cx, m, gl, gr) in enumerate(CH):
        s = math.sin(PH[f] + i * math.pi / 2)
        mx = cx + .12 * s
        m.location = (mx, 0, .52); m.keyframe_insert('location', frame=f)
        L, R = cx - .165, cx + .165
        # the side that is filling glows stronger: just show both volumes, sized to the membrane
        gl.location = ((L + mx) / 2, 0, .52); gl.scale = (max(mx - L - .015, .01), .28, .4)
        gr.location = ((mx + R) / 2, 0, .52); gr.scale = (max(R - mx - .015, .01), .28, .4)
        for o in (gl, gr): o.keyframe_insert('location', frame=f); o.keyframe_insert('scale', frame=f)

# ---------- slide valves on the top plate ----------
VALVES = []
for i, cx in enumerate((-.2, .2)):
    box(f'Seat{i}', steel_m, (cx, 0, .86), (.2, .14, .02))
    v = box(f'Valve{i}', valve_m, (cx, 0, .885), (.09, .12, .03), .006)
    VALVES.append((cx, v, i))
for f in range(0, e7 + 1, 2):
    for cx, v, i in VALVES:
        v.location = (cx + .05 * math.cos(PH[f] + i * math.pi / 2), 0, .885); v.keyframe_insert('location', frame=f)

# ---------- crank: vertical shaft with an arm and pin ----------
cyl(steel_m, .012, .12, (0, .05, .92), v=12)
crank = b3d.empty('Crank', (0, .05, .97))
arm = box('CrankArm', steel_m, (0, 0, 0), (.1, .025, .015)); arm.parent = crank; arm.location = (.05, 0, 0)
pin = cyl(glow_m, .012, .04, (0, 0, 0), v=12); pin.parent = crank; pin.location = (.1, 0, .015)
for f in range(0, e7 + 1, 2):
    crank.rotation_euler = (0, 0, PH[f]); crank.keyframe_insert('rotation_euler', frame=f)

# ---------- counter on the front face: 8 drums, last one red ----------
CNT = [box('CounterFace', face_m, (0, -.205, .72), (.5, .01, .14), .01), box('Window', drum_m, (0, -.21, .72), (.44, .01, .08))]
DR = []
for i in range(8):
    r = b3d.empty(f'Drum{i}', (-.19 + i * .054, -.215, .72))
    d = cyl(red_m if i >= 5 else drum_m, .034, .046, (0, 0, 0), (0, RX, 0), 20); d.parent = r; d.location = (0, 0, 0)
    for k in range(5):
        a = k * 2 * math.pi / 5
        bd = box('Band', band_m, (0, 0, 0), (.03, .012, .006)); bd.parent = r
        bd.location = (0, .035 * math.sin(a), .035 * math.cos(a)); bd.rotation_euler = (a, 0, 0)
    DR.append(r)
for o in CNT + DR: b3d.visible(o, [(0, s2), (e4, e7 + 1)])
for i, r in enumerate(DR):
    mul = [0, 0, 0, 0, .002, .02, .2, 1.0][i] * .5
    for f in range(0, e7 + 1, 2):
        r.rotation_euler = (PH[f] * mul, 0, 0); r.keyframe_insert('rotation_euler', frame=f)

# ---------- gas beads: down the inlet pipe, up the outlet pipe ----------
def beads(path, n, rng, speed=.03, seed=0):
    pts = [Vector(p) for p in path]
    seg = [(pts[k + 1] - pts[k]).length for k in range(len(pts) - 1)]; tot = sum(seg)
    def at(d):
        d %= tot
        for k, s in enumerate(seg):
            if d <= s: return pts[k].lerp(pts[k + 1], d / s)
            d -= s
        return pts[-1]
    for k in range(n):
        bd = b3d.prim('uv_sphere', [gasb_m], radius=.018, segments=10, ring_count=6, location=(0, 0, 0))
        d = k * tot / n
        for f in range(rng[0], rng[1] + 1, 2):
            d += speed; bd.location = at(d); bd.keyframe_insert('location', frame=f)
        b3d.visible(bd, [rng])
beads([(-.28, .3, 1.49), (-.28, 0, 1.49), (-.28, 0, .9), (-.2, 0, .75)], 12, (s2, s6))
beads([(.2, 0, .75), (.28, 0, .9), (.28, 0, 1.49), (.28, .3, 1.49)], 12, (s2, s6))

# shot 6: everything off, but a leak somewhere -> tiny puffs at the outlet nut
for t0 in range(s6 + 4, e7, 14):
    p = b3d.smooth(b3d.prim('uv_sphere', [gas_m], radius=.02, segments=12, ring_count=8, location=(.33, -.04, 1.03)))
    p.scale = (.3, .3, .3); p.keyframe_insert('scale', frame=t0)
    p.location = (.33, -.04, 1.03); p.keyframe_insert('location', frame=t0)
    p.scale = (1.6, 1.6, 1.6); p.keyframe_insert('scale', frame=t0 + 12)
    p.location = (.4, -.1, 1.1); p.keyframe_insert('location', frame=t0 + 12)
    b3d.visible(p, [(t0, t0 + 12)])

b3d.light('AREA', 'Key', (-1.2, -2.2, 2.4), 170, (1, .88, .75), 3, rot=(50, 0, -25))
b3d.light('AREA', 'Fill', (2.0, -1.8, 1.4), 60, (.6, .7, 1), 3, rot=(65, 0, 45))
b3d.light('POINT', 'Inside', (0, -.8, .9), 14, (1, .9, .8), .2)

# ---------- camera ----------
cam, tgt = b3d.camera(35)
b3d.shot(cam, tgt, s1, e1, (.3, -2.6, 1.3), (.25, -2.35, 1.25), (0, 0, .8), lens=35)
b3d.shot(cam, tgt, s2, e2, (0, -1.5, .85), (0, -1.35, .8), (0, 0, .55), lens=36)
b3d.shot(cam, tgt, s3, e3, (-.7, -1.0, .7), (-.62, -.92, .68), (-.18, 0, .52), lens=38)
b3d.shot(cam, tgt, s4, e4, (.15, -.85, 1.45), (.1, -.75, 1.38), (0, 0, .86), lens=38)
b3d.shot(cam, tgt, s5, e5, (.35, -.95, 1.1), (.3, -.85, 1.05), (0, -.05, .78), lens=38)
b3d.shot(cam, tgt, s6, e6, (.45, -.75, .95), (.4, -.65, .9), (.15, -.2, .8), lens=40)
b3d.shot(cam, tgt, s7, e7, (.25, -2.0, 1.2), (.3, -3.2, 1.6), (0, 0, .75), lens=35)

b3d.render(OUT, cfg.get('frames'))
