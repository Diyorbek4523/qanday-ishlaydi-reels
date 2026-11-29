"""Elektr hisoblagich: old induction meter (see-through glass, two coils glow, aluminium disk with a mark spins,
counter drums roll; faster in shot 3); new electronic meter goes see-through: current beads run from the
terminals through a copper shunt into a chip, red LED blinks per energy portion; shot 6: fridge, router and a
standby TV still feed slow beads to the meter and the LED blinks slowly; pull back. 7 shots."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import b3d, bpy
from mathutils import Vector

cfg, OUT, S = b3d.args(); N = S[-1]; sc = b3d.setup(N, sky=(.02, .02, .045), preview=cfg.get('preview'))
(s1, e1), (s2, e2), (s3, e3), (s4, e4), (s5, e5), (s6, e6), (s7, e7) = list(zip(S[:-1], S[1:]))
RX = math.pi / 2

def blend(m, a):
    b3d.bsdf(m).inputs['Alpha'].default_value = a
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m

floor_m = b3d.mat('Floor', (.36, .23, .13), .55)
wall_m = b3d.mat('Wall', (.5, .45, .38), .85, bump=.02)
bake_m = b3d.mat('Bakelite', (.05, .05, .06), .35)
glass_m = blend(b3d.mat('Glass', (.8, .9, 1), .05), .12)
alu_m = b3d.mat('Alu', (.85, .87, .9), .2, metal=1)
mark_m = b3d.mat('Mark', (.9, .1, .05), .3, emit=(1, .1, .05), estr=1.5)
copper_m = b3d.mat('Copper', (.85, .45, .25), .3, metal=.9)
fieldU_m = blend(b3d.mat('FieldU', (.3, .6, 1), .3, emit=(.3, .6, 1), estr=0), .18)
fieldI_m = blend(b3d.mat('FieldI', (1, .6, .2), .3, emit=(1, .6, .2), estr=0), .18)
drum_m = b3d.mat('Drum', (.06, .06, .07), .4)
band_m = b3d.mat('Band', (.95, .95, .95), .4, emit=(1, 1, 1), estr=.6)
plast_m = b3d.mat('Plastic', (.85, .86, .88), .4)
lcd_m = b3d.mat('LCD', (.3, .9, .8), .2, emit=(.3, 1, .8), estr=2.5)
led_m = b3d.mat('LED', (1, .05, .02), .2, emit=(1, .05, .02), estr=30)
pcb_m = b3d.mat('PCB', (.05, .4, .15), .5)
chip_m = b3d.mat('Chip', (.03, .03, .03), .3)
curr_m = b3d.mat('Current', (1, .8, .2), .2, emit=(1, .8, .2), estr=6)
wire_m = b3d.mat('Wire', (.1, .1, .1), .5)
fridge_m = b3d.mat('Fridge', (.9, .9, .92), .3)
tv_m = b3d.mat('TV', (.03, .03, .035), .2)
green_m = b3d.mat('Green', (.1, 1, .2), .2, emit=(.1, 1, .2), estr=8)
blue_m = b3d.mat('BlueL', (.2, .5, 1), .2, emit=(.2, .5, 1), estr=6)

def box(name, m, loc, dims, bev=0):
    ob = b3d.prim('cube', [m], size=1, location=loc); ob.scale = dims; ob.name = name
    if bev: ob.modifiers.new('bev', 'BEVEL').width = bev
    return ob

def cyl(m, r, d, loc, rot=(0, 0, 0), v=32):
    ob = b3d.smooth(b3d.prim('cylinder', [m], vertices=v, radius=r, depth=d, location=loc)); ob.rotation_euler = rot; return ob

# ---------- room ----------
b3d.prim('plane', [floor_m], size=12, location=(0, 0, 0))
b3d.prim('plane', [wall_m], size=12, location=(0, .6, 3), rotation=(RX, 0, 0))

# ================= OLD induction meter at x = -0.6 =================
OX, OZ = -.6, 1.15
box('OldBack', bake_m, (OX, .56, OZ), (.38, .08, .56), .02)
box('OldTerm', bake_m, (OX, .44, OZ - .33), (.3, .16, .1), .01)
for k in range(4): cyl(copper_m, .012, .08, (OX - .1 + k * .066, .44, OZ - .42))
box('OldGlass', glass_m, (OX, .41, OZ + .02), (.34, .3, .46), .02)
# coils: voltage above the disk, current below
cyl(copper_m, .045, .1, (OX, .42, OZ + .1)); cyl(bake_m, .02, .2, (OX, .42, OZ + .1))
cyl(copper_m, .05, .06, (OX - .07, .42, OZ - .1)); cyl(copper_m, .05, .06, (OX + .07, .42, OZ - .1))
fu = cyl(fieldU_m, .075, .14, (OX, .42, OZ + .1)); fi = cyl(fieldI_m, .14, .05, (OX, .42, OZ - .1))
b3d.key_input(fieldU_m, 'Emission Strength', [(0, 0), (s2, 0), (s2 + 10, 1.2), (e3, 1.2), (e3 + 6, 0)])
b3d.key_input(fieldI_m, 'Emission Strength', [(0, 0), (s2 + 6, 0), (s2 + 16, .8), (s3, .8), (s3 + 8, 2), (e3, 2), (e3 + 6, 0)])
# disk
dr = b3d.empty('DiskRoot', (OX, .42, OZ))
dk = cyl(alu_m, .15, .008, (0, 0, 0), v=64); dk.parent = dr; dk.location = (0, 0, 0)
mk = box('DiskMark', mark_m, (0, 0, 0), (.05, .02, .012)); mk.parent = dr; mk.location = (0, -.125, 0)
cyl(bake_m, .006, .32, (OX, .42, OZ + .02))  # spindle
# counter drums
drums = []
for i in range(5):
    r = b3d.empty(f'Drum{i}', (OX - .1 + i * .05, .32, OZ + .2))
    d = cyl(drum_m, .022, .042, (0, 0, 0), (0, RX, 0), 20); d.parent = r; d.location = (0, 0, 0)
    for k in range(5):
        a = k * 2 * math.pi / 5
        bd = box('Band', band_m, (0, 0, 0), (.03, .01, .005)); bd.parent = r
        bd.location = (0, .023 * math.sin(a), .023 * math.cos(a)); bd.rotation_euler = (a, 0, 0)
    drums.append(r)

def oldspeed(f):
    if s2 <= f < s3: return .05
    if s3 <= f < s4: return .16
    if s4 <= f < e7: return .02
    return .006
a = 0.; rolls = [0.] * 5
for f in range(0, e7 + 1, 2):
    a += oldspeed(f) * 2; dr.rotation_euler = (0, 0, a); dr.keyframe_insert('rotation_euler', frame=f)
    for i, d in enumerate(drums):
        d.rotation_euler = (a * [0, 0, .003, .03, .3][i], 0, 0); d.keyframe_insert('rotation_euler', frame=f)

# ================= NEW electronic meter at x = +0.6 =================
NX, NZ = .6, 1.15
cover_m = b3d.mat('Cover', (.85, .86, .88), .4)
cov = box('NewCover', cover_m, (NX, .45, NZ), (.3, .2, .44), .03)
b3d.key_input(cover_m, 'Alpha', [(0, 1), (s4 - 1, 1), (s4 + 6, .12), (e5 - 4, .12), (e5 + 3, 1)])
try: cover_m.surface_render_method = 'BLENDED'
except Exception: pass
box('NewBack', plast_m, (NX, .57, NZ), (.32, .04, .46), .01)
box('LCD', lcd_m, (NX - .03, .345, NZ + .11), (.17, .006, .055))
for k in range(5): box('Digit', drum_m, (NX - .1 + k * .035, .341, NZ + .11), (.018, .004, .035))
led = cyl(led_m, .012, .01, (NX + .1, .345, NZ + .11), (RX, 0, 0), 16)
box('Btn', plast_m, (NX + .08, .345, NZ + .02), (.04, .01, .03), .005)
box('NewTerm', bake_m, (NX, .45, NZ - .29), (.26, .18, .08), .01)
# inside (seen through the cover in shots 4-5)
box('PCB', pcb_m, (NX, .48, NZ), (.24, .01, .3))
chip = box('Chip', chip_m, (NX, .47, NZ + .02), (.06, .012, .06))
for k in range(6):
    box('Pin', alu_m, (NX - .025 + k * .01, .47, NZ - .013), (.004, .01, .008))
box('Shunt', copper_m, (NX - .07, .465, NZ - .14), (.03, .02, .1), .004)
# current beads: terminal -> shunt -> chip (shots 4-5), and appliance beads (shot 6)
def path_anim(pts, nb, f0, f1, step, mat, r=.012):
    pts = [Vector(p) for p in pts]
    seg = [(pts[k + 1] - pts[k]).length for k in range(len(pts) - 1)]; TOT = sum(seg)
    def at(d):
        d %= TOT
        for k, s in enumerate(seg):
            if d <= s: return pts[k].lerp(pts[k + 1], d / s)
            d -= s
        return pts[-1]
    for k in range(nb):
        bd = b3d.prim('uv_sphere', [mat], radius=r, segments=10, ring_count=6, location=(0, 0, 0))
        d = k * TOT / nb
        for f in range(f0, f1 + 1, 2):
            d += step; bd.location = at(d); bd.keyframe_insert('location', frame=f)
        b3d.visible(bd, [(f0, f1)])
path_anim([(NX - .07, .46, NZ - .3), (NX - .07, .46, NZ - .09), (NX - .03, .46, NZ - .02), (NX, .46, NZ + .02)],
          14, s4, e5, .012, curr_m)
path_anim([(NX + .07, .46, NZ - .3), (NX + .07, .46, NZ - .05), (NX + .03, .46, NZ + .02)], 8, s4, e5, .008, b3d.mat('Volt', (.3, .6, 1), .2, emit=(.3, .6, 1), estr=6))

# LED blink: fast while shots 4-5 (many appliances), slow in shot 6, slower in 7
on = []
f = s4
while f < e7:
    per = 9 if f < s6 else 34
    on.append((f, f + 3)); f += per
b3d.visible(led, on)
glow = b3d.light('POINT', 'LedGlow', (NX + .1, .3, NZ + .11), 0, (1, .1, .05), .02)
for a0, a1 in on:
    glow.data.energy = 0; glow.data.keyframe_insert('energy', frame=a0 - 1)
    glow.data.energy = 1.2; glow.data.keyframe_insert('energy', frame=a0)
    glow.data.energy = 0; glow.data.keyframe_insert('energy', frame=a1)

# ================= standby appliances (shot 6) =================
box('Fridge', fridge_m, (1.75, .2, .5), (.55, .5, 1.0), .03)
box('FridgeLine', b3d.mat('Gap', (.3, .3, .3), .5), (1.75, -.052, .7), (.54, .005, .01))
cyl(blue_m, .012, .01, (1.95, -.053, .88), (RX, 0, 0), 12)
box('Shelf', b3d.mat('Wood', (.45, .28, .15), .6), (.95, .4, .55), (.5, .3, .04))
box('Router', plast_m, (.85, .4, .6), (.2, .14, .04), .008)
for k in range(4): cyl(green_m, .006, .01, (.79 + k * .03, .329, .6), (RX, 0, 0), 10)
box('TV', tv_m, (1.1, .5, .95), (.5, .04, .3), .01)
tvled = cyl(b3d.mat('TvLed', (1, .1, .05), .2, emit=(1, .1, .05), estr=10), .006, .01, (1.1, .477, .81), (RX, 0, 0), 10)
# wires on the wall up to the meter
for p0, p1 in [((1.5, .58, .9), (NX + .07, .58, NZ - .35)), ((.95, .58, .58), (NX, .58, NZ - .35))]:
    v = Vector(p1) - Vector(p0)
    w = cyl(wire_m, .008, v.length, ((Vector(p0) + Vector(p1)) / 2)[:], v.to_track_quat('Z', 'Y').to_euler())
path_anim([(1.5, .55, .9), (NX + .07, .55, NZ - .35)], 6, s6, e7, .01, curr_m, .014)
path_anim([(.95, .55, .58), (NX, .55, NZ - .35)], 4, s6, e7, .008, curr_m, .014)

b3d.light('AREA', 'Key', (-1.2, -2.4, 2.6), 200, (1, .88, .75), 3, rot=(50, 0, -25))
b3d.light('AREA', 'Fill', (2.2, -1.8, 1.4), 70, (.6, .7, 1), 3, rot=(65, 0, 45))
b3d.light('POINT', 'Front', (0, -.9, 1.3), 14, (1, .9, .8), .2)

# ---------- camera ----------
cam, tgt = b3d.camera(35)
b3d.shot(cam, tgt, s1, e1, (OX + .2, -1.25, 1.3), (OX + .15, -1.1, 1.26), (OX + .1, .4, 1.12), lens=35)
b3d.shot(cam, tgt, s2, e2, (OX + .05, -.75, 1.3), (OX, -.68, 1.25), (OX, .42, 1.12), lens=40)
b3d.shot(cam, tgt, s3, e3, (OX - .3, -.42, 1.42), (OX - .25, -.38, 1.38), (OX, .42, OZ), lens=40)
b3d.shot(cam, tgt, s4, e4, (NX - .05, -.75, 1.3), (NX, -.68, 1.25), (NX, .45, 1.12), lens=40)
b3d.shot(cam, tgt, s5, e5, (NX + .06, -.32, 1.3), (NX + .05, -.27, 1.28), (NX + .03, .4, 1.22), lens=40)
b3d.shot(cam, tgt, s6, e6, (1.0, -2.0, 1.25), (1.05, -1.85, 1.2), (1.05, .35, .8), lens=32)
b3d.shot(cam, tgt, s7, e7, (.3, -2.4, 1.4), (.3, -3.6, 2.0), (.3, .4, .9), lens=35)

b3d.render(OUT, cfg.get('frames'))
