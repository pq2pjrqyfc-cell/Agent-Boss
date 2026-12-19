# -*- coding: utf-8 -*-
"""byg_by.py - Mini-by til Agent Boss (Blender/bpy 5.x). Koer: python byg_by.py [alle|huse|moebler|figurer|kharvox|preview]
Bygger huse.glb, moebler.glb, figurer.glb, kharvox_chibi.glb + preview-billeder i samme mappe."""
import bpy, bmesh, math, sys, os, json, struct, re, random
from mathutils import Vector, Matrix, Euler, Quaternion

OUT = os.path.dirname(os.path.abspath(__file__))
MATS = {}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()

def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]

def mat(name, col='#cccccc', rough=0.7, metal=0.0, alpha=1.0, emit=None, es=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*lin(col), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Alpha'].default_value = alpha
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(emit), 1)
        b.inputs['Emission Strength'].default_value = es
    m.diffuse_color = (*lin(col), alpha)
    return m

# ---------- primitiver (bmesh) ----------
def p_box(w, d, h, r=0.03, seg=1, center=False):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    k = 1.0 / max(abs(v.co.x) for v in bm.verts) / 2   # normaliser til +-0.5
    for v in bm.verts:
        v.co.x *= k * w; v.co.y *= k * d; v.co.z = v.co.z * k * h + (0 if center else h / 2)
    r = min(r, min(w, d, h) * 0.45)
    if r > 0.003 and seg > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, offset_type='OFFSET', segments=seg, affect='EDGES')
    return bm

def p_cyl(r, h, seg=12, r2=None, center=False):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=(r if r2 is None else r2), depth=h)
    if not center:
        for v in bm.verts: v.co.z += h / 2
    return bm

def p_sph(r=0.5, seg=12, rings=8):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r); return bm

def p_dome(r, seg=14, rings=10, keep=lambda v: True):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    bad = [v for v in bm.verts if not keep(v.co)]
    bmesh.ops.delete(bm, geom=bad, context='VERTS')
    return bm

