# Phase 3, step 2: two separate eyeballs with a set-back iris and a clear front, and an upper lash edge. Saves ren_phase3.blend. Pictures: ren_phase3.py -- views...
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V, ren_phase2 as P2
W = V.W; T = os.path.join(W, 'phase3'); m = 1e-3; C = Vector((16.8, -40.0, 870.6)) * m; R = 13.2 * m; IR = math.asin(3.9 / 13.2); TH = math.radians(80); YAW = math.asin(1.0 / 13.2)
def img(p, cs): i = bpy.data.images.load(os.path.join(T, p), check_existing=True); i.colorspace_settings.name = cs; return i
def eye_material():
    a = bpy.data.materials.new('Ren_Eye'); a.use_nodes = True; nt = a.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    for f, k, cs in (('BaseColor', 'Base Color', 'sRGB'), ('Roughness', 'Roughness', 'Non-Color')): t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(f'Ren_Eye_{f}.png', cs); nt.links.new(t.outputs[0], b.inputs[k])
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img('Ren_Eye_Normal.png', 'Non-Color'); n = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal']); b.inputs['Specular IOR Level'].default_value = .2
    c = bpy.data.materials.new('Ren_Cornea'); c.use_nodes = True; nt = c.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img('Ren_Cornea_BaseColor.png', 'sRGB'); e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = .92; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(t.outputs[1], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .09; fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.22; m2 = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(fr.outputs[0], m2.inputs[0]); nt.links.new(mx.outputs[0], m2.inputs[1]); nt.links.new(gl.outputs[0], m2.inputs[2]); nt.links.new(m2.outputs[0], o.inputs[0]); c.surface_render_method = 'BLENDED'
    l = bpy.data.materials.new('Ren_Lash'); l.use_nodes = True; b = next(n for n in l.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.012, .008, .010, 1); b.inputs['Roughness'].default_value = .6; b.inputs['Specular IOR Level'].default_value = .2; return a, c, l
def eye(side, mats):
    "a ball seen from the pupil; +Y of the parts points out of the pupil"
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); K = 32
    def shell(prof, mat, flip_u):
        rows = []
        for th, r in prof:
            if th < 1e-6: rows.append(([bm.verts.new((0, 0, r))], th)); continue
            rows.append(([bm.verts.new((r * math.sin(th) * math.cos(2 * math.pi * k / K), r * math.sin(th) * math.sin(2 * math.pi * k / K), r * math.cos(th))) for k in range(K)], th))
        for (a, ta), (b, tb) in zip(rows, rows[1:]):
            for k in range(K):
                j = (k + 1) % K
                if len(a) == 1: vs, ks, ts = (a[0], b[k], b[j]), (k + .5, k, k + 1), (ta, tb, tb)
                elif len(b) == 1: vs, ks, ts = (a[k], b[0], a[j]), (k, k + .5, k + 1), (ta, tb, ta)
                else: vs, ks, ts = (a[k], b[k], b[j], a[j]), (k, k, k + 1, k + 1), (ta, tb, tb, ta)
                f = bm.faces.new(vs); f.material_index = mat; f.smooth = True
                for l, kk, t in zip(f.loops, ks, ts): q = min(t / TH, 1.) * .5; an = 2 * math.pi * kk / K; l[uv].uv = (.5 + q * math.cos(an) * (-1 if flip_u else 1), .5 + q * math.sin(an))
    dish = lambda q: R * (math.cos(IR) / math.cos(q * IR)) - .00028 * (1 - q ** 4)      # iris: nearly flat, a little behind the edge
    shell([(q * IR, dish(q)) for q in (0, .36, .62, .86)] + [(IR * q, R) for q in (1.03, 1.35, 1.9, 2.6, 3.4)] + [(a_, R) for a_ in (1.35, 1.75, 2.2, 2.7, math.pi)], 0, side < 0)
    shell([(q * IR, R + (.00022 * math.cos(q / 1.3 * math.pi / 2) ** 1.5 if q < 1.3 else 0) + .00003) for q in (0, .35, .7, 1.0, 1.3)] + [(IR * q, R + .00003) for q in (1.9, 2.6, 3.4)], 1, False)
    bm.normal_update(); me = bpy.data.meshes.new('Ren_Eye_' + 'LR'[side < 0]); bm.to_mesh(me); bm.free(); [me.materials.append(x) for x in mats[:2]]; o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o)
    f = Vector((side * math.sin(YAW), -math.cos(YAW), 0)); r = Vector((0, 0, 1)).cross(f) ; r = r if r.x > 0 else -r; u = Vector((0, 0, 1)); M = Matrix((r, u, f)).transposed()      # x: to the picture's right, y: up, z: out of the pupil
    if M.determinant() < 0: raise SystemExit('EB mirrored eye')
    me.transform(M.to_4x4()); o.location = (C.x * side, C.y, C.z); return o
