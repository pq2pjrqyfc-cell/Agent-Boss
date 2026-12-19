# Gnist: procedural babydrage -> voldsom drage. Brug: python byg_gnist.py [sti til frames-mappe] [navn1 navn2 ...]
import bpy, math, sys, os, colorsys
from math import sin, cos, pi
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sandkasse/sb-vaesen/frames'
ONLY = sys.argv[2:]
RES = int(os.environ.get('RES', 320)); SAMPLES = int(os.environ.get('SAMPLES', 24))
os.makedirs(OUT, exist_ok=True)

def lin(c):  # sRGB 0-255 -> lineaer
    f = lambda v: (v/255/12.92) if v/255 <= .04045 else ((v/255+.055)/1.055)**2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1)
def mix(a, b, t): return tuple(a[i]+(b[i]-a[i])*t for i in range(len(a)))
def ss(x): x = max(0, min(1, x)); return x*x*(3-2*x)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
mats = {}
def mat(name, rough=.45):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    mats[name] = b; return m
def setm(name, col, emit=None, es=0):
    b = mats[name]; b.inputs['Base Color'].default_value = col
    b.inputs['Emission Color'].default_value = emit or col; b.inputs['Emission Strength'].default_value = es

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
def sph(name, m, loc=(0,0,0), sc_=(1,1,1), parent=None, r=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=r, location=loc)
    o = bpy.context.object; o.name = name; o.scale = sc_; o.data.materials.append(m); smooth(o)
    o.parent = parent; return o
def cone(name, m, r=.15, d=.5, parent=None):
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=r, depth=d, location=(0,0,0))
    o = bpy.context.object; o.name = name
    # spids i origo, kegle op langs +z
    for v in o.data.vertices: v.co.z += d/2
    o.data.materials.append(m); smooth(o); o.parent = parent; return o
def empty(name, loc=(0,0,0), parent=None):
    o = bpy.data.objects.new(name, None); sc.collection.objects.link(o); o.location = loc; o.parent = parent; return o

# ---- materialer
M = {k: mat(k, r) for k, r in dict(body=.5, belly=.55, wing=.5, horn=.4, eyew=.15, pupil=.1, hl=.1, cheek=.6,
      mouth=.5, tongue=.5, teeth=.3, brow=.5, flame=.5, smoke=1, ember=.5).items()}
setm('hl', (1,1,1,1), (1,1,1,1), 1)
setm('teeth', lin((245,235,215)))
for n in ('flame', 'ember'): setm(n, lin((255,70,10)), lin((255,70,10)), 6)
setm('smoke', lin((70,55,55)))
setm('tongue', lin((255,140,150)))

root = empty('root')
body = sph('body', M['body'], (0, .12, .3), (.78, .66, .72), root)
belly = sph('belly', M['belly'], (0, -.1, .22), (.55, .45, .55), root)
foot = [sph('foot%d' % i, M['belly'], (s*.4, -.28, -.2), (.3, .4, .2), root) for i, s in enumerate((-1, 1))]
head = empty('head', (0, -.05, 1.3), root)
sph('skull', M['body'], (0, 0, 0), (1, 1, .93), head)
snout = sph('snout', M['belly'], (0, -.7, -.3), (.001, .001, .001), head)
eyes = []
for i, s in enumerate((-1, 1)):
    e = empty('eye%d' % i, (s*.4, -.84, .12), head)
    w = sph('eyew', M['eyew'], (0, 0, 0), (.3, .17, .33), e)
    p = sph('pupil', M['pupil'], (0, -.1, -.02), (.2, .1, .24), e)
    h1 = sph('hl1', M['hl'], (s*.05+.05, -.19, .1), (.07, .04, .07), e)
    h2 = sph('hl2', M['hl'], (s*.05-.07, -.19, -.08), (.035, .02, .035), e)
    br = bpy.ops.mesh.primitive_cube_add(size=1); br = bpy.context.object; br.data.materials.append(M['brow'])
    br.location = (s*.4, -.8, .5); br.parent = head
    ch = sph('cheek', M['cheek'], (s*.62, -.66, -.12), (.2, .08, .13), head)
    eyes.append(dict(e=e, p=p, w=w, hl=(h1, h2), br=br, ch=ch, s=s))