def p_arc(cx, cy, r, th, z0, z1, a0, a1, n=None):
    """Buet vaeg (fra vinkel a0 til a1, radianer) som lukket legeme."""
    n = n or max(2, int(abs(a1 - a0) / (math.pi / 10)))
    bm = bmesh.new(); ri, ro = r - th / 2, r + th / 2
    cols = []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n; c, s = math.cos(a), math.sin(a)
        cols.append([bm.verts.new((cx + ri * c, cy + ri * s, z0)), bm.verts.new((cx + ro * c, cy + ro * s, z0)),
                     bm.verts.new((cx + ro * c, cy + ro * s, z1)), bm.verts.new((cx + ri * c, cy + ri * s, z1))])
    for i in range(n):
        a, b = cols[i], cols[i + 1]
        for j in range(4):
            bm.faces.new([a[j], a[(j + 1) % 4], b[(j + 1) % 4], b[j]])
    bm.faces.new(cols[0][::-1]); bm.faces.new(cols[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def tube_coords(pts, radii, sides=6, ref=(0, 1, 0)):
    out = []; ref = Vector(ref)
    for i, p in enumerate(pts):
        p = Vector(p)
        t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        a = t.cross(ref)
        if a.length < 1e-4: a = t.cross(Vector((1, 0, 0)))
        a.normalize(); b = t.cross(a).normalized()
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            out.append(p + (a * math.cos(ang) + b * math.sin(ang)) * radii[i])
    return out

def p_tube(pts, radii, sides=6, ref=(0, 1, 0), caps=True):
    bm = bmesh.new(); co = tube_coords(pts, radii, sides, ref)
    vs = [bm.verts.new(c) for c in co]; n = len(pts)
    for i in range(n - 1):
        for k in range(sides):
            bm.faces.new([vs[i * sides + k], vs[i * sides + (k + 1) % sides], vs[(i + 1) * sides + (k + 1) % sides], vs[(i + 1) * sides + k]])
    if caps:
        bm.faces.new(vs[:sides][::-1]); bm.faces.new(vs[(n - 1) * sides:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

class B:
    """Samler primitiver i ét mesh med flere materialer."""
    def __init__(s):
        s.bm = bmesh.new(); s.slots = []; s.tags = {}; s.vw = {}
    def add(s, piece, m, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1), smooth=False, tag=None, bone=None):
        M = Matrix.LocRotScale(Vector(loc), Euler(rot, 'XYZ'), Vector(sc))
        if smooth and piece.faces:
            sharp = [e for e in piece.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 0.85]
            if sharp: bmesh.ops.split_edges(piece, edges=sharp)
        if m not in s.slots: s.slots.append(m)
        i = s.slots.index(m); n0 = len(s.bm.verts); mp = {}
        for v in piece.verts: mp[v] = s.bm.verts.new(M @ v.co)
        for f in piece.faces:
            try: nf = s.bm.faces.new([mp[v] for v in f.verts])
            except ValueError: continue
            nf.material_index = i; nf.smooth = smooth
        piece.free()
        idx = range(n0, len(s.bm.verts))
        if tag: s.tags.setdefault(tag, []).extend(idx)
        if bone:
            for j in idx: s.vw[j] = bone if isinstance(bone, list) else [(bone, 1.0)]
        return list(idx)
    def box(s, w, d, h, loc, m, r=0.03, seg=1, rot=(0, 0, 0), **k):
        return s.add(p_box(w, d, h, r, seg), m, loc, rot, **k)
    def cyl(s, r, h, loc, m, seg=12, r2=None, rot=(0, 0, 0), **k):
        return s.add(p_cyl(r, h, seg, r2), m, loc, rot, smooth=True, **k)
    def sph(s, r, loc, m, sc=(1, 1, 1), seg=12, rings=8, rot=(0, 0, 0), **k):
        k.setdefault('smooth', True)
        return s.add(p_sph(r, seg, rings), m, loc, rot, sc, **k)
    def obj(s, name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
        me = bpy.data.meshes.new(name); s.bm.to_mesh(me); s.bm.free()
        for m in s.slots: me.materials.append(bpy.data.materials[m])
        o = bpy.data.objects.new(name, me); link(o, parent, loc, rot); return o

def link(o, parent=None, loc=None, rot=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = rot
    return o

def emp(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, size=0.25, disp='PLAIN_AXES'):
    o = bpy.data.objects.new(name, None); o.empty_display_type = disp; o.empty_display_size = size
    return link(o, parent, loc, rot)

def descendants(o):
    out = [o]
    for c in o.children: out += descendants(c)
    return out

# ---------- eksport + efterbehandling ----------
def export_glb(path, roots, anim=False):
    bpy.ops.object.select_all(action='DESELECT')
    objs = []
    for r in roots: objs += descendants(r)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = roots[0]
    kw = dict(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False,
              export_cameras=False, export_lights=False, export_materials='EXPORT', export_image_format='NONE',
              export_animations=anim, export_morph=True, export_skins=True)
    if anim:
        kw.update(export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=False)
    bpy.ops.export_scene.gltf(**kw)
    post(path)

def post(path):
    """Fjerner '__suffix' fra node-navne (saa plads_0 findes i hvert hus) og saetter alphaMode BLEND paa glas."""
    d = open(path, 'rb').read()
    ln, = struct.unpack('<I', d[12:16]); js = json.loads(d[20:20 + ln]); rest = d[20 + ln:]
    for n in js.get('nodes', []):
        if 'name' in n: n['name'] = n['name'].split('__')[0]
    for m in js.get('materials', []):
        if m.get('name', '').startswith('glas'): m['alphaMode'] = 'BLEND'; m['doubleSided'] = True
    b = json.dumps(js, separators=(',', ':'), ensure_ascii=False).encode('utf-8'); b += b' ' * ((4 - len(b) % 4) % 4)
    out = d[:12] + struct.pack('<I', len(b)) + b'JSON' + b + rest
    out = out[:8] + struct.pack('<I', len(out)) + out[12:]
    open(path, 'wb').write(out)

def tris(objs):
    n = 0
    for o in objs:
        if o.type == 'MESH':
            o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    return n

# ---------- materialer (glade, mættede farver) ----------
MD = {
 'trae': ('#d9975a', .75), 'trae_m': ('#a8693a', .75), 'vit': ('#f7f4ec', .6), 'graa': ('#9aa6b4', .6), 'moerk': ('#46506a', .6),
 'sort': ('#262c38', .5), 'metal': ('#c4ccd6', .35, .6), 'gul': ('#ffd23f', .6), 'orange': ('#ff9a3c', .6), 'roed': ('#ef4b4b', .6),
 'blaa': ('#3d8bf2', .6), 'lilla': ('#9d6be0', .6), 'pink': ('#ff8fb8', .6), 'groen': ('#48b85a', .7), 'groen2': ('#86dc4f', .7),
 'jord': ('#7b4a2c', .9), 'pot': ('#e8864a', .7), 'sne': ('#fcfeff', .9), 'sand': ('#f3d68a', .95), 'asfalt': ('#5d6672', .9),
 'fortov': ('#cfd3d8', .85), 'fliser1': ('#efe2c8', .8), 'fliser2': ('#dcc9a2', .8), 'graes': ('#7ccb4a', .9), 'sofa': ('#f0606a', .8),
 'sofa2': ('#ffb35c', .8), 'stol': ('#2fb6b0', .7), 'skaerm': ('#8fdcff', .3, 0, 1, '#8fdcff', 1.6), 'skaerm_tekst': ('#2b6cb0', .3),
 'lys': ('#fff0b0', .3, 0, 1, '#ffe08a', 6.0), 'glas': ('#8fd0f0', .1, 0, .42), 'vand': ('#59c3f0', .2, 0, .8), 'bordeaux': ('#8e1f3a', .6),
 'guld': ('#f2b632', .35, .5), 'kork': ('#c88b55', .9), 'tegl': ('#d9604c', .8), 'beton': ('#b6b3ab', .95), 'tr_brun': ('#8a5a35', .9),
 'blomst1': ('#ff6f91', .6), 'blomst2': ('#ffd23f', .6), 'blomst3': ('#ffffff', .6), 'gummi': ('#2a2f38', .9), 'pastel': ('#bfe9d8', .7),
}
def m(n):
    if n not in bpy.data.materials:
        d = MD[n]; mat(n, d[0], d[1], d[2] if len(d) > 2 else 0, d[3] if len(d) > 3 else 1, d[4] if len(d) > 4 else None, d[5] if len(d) > 5 else 1)
    return n

def p_prism(w, d, h):
    """Sadeltag-prisme: bredde w (x), laengde d (y), hoejde h; bund z=0, kam langs y."""
    bm = bmesh.new(); a = w / 2
    v = [bm.verts.new(c) for c in [(-a, -d / 2, 0), (a, -d / 2, 0), (0, -d / 2, h), (-a, d / 2, 0), (a, d / 2, 0), (0, d / 2, h)]]
    for f in [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)]: bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm

def R(nm, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    return emp(nm, loc, rot, parent, 0.3, 'ARROWS')

# ---- kontor ----
def f_skrivebord(nm='skrivebord', parent=None, loc=(0, 0, 0), rot=(0, 0, 0), col='trae'):
    r = R(nm, parent, loc, rot); b = B()
    b.box(1.1, .55, .05, (0, 0, .5), m(col), .02)
    b.box(.04, .5, .5, (-.5, 0, 0), m('trae_m'), .01); b.box(.04, .5, .5, (.5, 0, 0), m('trae_m'), .01)
    b.box(.3, .48, .4, (.33, 0, .1), m('trae_m'), .02)
    b.box(.26, .01, .08, (.33, .245, .36), m('metal'), .005); b.box(.26, .01, .08, (.33, .245, .24), m('metal'), .005)
    b.obj(nm + '_krop', r); return r

def f_kontorstol(nm='kontorstol', parent=None, loc=(0, 0, 0), rot=(0, 0, 0), col='stol'):
    r = R(nm, parent, loc, rot); b = B()
    for k in range(5):
        a = k * 2 * math.pi / 5 + .3; c, s = math.cos(a), math.sin(a)
        b.box(.22, .035, .03, (c * .11, s * .11, .06), m('sort'), 0, 0, rot=(0, 0, a))
        b.box(.05, .035, .05, (c * .22, s * .22, 0), m('gummi'), 0, 0, rot=(0, 0, a))
    b.cyl(.03, .13, (0, 0, .07), m('metal'), 8)
    b.box(.42, .42, .08, (0, 0, .15), m(col), .035, 1)
    b.box(.4, .07, .3, (0, .2, .24), m(col), .035, 1, rot=(-.12, 0, 0))
    b.box(.06, .06, .07, (0, .18, .17), m('sort'), .01)
    b.obj(nm + '_krop', r); return r

def f_computer(nm='computer', parent=None, loc=(0, 0, 0), rot=(0, 0, 0), screen=True, mx=.36):
    """Origin paa bordpladen. Skaermen vender mod +Y (mod en person der kigger mod -Y). Skaermen staar mx til siden og er drejet mod brugeren,
    saa man kan se figurens ansigt ovenfra. Tastatur og mus ligger midt foran."""
    r = R(nm, parent, loc, rot); b = B(); yaw = .42 * (1 if mx > 0 else -1) if mx else 0
    b.box(.42, .03, .27, (mx, -.06, .12), m('sort'), .015, rot=(0, 0, yaw))
    b.box(.05, .04, .12, (mx, -.07, .01), m('metal'), .005, rot=(0, 0, yaw)); b.cyl(.09, .015, (mx, -.07, 0), m('metal'), 14)
    b.box(.34, .12, .015, (0, .2, 0), m('vit'), .006)
    b.sph(.03, (.26, .2, .01), m('vit'), (1, 1.4, .6), 8, 6)
    b.obj(nm + '_krop', r)
    if screen:
        so = None; s_ = B(); s_.box(.37, .006, .21, (0, .0, .0), m('skaerm'), 0, 0)
        so = s_.obj('skaerm', r, (mx, -.06, .145), (0, 0, yaw)); so.location = (mx - math.sin(yaw) * .017, -.06 + .017 * math.cos(yaw), .145)
        t = B()
        for i, (w, y) in enumerate([(.3, .08), (.22, .03), (.34, -.02), (.18, -.07)]):
            t.box(w * .85, .004, .012, (-(.34 - w) / 2 - .02, 0, y * .8), m('skaerm_tekst'), 0, 0)
        t.obj('skaerm_linjer', so, (0, .004, 0))
    return r

# ---- stue ----
def f_sofa(nm='sofa', parent=None, loc=(0, 0, 0), rot=(0, 0, 0), col='sofa'):
    r = R(nm, parent, loc, rot); b = B()
    b.box(1.72, .8, .16, (0, 0, .06), m('trae_m'), .03)
    for i in (-1, 0, 1): b.box(.55, .6, .14, (i * .56, -.05, .18), m(col), .05)
    b.box(1.64, .2, .44, (0, .29, .12), m(col), .06, rot=(-.08, 0, 0))
    for sx in (-1, 1): b.box(.2, .78, .42, (sx * .745, 0, .1), m(col), .06)
    b.box(.2, .06, .2, (-.4, .12, .34), m('sofa2'), .05, rot=(-.3, 0, .2)); b.box(.2, .06, .2, (.45, .12, .34), m('gul'), .05, rot=(-.3, 0, -.15))
    b.obj(nm + '_krop', r); return r

def f_kaffemaskine(nm='kaffemaskine', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()
    b.box(.9, .42, .5, (0, 0, 0), m('vit'), .03); b.box(.94, .46, .04, (0, 0, .5), m('trae'), .015)
    b.box(.26, .28, .34, (-.2, .03, .54), m('roed'), .04)
    b.box(.2, .05, .06, (-.2, -.12, .66), m('sort'), .01); b.cyl(.012, .1, (-.2, -.12, .56), m('metal'), 8)
    b.cyl(.04, .07, (-.2, -.13, .54), m('vit'), 10, r2=.035)
    b.cyl(.07, .12, (.22, 0, .54), m('glas'), 10); b.cyl(.06, .05, (.22, 0, .54), m('moerk'), 10)
    for i in range(3): b.cyl(.035, .06, (.1 + i * .07, .14, .54), m(['gul', 'blaa', 'pink'][i]), 8)
    b.obj(nm + '_krop', r); return r

def f_plante(nm='plante', parent=None, loc=(0, 0, 0), rot=(0, 0, 0), size=1.0, kind=0):
    r = R(nm, parent, loc, rot); b = B(); s = size
    b.cyl(.17 * s, .24 * s, (0, 0, 0), m('pot'), 10, r2=.12 * s); b.cyl(.15 * s, .02, (0, 0, .24 * s), m('jord'), 10)
    rnd = random.Random(7 + kind)
    if kind == 1:   # stor ficus
        b.cyl(.035 * s, .5 * s, (0, 0, .24 * s), m('tr_brun'), 6)
        for (x, y, z, q) in [(0, 0, .85, .3), (.17, .05, .72, .22), (-.16, -.05, .68, .22), (.03, .15, .62, .18), (0, -.15, .8, .2)]:
            b.sph(q * s, (x * s, y * s, z * s), m('groen'), seg=8, rings=6)
    else:
        for i in range(7):
            a = i * 2 * math.pi / 7 + rnd.random() * .3; t = .45 + rnd.random() * .3
            b.sph(.1 * s, (math.cos(a) * .06 * s, math.sin(a) * .06 * s, .38 * s), m('groen2' if i % 2 else 'groen'), (.3, .12, 1.5), 8, 6, rot=(0, 0, a + math.pi / 2), smooth=True) if False else \
            b.sph(.1 * s, (math.cos(a) * .1 * s, math.sin(a) * .1 * s, .42 * s), m('groen2' if i % 2 else 'groen'), (.3, 1, 1.9), 6, 4, rot=(math.sin(a) * -t, math.cos(a) * t, a + math.pi / 2))
    b.obj(nm + '_krop', r); return r

def f_opslagtavle(nm='opslagtavle', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()
    for sx in (-1, 1): b.box(.05, .3, .05, (sx * .42, 0, 0), m('trae_m'), .01); b.box(.05, .05, .5, (sx * .42, 0, 0), m('trae_m'), .01)
    b.box(.95, .05, .72, (0, 0, .4), m('trae_m'), .02); b.box(.85, .02, .62, (0, -.02, .45), m('kork'), .005)
    rnd = random.Random(3)
    for i, c in enumerate(['gul', 'pink', 'blaa', 'groen2', 'orange', 'lilla']):
        b.box(.15, .006, .15, (-.28 + (i % 3) * .28 + rnd.uniform(-.03, .03), -.03, .38 + (i // 3) * .25 + rnd.uniform(-.02, .02)), m(c), .004, rot=(0, rnd.uniform(-.2, .2), 0))
    b.obj(nm + '_krop', r); return r

def f_whiteboard(nm='whiteboard', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()
    b.box(.8, .04, .08, (0, 0, .02), m('metal'), .01)
    for sx in (-1, 1):
        b.box(.04, .04, .55, (sx * .36, 0, .06), m('metal'), .01); b.sph(.035, (sx * .36, 0, .03), m('gummi'), seg=8, rings=6)
    b.box(1.0, .04, .65, (0, 0, .42), m('metal'), .02); b.box(.92, .02, .57, (0, -.015, .46), m('vit'), .005)
    for i, (c, w, y) in enumerate([('roed', .5, .6), ('blaa', .35, .5), ('groen', .6, .4), ('blaa', .25, .3)]):
        b.box(w, .005, .02, (-.25 + w / 2 - .0 + i * .02, -.03, .35 + y * .4), m(c), .003)
    b.box(.14, .005, .12, (.3, -.03, .62), m('guld'), .004)
    b.obj(nm + '_krop', r); return r

def f_parabol(nm='parabol', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()
    b.cyl(.2, .08, (0, 0, 0), m('beton'), 12); b.cyl(.05, .5, (0, 0, .08), m('metal'), 8)
    b.sph(.07, (0, 0, .6), m('graa'), seg=8, rings=6)
    b.add(p_dome(.6, 14, 8, lambda c: c.z > .38), m('vit'), (0, .1, .8), rot=(-2.5, 0, 0), smooth=True)
    b.cyl(.012, .42, (0, .1, .8), m('metal'), 6, rot=(.64, 0, 0)); b.sph(.035, (0, .1 - .26, .8 + .35), m('roed'), seg=8, rings=6)
    b.obj(nm + '_krop', r); return r

# ---- by / ude ----
def f_kapel(nm='kapel', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()
    b.box(3.0, 2.4, .12, (0, 0, 0), m('beton'), .03)
    b.box(2.7, 2.1, 1.5, (0, 0, .12), m('vit'), .04)
    b.add(p_prism(3.0, 2.4, 1.0), m('tegl'), (0, 0, 1.6), smooth=False)
    b.box(.95, .95, 1.3, (0, -.75, 1.2), m('vit'), .03)
    b.add(p_prism(1.05, 1.05, .6), m('tegl'), (0, -.75, 2.5))
    b.box(.05, .05, .35, (0, -.75, 3.05), m('guld'), .01); b.box(.22, .05, .05, (0, -.75, 3.2), m('guld'), .01)
    b.sph(.16, (0, -1.24, 2.0), m('blaa'), seg=10, rings=6)
    b.box(.7, .1, .95, (0, -1.07, .16), m('roed'), .04); b.sph(.14, (0, -1.13, 1.0), m('blaa'), seg=10, rings=6)
    for sx in (-1, 1):
        b.box(.1, .5, .6, (sx * 1.35, -.2, .6), m('blaa'), .03); b.box(.1, .5, .6, (sx * 1.35, .5, .6), m('blaa'), .03)
        b.sph(.14, (sx * .8, -1.12, .75), m('blomst1' if sx > 0 else 'blomst2'), seg=8, rings=6)
    for i in range(3): b.box(1.0 - i * .1, .22, .07, (0, -1.3 - i * .0 - .0, .06 - i * .0), m('beton'), .02) if i == 0 else None
    b.obj(nm + '_krop', r); return r

def f_blomsterbue(nm='blomsterbue', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B(); rnd = random.Random(5)
    n = 10; pts = [(math.cos(math.pi * i / n) * .85, 0, 1.0 + math.sin(math.pi * i / n) * .75) for i in range(n + 1)]
    b.add(p_tube(pts[:], [.045] * (n + 1), 6, ref=(0, 1, 0)), m('vit'), smooth=True)
    for sx in (-1, 1): b.cyl(.045, 1.0, (sx * .85, 0, 0), m('vit'), 6)
    for i, p in enumerate(pts + [(.85, 0, .5), (-.85, 0, .5), (.85, 0, .25), (-.85, 0, .25)]):
        for k in range(2): b.sph(.07 + rnd.random() * .03, (p[0] + rnd.uniform(-.05, .05), rnd.uniform(-.05, .05) - .03, p[2] + rnd.uniform(-.04, .04)),
                                  m(['blomst1', 'blomst2', 'blomst3', 'pink'][(i + k) % 4]), seg=6, rings=4)
    b.sph(.12, (0, -.03, 1.88), m('roed'), (1, .5, 1), 8, 6)
    b.box(2.0, .5, .05, (0, 0, 0), m('graes'), .02)
    b.obj(nm + '_krop', r); return r

def f_kassestabel(nm='kassestabel', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()
    b.box(1.5, 1.0, .06, (0, 0, 0), m('trae_m'), .02); b.box(1.5, 1.0, .05, (0, 0, .06), m('trae_m'), .02)
    spec = [(-.42, -.2, .11, 'trae'), (.0, -.2, .11, 'trae'), (.42, -.2, .11, 'trae'), (-.2, .25, .11, 'orange'), (.25, .25, .11, 'trae'),
            (-.2, -.2, .5, 'orange'), (.2, -.2, .5, 'trae'), (0, .2, .5, 'trae'), (0, 0, .89, 'trae')]
    for x, y, z, c in spec:
        b.box(.4, .4, .38, (x, y, z), m(c), .03); b.box(.42, .04, .39, (x, y, z), m('trae_m'), .01); b.box(.04, .42, .39, (x, y, z), m('trae_m'), .01)
    b.obj(nm + '_krop', r); return r

def f_gadelampe(nm='gadelampe', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()
    b.cyl(.1, .12, (0, 0, 0), m('sort'), 10, r2=.07); b.cyl(.04, 1.9, (0, 0, .1), m('sort'), 8)
    b.box(.4, .04, .04, (.15, 0, 1.95), m('sort'), .01); b.cyl(.14, .1, (.34, 0, 1.97), m('sort'), 10, r2=.05)
    b.obj(nm + '_krop', r)
    l = B(); l.sph(.11, (0, 0, 0), m('lys'), seg=10, rings=7); l.obj('lys', r, (.34, 0, 1.9)); return r

def f_trae(nm='trae', parent=None, loc=(0, 0, 0), rot=(0, 0, 0), size=1.0, snow=True):
    r = R(nm, parent, loc, rot); b = B(); s = size
    b.cyl(.13 * s, .5 * s, (0, 0, 0), m('tr_brun'), 8)
    for i, (rad, h, z) in enumerate([(.95, 1.0, .35), (.72, .9, 1.0), (.5, .85, 1.6)]):
        b.cyl(rad * s, h * s, (0, 0, z * s), m('groen' if i % 2 == 0 else 'groen2'), 10, r2=.0)
        if snow: b.cyl(rad * s * .58, h * s * .56, (0, 0, (z + h * .46 + .0) * s), m('sne'), 10, r2=0.0)
    b.obj(nm + '_krop', r); return r

def f_trae_blomst(nm='trae_blomst', parent=None, loc=(0, 0, 0), rot=(0, 0, 0), size=1.0):
    r = R(nm, parent, loc, rot); b = B(); s = size
    b.cyl(.12 * s, 1.0 * s, (0, 0, 0), m('tr_brun'), 8, r2=.08 * s)
    for (x, y, z, q, c) in [(0, 0, 1.55, .7, 'pink'), (.5, .1, 1.3, .5, 'blomst1'), (-.5, -.1, 1.3, .5, 'pink'), (.1, .4, 1.25, .45, 'blomst1'), (-.15, -.45, 1.3, .45, 'pink'), (0, 0, 1.95, .35, 'sne')]:
        b.sph(q * s, (x * s, y * s, z * s), m(c), seg=8, rings=5)
    b.obj(nm + '_krop', r); return r

def f_baenk(nm='baenk', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()
    for sx in (-.6, .6): b.box(.06, .45, .28, (sx, 0, 0), m('sort'), .01); b.box(.06, .06, .55, (sx, .22, 0), m('sort'), .01)
    for i in range(3): b.box(1.4, .13, .04, (0, -.15 + i * .15, .28), m('trae'), .01)
    for i in range(2): b.box(1.4, .04, .12, (0, .24, .38 + i * .16), m('trae'), .01, rot=(-.12, 0, 0))
    b.box(1.2, .3, .05, (0, 0, .32), m('sne'), .02)
    b.obj(nm + '_krop', r); return r

def f_flyttebil(nm='flyttebil', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()   # front mod -Y
    b.box(1.3, 2.3, 1.15, (0, .75, .3), m('vit'), .06); b.box(1.32, 2.2, .14, (0, .75, .62), m('orange'), .02)
    b.box(1.25, 1.0, .8, (0, -.95, .3), m('blaa'), .1); b.box(1.2, .08, .45, (0, -1.42, .62), m('glas'), .03)
    b.box(.05, .6, .35, (.64, -.95, .66), m('glas'), .02); b.box(.05, .6, .35, (-.64, -.95, .66), m('glas'), .02)
    b.box(1.3, .15, .2, (0, -1.5, .22), m('graa'), .04)
    for sx in (-1, 1):
        for y in (-.85, 1.15):
            b.cyl(.25, .16, (sx * .62, y, .25), m('gummi'), 12, rot=(0, math.pi / 2, 0)); b.cyl(.12, .18, (sx * .62, y, .25), m('metal'), 8, rot=(0, math.pi / 2, 0))
    b.sph(.07, (.4, -1.5, .32), m('lys'), seg=8, rings=6); b.sph(.07, (-.4, -1.5, .32), m('lys'), seg=8, rings=6)
    b.box(1.1, .4, .06, (0, 2.1, .12), m('metal'), .01, rot=(.35, 0, 0))
    b.obj(nm + '_krop', r); return r

def f_byggehegn(nm='byggehegn', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()
    for i in range(3):
        x = (i - 1) * 1.25
        b.box(1.2, .06, .7, (x, 0, .25), m('vit'), .02)
        for k in range(6): b.box(.09, .07, .7, (x - .5 + k * .2, 0, .25), m('orange' if k % 2 == 0 else 'vit'), .005, rot=(0, .0, 0)) if False else b.box(.1, .065, .68, (x - .5 + k * .2, 0, .26), m('orange'), .005)
        b.box(.05, .05, .1, (x - .5, 0, 0), m('sort'), .01); b.box(.05, .05, .1, (x + .5, 0, 0), m('sort'), .01)
        b.box(.5, .25, .04, (x, .0, 0), m('metal'), .01)
    for x in (-1.0, 1.0): b.cyl(.14, .5, (x, -.45, 0), m('orange'), 10, r2=.05); b.cyl(.15, .02, (x, -.45, .2), m('vit'), 10)
    b.box(.4, .4, .03, (-1.0, -.45, 0), m('gummi'), .01); b.box(.4, .4, .03, (1.0, -.45, 0), m('gummi'), .01)
    b.obj(nm + '_krop', r); return r

def f_kran(nm='kran', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B(); H = 4.8; w = .55
    b.box(1.5, 1.5, .25, (0, 0, 0), m('beton'), .04)
    for sx in (-1, 1):
        for sy in (-1, 1): b.box(.06, .06, H, (sx * w / 2, sy * w / 2, .25), m('gul'), .01)
    n = 7; dz = H / n
    for i in range(n):
        z = .25 + i * dz
        for sx, sy, ax in [(0, -1, 0), (0, 1, 0), (-1, 0, 1), (1, 0, 1)]:
            L = math.hypot(w, dz)
            ang = math.atan2(dz, w)
            b.box(L, .035, .035, (sx * w / 2, sy * w / 2, z + dz / 2), m('gul'), .005, rot=(0, -ang if i % 2 else ang, 0 if ax == 0 else math.pi / 2))
        for sy in (-1, 1): b.box(w, .04, .04, (0, sy * w / 2, z), m('gul'), .005)
        for sx in (-1, 1): b.box(.04, w, .04, (sx * w / 2, 0, z), m('gul'), .005)
    zt = .25 + H
    b.cyl(.4, .12, (0, 0, zt), m('graa'), 12); b.box(.6, .7, .55, (0, .05, zt + .12), m('blaa'), .06); b.box(.45, .04, .22, (0, -.31, zt + .35), m('glas'), .02)
    b.box(5.2, .2, .22, (2.2, 0, zt + .72), m('gul'), .03); b.box(.1, .12, .5, (2.2, 0, zt + .86), m('gul'), .02)
    b.box(1.5, .3, .26, (-.95, 0, zt + .65), m('gul'), .03); b.box(.55, .45, .5, (-1.4, 0, zt + .25), m('beton'), .04)
    b.box(.04, .04, .9, (3.8, 0, zt - .25), m('sort'), .005)
    b.box(.22, .22, .12, (3.8, 0, zt - .45), m('roed'), .02); b.box(.04, .12, .12, (3.8, 0, zt - .55), m('metal'), .01)
    b.box(.5, .4, .4, (3.8, 0, zt - 1.0), m('trae'), .03)
    b.obj(nm + '_krop', r); return r

def f_torv(nm='torv', parent=None, loc=(0, 0, 0), rot=(0, 0, 0), n=8):
    r = R(nm, parent, loc, rot); b = B(); s = n / 2
    b.box(n + .4, n + .4, .06, (0, 0, 0), m('beton'), .02)
    for i in range(n):
        for j in range(n):
            b.box(.96, .96, .04, (-s + .5 + i, -s + .5 + j, .06), m('fliser1' if (i + j) % 2 == 0 else 'fliser2'), .015, 0)
    b.cyl(1.4, .02, (0, 0, .1), m('guld'), 16)
    b.obj(nm + '_krop', r); return r

def f_fontaene(nm='fontaene', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()
    b.cyl(1.1, .3, (0, 0, 0), m('graa'), 16); b.cyl(.95, .02, (0, 0, .3), m('vand'), 16)
    b.cyl(.15, .6, (0, 0, .3), m('graa'), 10); b.cyl(.45, .08, (0, 0, .7), m('graa'), 14, r2=.4); b.cyl(.38, .02, (0, 0, .78), m('vand'), 14)
    b.sph(.14, (0, 0, 1.0), m('vand'), (1, 1, 1.5), 10, 7)
    b.obj(nm + '_krop', r); return r

def f_vej(nm='vej', parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    r = R(nm, parent, loc, rot); b = B()   # kører langs Y, 3 bred x 4 lang
    b.box(3.0, 4.0, .05, (0, 0, 0), m('asfalt'), .01, 1)
    for sx in (-1, 1): b.box(.45, 4.0, .09, (sx * 1.72, 0, 0), m('fortov'), .025, 1)
    for y in (-1.5, .5): b.box(.12, 1.0, .01, (0, y, .05), m('sne'), .003, 1)
    b.obj(nm + '_krop', r); return r

def f_sneplet(nm='sneplet', parent=None, loc=(0, 0, 0), rot=(0, 0, 0), n=6):
    r = R(nm, parent, loc, rot); b = B(); rnd = random.Random(11)
    b.box(n, n, .15, (0, 0, -.1), m('graes'), .05, 2)
    for i in range(16):
        b.sph(rnd.uniform(.4, .9), (rnd.uniform(-n / 2.3, n / 2.3), rnd.uniform(-n / 2.3, n / 2.3), .05), m('sne'), (1, rnd.uniform(.7, 1.2), .09), 8, 4)
    for i in range(6): b.sph(.12, (rnd.uniform(-n / 2.3, n / 2.3), rnd.uniform(-n / 2.3, n / 2.3), .08), m('graa'), (1, 1, .6), 6, 4)
    b.obj(nm + '_krop', r); return r

FURN = [('skrivebord', f_skrivebord), ('kontorstol', f_kontorstol), ('computer', f_computer), ('sofa', f_sofa), ('kaffemaskine', f_kaffemaskine),
        ('plante', f_plante), ('opslagtavle', f_opslagtavle), ('whiteboard', f_whiteboard), ('parabol', f_parabol), ('kapel', f_kapel),
        ('blomsterbue', f_blomsterbue), ('kassestabel', f_kassestabel), ('gadelampe', f_gadelampe), ('trae', f_trae), ('trae_blomst', f_trae_blomst),
        ('baenk', f_baenk), ('flyttebil', f_flyttebil), ('byggehegn', f_byggehegn), ('kran', f_kran), ('torv', f_torv), ('fontaene', f_fontaene),
        ('vej', f_vej), ('sneplet', f_sneplet)]

def build_moebler(path=None):
    reset(); roots = []
    for i, (nm, fn) in enumerate(FURN):
        r = fn(); r.location = (i % 8 * 6.0, -(i // 8) * 8.0, 0); roots.append(r)
    r = f_plante('plante_stor', None, (0, 0, 0), size=1.6, kind=1); r.location = (6 * 5, -8 * 2 - 0, 0); roots.append(r)
    r = f_plante('plante_lille', None, (0, 0, 0), size=.7, kind=0); r.location = (6 * 6, -8 * 2 - 0, 0); roots.append(r)
    all_o = [o for r in roots for o in descendants(r)]
    if path: export_glb(path, roots)
    return roots, tris(all_o)

# ---------- opstilling (bruges af preview) ----------
def fwd(rot): return (math.sin(rot), -math.cos(rot))

def furnish(s, tavle=True):
    root = s.root
    for (x, y, rot, z) in s.pl:
        dx, dy = fwd(rot)
        f_kontorstol('stol', root, (x, y, z), (0, 0, rot), col=random.Random(int(x * 10 + y * 7)).choice(['stol', 'roed', 'blaa', 'lilla', 'orange']))
        f_skrivebord('bord', root, (x + dx * .6, y + dy * .6, z), (0, 0, rot))
        f_computer('pc', root, (x + dx * .6, y + dy * .6, z + .55), (0, 0, rot))
    for e in s.furn:
        nm, x, y, rot = e[:4]; kw = e[4] if len(e) > 4 else {}
        z = s.fl
        {'sofa': f_sofa, 'kaffemaskine': f_kaffemaskine, 'plante': f_plante, 'whiteboard': f_whiteboard, 'opslagtavle': f_opslagtavle, 'parabol': f_parabol}[nm](nm, root, (x, y, z), (0, 0, rot), **kw)
    if tavle and hasattr(s, 'tavle'):
        x, y, rot, z = s.tavle; f_opslagtavle('tavle_mesh', root, (x, y, z), (0, 0, rot))

# ---------- huse (uden tag) ----------
class H:
    FZ = .12
    def __init__(s, node, short, cols):
        s.node, s.short = node, short
        s.root = emp(node, size=.5, disp='CUBE')
        s.mats = {k: mat(f'{short}_{k}', v[0], v[1] if len(v) > 1 else .75) for k, v in cols.items()}
        s.fb = B(); s.db = B(); s.pl = []; s.furn = []; s.door = (0, 0); s.fl = s.FZ + .02
        s.n_pl = 0; s.wc = 0
    def M(s, k):
        return s.mats[k].name if k in s.mats else m(k)
    # --- gulv/dekor ---
    def slab(s, x0, y0, x1, y1, k='sockel', h=None):
        s.fb.box(x1 - x0, y1 - y0, h or s.FZ, ((x0 + x1) / 2, (y0 + y1) / 2, 0), s.M(k), .03, 1)
    def pz(s):
        s.pc = getattr(s, 'pc', 0) + 1; return s.FZ + .0007 * s.pc
    def patch(s, x0, y0, x1, y1, k, z=None, h=.02, r=.01):
        z = s.pz() if z is None else z
        s.fb.box(x1 - x0, y1 - y0, h, ((x0 + x1) / 2, (y0 + y1) / 2, z), s.M(k), r, 1)
    def dbox(s, w, d, h, x, y, z, k, r=.02, rot=0, seg=2):
        s.db.box(w, d, h, (x, y, z), s.M(k), r, seg, rot=(0, 0, rot))
    def dcyl(s, r, h, x, y, z, k, seg=12, r2=None):
        s.db.cyl(r, h, (x, y, z), s.M(k), seg, r2)
    def dsph(s, r, x, y, z, k, sc=(1, 1, 1), seg=10, rings=7):
        s.db.sph(r, (x, y, z), s.M(k), sc, seg, rings)
    def steps(s, x, y, w, n=2, d=.4):
        """Trin ned mod -Y fra (x,y) = dørens yderkant."""
        for i in range(n):
            s.db.box(w, d, s.FZ * (n - i) / n - .004 * (i + 1), (x, y - d / 2 - i * d, 0), s.M('trin'), .02, 1)
    # --- vaegge (egne objekter, kan fades) ---
    def wall(s, name, p0, p1, ops=(), h=1.2, th=.18, z0=None, wm='vaeg', tm='top', sill=.45, ext=True, cap=True, base=0):
        z0 = s.FZ if z0 is None else z0
        horiz = abs(p0[1] - p1[1]) < 1e-6
        a0, a1 = (p0[0], p1[0]) if horiz else (p0[1], p1[1]); lo, hi = min(a0, a1), max(a0, a1); fx = p0[1] if horiz else p0[0]
        if ext: lo -= th / 2 - .006; hi += th / 2 - .006
        s.wc += 1; e = .0013 * s.wc
        b = B()
        def seg(u0, u1, za, zb, mn, r=.02, tk=0):
            L = u1 - u0
            if L < .004 or zb - za < .004: return
            c = (u0 + u1) / 2; t = th + tk; r = min(r, .5 * t) if (mn == tm and tk >= .055) else 0
            if horiz: b.box(L, t, zb - za, (c, fx, za), s.M(mn), r, 1 if r else 0)
            else: b.box(t, L, zb - za, (fx, c, za), s.M(mn), r, 1 if r else 0)
        def solid(u0, u1):
            seg(u0, u1, z0, z0 + h, wm)
            if cap: seg(u0, u1, z0 + h, z0 + h + .06 + e, tm, .01, .06)
        cur = lo
        for c, wd, kind in sorted(ops):
            u0, u1 = c - wd / 2, c + wd / 2
            solid(cur, u0)
            if kind == 'window':
                sl = sill
                seg(u0, u1, z0, z0 + sl, wm); seg(u0 - .04, u1 + .04, z0 + sl - .03, z0 + sl + .02, tm, .01, .12)
                seg(u0, u1, z0 + sl, z0 + h - .02, 'glas', 0, -(th * .62))
                seg(u0, u0 + .07, z0 + sl, z0 + h, tm, .01, .02); seg(u1 - .07, u1, z0 + sl, z0 + h, tm, .01, .02)
                if wd > 1.7: seg(c - .03, c + .03, z0 + sl, z0 + h, tm, .005, .02)
                seg(u0, u1, z0 + h - .05, z0 + h, tm, .005, .02)
                if cap: seg(u0, u1, z0 + h, z0 + h + .06 + e, tm, .01, .06)
            elif kind == 'door':
                seg(u0, u0 + .09, z0, z0 + h + .06, tm, .015, .05); seg(u1 - .09, u1, z0, z0 + h + .06, tm, .015, .05)
            cur = u1
        solid(cur, hi)
        return b.obj(f'{s.short}_vaeg_{name}', s.root)
    def arc(s, name, cx, cy, r, a0, a1, ops=(), h=1.2, th=.18, z0=None, wm='vaeg', tm='top', sill=.45):
        """Rund vaeg. Vinkler i grader (0=oest, 90=nord, -90=syd). ops: (midt_grad, bredde_grad, 'window'|'door'|'slit')."""
        z0 = s.FZ if z0 is None else z0; b = B(); R_ = math.radians; cur = a0; s.wc += 1; e = .0013 * s.wc
        def piece(u0, u1, za, zb, mn, t=th, rr=r):
            if u1 - u0 > .05 and zb - za > .004: b.add(p_arc(cx, cy, rr, t, za, zb, R_(u0), R_(u1)), s.M(mn))
        def solid(u0, u1): piece(u0, u1, z0, z0 + h, wm); piece(u0, u1, z0 + h, z0 + h + .06 + e, tm, th + .06)
        for c, wd, kind in sorted(ops):
            u0, u1 = c - wd / 2, c + wd / 2; solid(cur, u0)
            if kind == 'window':
                piece(u0, u1, z0, z0 + sill, wm); piece(u0, u1, z0 + sill, z0 + h - .02, 'glas', th * .35)
                piece(u0, u0 + 1.5, z0 + sill, z0 + h, tm, th + .03); piece(u1 - 1.5, u1, z0 + sill, z0 + h, tm, th + .03)
                piece(u0, u1, z0 + h - .05, z0 + h + .06 + e, tm, th + .06)
            elif kind == 'door':
                piece(u0, u0 + 1.6, z0, z0 + h + .06, tm, th + .08); piece(u1 - 1.6, u1, z0, z0 + h + .06, tm, th + .08)
            cur = u1
        solid(cur, a1)
        return b.obj(f'{s.short}_vaeg_{name}', s.root)
    # --- empties ---
    def plads(s, x, y, rot=0, z=None):
        z = s.fl if z is None else z
        emp(f'plads_{s.n_pl}__{s.node}', (x, y, z), (0, 0, rot), s.root, .3, 'SINGLE_ARROW'); s.pl.append((x, y, rot, z)); s.n_pl += 1
    def mark(s, name, x, y, rot=0, z=None):
        z = s.fl if z is None else z
        emp(f'{name}__{s.node}', (x, y, z), (0, 0, rot), s.root, .4, 'ARROWS'); setattr(s, name, (x, y, rot, z))
    def finish(s):
        s.fb.obj(f'{s.short}_gulv', s.root); s.db.obj(f'{s.short}_dekor', s.root)
        return s

def std_cols(wall, top, f1, f2='#e6d3b0', f3='#9fd8d0', trin='#bdbab2', sockel='#a9a49b', acc='#e5484d'):
    return dict(vaeg=(wall,), top=(top,), g1=(f1, .8), g2=(f2, .8), g3=(f3, .85), trin=(trin,), sockel=(sockel,), acc=(acc,), vaeg_in=(wall,))

def door_marks(s, dx, dy, rot=0):
    s.door = (dx, dy); s.mark('doer', dx, dy, rot, s.FZ)

# ---------------- 1. HOVEDKONTOR ----------------
def h_boss():
    s = H('hus_boss', 'boss', std_cols('#f8ecd0', '#d9a520', '#d99a5e', '#8b5a3a', '#4aa3a0', acc='#8e1f3a'))
    FZ = s.FZ
    s.slab(-5.3, -4.3, 5.3, 4.2); s.patch(-5, -4, 5, .4, 'g1'); s.patch(-5, .4, -.6, 4, 'g2'); s.patch(-.6, .4, 5, 4, 'g3')
    t = .2
    s.wall('syd', (-5, -4), (5, -4), [(0, 1.6, 'door'), (-3.4, 1.8, 'window'), (3.4, 1.8, 'window'), (-1.7, 0.9, 'window'), (1.7, .9, 'window')], th=t)
    s.wall('nord_nede', (-5, 4), (5, 4), [(-3, 1.6, 'window'), (0, 1.6, 'window'), (3, 1.6, 'window')], th=t)
    s.wall('nord_band', (-5, 4), (5, 4), [], z0=FZ + 1.2, h=.4, th=t, cap=False)
    s.wall('nord_oppe', (-5, 4), (5, 4), [(-2.5, 1.8, 'window'), (.7, 1.8, 'window'), (3.2, 1.2, 'window')], z0=1.72, th=t)
    for sx, nm in ((-5, 'vest'), (5, 'oest')):
        s.wall(nm + '_nede', (sx, -4), (sx, 4), [(-2.2, 1.6, 'window'), (1.0, 1.6, 'window'), (2.8 if sx > 0 else 3.0, 1.0, 'window')], th=t)
        s.wall(nm + '_band', (sx, 2.55), (sx, 4), [], z0=FZ + 1.2, h=.4, th=t, cap=False)
        s.wall(nm + '_oppe', (sx, 2.55), (sx, 4), [(3.2, .9, 'window')], z0=1.72, th=t)
    s.wall('inde_a', (-5, .4), (-.6, .4), [(-2.8, 1.2, 'door')], th=.14, ext=False, wm='vaeg_in')
    s.wall('inde_b', (-.6, .4), (5, .4), [(1.6, 1.6, 'door')], th=.14, ext=False, wm='vaeg_in')
    s.wall('inde_c', (-.6, .4), (-.6, 4), [(1.2, 1.0, 'door')], th=.14, ext=False, wm='vaeg_in')
    # hems
    s.db.box(9.8, 1.35, .2, (0, 3.225, 1.52), s.M('g2'), .03, 1)
    for x in (-4.7, -1.6, 1.6): s.dcyl(.09, 1.4, x, 2.65, FZ, 'top', 10)
    s.dcyl(.09, 1.4, 4.7, 2.65, FZ, 'top', 10)
    s.wall('hems_raekke', (-4.9, 2.55), (3.75, 2.55), [(-.6, 8.4, 'window')], h=.55, th=.08, z0=1.72, sill=.04, ext=False, tm='top')
    # trappe i loungen
    for i in range(8):
        s.db.box(.9, .26, .2 * (i + 1) - .0, (4.35, .65 + .25 * i, FZ), s.M('trin'), .015, 1)
    for sx in (3.85, 4.85): s.db.box(.05, 2.2, .45, (sx, 1.6, 1.28), s.M('top'), .01, 1, rot=(math.atan2(1.6, 2.0) * 0 + .0, 0, 0))
    # loper, tæppe, portik, emblem
    s.dbox(1.5, 3.7, .02, 0, -2.15, s.fl - .0 + .0, 'acc', .005, seg=1); s.dbox(2.6, 1.8, .02, -2.8, 1.9, s.fl, 'top', .005, seg=1)
    s.dbox(3.0, 1.5, .02, 1.9, 1.5, s.fl, 'sofa2', .005, seg=1)
    s.steps(0, -4.1, 2.2, 2, .45)
    s.wall('portik', (-1.2, -4.55), (1.2, -4.55), [], h=.02, z0=1.75, th=1.0, ext=False, wm='top', tm='top', cap=False)
    for x in (-1.1, 1.1): s.dcyl(.12, 1.75, x, -4.55, FZ - .02, 'vaeg', 12)
    s.dcyl(.9, .5, -3.6, -5.4, 0, 'beton', 12, .8); s.db.cyl(.58, .85, (-3.6, -5.4, .5), s.M('guld'), 4, 0.0, rot=(0, 0, math.pi / 4))
    s.dcyl(.05, 3.4, 3.7, -5.0, 0, 'metal', 8); s.dbox(.7, .03, .45, 4.05, -5.0, 2.6, 'roed', .01)
    for x in (-2.4, 2.4): s.dcyl(.05, 1.2, x, -4.7, 0, 'sort', 8); s.dsph(.12, x, -4.7, 1.3, 'lys')
    door_marks(s, 0, -4.0); s.mark('tavle', -1.9, -3.82, math.pi)
    for p in [(-2.8, 1.95, 0), (-3.6, -.6, 0), (-1.6, -.6, 0), (2.8, -.6, 0)]: s.plads(*p)
    s.plads(-2.5, 3.45, 0, 1.72); s.plads(.7, 3.45, 0, 1.72)
    s.mark('sofa_plads', .9, 1.7, 0); s.mark('kaffe_plads', 3.1, 1.2)
    s.furn += [('sofa', .9, 1.7, 0), ('kaffemaskine', 3.1, 2.0, 0), ('plante', -4.5, 3.3, 0, dict(size=1.5, kind=1)), ('plante', 4.5, -3.4, 0, dict(size=1.5, kind=1)), ('plante', -4.4, -3.3, 0, dict(size=1.3, kind=1)), ('whiteboard', -.2, 3.5, math.pi), ('opslagtavle', -1.0, 3.5, 0)]
    return s

def h_boss_fix(s):
    """Rækkefølge: plads_0 = chefens skrivebord (Kharvox)."""
    return s

# ---------------- 2. L-HUS ----------------
def h_L():
    s = H('hus_L', 'L', std_cols('#f2865e', '#fff3e3', '#e9d4a8', '#bfe0f2', '#f6c7d4', acc='#2c7da0')); FZ = s.FZ
    s.slab(-4.3, -3.3, 4.3, .8); s.slab(-.3, .5, 4.3, 4.3)
    s.patch(-4, -3, 0, .5, 'g1'); s.patch(0, -3, 4, .5, 'g2'); s.patch(0, .5, 4, 4, 'g3')
    t = .2
    s.wall('syd', (-4, -3), (4, -3), [(-2, 1.4, 'door'), (-3.3, 1.0, 'window'), (1.6, 1.6, 'window'), (3.2, 1.0, 'window')], th=t)
    s.wall('vest', (-4, -3), (-4, .5), [(-1.2, 1.6, 'window')], th=t)
    s.wall('nord_a', (-4, .5), (0, .5), [(-2, 1.8, 'window')], th=t)
    s.wall('vest_floj', (0, .5), (0, 4), [(2.4, 1.6, 'window')], th=t)
    s.wall('nord_b', (0, 4), (4, 4), [(2, 2.0, 'window')], th=t)
    s.wall('oest', (4, -3), (4, 4), [(-1.5, 1.6, 'window'), (1.2, 1.6, 'window'), (3.0, 1.0, 'window')], th=t)
    s.wall('inde_a', (0, -3), (0, .5), [(-1.0, 1.0, 'door')], th=.14, ext=False, wm='vaeg_in')
    s.wall('inde_b', (0, .5), (4, .5), [(2, 1.2, 'door')], th=.14, ext=False, wm='vaeg_in')
    s.dbox(2.4, 1.6, .02, -2.0, -1.6, s.fl, 'acc', .005, seg=1); s.dbox(2.0, 1.4, .02, 2, 2.3, s.fl, 'sofa2', .005, seg=1)
    s.steps(-2, -3.1, 1.8, 2, .4)
    s.dbox(.5, .3, .12, -3.4, -3.35, 0, 'beton', .03); s.dsph(.28, -3.4, -3.35, .35, 'groen')   # urtepotte ved døren
    s.dbox(.5, .3, .12, -.6, -3.35, 0, 'beton', .03); s.dsph(.28, -.6, -3.35, .35, 'groen2')
    for x in (1.6, -3.3, 3.2): s.dbox(1.0 if x == 1.6 else .7, .22, .16, x, -3.2, FZ + .45, 'trae_m', .03); s.dsph(.12, x - .2, -3.22, FZ + .65, 'blomst1'); s.dsph(.12, x + .2, -3.22, FZ + .65, 'blomst2')
    s.dbox(.5, .5, 1.8, 3.6, 3.6, FZ, 'tegl', .04)   # skorsten-søjle i fløjens hjørne (lav, ikke tag)
    s.dbox(.62, .62, .12, 3.6, 3.6, FZ + 1.8, 'top', .03)
    door_marks(s, -2, -3.0); s.mark('tavle', -3.55, -2.6, -math.pi / 2)
    for p in [(-3.0, -.3, 0), (-1.0, -.3, 0), (1.0, 3.3, 0), (3.0, 3.3, 0), (3.0, -.1, 0)]: s.plads(*p)
    s.mark('sofa_plads', 1.7, -2.3, math.pi); s.mark('kaffe_plads', 3.3, -1.8)
    s.furn += [('sofa', 1.7, -2.3, math.pi), ('kaffemaskine', 3.3, -2.55, math.pi)]
    return s

# ---------------- 3. TAARNHUS ----------------
def h_taarn():
    s = H('hus_taarn', 'taarn', std_cols('#9db8e0', '#3b4d7a', '#e0d4bd', '#c9d9f0', '#f2c9a0', acc='#f2b632'))
    FZ = s.FZ; cx, cy, R_ = -3.5, 2.5, 1.7
    s.slab(-3.8, -2.8, 3.8, 2.8); s.patch(-3.5, -2.5, .5, 2.5, 'g1'); s.patch(.5, -2.5, 3.5, 2.5, 'g2')
    s.db.cyl(R_ + .25, FZ - .004, (cx, cy, 0), s.M('sockel'), 20); s.fb.cyl(R_ - .05, .02, (cx, cy, s.pz()), s.M('g3'), 20)
    t = .2
    s.wall('syd', (-3.5, -2.5), (3.5, -2.5), [(-1.4, 1.4, 'door'), (1.8, 1.6, 'window'), (-3.0, .0, 'window')][:2], th=t)
    s.wall('vest', (-3.5, -2.5), (-3.5, .8), [(-.9, 1.2, 'window')], th=t, ext=False)
    s.wall('nord', (cx + R_, 2.5), (3.5, 2.5), [(1.2, 1.6, 'window')], th=t)
    s.wall('oest', (3.5, -2.5), (3.5, 2.5), [(-1.0, 1.6, 'window'), (1.2, 1.4, 'window')], th=t)
    s.wall('inde', (.5, -2.5), (.5, 2.5), [(.5, 1.2, 'door')], th=.14, ext=False, wm='vaeg_in')
    s.arc('taarn', cx, cy, R_, 0, 270, [(45, 22, 'slit'), (140, 22, 'window'), (225, 18, 'slit')][:0] + [(140, 24, 'window')], h=2.0, th=.22, tm='top')
    for i in range(7):
        a = i * 38.5 + 4; s.arc(f'taarn_tinde{i}', cx, cy, R_, a, a + 19, [], h=.38, th=.26, z0=FZ + 2.06, wm='top', tm='top')
    for i in range(9):     # spiraltrappe langs indersiden
        a = math.radians(-80 + i * 11); s.db.box(.7, .3, .08 + i * .22, (cx + (R_ - .5) * math.cos(a), cy + (R_ - .5) * math.sin(a), FZ), s.M('trin'), .01, 1, rot=(0, 0, a + math.pi / 2))
    s.dbox(1.3, 1.3, .02, -2.6, 1.0, s.fl, 'sofa2', .005, seg=1); s.dcyl(.55, .02, -2.6, 1.0, s.fl, 'acc', 14)
    s.steps(-1.4, -2.6, 1.8, 2, .4)
    s.dbox(1.0, .06, .5, 1.8, -2.62, FZ + .6, 'trae_m', .02)       # lille skilt over vindue
    door_marks(s, -1.4, -2.5); s.mark('tavle', -2.9, -2.35, math.pi)
    for p in [(-2.6, -.6, 0), (-1.0, -.6, 0), (-.8, 1.9, 0), (1.5, 1.9, 0), (2.7, -.6, 0)]: s.plads(*p)
    s.mark('sofa_plads', -2.9, 1.5, 0); s.mark('kaffe_plads', 3.0, 1.5)
    s.furn += [('sofa', -2.9, 1.5, 0), ('kaffemaskine', 3.0, 2.15, math.pi)]
    return s

# ---------------- 4. GLASHUS ----------------
def h_glas():
    s = H('hus_glas', 'glas', std_cols('#d7f5ea', '#ffffff', '#b6e4cf', '#d4eeb8', '#bfe0f2', trin='#dfe6e2', sockel='#9bbfb2', acc='#48b85a')); FZ = s.FZ
    s.slab(-4.3, -3.3, 4.3, 3.3); s.patch(-4, -3, 1.5, 3, 'g1'); s.patch(1.5, -3, 4, .8, 'g2'); s.patch(1.5, .8, 4, 3, 'g3')
    t = .12
    G = lambda lst: [(c, w, 'window') for c, w in lst]
    s.wall('syd', (-4, -3), (4, -3), [(-3.0, 1.8, 'window'), (-1.2, 1.4, 'door'), (.5, 1.6, 'window'), (2.4, 1.8, 'window'), (3.6, .0, 'window')][:4], th=t, sill=.14, wm='top')
    s.wall('nord', (-4, 3), (4, 3), G([(-3.0, 1.8), (-1.2, 1.8), (.6, 1.8), (2.4, 1.8)]) + [(3.7, .0, 'window')][:0], th=t, sill=.14, wm='top')
    s.wall('vest', (-4, -3), (-4, 3), G([(-2, 1.9), (0, 1.9), (2, 1.9)]), th=t, sill=.14, wm='top')
    s.wall('oest', (4, -3), (4, 3), G([(-2, 1.9), (0, 1.9), (2, 1.9)]), th=t, sill=.14, wm='top')
    s.wall('inde_a', (1.5, -3), (1.5, 3), [(-1.1, 1.2, 'door'), (1.9, 1.2, 'door')], th=.1, ext=False, sill=.14, wm='top')
    s.wall('inde_b', (1.5, .8), (4, .8), [(2.7, 1.2, 'door')], th=.1, ext=False, sill=.14, wm='top')
    for sx in (-4, 4):
        for sy in (-3, 3): s.dcyl(.1, 1.45, sx, sy, FZ, 'acc', 8)
    for i, x in enumerate((-3.0, -.6, 1.9, 3.6)):      # plantebede langs facaden
        s.dbox(1.8, .4, .28, x - .3 if i < 3 else x, -3.45, 0, 'trae_m', .04); s.dbox(1.7, .3, .04, x - .3 if i < 3 else x, -3.45, .28, 'jord', .01, seg=1)
        for k in range(4): s.dsph(.11, (x - .3 if i < 3 else x) - .6 + k * .4, -3.45, .38, ['blomst1', 'blomst2', 'blomst3', 'pink'][(i + k) % 4])
    s.dbox(.6, .06, .6, 3.2, 3.18, FZ + .3, 'acc', .02)
    s.steps(-1.2, -3.1, 1.8, 2, .4)
    door_marks(s, -1.2, -3.0); s.mark('tavle', -3.7, -2.7, math.pi)
    for p in [(-3.2, 2.0, 0), (-1.6, 2.0, 0), (.0, 2.0, 0), (2.7, 2.2, 0), (-3.0, -.6, 0)]: s.plads(*p)
    s.mark('sofa_plads', 2.6, -1.9, math.pi); s.mark('kaffe_plads', 3.5, -1.2)
    s.furn += [('sofa', 2.6, -1.9, math.pi), ('kaffemaskine', 3.4, -2.6, math.pi), ('plante', -3.8, 2.7, 0, dict(size=1.5, kind=1)), ('plante', 3.8, 2.7, 0, dict(size=1.5, kind=1)), ('plante', 1.0, -2.6, 0, dict(size=1.3, kind=1)), ('plante', -3.8, -2.7, 0, dict(size=1.4, kind=1))]
    return s

# ---------------- 5. TERRASSEHUS ----------------
def h_terrasse():
    s = H('hus_terrasse', 'terr', std_cols('#ffd070', '#ffffff', '#d7a46c', '#f4e2b8', '#c8e6b0', trin='#c99a62', sockel='#a37a52', acc='#2c7da0'))
    FZ = s.FZ; s.slab(-4.3, -2.8, 4.3, 2.8); s.patch(-4, -2.5, 0, 2.5, 'g1'); s.patch(0, 0, 4, 2.5, 'g2'); s.patch(0, -2.5, 4, 0, 'g3')
    s.db.box(9.4, 3.2, .16, (0, -4.1, 0), s.M('g1'), .03, 1)     # terrasse
    for i in range(12): s.db.box(.04, 3.2, .02, (-4.4 + i * .8, -4.1, .16), s.M('trae_m'), 0, 0)
    t = .2; s.fl2 = .18
    s.wall('syd', (-4, -2.5), (4, -2.5), [(0, 1.6, 'door'), (-2.6, 1.8, 'window'), (2.6, 1.8, 'window')], th=t)
    s.wall('nord', (-4, 2.5), (4, 2.5), [(-2.6, 1.6, 'window'), (0, 1.6, 'window'), (2.6, 1.6, 'window')], th=t)
    s.wall('vest', (-4, -2.5), (-4, 2.5), [(-.6, 1.6, 'window'), (1.4, 1.2, 'window')], th=t)
    s.wall('oest', (4, -2.5), (4, 2.5), [(-.8, 1.6, 'window'), (1.4, 1.2, 'window')], th=t)
    s.wall('inde_a', (0, -2.5), (0, 2.5), [(-1.0, 1.2, 'door')], th=.14, ext=False, wm='vaeg_in')
    s.wall('inde_b', (0, 0), (4, 0), [(2.0, 1.2, 'door')], th=.14, ext=False, wm='vaeg_in')
    s.wall('terr_front', (-4.6, -5.7), (4.6, -5.7), [(0, 1.6, 'door')], h=.55, th=.07, z0=.16, wm='trae', tm='trae_m', ext=False)
    s.wall('terr_vest', (-4.6, -5.7), (-4.6, -2.5), [], h=.55, th=.07, z0=.16, wm='trae', tm='trae_m', ext=False)
    s.wall('terr_oest', (4.6, -5.7), (4.6, -2.5), [], h=.55, th=.07, z0=.16, wm='trae', tm='trae_m', ext=False)
    s.steps(0, -5.7, 1.8, 1, .5)
    # parasolbord
    s.dcyl(.5, .05, -2.8, -4.0, .16, 'trae', 12); s.dcyl(.05, .45, -2.8, -4.0, .16, 'metal', 8)
    s.dcyl(.04, 1.7, -2.8, -4.0, .16, 'metal', 8); s.db.cyl(1.0, .45, (-2.8, -4.0, 1.6), s.M('acc'), 10, 0.02)
    s.dsph(.06, -2.8, -4.0, 2.05, 'gul')
    for a in (0, 2.1, 4.2): s.dbox(.4, .4, .06, -2.8 + math.cos(a) * .95, -4.0 + math.sin(a) * .95, .16 + .27, 'sofa2', .03); s.dbox(.06, .06, .27, -2.8 + math.cos(a) * .95, -4.0 + math.sin(a) * .95, .16, 'trae_m', .01)
    # grill + lyskæde-pæle
    s.dbox(.6, .4, .3, 3.1, -4.6, .16, 'sort', .04); s.dbox(.6, .06, .35, 3.1, -4.4, .46, 'metal', .02); s.dsph(.06, 3.0, -4.6, .5, 'orange')
    for x in (-4.5, 4.5): s.dcyl(.04, 1.6, x, -5.6, .16, 'trae_m', 6)
    for i in range(9): s.dsph(.05, -4.5 + i, -5.6, 1.5 - .12 * math.sin(math.pi * i / 8), 'lys')
    door_marks(s, 0, -2.5); s.mark('tavle', -1.1, -2.28, math.pi)
    for p in [(-3.0, 1.6, 0), (-1.2, 1.6, 0), (1.4, 1.6, 0), (3.0, 1.6, 0), (-2.9, -.6, 0)]: s.plads(*p)
    s.mark('sofa_plads', 1.8, -1.7, math.pi); s.mark('kaffe_plads', 3.3, -1.1)
    s.furn += [('sofa', 1.8, -1.7, math.pi), ('kaffemaskine', 3.3, -2.0, math.pi), ('plante', -3.7, -2.2, 0, dict(size=1.3, kind=1)), ('plante', 3.8, 2.1, 0, dict(size=1.3, kind=1)),
               ('plante', 4.2, -5.2, 0, dict(size=1.2, kind=0)), ('plante', -4.2, -5.2, 0, dict(size=1.2, kind=0))]
    return s

# ---------------- 6. LABORATORIUM / SANDKASSE ----------------
def h_lab():
    s = H('hus_lab', 'lab', std_cols('#f4fbfa', '#3cc9c0', '#cfeff1', '#e2f6ec', '#f6edc9', trin='#cfd8dc', sockel='#8ba7a6', acc='#8a5df0'))
    FZ = s.FZ; R_ = 3.8; t = .22
    s.db.cyl(R_ + .3, FZ, (0, 0, 0), s.M('sockel'), 24)
    s.fb.cyl(R_ - .05, .02, (0, 0, s.pz()), s.M('g1'), 24)
    s.fb.box(2.4, 3.6, .02, (2.55, -1.8, s.pz()), s.M('g2'), .005, 0); s.fb.box(2.4, 3.8, .02, (2.55, 1.9, s.pz()), s.M('g3'), .005, 0)
    # ring i to stykker + dør mod syd (-90 grader)
    s.arc('ring_a', 0, 0, R_, -77, 77, [(0, 26, 'window'), (45, 26, 'window')], th=t)
    s.arc('ring_b', 0, 0, R_, 77, 257, [(105, 24, 'window'), (150, 26, 'window'), (200, 26, 'window')], th=t)
    s.arc('ring_d', 0, 0, R_, 257, 283, [(270, 26, 'door')], th=t)
    s.wall('inde_a', (1.4, -3.5), (1.4, 3.5), [(-.6, 1.1, 'door'), (2.0, 1.0, 'door')], th=.14, ext=False, wm='vaeg_in')
    s.wall('inde_b', (1.4, .2), (3.7, .2), [(2.5, 1.0, 'door')], th=.14, ext=False, wm='vaeg_in')
    # sandkasse
    s.dbox(2.0, 1.7, .28, 2.5, 1.9, FZ, 'trae', .05); s.dbox(1.7, 1.4, .26, 2.5, 1.9, FZ + .06, 'sand', .02, seg=1)
    for i, (x, y, r) in enumerate([(2.0, 1.7, .22), (2.7, 2.2, .17), (3.0, 1.6, .12)]): s.db.cyl(r, r * 1.2, (x, y, FZ + .3), s.M('sand'), 10, r * .15)
    s.dcyl(.12, .16, 3.15, 2.45, FZ + .3, 'roed', 10, .09); s.dbox(.04, .04, .3, 3.15, 2.45, FZ + .42, 'moerk', .005, rot=.4)
    s.dbox(.06, .4, .04, 1.95, 2.55, FZ + .3, 'gul', .01, rot=.5)
    s.dbox(1.0, .1, 1.0, 3.35, 3.0, FZ, 'acc', .04); s.dsph(.13, 3.35, 2.93, FZ + .5, 'gul')     # skilt-klods "sandkasse mode"
    # labbord + kolber
    s.dbox(2.3, .8, .55, -1.5, 0.0, FZ, 'vaeg', .04); s.dbox(2.34, .84, .05, -1.5, 0, FZ + .55, 'top', .02)
    for i, c in enumerate(['groen2', 'pink', 'blaa']):
        s.db.sph(.14, (-2.3 + i * .5, 0.1, FZ + .74), s.M('glas'), (1, 1, 1), 10, 7); s.db.sph(.1, (-2.3 + i * .5, 0.1, FZ + .72), s.M(c), (1, 1, .8), 10, 7)
        s.dcyl(.045, .16, -2.3 + i * .5, 0.1, FZ + .87, 'glas', 8)
    s.dcyl(.12, .3, -.9, -.1, FZ + .6, 'metal', 10, .08); s.dsph(.12, -.9, -.1, FZ + .92, 'lilla')
    # stort glasrør-tårn med lysende væske
    s.dcyl(.5, .2, 3.1, -2.3, FZ, 'moerk', 12); s.dcyl(.4, 1.3, 3.1, -2.3, FZ + .2, 'glas', 12); s.dcyl(.34, .9, 3.1, -2.3, FZ + .2, 'groen2', 12)
    s.db.sph(.4, (3.1, -2.3, FZ + 1.52), s.M('glas'), (1, 1, .5), 12, 7)
    s.dsph(.1, 3.0, -2.25, FZ + .7, 'sne'); s.dsph(.08, 3.2, -2.3, FZ + 1.0, 'sne')
    s.dbox(.4, .06, .35, -3.0, 2.2, FZ + .55, 'sort', .02); s.dbox(.34, .01, .28, -3.0, 2.16, FZ + .57, 'skaerm', 0, seg=0)
    s.steps(0, -3.8, 1.8, 2, .4)
    door_marks(s, 0, -R_); s.mark('tavle', -1.8, -3.15, math.pi * .12 + math.pi)
    for p in [(-2.4, 1.9, 0), (-.5, 2.3, 0), (-2.9, -.4, math.pi / 2 * 1), (-.8, -1.6, 0), (.1, -2.5, 0)]: s.plads(*p)
    s.mark('sofa_plads', 2.5, -1.0, math.pi); s.mark('kaffe_plads', 2.5, -2.1)
    s.furn += [('sofa', 2.5, -1.0, math.pi), ('kaffemaskine', 2.0, -2.7, 0)]
    return s

# ---------------- 7. VAGTTAARN ----------------
def h_vagt():
    s = H('vagttaarn', 'vagt', std_cols('#d9dde8', '#f2b632', '#d5dbe6', '#e6e0d6', '#cfd8dc', trin='#9aa3b2', sockel='#6c7685', acc='#ef4b4b'))
    FZ = s.FZ; s.slab(-3.3, -2.8, 3.3, 2.8); s.patch(-3, -2.5, 3, -.9, 'g2'); s.patch(-3, -.9, 3, 2.5, 'g1')
    t = .2
    s.wall('syd', (-3, -2.5), (3, -2.5), [(1.8, 1.2, 'door'), (-1.8, 1.6, 'window'), (-.2, 1.2, 'window')], th=t)
    s.wall('nord', (-3, 2.5), (3, 2.5), [(-1.4, 1.0, 'window')], th=t)
    s.wall('vest', (-3, -2.5), (-3, 2.5), [(-1.2, 1.4, 'window'), (1.2, 1.4, 'window')], th=t)
    s.wall('oest', (3, -2.5), (3, 2.5), [(-.0, 1.0, 'window')], th=t)
    s.wall('inde', (-3, -.9), (3, -.9), [(-.5, 1.2, 'door')], th=.14, ext=False, wm='vaeg_in')
    # udkigstaarn (NO-hjoerne): 4 ben + platform + gelænder + trappe
    for x in (1.7, 2.9):
        for y in (1.1, 2.4): s.dcyl(.1, 2.6, x, y, FZ, 'top', 8)
    for z in (1.0, 1.9):
        for x in (1.7, 2.9): s.dbox(.05, 1.3, .05, x, 1.75, FZ + z, 'top', .01)
        for y in (1.1, 2.4): s.dbox(1.2, .05, .05, 2.3, y, FZ + z, 'top', .01)
    s.dbox(1.6, 1.7, .14, 2.3, 1.75, FZ + 2.6, 'sockel', .03)
    s.wall('udkig_raekke_a', (1.5, 1.0), (3.1, 1.0), [], h=.55, th=.06, z0=FZ + 2.74, wm='acc', tm='top', ext=False)
    s.wall('udkig_raekke_b', (1.5, 1.0), (1.5, 2.6), [], h=.55, th=.06, z0=FZ + 2.74, wm='acc', tm='top', ext=False)
    s.wall('udkig_raekke_c', (3.1, 1.0), (3.1, 2.6), [], h=.55, th=.06, z0=FZ + 2.74, wm='acc', tm='top', ext=False)
    s.wall('udkig_raekke_d', (1.5, 2.6), (3.1, 2.6), [], h=.55, th=.06, z0=FZ + 2.74, wm='acc', tm='top', ext=False)
    for i in range(10): s.db.box(.55, .26, .26 * (i + 1) - .0 + (0 if i else 0), (2.55, -1.55 + .26 * i, FZ), s.M('trin'), .012, 1)
    s.dsph(.28, 2.2, 1.9, FZ + 3.0, 'vit', (1, 1, 1)); s.dsph(.15, 2.2, 1.65, FZ + 3.02, 'blaa'); s.dsph(.07, 2.2, 1.56, FZ + 3.03, 'sort')   # det store øje
    s.dcyl(.16, .3, 2.8, 2.2, FZ + 2.74, 'moerk', 10); s.db.sph(.1, (2.8, 2.05, FZ + 3.1), s.M('lys'), (1, 1, 1), 10, 7)
    for i in range(6): s.dbox(.5, .04, .34, -2.5 + i * .55 if i < 5 else 0, 2.38, FZ + .45, 'sort', .02); s.dbox(.44, .01, .28, -2.5 + i * .55 if i < 5 else 0, 2.34, FZ + .48, 'skaerm', 0, seg=0)
    s.dbox(1.6, 1.1, .02, -1.2, -1.7, s.fl, 'acc', .005, seg=1)
    s.steps(1.8, -2.6, 1.4, 2, .4)
    door_marks(s, 1.8, -2.5); s.mark('tavle', 2.8, -1.95, -math.pi / 2)
    for p in [(-2.1, 1.9, 0), (-.4, 1.9, 0), (-2.1, .35, 0), (-.4, .35, 0)]: s.plads(*p)
    s.mark('sofa_plads', -1.9, -1.55, math.pi); s.mark('kaffe_plads', .6, -1.5)
    s.furn += [('sofa', -1.9, -1.55, math.pi), ('kaffemaskine', .6, -2.1, math.pi)]
    return s

HOUSES = [('hus_boss', h_boss), ('hus_L', h_L), ('hus_taarn', h_taarn), ('hus_glas', h_glas), ('hus_terrasse', h_terrasse), ('hus_lab', h_lab), ('vagttaarn', h_vagt)]

def build_huse(path=None):
    reset(); out = {}; x = 0
    for node, fn in HOUSES:
        s = fn().finish(); s.root.location = (x, 0, 0); out[node] = s; x += 16 if node == 'hus_boss' else 13
    n = tris([o for s in out.values() for o in descendants(s.root)])
    if path: export_glb(path, [s.root for s in out.values()])
    return out, n

# ---------- figurer (chibi, rigget) ----------
BONES = {   # navn: (hoved, hale, foraeldre)
    'hofte': ((0, 0, .30), (0, 0, .38), None), 'ryg': ((0, 0, .38), (0, 0, .60), 'hofte'), 'hoved': ((0, 0, .62), (0, 0, .95), 'ryg'),
    'arm_o_L': ((.21, 0, .56), (.21, 0, .39), 'ryg'), 'arm_u_L': ((.21, 0, .39), (.21, 0, .23), 'arm_o_L'),
    'arm_o_R': ((-.21, 0, .56), (-.21, 0, .39), 'ryg'), 'arm_u_R': ((-.21, 0, .39), (-.21, 0, .23), 'arm_o_R'),
    'ben_o_L': ((.09, 0, .30), (.09, 0, .16), 'hofte'), 'ben_u_L': ((.09, 0, .16), (.09, 0, .03), 'ben_o_L'),
    'ben_o_R': ((-.09, 0, .30), (-.09, 0, .16), 'hofte'), 'ben_u_R': ((-.09, 0, .16), (-.09, 0, .03), 'ben_o_R'),
}
TAIL = {'hale_0': ((0, .10, .31), (0, .30, .22), 'hofte'), 'hale_1': ((0, .30, .22), (0, .50, .15), 'hale_0'),
        'hale_2': ((0, .50, .15), (0, .68, .14), 'hale_1'), 'hale_3': ((0, .68, .14), (0, .84, .19), 'hale_2')}
FACE_KEYS = ['glad', 'koncentreret', 'sur', 'sover']

def make_armature(name, bones):
    ad = bpy.data.armatures.new(name); ao = bpy.data.objects.new(name, ad); link(ao)
    bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    for n, (h, t, p) in bones.items():
        eb = ad.edit_bones.new(n); eb.head = h; eb.tail = t
        if p: eb.parent = ad.edit_bones[p]; eb.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in ao.pose.bones: pb.rotation_mode = 'QUATERNION'
    return ao

def fmat(n, col, sfx, rough=.65, **k): return mat(n + sfx, col, rough, **k).name

def lerp3(a, b, t): return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))

def ell_y(c, s_, x, z):
    q = 1 - ((x - c[0]) / s_[0]) ** 2 - ((z - c[2]) / s_[2]) ** 2
    return c[1] - s_[1] * math.sqrt(max(q, 0.02))

def mouth_pts(c, s_, x0, zc, w, k, n=9):
    pts = []
    for i in range(n):
        x = x0 + (-w + 2 * w * i / (n - 1)); z = zc + k * (((x - x0) / w) ** 2 - .5)
        pts.append((x, ell_y(c, s_, x, z) + .004, z))
    return pts

MOUTH = {'base': (.06, .05), 'glad': (.078, .085), 'koncentreret': (.038, .0), 'sur': (.055, -.09), 'sover': (.02, -.02)}

def face_keys(head_obj, tags, mouth_args):
    me = head_obj.data; head_obj.shape_key_add(name='Basis', from_mix=False)
    base = [v.co.copy() for v in me.vertices]
    C = {k: sum((base[i] for i in tags[k]), Vector()) / len(tags[k]) for k in tags if k != 'mund'}
    def sz(co, c, f, dz=0): return Vector((co.x, co.y, c.z + (co.z - c.z) * f + dz))
    def rot(co, c, a):
        x, z = co.x - c.x, co.z - c.z; ca, sa = math.cos(a), math.sin(a)
        return Vector((c.x + x * ca - z * sa, co.y, c.z + x * sa + z * ca))
    # eye-faktor, brynhoejde, bryn-vinkel (positiv = indre ende ned), mund
    spec = {'glad': (.5, .004, .018, -.12), 'koncentreret': (.72, -.003, -.014, .22), 'sur': (.6, -.002, -.012, .5), 'sover': (.09, -.012, .006, -.15)}
    for key, (ef, edz, bdz, ba) in spec.items():
        sk = head_obj.shape_key_add(name=key, from_mix=False)
        for i, v in enumerate(me.vertices): sk.data[i].co = base[i]
        for sd in 'LR':
            for i in tags['oje_' + sd]: sk.data[i].co = sz(base[i], C['oje_' + sd], ef, edz)
            for i in tags['bryn_' + sd]:
                c = C['bryn_' + sd]; a = ba if sd == 'L' else -ba     # L: indre ende = -x
                sk.data[i].co = rot(base[i] + Vector((0, 0, bdz)), c + Vector((0, 0, bdz)), a * .6)
        w, k = MOUTH[key]
        for i, co in zip(tags['mund'], tube_coords(mouth_pts(*mouth_args, w, k), [.011] * 9, 4, (0, -1, 0))): sk.data[i].co = co
    for kb in head_obj.data.shape_keys.key_blocks: kb.value = 0.0
    head_obj.data.shape_keys.name = 'ansigt'

def build_figur(kind='std', sfx='', pal=None, loc=(0, 0, 0), rot=0.0):
    """kind: 'std' eller 'kharvox'. Returnerer dict med armature, objekter og navne."""
    K = kind == 'kharvox'
    pal = pal or {}
    HUD = fmat('hud', pal.get('hud', '#2f8f8c' if K else '#ffcf9f'), sfx); TOEJ = fmat('toej', pal.get('toej', '#1d2b53' if K else '#4a90e2'), sfx)
    HAAR = fmat('haar', pal.get('haar', '#1c2033' if K else '#6b3f26'), sfx)
    BUK = fmat('bukser', '#1d2b53' if K else '#46506a', sfx); SKO = fmat('sko', '#2a2f38', sfx)
    OJE = fmat('oje', '#2a1f3d', sfx, .25); OGL = fmat('oje_glans', '#ffffff', sfx, .2, emit='#ffffff', es=1.0)
    BRYN = fmat('bryn', '#3a2a20' if not K else '#17323a', sfx); MUND = fmat('mund', '#7a2d3a' if not K else '#14272b', sfx); KIND = fmat('kind', '#ff8fa3', sfx)
    bones = dict(BONES); bones.update(TAIL if K else {})
    ao = make_armature('figur' + sfx, bones)
    ao.location = loc; ao.rotation_euler = (0, 0, rot)
    out = dict(armature=ao, sfx=sfx, kind=kind, objs=[ao])
    # --- krop (rigid skinning pr. knogle) ---
    b = B()
    def lr(f):
        for sd, sx in (('L', 1), ('R', -1)): f(sd, sx)
    if not K:
        b.sph(.17, (0, 0, .33), BUK, (1.0, .82, .62), 10, 6, bone='hofte')
        b.sph(.19, (0, 0, .47), TOEJ, (1.0, .78, 1.08), 12, 8, bone='ryg')
        def limbs(sd, sx):
            b.sph(.06, (sx * .21, 0, .55), TOEJ, seg=6, rings=4, bone='arm_o_' + sd)
            b.cyl(.052, .18, (sx * .21, 0, .385), TOEJ, 8, r2=.046, bone='arm_o_' + sd)
            b.cyl(.044, .17, (sx * .21, 0, .225), HUD, 8, r2=.04, bone='arm_u_' + sd)
            b.sph(.056, (sx * .21, 0, .215), HUD, seg=7, rings=5, bone='arm_u_' + sd)
            b.cyl(.068, .15, (sx * .09, 0, .165), BUK, 8, r2=.058, bone='ben_o_' + sd)
            b.cyl(.056, .13, (sx * .09, 0, .045), BUK, 8, r2=.05, bone='ben_u_' + sd)
            b.sph(.07, (sx * .09, -.045, .045), SKO, (.9, 1.45, .72), 8, 5, bone='ben_u_' + sd)
        lr(limbs)
    else:
        b.box(.34, .26, .16, (0, 0, .24), BUK, .06, 2, bone='hofte')
        b.box(.42, .31, .34, (0, 0, .30), TOEJ, .1, 1, bone='ryg', smooth=True)
        b.box(.11, .02, .2, (0, -.152, .34), fmat('skjorte', '#fbfbf6', sfx), .01, 1, bone='ryg')
        b.box(.045, .016, .17, (0, -.162, .30), fmat('slips', '#8e1f3a', sfx), .006, 1, bone='ryg'); b.sph(.032, (0, -.16, .46), fmat('slips', '#8e1f3a', sfx), (1, .6, .8), 8, 6, bone='ryg')
        for z in (.33, .40): b.sph(.016, (.12, -.152, z), fmat('guld', '#f2b632', sfx, .35, metal=.5), seg=6, rings=4, bone='ryg')
        def limbs(sd, sx):
            b.sph(.07, (sx * .245, 0, .55), TOEJ, seg=8, rings=6, bone='arm_o_' + sd)
            b.cyl(.058, .18, (sx * .245, 0, .385), TOEJ, 8, r2=.052, bone='arm_o_' + sd)
            b.cyl(.05, .15, (sx * .245, 0, .235), TOEJ, 8, r2=.045, bone='arm_u_' + sd)
            b.cyl(.052, .025, (sx * .245, 0, .23), fmat('skjorte', '#fbfbf6', sfx), 8, bone='arm_u_' + sd)
            b.sph(.058, (sx * .245, 0, .205), HUD, seg=8, rings=6, bone='arm_u_' + sd)
            b.cyl(.075, .15, (sx * .1, 0, .165), BUK, 8, r2=.065, bone='ben_o_' + sd)
            b.cyl(.065, .06, (sx * .1, 0, .075), BUK, 8, r2=.058, bone='ben_u_' + sd)
            b.cyl(.052, .05, (sx * .1, 0, .035), HUD, 8, r2=.05, bone='ben_u_' + sd)
            HOV = fmat('hov', '#2d2a33', sfx, .5)
            for dx in (-.03, .03): b.box(.045, .1, .05, (sx * .1 + dx, -.04, 0), HOV, .015, 0, bone='ben_u_' + sd)
        lr(limbs)
        # hale (glat vaegtning mellem haleknogler)
        pts = [(0, .12, .30), (0, .30, .22), (0, .50, .15), (0, .68, .14), (0, .84, .19)]
        rad = [.095, .085, .065, .045, .02]
        pp = []; rr = []
        for i in range(len(pts) - 1):
            for j in range(2):
                t = j / 2; pp.append(lerp3(pts[i], pts[i + 1], t)); rr.append(rad[i] + (rad[i + 1] - rad[i]) * t)
        pp.append(pts[-1]); rr.append(rad[-1])
        def tw(y):
            u = min(3.0, max(0.0, 3.0 * (y - .12) / .72)); w = [max(0, 1 - abs(u - (j + .5))) for j in range(4)]; s_ = sum(w)
            return [('hale_%d' % j, w[j] / s_) for j in range(4) if w[j] > 0]
        for part, rs, off, col in (('top', 1.0, 0, HUD), ('bund', .78, -.3, fmat('guld', '#f2b632', sfx, .35, metal=.5))):
            piece = p_tube([(p[0], p[1], p[2] + off * r_) for p, r_ in zip(pp, rr)], [r_ * rs for r_ in rr], 6, (1, 0, 0), True)
            idx = b.add(piece, col, smooth=True); b.bm.verts.ensure_lookup_table()
            for v_ in idx: b.vw[v_] = tw(b.bm.verts[v_].co.y)
        b.sph(.028, (0, .86, .2), fmat('guld', '#f2b632', sfx, .35, metal=.5), (1, 1.3, 1), 6, 5, bone='hale_3')
    out['krop'] = b.obj('krop' + sfx, ao)
    # --- hoved + ansigt ---
    h = B(); hc = (0, 0, .80); hs = (.27, .26, .25) if not K else (.245, .26, .245)
    h.sph(1.0, hc, HUD, hs, 14 if not K else 12, 9 if not K else 9, bone='hoved')
    ex, ez = .105, .805 if not K else .835
    tags_ = {}
    if not K:
        for sd, sx in (('L', 1), ('R', -1)):
            ey = ell_y(hc, hs, sx * ex, ez)
            h.sph(.05, (sx * ex, ey + .012, ez), OJE, (.85, .55, 1.2), 8, 6, tag='oje_' + sd, bone='hoved')
            h.sph(.017, (sx * ex + .012, ey - .004, ez + .022), OGL, seg=5, rings=3, tag='oje_' + sd, bone='hoved')
            by = ell_y(hc, hs, sx * ex, ez + .085)
            h.box(.08, .016, .018, (sx * ex, by + .002, ez + .085), BRYN, .007, 0, tag='bryn_' + sd, bone='hoved')
            cy = ell_y(hc, hs, sx * .17, ez - .075)
            h.sph(.036, (sx * .175, cy + .012, ez - .075), KIND, (1, .35, .6), 6, 4, bone='hoved')
            h.sph(.05, (sx * .265, .0, .79), HUD, (.45, 1, 1), 6, 4, bone='hoved')
        margs = (hc, hs, 0.0, .685)
        h.add(p_tube(mouth_pts(*margs, *MOUTH['base']), [.011] * 9, 4, (0, -1, 0)), MUND, tag='mund', bone='hoved')
    else:
        mc, ms = (0, -.285, .745), (.125, .135, .1)
        h.sph(1.0, mc, HUD, ms, 10, 7, bone='hoved')
        for sx in (-1, 1): h.sph(.02, (sx * .045, -.404, .775), fmat('hov', '#2d2a33', sfx, .5), (1, .6, .8), 6, 5, bone='hoved')
        for sd, sx in (('L', 1), ('R', -1)):
            ey = ell_y(hc, hs, sx * ex, ez)
            h.sph(.043, (sx * ex, ey + .02, ez), fmat('oje_orange', '#ffb020', sfx, .3, emit='#ff9a10', es=1.3), (1, .5, .95), 8, 6, tag='oje_' + sd, bone='hoved')
            h.sph(.014, (sx * ex, ey - .002, ez), OJE, (.35, .4, 1.5), 6, 5, tag='oje_' + sd, bone='hoved')
            h.box(.1, .03, .028, (sx * ex, ey - .012, ez + .075), fmat('hud_m', '#216f6e', sfx), .01, 1, tag='bryn_' + sd, bone='hoved')
            for dz in (-.0,): pass
        margs = (mc, ms, 0.0, .705)
        h.add(p_tube(mouth_pts(*margs, *MOUTH['base']), [.011] * 9, 4, (0, -1, 0)), MUND, tag='mund', bone='hoved')
        # briller
        GL = fmat('briller', '#20242b', sfx, .4, metal=.3); fy = ell_y(hc, hs, ex, ez) - .035
        for sx in (-1, 1):
            x = sx * ex
            h.box(.16, .012, .012, (x, fy, ez + .052), GL, .004, 0, bone='hoved'); h.box(.16, .012, .012, (x, fy, ez - .058), GL, .004, 0, bone='hoved')
            h.box(.012, .012, .11, (x - .08, fy, ez - .056), GL, .004, 0, bone='hoved'); h.box(.012, .012, .11, (x + .08, fy, ez - .056), GL, .004, 0, bone='hoved')
            h.box(.012, .2, .012, (sx * .2, fy + .1, ez + .0), GL, .004, 0, rot=(0, 0, -sx * .22), bone='hoved')
        h.box(.07, .012, .012, (0, fy - .0, ez + .03), GL, .004, 0, bone='hoved')
        # horn
        HORN = fmat('horn', '#dccfae', sfx, .5)
        for sx in (-1, 1):
            hp = [(sx * .12, -.01, .96), (sx * .21, -.02, 1.02), (sx * .27, -.03, 1.10), (sx * .27, -.06, 1.18), (sx * .21, -.10, 1.24)]
            hp2 = []
            for i in range(len(hp) - 1):
                for j in range(2): hp2.append(lerp3(hp[i], hp[i + 1], j / 2))
            hp2.append(hp[-1])
            h.add(p_tube(hp2, [.062 - .05 * i / (len(hp2) - 1) for i in range(len(hp2))], 5, (0, 1, 0)), HORN, smooth=True, bone='hoved')
        for sx in (-1, 1): h.sph(.045, (sx * .245, .02, .79), HUD, (.5, 1, 1.2), 6, 4, bone='hoved')
    out['hoved'] = ho = h.obj('hoved_mesh' + sfx, ao)
    face_keys(ho, h.tags, margs)
    # --- haar ---
    hh = B()
    if not K:
        hh.add(p_dome(.285, 16, 10, lambda c: c.z > (.13 if c.y < 0 else .13 - 1.0 * c.y)), HAAR, (0, .015, .80), (0, 0, 0), (1.0, 1.02, 1.05), smooth=True, bone='hoved')
        hh.sph(.07, (.02, -.02, 1.065), HAAR, (.7, .7, 1.4), 8, 6, rot=(0, .5, 0), bone='hoved')
    else:
        hh.add(p_dome(.262, 16, 10, lambda c: c.z > (.09 if c.y < 0 else .09 - 1.2 * c.y)), HAAR, (0, .01, .81), (0, 0, 0), (.95, 1.0, .95), smooth=True, bone='hoved')
        for x in (-.09, 0, .09):
            hh.add(p_tube([(x, -.1, .99), (x, .08, 1.06), (x, .26, 1.02), (x, .36, .94)], [.04, .045, .035, .012], 5, (1, 0, 0)), HAAR, smooth=True, bone='hoved')
    out['haar'] = hh.obj('haar' + sfx, ao)
    # --- tilbehoer ---
    k = B(); kx = -.21 if not K else -.245
    k.box(.15, .012, .1, (kx, -.07, .17), fmat('kuvert', '#fff6df', sfx), .004, 0, bone='arm_u_R')
    k.box(.04, .014, .035, (kx + .035, -.077, .2), fmat('stempel', '#ef4b4b', sfx), .004, 0, bone='arm_u_R')
    out['kuvert'] = k.obj('kuvert' + sfx, ao)
    c = B(); c.cyl(.034, .06, (kx, -.06, .20), fmat('kop', '#ffffff', sfx), 10, r2=.028, bone='arm_u_R'); c.cyl(.027, .004, (kx, -.06, .259), fmat('kaffe', '#5a3420', sfx), 10, bone='arm_u_R')
    c.box(.025, .008, .03, (kx - .04, -.06, .22), fmat('kop', '#ffffff', sfx), .004, 0, bone='arm_u_R')
    out['kop'] = c.obj('kop' + sfx, ao)
    # --- skinning ---
    builders = {'krop': b, 'hoved': h, 'haar': hh, 'kuvert': k, 'kop': c}
    apply_weights(out, builders)
    out['objs'] += [out[x] for x in builders]
    return out

def apply_weights(out, builders):
    ao = out['armature']
    for key, bld in builders.items():
        o = out[key]; vgs = {}
        for vi, ws in bld.vw.items():
            for bn, w in ws:
                if bn not in vgs: vgs[bn] = o.vertex_groups.new(name=bn)
                vgs[bn].add([vi], w, 'REPLACE')
        md = o.modifiers.new('Armature', 'ARMATURE'); md.object = ao

# ---------- pose-motor ----------
def _rest(ao):
    return {pb.name: (pb.bone.matrix_local.to_3x3(), (pb.bone.tail_local - pb.bone.head_local).normalized()) for pb in ao.pose.bones}

def apply_pose(ao, pose, rest=None):
    rest = rest or _rest(ao)
    for pb in ao.pose.bones:
        M, d = rest[pb.name]; p = pose.get(pb.name, {})
        sgn = 1 if d.z > .2 else (-1 if d.z < -.2 else 1)
        s_ = 1 if pb.name.endswith('_L') else (-1 if pb.name.endswith('_R') else 0)
        rx = math.radians(p.get('fw', 0) * sgn + p.get('rx', 0)); ry = math.radians(p.get('side', 0) * s_ * sgn + p.get('roll', 0) + p.get('ry', 0)); rz = math.radians(p.get('yaw', 0))
        Rm = Euler((rx, ry, rz), 'XYZ').to_matrix()
        q = (M.inverted() @ Rm @ M).to_quaternion()
        pb.rotation_quaternion = q
        if pb.name == 'hofte': pb.location = M.inverted() @ Vector((p.get('lat', 0), -p.get('fwd', 0), p.get('up', 0)))

# ---------- animationer ----------
S = math.sin; PI2 = 2 * math.pi
def merge(*ds):
    out = {}
    for d in ds:
        for b_, p in d.items(): out.setdefault(b_, {}).update(p)
    return out
def both(**kw): return {'_L': dict(kw), '_R': dict(kw)}
def sym(base, **kw):
    d = {}
    for suf in ('_L', '_R'): d[base + suf] = dict(kw)
    return d

SIT = merge({'hofte': dict(up=-.02), 'ryg': dict(fw=6)}, sym('ben_o', fw=88, side=3), sym('ben_u', fw=-88))
def ease(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def c_idle(t):
    p = PI2 * t / 3
    return merge({'hofte': dict(up=.006 * S(2 * p)), 'ryg': dict(fw=1.5 * S(p)), 'hoved': dict(yaw=7 * S(p), fw=1.5 * S(2 * p))},
                 {'arm_o_L': dict(side=6 + 2 * S(p), fw=2 * S(p + 1)), 'arm_o_R': dict(side=6 - 2 * S(p), fw=-2 * S(p + 1))}, sym('arm_u', fw=6))

def walk(t, T, arm_amp=28, bob=.03):
    p = PI2 * t / T; l = S(p); r = -l
    d = {'hofte': dict(up=bob * abs(S(p)) - .01, yaw=7 * l, roll=2 * l), 'ryg': dict(yaw=-9 * l, fw=5), 'hoved': dict(yaw=5 * l)}
    d['ben_o_L'] = dict(fw=32 * l); d['ben_o_R'] = dict(fw=32 * r)
    d['ben_u_L'] = dict(fw=-8 - 42 * max(0, S(p + 1.3))); d['ben_u_R'] = dict(fw=-8 - 42 * max(0, S(p + 1.3 + math.pi)))
    d['arm_o_L'] = dict(fw=arm_amp * r, side=4); d['arm_o_R'] = dict(fw=arm_amp * l, side=4)
    d['arm_u_L'] = dict(fw=22 + 12 * max(0, -r)); d['arm_u_R'] = dict(fw=22 + 12 * max(0, -l))
    return d
def c_gaa(t): return walk(t, .8)
def c_kuvert(t):
    d = walk(t, .85, 18); p = PI2 * t / .85
    d['arm_o_R'] = dict(fw=58, side=-2); d['arm_u_R'] = dict(fw=42 + 2 * S(2 * p)); d['ryg'] = dict(yaw=-3 * S(p), fw=4)
    return d

def c_sid_tast(t):
    p = PI2 * t / .6
    return merge(SIT, {'ryg': dict(fw=9 + S(p) * .8), 'hoved': dict(fw=12, yaw=4 * S(p / 5)), 'hofte': dict(up=-.02)},
                 {'arm_o_L': dict(fw=52, side=-4), 'arm_o_R': dict(fw=52, side=-4), 'arm_u_L': dict(fw=50 + 9 * S(p)), 'arm_u_R': dict(fw=50 + 9 * S(p + math.pi))})
def c_sid_idle(t):
    p = PI2 * t / 3.2
    return merge(SIT, {'ryg': dict(fw=4 + 1.2 * S(p)), 'hoved': dict(yaw=14 * S(p), fw=3 + 2 * S(2 * p)), 'hofte': dict(up=-.02 + .004 * S(2 * p)),
                       'ben_u_L': dict(fw=-88 + 6 * max(0, S(p * 2))), 'ben_u_R': dict(fw=-88 + 6 * max(0, -S(p * 2)))},
                 {'arm_o_L': dict(fw=28, side=-2), 'arm_o_R': dict(fw=28, side=-2), 'arm_u_L': dict(fw=62 + 2 * S(p)), 'arm_u_R': dict(fw=62 + 2 * S(p))})
def c_sov(t):
    p = PI2 * t / 4
    return merge({'hofte': dict(fw=-90, yaw=90, up=-.165 + .004 * S(p)), 'ryg': dict(fw=1.5 * S(p)), 'hoved': dict(roll=9, fw=4, yaw=-10)},
                 sym('arm_o', fw=8, side=-8), sym('arm_u', fw=22, side=-62), sym('ben_o', fw=12, side=4), sym('ben_u', fw=-14))
def c_jubel(t):
    p = PI2 * t / .7; h = abs(S(p))
    d = merge({'hofte': dict(up=.11 * h - .02 + .0, roll=3 * S(p)), 'ryg': dict(fw=-4), 'hoved': dict(fw=-10, roll=6 * S(p))},
              sym('arm_o', side=148 + 14 * S(p + 1), fw=-6), sym('arm_u', fw=10), sym('ben_o', fw=-10 * h + 10, side=6), sym('ben_u', fw=-20 + 18 * h))
    d['arm_o_L']['side'] = 148 + 14 * S(p); d['arm_o_R']['side'] = 148 - 14 * S(p)
    return d
def c_hoved_i_haender(t):
    p = PI2 * t / 3
    return merge(SIT, {'ryg': dict(fw=14 + 2 * S(p)), 'hoved': dict(fw=12 + 3 * S(p), roll=3 * S(p / 2 + 1)), 'hofte': dict(up=-.02, fw=2)},
                 {'arm_o_L': dict(fw=70, side=30), 'arm_o_R': dict(fw=70, side=30), 'arm_u_L': dict(fw=118, side=-4), 'arm_u_R': dict(fw=118, side=-4)})
def c_vink(t):
    p = PI2 * t / 1.4
    return merge(c_idle(t * 3 / 1.4 * 0 + 0), {'arm_o_R': dict(side=125, fw=0), 'arm_u_R': dict(fw=-10 + 0, side=-30 + 28 * S(p * 2 + .5), roll=0), 'hoved': dict(roll=-8, yaw=-8 * 0, fw=0), 'ryg': dict(roll=-2), 'hofte': dict(up=0)})
def c_drik_kaffe(t):
    p = t / 4.0; up = ease((p - .12) / .16) - ease((p - .72) / .16)
    sip = ease((p - .44) / .06) - ease((p - .52) / .06)
    d = c_idle(t * 3 / 4); d = {k: dict(v) for k, v in d.items()}
    d['arm_o_R'] = dict(fw=38 * up, side=4); d['arm_u_R'] = dict(fw=6 + 102 * up)
    d['hoved'] = dict(fw=-9 * sip, yaw=3 * up); d['ryg'] = dict(fw=1.5 * S(PI2 * p) - 3 * sip)
    d['arm_u_L'] = dict(fw=35 * up + 6); d['arm_o_L'] = dict(side=6, fw=12 * up)
    return d
def c_snak(t):
    p = PI2 * t / 2.4
    return merge(c_idle(t * 3 / 2.4 * 0), {'arm_o_L': dict(fw=34 + 24 * S(p), side=14 + 8 * S(p + 1)), 'arm_o_R': dict(fw=40 + 22 * S(p + 2.2), side=16 + 8 * S(p + 3)),
                 'arm_u_L': dict(fw=62 + 28 * S(2 * p + 1)), 'arm_u_R': dict(fw=58 + 30 * S(2 * p + 2.6)),
                 'hoved': dict(yaw=12 * S(p), fw=3 + 5 * S(2 * p + 1)), 'ryg': dict(yaw=5 * S(p + .5), fw=3), 'hofte': dict(up=.005 * S(2 * p))})
def c_hale(t):
    return {}

def tail_motion(t, T, d, amp=1.0):
    p = PI2 * t / T
    for i in range(4):
        d.setdefault('hale_%d' % i, {}); d['hale_%d' % i]['yaw'] = amp * (9 + i * 2) * S(p * (3.0 * 1.0 / 1.0) - i * .9) if False else amp * (8 + 3 * i) * S(p - i * .8)
        d['hale_%d' % i]['rx'] = amp * (1.5 + i) * S(2 * p - i)
    return d

CLIPS = [  # navn, laengde (sek), funktion, loop
    ('idle', 3.0, c_idle), ('gaa', .8, c_gaa), ('sid_tast', .6, c_sid_tast), ('sid_idle', 3.2, c_sid_idle), ('sov', 4.0, c_sov),
    ('jubel', .7, c_jubel), ('hoved_i_haender', 3.0, c_hoved_i_haender), ('vink', 1.4, c_vink), ('drik_kaffe', 4.0, c_drik_kaffe),
    ('snak', 2.4, c_snak), ('bær_kuvert', .85, c_kuvert)]
CLIPS_K = CLIPS + [('hale_svaj', 3.0, c_hale)]

def clip_pose(name, t, kharvox=False):
    for n, T, fn in (CLIPS_K if kharvox else CLIPS):
        if n == name:
            d = fn(t % T) if True else {}
            d = {k: dict(v) for k, v in d.items()}
            if kharvox: tail_motion(t % T, T, d, 2.0 if n == 'hale_svaj' else .6)
            return d, T
    raise KeyError(name)

def bake_clips(out, kharvox=False):
    ao = out['armature']; rest = _rest(ao); ad = ao.animation_data_create(); fps = 24
    bpy.context.scene.render.fps = fps
    for name, T, fn in (CLIPS_K if kharvox else CLIPS):
        act = bpy.data.actions.new(name); ad.action = act; n = max(2, int(round(T * fps))); prev = {}
        for f in range(n + 1):
            d, _ = clip_pose(name, f / fps, kharvox)
            apply_pose(ao, d, rest)
            for pb in ao.pose.bones:
                q = pb.rotation_quaternion.copy()
                if pb.name in prev and prev[pb.name].dot(q) < 0: q.negate(); pb.rotation_quaternion = q
                prev[pb.name] = q.copy()
                pb.keyframe_insert('rotation_quaternion', frame=f + 1, group=pb.name)
                if pb.name == 'hofte': pb.keyframe_insert('location', frame=f + 1, group=pb.name)
        tr = ad.nla_tracks.new(); tr.name = name; st = tr.strips.new(name, 1, act); st.name = name
        ad.action = None
    apply_pose(ao, {}, rest)

def build_figurer(path=None, kharvox=False):
    reset()
    out = build_figur('kharvox' if kharvox else 'std', '', None)
    bake_clips(out, kharvox)
    if path: export_glb(path, [out['armature']], anim=True)
    return out

# ---------- rendering ----------
def setup_scene(res=(1200, 800), samples=24, sky=('#bfe3ff', '#eaf6ff'), sun_strength=3.6, sun_rot=(.9, .15, .6)):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4
    sc.cycles.transparent_max_bounces = 6
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    w = bpy.data.worlds.new('w'); w.use_nodes = True; sc.world = w
    n = w.node_tree.nodes; l = w.node_tree.links
    for x in list(n): n.remove(x)
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); ramp = n.new('ShaderNodeValToRGB'); bg = n.new('ShaderNodeBackground'); out = n.new('ShaderNodeOutputWorld')
    l.new(tc.outputs['Generated'], sep.inputs[0]); l.new(sep.outputs['Z'], ramp.inputs[0]); l.new(ramp.outputs[0], bg.inputs[0]); l.new(bg.outputs[0], out.inputs[0])
    ramp.color_ramp.elements[0].position = .35; ramp.color_ramp.elements[1].position = .75
    ramp.color_ramp.elements[0].color = (*lin(sky[1]), 1); ramp.color_ramp.elements[1].color = (*lin(sky[0]), 1)
    bg.inputs['Strength'].default_value = 1.1
    sd = bpy.data.lights.new('sol', 'SUN'); sd.energy = sun_strength; sd.angle = math.radians(6); sd.color = (1, .96, .88)
    so = bpy.data.objects.new('sol', sd); link(so); so.rotation_euler = sun_rot
    return sc

def camera(loc, target, ortho=None, lens=50, name='kam'):
    cd = bpy.data.cameras.new(name)
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else: cd.lens = lens
    co = bpy.data.objects.new(name, cd); link(co); co.location = loc
    d = Vector(target) - Vector(loc); co.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = co; cd.clip_end = 500; cd.clip_start = .05
    return co

def render(path):
    bpy.context.scene.render.filepath = path; bpy.context.scene.render.image_settings.file_format = 'PNG'
    bpy.ops.render.render(write_still=True)

# ---------- preview-by + hovedprogram ----------
PALS = [dict(hud='#ffcf9f', toej='#e5484d', haar='#6b3f26'), dict(hud='#c98f5e', toej='#2fb6b0', haar='#1c1c1c'), dict(hud='#ffd9b8', toej='#ffd23f', haar='#d9742b'),
        dict(hud='#8d5a3a', toej='#9d6be0', haar='#222222'), dict(hud='#f3c29a', toej='#4a90e2', haar='#b5432a'), dict(hud='#e0a878', toej='#7ed957', haar='#3b2a1a'),
        dict(hud='#ffcf9f', toej='#ff8fb8', haar='#f2c14e'), dict(hud='#b97a57', toej='#ff9a3c', haar='#2a2a35')]
_pc = [0, 0]
def person(clip, pos, rot, kind='std', t=None, key=None, pal=None, show=None):
    _pc[0] += 1; k = kind == 'kharvox'
    o = build_figur(kind, 'p%d' % _pc[0], None if k else (pal or PALS[_pc[0] % len(PALS)]), loc=pos, rot=rot)
    T = dict((n, T_) for n, T_, f in CLIPS_K)[clip]
    d, _ = clip_pose(clip, (t if t is not None else T * .37), k); apply_pose(o['armature'], d)
    o['kuvert'].hide_render = show != 'kuvert'; o['kop'].hide_render = show != 'kop'
    if key: o['hoved'].data.shape_keys.key_blocks[key].value = 1.0
    return o

def wpos(s, lx, ly, lz, lrot=0):
    M = Matrix.Translation(s.root.location) @ Matrix.Rotation(s.root.rotation_euler.z, 4, 'Z')
    return M @ Vector((lx, ly, lz)), s.root.rotation_euler.z + lrot

def stage_ground(size=90, snow=True):
    g = B(); g.box(size, size, .3, (0, 0, -.3), m('graes'), 0, 0); g.obj('grund')
    rnd = random.Random(21); s_ = B()
    for i in range(45):
        s_.sph(rnd.uniform(.7, 2.0), (rnd.uniform(-size / 2.3, size / 2.3), rnd.uniform(-size / 2.3, size / 2.3), -.02), m('sne'), (1, rnd.uniform(.6, 1.3), .05), 8, 4)
    s_.obj('sne_pletter')

def snow_flakes(n=220, ext=(-26, 26, -22, 26)):
    rnd = random.Random(5); b = B(); mat('flage', '#ffffff', 1, emit='#ffffff', es=3.0)
    for i in range(n): b.sph(rnd.uniform(.05, .1), (rnd.uniform(ext[0], ext[1]), rnd.uniform(ext[2], ext[3]), rnd.uniform(.3, 14)), 'flage', seg=4, rings=3)
    b.obj('sne_flager')

def build_by(path, res=(1200, 800), samples=24):
    reset(); _pc[0] = 0; stage_ground()
    pos = {'hus_boss': (0, 14.5), 'hus_L': (-14, 8.5), 'hus_taarn': (14, 8.5), 'hus_glas': (-16.5, -3), 'hus_terrasse': (16.5, -3.5), 'hus_lab': (-9.5, -14), 'vagttaarn': (9, -13)}
    H_ = {}
    f_torv('torv', None, (0, 0, 0)); f_fontaene('fontaene', None, (0, 0, .1))
    for node, fn in HOUSES:
        s = fn().finish(); x, y = pos[node]; u = Vector((-x, -y)).normalized()
        s.root.location = (x, y, 0); s.root.rotation_euler = (0, 0, math.atan2(u.x, -u.y)); furnish(s); H_[node] = s
    # veje fra torv til hver dør
    for node, s in H_.items():
        dpos, _ = wpos(s, s.door[0], s.door[1] - 1.0, 0); v = Vector((dpos.x, dpos.y)); L = v.length; dr = v / L
        a = Vector((dr.x * 4.2, dr.y * 4.2)); n = int(math.ceil((L - 4.2) / 4)); th = math.atan2(-dr.x, dr.y)
        for i in range(n):
            c = a + dr * (2 + 4 * i); _pc[1] += 1; f_vej('vej', None, (c.x, c.y, .0006 * _pc[1]), (0, 0, th))
    # indretning udenfor
    for (x, y, sz) in [(-6, 6.5, 1), (6, 6.5, 1.1), (-7.5, -6.5, 1.2), (7, -6.8, .9), (-22, 4, 1.3), (22, 3, 1.2), (-23, -10, 1.4), (23, -10, 1.3), (-4, 22, 1.2), (6, 22, 1.4), (-20, 18, 1.5), (20, 18, 1.3), (-2, -22, 1.2), (3, -21, 1.3)]:
        f_trae('trae', None, (x, y, 0), (0, 0, x), size=sz)
    for (x, y) in [(-8.5, 3.5), (-8.5, -3.8)]: f_trae_blomst('trae_blomst', None, (x, y, 0), size=.9)
    for (x, y) in [(8.5, 3.6), (8.8, -3.8)]: f_trae_blomst('trae_blomst', None, (x, y, 0), (0, 0, 1), size=1.0)
    for (x, y, r) in [(-3, 4.6, 0), (3, 4.6, 0), (-3, -4.8, math.pi), (3, -4.8, math.pi)]: f_baenk('baenk', None, (x, y, .08), (0, 0, r))
    for (x, y) in [(-4.4, 4.4), (4.4, 4.4), (-4.4, -4.4), (4.4, -4.4), (0, 8.6)]: f_gadelampe('gadelampe', None, (x, y, 0))
    f_kapel('kapel', None, (-24, 16, 0), (0, 0, -.5)); f_blomsterbue('blomsterbue', None, (-21, 12.3, 0), (0, 0, -.5))
    f_flyttebil('flyttebil', None, (6.3, 3.4, 0), (0, 0, math.pi / 2 - .2)); f_kassestabel('kassestabel', None, (3.3, 6.3, 0), (0, 0, .3))
    f_byggehegn('byggehegn', None, (22, -12.5, 0), (0, 0, .5)); f_kran('kran', None, (24.5, -16.5, 0), (0, 0, 2.2))
    for (x, y) in [(-18, 26), (14, 25), (-26, -20)]: f_sneplet('sneplet', None, (x, y, 0.0), (0, 0, x))
    vs = H_['vagttaarn']; p_, r_ = wpos(vs, 2.0, 1.9, vs.FZ + 2.74, 0); f_parabol('parabol', None, tuple(p_), (0, 0, r_ + .5))
    # figurer
    L = lambda node, lx, ly, lz, lr=0: wpos(H_[node], lx, ly, lz, lr)
    boss = H_['hus_boss']
    for i, (x, y, rot, z) in enumerate(boss.pl):
        p_, r_ = wpos(boss, x, y, z, rot)
        if i == 0: person('sid_tast', (p_.x, p_.y, p_.z + .0), r_, 'kharvox', t=.1)
        elif i in (1, 4): person(['sid_tast', 'sid_idle', 'hoved_i_haender', 'sid_tast', 'sid_tast'][i % 5], (p_.x, p_.y, p_.z), r_, t=(.1 if i % 5 in (0, 3, 4) else None))
    p_, r_ = wpos(boss, boss.sofa_plads[0], boss.sofa_plads[1], boss.fl + .3, 0); person('sov', tuple(p_), r_, key='sover')
    p_, r_ = wpos(boss, 2.4, -2.4, boss.fl, 0.3); person('bær_kuvert', tuple(p_), r_, show='kuvert', t=.2)
    for node, pls, clips in [('hus_L', [0, 4], ['sid_tast', 'sid_idle']), ('hus_taarn', [3], ['sid_idle']),
                             ('hus_glas', [1, 3], ['sid_tast', 'sid_idle']), ('hus_terrasse', [0, 3], ['sid_idle', 'sid_tast']),
                             ('hus_lab', [1, 3], ['hoved_i_haender', 'sid_tast']), ('vagttaarn', [0, 2], ['sid_tast', 'sid_idle'])]:
        s = H_[node]
        for pi, c in zip(pls, clips):
            x, y, rot, z = s.pl[pi]; p_, r_ = wpos(s, x, y, z, rot); person(c, tuple(p_), r_, t=(.1 if c == 'sid_tast' else None))
    s = H_['hus_L']; kp = s.kaffe_plads; p_, r_ = wpos(s, kp[0], kp[1], s.fl, math.pi); person('drik_kaffe', tuple(p_), r_, show='kop', t=2.1)
    # udenfor: torv
    person('jubel', (1.4, 0.2, .1), .5, t=.15); person('snak', (-1.6, 1.6, .1), -.6, t=.6); person('snak', (-2.5, 2.2, .1), -2.3, t=1.6)
    person('gaa', (-1.0, -5.6, 0), 0.2, t=.15); person('bær_kuvert', (4.5, 0.8, .0), -1.6, show='kuvert', t=.3)
    person('vink', (-1, -9.8, 0), .3, t=.35)
    snow_flakes(); print('CITY_TRIS', tris(bpy.data.objects), 'figurer', _pc[0]); import collections; cc = collections.Counter(); [cc.update({re.sub(r'[.0-9]+$', '', o.name).split('_')[0][:12]: tris([o])}) for o in bpy.data.objects if o.type == 'MESH']; print(cc.most_common(14))
    sc = setup_scene(res, samples); el = math.radians(41); az = math.radians(16); d = 90
    tgt = Vector((.5, 0.5, 0)); camera(tgt + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * d, tgt, ortho=45)
    render(path); return H_

def build_figurer_preview(path, res=(1200, 800), samples=24):
    reset(); _pc[0] = 0
    g = B(); g.box(60, 60, .2, (0, 0, -.2), m('graes'), 0, 0); g.obj('grund')
    sn = B(); rnd = random.Random(3)
    for i in range(26): sn.sph(rnd.uniform(.5, 1.2), (rnd.uniform(-7, 7), rnd.uniform(-3, 4), -.01), m('sne'), (1, 1, .04), 10, 5)
    sn.obj('sne')
    xs = [-2.9, -1.45, 0, 1.45]
    keys = ['glad', 'koncentreret', 'sur', 'sover']
    for x, k_, pal in zip(xs, keys, PALS):
        person('idle', (x - .55, 0, 0), -.15, key=k_, pal=pal, t=1.0)
    person('idle', (2.7, 0, 0), -.15, kind='kharvox', t=.8, key='glad')
    person('hoved_i_haender', (-3.5, -3.0, 0), .4, t=1.0, key='sur', pal=PALS[5]); person('jubel', (-1.6, -3.0, .0), .1, t=.14, key='glad', pal=PALS[6])
    person('vink', (0, -3.0, 0), .0, t=.35, key='glad', pal=PALS[7]); person('drik_kaffe', (1.6, -3.0, 0), -.2, t=2.1, show='kop', pal=PALS[4])
    person('bær_kuvert', (3.3, -3.0, 0), -.3, kind='kharvox', show='kuvert', t=.2)
    setup_scene(res, samples)
    camera((0.2, -9, 5.6), (0.2, -1.4, .7), ortho=8.2)
    render(path)

def build_hus_preview(path, res=(1200, 800), samples=24):
    reset(); _pc[0] = 0; stage_ground()
    s = h_boss().finish(); furnish(s); s.root.rotation_euler = (0, 0, 0)
    for i, (x, y, rot, z) in enumerate(s.pl):
        p_, r_ = wpos(s, x, y, z, rot)
        if i == 0: person('sid_tast', tuple(p_), r_, 'kharvox', t=.1)
        else: person(['sid_tast', 'sid_idle', 'hoved_i_haender', 'sid_tast', 'sid_tast'][i % 5], tuple(p_), r_, t=(.1 if i % 5 in (0, 3, 4) else None))
    p_, r_ = wpos(s, s.sofa_plads[0], s.sofa_plads[1], s.fl + .3, 0); person('sov', tuple(p_), r_, key='sover')
    p_, r_ = wpos(s, s.kaffe_plads[0], s.kaffe_plads[1], s.fl, math.pi); person('drik_kaffe', tuple(p_), r_, show='kop', t=2.1)
    p_, r_ = wpos(s, 2.4, -2.5, s.fl, 0.3); person('bær_kuvert', tuple(p_), r_, show='kuvert', t=.2)
    setup_scene(res, samples)
    tgt = Vector((.5, .4, .6)); el = math.radians(46); az = math.radians(14)
    camera(tgt + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * 40, tgt, ortho=12.6)
    render(path)

def checks():
    """Genindlaes GLB'erne og vis noder, clips, shape keys."""
    rep = {}
    for fn in ('huse', 'moebler', 'figurer', 'kharvox_chibi'):
        p = os.path.join(OUT, fn + '.glb')
        if not os.path.exists(p): continue
        d = open(p, 'rb').read(); ln, = struct.unpack('<I', d[12:16]); js = json.loads(d[20:20 + ln])
        reset(); bpy.ops.import_scene.gltf(filepath=p)
        r = dict(size=os.path.getsize(p), nodes=len(js['nodes']), meshes=len(js.get('meshes', [])), anims=[a['name'] for a in js.get('animations', [])],
                 morph=[m_.get('extras', {}).get('targetNames') for m_ in js.get('meshes', []) if m_.get('extras', {}).get('targetNames')],
                 draco='KHR_draco_mesh_compression' in js.get('extensionsUsed', []), tris=tris(bpy.data.objects))
        r['skins'] = len(js.get('skins', [])); r['names'] = sorted(n.get('name', '') for n in js['nodes'])
        rep[fn] = r
    return rep

def main(what):
    if what in ('huse', 'alle'): o, n = build_huse(os.path.join(OUT, 'huse.glb')); print('huse tris', n)
    if what in ('moebler', 'alle'): r, n = build_moebler(os.path.join(OUT, 'moebler.glb')); print('moebler tris', n)
    if what in ('figurer', 'alle'): o = build_figurer(os.path.join(OUT, 'figurer.glb'), False); print('figur tris', tris(o['objs']))
    if what in ('kharvox', 'alle'): o = build_figurer(os.path.join(OUT, 'kharvox_chibi.glb'), True); print('kharvox tris', tris(o['objs']))
    if what in ('preview', 'alle'):
        build_figurer_preview(os.path.join(OUT, 'preview_figurer.png')); build_hus_preview(os.path.join(OUT, 'preview_hus.png'))
        build_by(os.path.join(OUT, 'preview_by.png'))
    if what == 'preview_by': build_by(os.path.join(OUT, 'preview_by.png'))
    if what == 'preview_figurer': build_figurer_preview(os.path.join(OUT, 'preview_figurer.png'))
    if what == 'preview_hus': build_hus_preview(os.path.join(OUT, 'preview_hus.png'))
    if what == 'check':
        print(json.dumps(checks(), ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main(sys.argv[-1] if sys.argv[-1] in ('alle', 'huse', 'moebler', 'figurer', 'kharvox', 'preview', 'check', 'preview_by', 'preview_figurer', 'preview_hus') else 'alle')