def lash(o, side, mats):
    me = o.data; K = [x.value if isinstance(x.value, str) else x.value.decode() for x in me.attributes['kind'].data]; B = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons])
    P = [v.co.copy() for v, n in zip(me.vertices, K) if n == 'lid' and v.co.x > 0]; P = sorted([p for p in P if p.z > .8706 - .0002 + max(0, (p.x - .0105)) * .13 and p.x > .0108], key=lambda p: p.x); P = P + [Vector((30.6, -45.9, 874.2)) * m]; n = 26      # the lid edge of his left eye, drawn on for the small wing at the corner
    L = [0]; [L.append(L[-1] + (a - b).length) for a, b in zip(P[1:], P)]; L = np.array(L); Q = [Vector([np.interp(t * L[-1], L, [p[c] for p in P]) for c in range(3)]) for t in np.linspace(0, 1, n)]
    for _ in range(2): Q = [Q[0]] + [(a + b * 2 + c) / 4 for a, b, c in zip(Q, Q[1:], Q[2:])] + [Q[-1]]
    bm = bmesh.new(); rows = []
    for i, p in enumerate(Q):
        t = i / (n - 1); w = min(1, .12 + t / .30) * (1 if t < .80 else max(.0, 1 - ((t - .80) / .20) ** 1.6)); out = (p - C); out.z = 0; out.normalize(); q = Vector((p.x, 0, 0)) ; p = p.copy()
        if side < 0: p.x = -p.x; out.x = -out.x
        def skin(z, lift):
            s = Vector((p.x, p.y, z)) + out * .010; h = B.ray_cast(s, -out, .016); return (h[0] + out * lift) if h[0] and (h[0] - p).length < .0035 else Vector((p.x, p.y, z)) + out * lift
        top = skin(p.z + .00085 * w + .00008, .00006); base = p + out * .00004 - Vector((0, 0, .00012 * w)); tip = p + out * (.00095 * w + .00008) + Vector((0, 0, (.00062 + .00055 * t) * w)); rows.append([bm.verts.new(x) for x in (base, tip, top)])
    for a, b in zip(rows, rows[1:]):
        for k in range(3): j = (k + 1) % 3; bm.faces.new((a[k], b[k], b[j], a[j]))
    bm.faces.new(rows[0]); bm.faces.new(rows[-1][::-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces: f.smooth = True
    me = bpy.data.meshes.new('Ren_Lash_' + 'LR'[side < 0]); uv = bm.loops.layers.uv.new('UVMap'); [setattr(l[uv], 'uv', (.5, .5)) for f in bm.faces for l in f.loops]; bm.to_mesh(me); bm.free(); me.materials.append(mats[2]); x = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(x); return x
def load():
    o = P2.load(); [bpy.data.objects.remove(bpy.data.objects[n]) for n in ('EYE_L', 'EYE_R')]; mt = eye_material(); return o, [eye(1, mt), eye(-1, mt), lash(o, 1, mt), lash(o, -1, mt)]
if __name__ == '__main__':
    o, ex = load(); print('EB eye tris', [sum(len(p.vertices) - 2 for p in x.data.polygons) for x in ex]); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, 'ren_phase3.blend'), copy=True); a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; V.setup(samples=64); bpy.context.scene.cycles.transparent_max_bounces = 8; V.VIEWS.update(nk1=(62, .855, .10, 1.3, 0), nk2=(-62, .855, .10, 1.3, 0), eyes=(0, .872, .070, 2, 0), eyes3=(38, .872, .050, 1.5, 0), eyeL=(12, .8715, .032, 1.6, 0), neck=(0, .80, .09, 1.6, 0), nk3=(25, .862, .075, 1.6, 0), nose=(-22, .85, .04, 1.6, 0), hand=(0, .455, .60, 1.6, 0), feet=(20, .06, .25, 1.6, 0))
    for x in ex: x.visible_shadow = 'Eye' not in x.name
    for v in a: V.shoot(o, v, os.path.join(W, 'renders', 'wip', 'p3_' + v + '.png'), res=1000, extra=ex)