# mund
cv = bpy.data.curves.new('smile', 'CURVE'); cv.dimensions = '3D'; cv.bevel_depth = .028; cv.bevel_resolution = 3; cv.use_fill_caps = True
sp = cv.splines.new('POLY'); sp.points.add(8)
for i, pt in enumerate(sp.points):
    x = -.2 + .4*i/8; z = -.4 - .07*(1-(x/.2)**2)*-1 + .0  # let u-formet smil
    z = -.37 - .08*(1-(x/.2)**2)
    y = -math.sqrt(max(.01, 1-x*x-z*z*.93)) - .01
    pt.co = (x, y, z, 1)
smile = bpy.data.objects.new('smile', cv); sc.collection.objects.link(smile); smile.parent = head; cv.materials.append(M['brow'])
mouth = sph('mouth', M['mouth'], (0, -.84, -.4), (.3, .14, .1), head)
tongue = sph('tongue', M['tongue'], (0, -.9, -.5), (.16, .08, .07), head)
tu = [cone('tu%d' % i, M['teeth'], .06, .2, head) for i in range(6)]
tl = [cone('tl%d' % i, M['teeth'], .05, .17, head) for i in range(5)]
horns = [cone('horn%d' % i, M['horn'], .17, .8, head) for i in range(2)]
crest = [cone('crest%d' % i, M['horn'], .11, .4, head) for i in range(3)]
# vinger
wings = []
for i, s in enumerate((-1, 1)):
    piv = empty('wp%d' % i, (s*.5, .35, .3), root)
    wm = sph('wing', M['wing'], (s*.55, 0, .05), (.62, .05, .3), piv)
    tip = cone('wtip', M['horn'], .06, .3, piv)
    wings.append(dict(piv=piv, wm=wm, tip=tip, s=s))
tailv = [sph('tail%d' % i, M['body'], (0, 0, 0), (1, 1, 1), root) for i in range(6)]
tailtip = cone('tailtip', M['horn'], .18, .5, root)
# ild og roeg
fl = [cone('flame%d' % i, M['flame'], .16, .75, root) for i in range(8)]
sm = [sph('smoke%d' % i, M['smoke'], r=.3, parent=root) for i in range(6)]
em = [sph('ember%d' % i, M['ember'], r=.05, parent=root) for i in range(7)]

# ---- lys, kamera
def area(name, loc, energy, size, col=(1,1,1)):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.size = size; d.color = col
    o = bpy.data.objects.new(name, d); sc.collection.objects.link(o); o.location = loc
    t = o.constraints.new('TRACK_TO'); t.target = tgt; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'; return d
tgt = empty('tgt', (0, 0, 1.55))
key = area('key', (-3.5, -5, 5.5), 600, 6, (1, .96, .92))
fill = area('fill', (4.5, -4, 2), 250, 6, (.85, .92, 1))
rim = area('rim', (0, 5, 3.5), 300, 5, (1, 1, 1))
cam = bpy.data.cameras.new('cam'); cam.lens = 95; cam.sensor_width = 36
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); co.location = (0, -14, 3.4)
t = co.constraints.new('TRACK_TO'); t.target = tgt; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
sc.camera = co
w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.8, .85, .9, 1); bg.inputs[1].default_value = .55
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = RES
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'; sc.render.use_persistent_data = False

C_CUTE = dict(body=lin((150,232,200)), belly=lin((255,214,180)), wing=lin((255,196,160)), horn=lin((255,200,170)),
              mouth=lin((120,40,55)), brow=lin((70,40,60)), eyew=lin((255,255,255)), pupil=lin((55,35,60)), cheek=lin((255,150,165)))
C_FIERCE = dict(body=lin((52,10,14)), belly=lin((120,24,18)), wing=lin((92,12,16)), horn=lin((26,20,20)),
              mouth=lin((25,0,0)), brow=lin((14,2,4)), eyew=lin((255,175,40)), pupil=lin((20,4,0)), cheek=lin((52,10,14)))

