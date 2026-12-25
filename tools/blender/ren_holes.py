# Which gaps can be seen, and what does the surface behind them look like on the high model?
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V, ren_audit as A
def high_bvh():
    me = bpy.data.objects['REN_HIGH'].data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv)
    return BVHTree.FromPolygons(co.reshape(-1, 3).tolist(), lv.reshape(-1, 3).tolist(), all_triangles=True)
G = 2.399963
DIRS = [Vector((math.sqrt(1 - z * z) * math.cos(i * G), math.sqrt(1 - z * z) * math.sin(i * G), z)) for i in range(160) for z in [1 - 2 * (i + .5) / 160]]
def seen(T, p, n):
    "share of the directions above the surface that lead out to open air"
    q = p + n * .0006; D = [d for d in DIRS if d.dot(n) > .1]; return sum(T.ray_cast(q, d, 3)[0] is None for d in D) / len(D)
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=os.path.join(V.W, 'ren_sources.blend')); L = bpy.data.objects['REN_RETOPO_SRC']; H = high_bvh(); bm = bmesh.new(); bm.from_mesh(L.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); lo = BVHTree.FromBMesh(bm)
    # sample the high surface: where is it far from the retopo, and is that place visible?
    me = bpy.data.objects['REN_HIGH'].data; rng = np.random.default_rng(3); ids = rng.choice(len(me.polygons), 60000, replace=False); out = []
    for i in ids:
        p = me.polygons[int(i)]; c = p.center; d = lo.find_nearest(c); s = d[1].dot(p.normal)
        if d[3] > .003 or s < .2: out.append((*c, d[3], s, seen(H, c, p.normal)))
    out = np.array(out); np.save(os.path.join(V.W, 'missing.npy'), out); vis = out[:, 5] > .08; print('EB high samples not matched by the retopo: %d of 60000, visible %d' % (len(out), vis.sum()))
    S = []
    for k, c in enumerate(A.loops(bm)):
        n = [seen(H, *(lambda r: (r[0], r[1]))(H.find_nearest((e.verts[0].co + e.verts[1].co) / 2))) for e in c]; S.append(dict(i=k, edges=len(c), length=sum(e.calc_length() for e in c), vis=float(np.mean(n)), vmax=float(np.max(n)), mid=list(np.mean([v.co[:] for e in c for v in e.verts], 0))))
    json.dump(S, open(os.path.join(V.W, 'loops.json'), 'w')); print('EB gaps', len(S), 'visible', sum(s['vmax'] > .08 for s in S), 'open edges on visible gaps', sum(s['edges'] for s in S if s['vmax'] > .08)); X = A.crossings(bm); xf = {i for p in X for i in p}
    # coloured picture: red bars = open edges, orange = faces cutting through each other
    o = L.copy(); o.data = L.data.copy(); o.name = 'MARKED'; bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); [o.data.materials.append(m) for m in (V.flat('M0', (.62, .62, .63)), V.flat('M1', (.95, .45, .08)))]
    for p in o.data.polygons: p.material_index = int(p.index in xf)
    cu = bpy.data.curves.new('gaps', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0007
    for e in bm.edges:
        if e.is_boundary: s = cu.splines.new('POLY'); s.points.add(1); s.points[0].co = (*e.verts[0].co, 1); s.points[1].co = (*e.verts[1].co, 1)
    g = bpy.data.objects.new('GAPS', cu); bpy.context.scene.collection.objects.link(g); m = V.flat('RED', (.9, .02, .02)); n = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); n.inputs['Emission Color'].default_value = (.9, .02, .02, 1); n.inputs['Emission Strength'].default_value = .6; cu.materials.append(m)
    V.setup(samples=24); R = os.path.join(V.W, 'renders', 'p1_before')
    for v in ('front', 'three', 'side', 'back', 'head_front', 'head_three', 'head_side', 'head_right', 'head_back', 'face'): V.shoot(o, v, f'{R}/{v}_marked.png')
