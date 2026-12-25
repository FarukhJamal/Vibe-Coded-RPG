# Geometry audit. audit(obj) returns numbers and lists; run as a script it reports the untouched sources.
import bpy, bmesh, sys, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V
def comps(bm):
    seen = set(); out = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; seen.add(f.index); c = []
        while st:
            g = st.pop(); c.append(g)
            for v in g.verts:
                for h in v.link_faces:
                    if h.index not in seen: seen.add(h.index); st.append(h)
        out.append(c)
    return sorted(out, key=len, reverse=True)
def loops(bm):
    E = {e for e in bm.edges if e.is_boundary}; out = []
    while E:
        e = E.pop(); ch = [e]; st = list(e.verts)
        while st:
            v = st.pop()
            for g in v.link_edges:
                if g in E: E.discard(g); ch.append(g); st.append(g.other_vert(v))
        out.append(ch)
    return sorted(out, key=lambda c: -sum(e.calc_length() for e in c))
def box(vs): P = np.array([v.co[:] for v in vs]); return P.min(0).round(4).tolist(), P.max(0).round(4).tolist()
def crossings(bm):
    "pairs of faces that cut each other without sharing a vertex"
    bm.faces.ensure_lookup_table(); T = BVHTree.FromBMesh(bm, epsilon=0.0); S = set()
    for a, b in T.overlap(T):
        if a < b and not ({v.index for v in bm.faces[a].verts} & {v.index for v in bm.faces[b].verts}): S.add((a, b))
    return S
def audit(me, name, full=True):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table(); R = dict(name=name, verts=len(bm.verts), faces=len(bm.faces), tris=sum(len(f.verts) - 2 for f in bm.faces), quads=sum(len(f.verts) == 4 for f in bm.faces))
    R['boundary_edges'] = sum(e.is_boundary for e in bm.edges); R['edges_3plus_faces'] = sum(len(e.link_faces) > 2 for e in bm.edges); R['wire_edges'] = sum(e.is_wire for e in bm.edges); R['loose_verts'] = sum(not v.link_edges for v in bm.verts)
    R['flipped_neighbours'] = sum(len(e.link_faces) == 2 and not e.is_contiguous for e in bm.edges); R['pinched_verts'] = sum(1 for v in bm.verts if not v.is_manifold and v.link_faces and not v.is_boundary and all(len(e.link_faces) == 2 for e in v.link_edges)); R['zero_area_faces'] = sum(f.calc_area() < 1e-10 for f in bm.faces)
    d = {}; 
    for f in bm.faces: k = tuple(sorted(v.index for v in f.verts)); d[k] = d.get(k, 0) + 1
    R['duplicate_faces'] = sum(n - 1 for n in d.values()); R['folded_quads'] = sum(1 for f in bm.faces if len(f.verts) == 4 and min((f.verts[(i + 1) % 4].co - f.verts[i].co).cross(f.verts[(i + 2) % 4].co - f.verts[(i + 1) % 4].co).dot(f.normal) for i in range(4)) < 0)
    if full:
        C = comps(bm); R['parts'] = len(C); R['part_list'] = [dict(faces=len(c), box=box({v for f in c for v in f.verts}), open=sum(e.is_boundary for e in {e for f in c for e in f.edges}), vol=sum((f.verts[0].co.cross(f.verts[i].co)).dot(f.verts[i + 1].co) / 6 for f in c for i in range(1, len(f.verts) - 1))) for c in C]
        L = loops(bm); R['open_loops'] = len(L); R['loop_list'] = [dict(edges=len(c), length=round(sum(e.calc_length() for e in c), 4), box=box({v for e in c for v in e.verts})) for c in L]
        X = crossings(bm); R['crossing_pairs'] = len(X); R['crossing_faces'] = len({i for p in X for i in p})
        for eps in (1e-6, 1e-5, 1e-4): R[f'near_dupes_{eps}'] = len(bmesh.ops.find_doubles(bm, verts=bm.verts, dist=eps)['targetmap'])
    bm.free(); return R
if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=os.path.join(V.W, 'ren_sources.blend')); L = bpy.data.objects['REN_RETOPO_SRC']; H = bpy.data.objects['REN_HIGH']
    r = audit(L.data, 'retopo'); json.dump(r, open(os.path.join(V.W, 'audit_before.json'), 'w'), indent=1); print('EB', {k: v for k, v in r.items() if not k.endswith('list')})
    for p in r['part_list'][:40]: print('EB part', p)
    for p in r['loop_list'][:60]: print('EB loop', p)
    # high poly: fast numpy version
    me = H.data; n = len(me.loops); lv = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', lv); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    u, inv = np.unique(np.round(co * 1e6).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); T = inv[lv].reshape(-1, 3); E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); k = E[:, 0].astype(np.int64) * len(u) + E[:, 1]; _, c = np.unique(k, return_counts=True)
    print('EB high: positions', len(u), 'of', len(co), 'edges', len(c), 'open', int((c == 1).sum()), '3+', int((c > 2).sum()), 'degenerate', int(((T[:, 0] == T[:, 1]) | (T[:, 1] == T[:, 2]) | (T[:, 0] == T[:, 2])).sum()))
    # distance between the two surfaces, both ways
    nv = np.empty(len(L.data.vertices) * 3, np.float32); L.data.vertices.foreach_get('co', nv); M = L.matrix_world
    from mathutils.kdtree import KDTree
    hb = BVHTree.FromPolygons([tuple(p) for p in u / 1e6], [tuple(int(x) for x in t) for t in T], all_triangles=True); D = np.array([hb.find_nearest(M @ v.co)[3] for v in L.data.vertices]); print('EB retopo vertices to high surface: mean %.5f median %.5f p95 %.5f p99 %.5f max %.5f' % (D.mean(), np.median(D), *np.percentile(D, [95, 99]), D.max()))
    lb = BVHTree.FromPolygons([M @ v.co for v in L.data.vertices], [tuple(p.vertices) for p in L.data.polygons]); s = np.random.default_rng(1).choice(len(u), 120000, replace=False); P = u[s] / 1e6; Q = np.array([lb.find_nearest(Vector(p))[3] for p in P]); print('EB high points to retopo: mean %.5f median %.5f p95 %.5f p99 %.5f max %.5f' % (Q.mean(), np.median(Q), *np.percentile(Q, [95, 99]), Q.max()))
    for nm, a, b in (('head z>.82', .82, 1.1), ('torso', .45, .82), ('legs', -1, .45)): q = Q[(P[:, 2] > a) & (P[:, 2] <= b)]; print('EB  ', nm, 'mean %.5f p95 %.5f max %.5f' % (q.mean(), np.percentile(q, 95), q.max()))
    # best rigid fit residual: is any offset, turn or scale left between them?
    N = [hb.find_nearest(M @ v.co)[0] for v in L.data.vertices]; A = np.array([(M @ v.co)[:] for v in L.data.vertices]); B = np.array([x[:] for x in N]); ok = D < np.percentile(D, 80); A, B = A[ok], B[ok]; ca, cb = A.mean(0), B.mean(0); U, S, Vt = np.linalg.svd((A - ca).T @ (B - cb)); R_ = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T; sc = S.sum() / ((A - ca) ** 2).sum(); print('EB fit: turn %.4f deg, scale %.5f, shift %s' % (math.degrees(math.acos(min(1, (np.trace(R_) - 1) / 2))), sc, (cb - R_ @ ca * sc).round(6).tolist()))