def pose(t=0, breathe=1, blink=1, flap=0, hop=0, squash=0, mouth=0, tail=0, tilt=0, fire=0, ph=0, shake=0, scl=None, happy=0, wingup=0):
    s = scl if scl else 1 + .22*t
    for k, c in C_CUTE.items():
        setm(k, mix(c, C_FIERCE[k], t), (mix(c, C_FIERCE[k], t) if k != 'eyew' else None) if False else None, 0)
    setm('eyew', mix(C_CUTE['eyew'], C_FIERCE['eyew'], t), lin((255,150,20)), 5*t)
    setm('mouth', mix(C_CUTE['mouth'], C_FIERCE['mouth'], t), lin((255,40,0)), 1.2*t*mouth)
    setm('cheek', mix(C_CUTE['cheek'], C_FIERCE['cheek'], t))
    rim.color = mix((1,1,1,1), (1,.25,.1,1), t)[:3]; rim.energy = 300 + 900*t
    key.energy = 600 - 150*t
    sq = 1 - .12*squash
    root.scale = (s/sq**.5, s/sq**.5, s*sq*breathe)
    root.location = (shake, 0, .35*(s-1)*0 + .35*(s-1) + hop)
    root.rotation_euler = (0, 0, 0)
    head.rotation_euler = (0, tilt, 0)
    head.location = (0, -.05, 1.3 + .02*(breathe-1)*10)
    ob = blink * (1 - .3*t) * (1 - .45*happy)
    for E in eyes:
        s_ = E['s']
        E['e'].scale = (1 + .1*t, 1, max(.06, ob) * (1 + .1*t))
        E['p'].scale = ((.2*(1 - .75*t)), .1, .24)
        for h in E['hl']: h.scale = tuple(v*(1 - t) + .0001 for v in (1,1,1)) if False else (h.scale[0], h.scale[1], h.scale[2])
        E['hl'][0].hide_render = E['hl'][1].hide_render = t > .6
        b = E['br']; b.scale = (.34*t + .001, .07*t + .001, .09*t + .001); b.rotation_euler = (0, s_*(-1)*-.5*t*-1 if False else (.5*t if s_ < 0 else -.5*t), 0)
        b.location = (s_*.4, -.8, .46 - .05*t)
        E['ch'].scale = (.2*(1-t)+.001, .08, .13*(1-t)+.001)
    # mund: lukket smil, aaben (glad) eller bred bruller (vred)
    op = mouth
    smile.hide_render = op > .15 or t > .3
    mw = .22 + .3*t; mh = .02 + .26*op
    mouth_o = bpy.data.objects['mouth']
    mouth_o.scale = (mw, .14, mh if op > .05 else .001)
    mz = -.38 - .02*t
    mouth_o.location = (0, -.82 - .02*t, mz)
    tongue.scale = ((.17 + .1*t)*(1 - t) + .001, .08, (.07)*op*(1 - t) + .001)
    tongue.location = (0, -.88, mz - mh*.45)
    for i, o in enumerate(tu):
        x = -mw*.8 + 1.6*mw*i/5
        o.location = (x, -.93, mz + mh*.7); o.rotation_euler = (pi, 0, 0)
        o.scale = (t*op + .0001, t*op + .0001, t*op*(1.25 if i % 5 in (1, 4) else .9) + .0001)
    for i, o in enumerate(tl):
        x = -mw*.65 + 1.3*mw*i/4
        o.location = (x, -.93, mz - mh*.7)
        o.scale = (t*op + .0001, t*op + .0001, t*op*.8 + .0001)
    for i, o in enumerate(horns):
        sg = -1 if i == 0 else 1
        hs = .28 + .72*t
        o.scale = (hs, hs, hs); o.location = (sg*.5, 0, .8)
        o.rotation_euler = (-.35*t, sg*(.35 + .35*t), 0)
    for i, o in enumerate(crest):
        cs = t*.8*(1 - .25*abs(i-1))
        o.scale = (cs+.0001,)*3; o.location = (0, .35 + .25*i, .78 - .08*i - .2*i); o.rotation_euler = (-.55 - .25*i, 0, 0)
    pass
    for W in wings:
        s_ = W['s']
        ws = 1 + .5*t
        ang = .25 + .6*t + wingup + flap
        W['piv'].rotation_euler = (0, s_*ang if False else (-s_)*ang, 0)
        W['piv'].scale = (ws, ws, ws)
        W['tip'].scale = (.0001 + t*2,)*3 if False else (.0001+t, .0001+t, .0001+t*1.1)
        W['tip'].location = (s_*.9, 0, .3); W['tip'].rotation_euler = (0, s_*1.2, 0)
    # hale
    for i, o in enumerate(tailv):
        f = i/5; L = 1 + .45*t
        r = (.3 - .2*f)
        o.scale = (r,)*3
        wag = tail*f*f
        o.location = (.35 + .2*i*L + wag*.5, .6 + .05*i*L, -.05 + .05*i*L + .05*i*i*.5*L + wag*.15)
    p = tail_end = tailv[-1].location
    tailtip.scale = (t+.0001,)*3
    tailtip.location = (p[0] + .05, p[1], p[2] + .05); tailtip.rotation_euler = (0, 1.1, 0)
    # ild
    for i, o in enumerate(fl):
        a = i/8*2*pi; k = i % 4
        fs = fire*(.8 + .5*sin(2*pi*(ph*(1 + k % 2) + i/8)) )
        o.scale = (.8*fire+.0001, .8*fire+.0001, max(.0001, fs*1.0))
        if i < 5:   # bag hovedet / sider
            o.location = (-.95 + .48*i, .45, 2.15 + .1*(i % 2)); o.rotation_euler = (0, (i-2)*.28, 0)
        else:       # ved munden
            o.location = ((i-6)*.2, -1.0, 1.0); o.rotation_euler = (-1.9, 0, 0)
            o.scale = (.5*fire+.0001, .5*fire+.0001, max(.0001, fs*.8*mouth))
    for i, o in enumerate(sm):
        u = (ph + i/6) % 1
        o.location = (-.6 + .24*i + .12*sin(2*pi*(u + i)), .2, 2.7 + .9*u)
        r = fire*sin(pi*u)*(.5 + .35*(i % 3)/2)
        o.scale = (r+.0001,)*3
    for i, o in enumerate(em):
        u = (ph*1 + i/7) % 1
        o.location = (-.9 + .3*i + .15*sin(2*pi*(u*2 + i)), -.2, 2.3 + 1.2*u)
        o.scale = (fire*(1-u)+.0001,)*3

def render(name, n, fn):
    for f in range(n):
        fn(f, n)
        sc.render.filepath = '%s/%s_%02d.png' % (OUT, name, f); bpy.ops.render.render(write_still=True)
    print('klar', name, n, flush=True)

def rolig(f, n):
    ph = f/n
    bl = {8: .15, 9: .5}.get(f, 1)
    pose(0, 1 + .03*sin(2*pi*ph), bl, flap=.1*sin(2*pi*2*ph), tail=sin(2*pi*ph), tilt=.04*sin(2*pi*ph), ph=ph)
def glad(f, n):
    ph = f/(n-1); u = sin(pi*ph)
    sq = .8 if f in (0, n-1) else (-.4 if f == 2 else 0)
    pose(0, 1, 1, flap=.5*sin(2*pi*2*ph), hop=.7*u*u, squash=max(sq, 0) if sq > 0 else 0, mouth=min(1, u*1.6), tail=sin(4*pi*ph), tilt=.15*sin(2*pi*ph), happy=u, wingup=.2*u, ph=ph)
def forvandling(f, n):
    ph = f/(n-1); t = ss(ph)
    sh = .05*sin(f*5.1)*sin(pi*ph)*3
    pose(t, 1 + .05*sin(f*2), 1, flap=.2*sin(f*1.7)*sin(pi*ph), mouth=ss((ph-.3)/.5), shake=sh, tilt=.08*sin(f*3)*sin(pi*ph), fire=ss((ph-.55)/.45)*.9, ph=ph, tail=sin(f)*.5)
def vred(f, n):
    ph = f/n
    pose(1, 1 + .05*sin(2*pi*ph), 1, flap=.14*sin(2*pi*2*ph), mouth=.85 + .15*sin(2*pi*ph), shake=.06*sin(2*pi*3*ph), scl=1.22 + .04*sin(2*pi*ph),
         fire=.95, ph=ph, tail=sin(2*pi*2*ph)*.8, tilt=.05*sin(2*pi*3*ph))

SETS = dict(rolig=(12, rolig), glad=(8, glad), forvandling=(10, forvandling), vred=(10, vred))
for k, (n, fn) in SETS.items():
    if not ONLY or k in ONLY: render(k, n, fn)
