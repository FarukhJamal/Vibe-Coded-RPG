# Phase 1, step 3: repair the retopologised Ren.
# Damaged faces are cut out, the outline of each cut is traced over the high model, and the surface inside it is taken
# from the high model and simplified until it matches the density around it. Undamaged faces are never moved.
import bpy, bmesh, sys, os, math, json, time, heapq, faulthandler; faulthandler.enable()
import numpy as np
from mathutils import Vector
from mathutils.geometry import normal as fnormal
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V, ren_audit as A
T0 = time.time()
def log(*a): print('EB %5.0fs' % (time.time() - T0), *a, flush=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(V.W, 'ren_sources.blend')); SRC = bpy.data.objects['REN_RETOPO_SRC']
# ---- the high model as plain arrays, points at the same place counted once
me = bpy.data.objects['REN_HIGH'].data; co = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', co); f = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', f)
P, inv = np.unique(np.round(co.reshape(-1, 3), 7), axis=0, return_inverse=True); inv = inv.reshape(-1); F = inv[f].reshape(-1, 3).astype('i8'); N = len(P); HB = BVHTree.FromPolygons(P.tolist(), F.tolist(), all_triangles=True)
he = np.stack([F, np.roll(F, -1, 1)], 2).reshape(-1, 2); key = he[:, 0] * N + he[:, 1]; so = np.argsort(key); sk = key[so]; rk = he[:, 1] * N + he[:, 0]; ix = np.minimum(np.searchsorted(sk, rk), len(sk) - 1); twin = np.where(sk[ix] == rk, so[ix], -1)
def half(p, q): k = p * N + q; i = np.searchsorted(sk, k); return int(so[i]) if i < len(sk) and sk[i] == k else -1
o2 = np.argsort(he[:, 0], kind='stable'); nbr = he[o2, 1]; start = np.searchsorted(he[o2, 0], np.arange(N + 1)); log('high model ready', N, len(F), 'without partner', int((twin < 0).sum()))
def onto(p, n, r=.004, c=.3):
    h = HB.find_nearest(p)
    if h[0] and h[3] <= r and h[1].dot(n) > c: return h
    best = None
    for q in HB.find_nearest_range(p, r):
        if q[1].dot(n) > c and (best is None or q[3] < best[3]): best = q
    return best
# ---- the working copy
o = SRC.copy(); o.data = SRC.data.copy(); o.name = o.data.name = 'REN_REPAIRED'; bpy.context.scene.collection.objects.link(o)
bm = bmesh.new(); bm.from_mesh(o.data); TAG = bm.faces.layers.int.new('repair'); MOVED = bm.verts.layers.int.new('moved')     # repair: 0 original face, 1 rebuilt from the high model, 2 original face split along a seam
def refresh(): bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.verts.index_update(); bm.edges.index_update(); bm.faces.index_update(); bm.normal_update()
def state(t): refresh(); log(t, 'faces', len(bm.faces), 'tris', sum(len(f.verts) - 2 for f in bm.faces), 'open', sum(e.is_boundary for e in bm.edges), '3+', sum(len(e.link_faces) > 2 for e in bm.edges), 'bad pairs', sum(len(e.link_faces) == 2 and not e.is_contiguous for e in bm.edges))
def tidy():
    bad = [e for e in bm.edges if len(e.link_faces) > 2 or len(e.link_faces) == 2 and not e.is_contiguous]
    if bad: bmesh.ops.split_edges(bm, edges=bad); log('released', len(bad), 'overfull edges')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); refresh()
state('source')
# ---- 1. seams that were only cut, not lost: open edges that lie on each other and face opposite ways
par = {}
def root(v):
    while par.get(v, v) is not v: v = par[v]
    return v
kv = lambda v: tuple(round(c * 1e5) for c in v.co); E = {}
for e in bm.edges:
    if e.is_boundary: l = e.link_loops[0]; E.setdefault((kv(l.vert), kv(l.link_loop_next.vert)), []).append(l)
n = 0
for (a, b), ls in list(E.items()):
    other = E.get((b, a), [])
    if a < b or not other or a == b: continue
    ui, uj = set(), set()
    for s, i, j in sorted(((x.face.normal.dot(y.face.normal), i, j) for i, x in enumerate(ls) for j, y in enumerate(other)), reverse=True):
        if i in ui or j in uj or s < 0: continue
        ui.add(i); uj.add(j); x, y = ls[i], other[j]; n += 1
        for p, q in ((x.vert, y.link_loop_next.vert), (x.link_loop_next.vert, y.vert)):
            p, q = root(p), root(q)
            if p is not q: par[p] = q
bmesh.ops.weld_verts(bm, targetmap={v: root(v) for v in par if root(v) is not v}); refresh(); tidy(); state('stitched %d seam edges;' % n)
SI = bm.faces.layers.int.new('source_face')
for f in bm.faces: f[SI] = f.index
# ---- 2. which faces are damaged
def crossing(): refresh(); X = A.crossings(bm); return {i for p in X for i in p}
def fold(f): return len(f.verts) == 4 and min((f.verts[(i + 1) % 4].co - f.verts[i].co).cross(f.verts[(i + 2) % 4].co - f.verts[(i + 1) % 4].co).dot(f.normal) for i in range(4)) < 0
def damaged(rings=0):
    X = crossing(); bv = {v for e in bm.edges if e.is_boundary for v in e.verts}; D = {f.index for v in bv for f in v.link_faces} | X | {f.index for f in bm.faces if fold(f) or f.calc_area() < 1e-9}
    for _ in range(rings): D |= {g.index for i in D for v in bm.faces[i].verts for g in v.link_faces}
    return D
# ---- 3. outline of the cut, traced over the high model
def trace(D):
    "returns (ring path per directed edge, faces that must join the cut)"
    grow = {}; hv = {}; own = {}; block = {}
    def bad(f, why): grow.setdefault(why, set()).add(f)
    rim = [l for i in D for l in [None]]; R = []
    for e in bm.edges:
        k = [l for l in e.link_loops if l.face.index not in D]
        if len(k) == 1 and len(e.link_loops) == 2: R.append(k[0])
        elif len(k) == 1: bad(k[0].face.index, 'open')
    for l in R:
        for v in (l.vert, l.link_loop_next.vert):
            if v in hv: continue
            h = onto(v.co, v.normal, .0025, .45)
            if h is None: hv[v] = -1; [bad(f.index, 'far') for f in v.link_faces]; continue
            t = F[h[2]]; c = int(t[np.argmin(((P[t] - np.array(v.co)) ** 2).sum(1))])
            if c in own: [bad(f.index, 'shared') for w in (v, own[c]) for f in w.link_faces]; hv[v] = -1; continue
            own[c] = v; hv[v] = c
    paths = {}
    for l in sorted(R, key=lambda l: l.edge.calc_length()):
        a, b = l.vert, l.link_loop_next.vert; s, t = hv[a], hv[b]
        if s < 0 or t < 0: continue
        A0 = P[s].astype('f8'); B0 = P[t].astype('f8'); d = B0 - A0; L = np.linalg.norm(d); d = d / max(L, 1e-9); lim = 2.2 * L + .003; best = {s: 0.}; prev = {}; Q = [(L, 0., s)]; done = set(); ok = False
        while Q and len(done) < 9000:
            _, g, x = heapq.heappop(Q)
            if x in done: continue
            done.add(x)
            if x == t: ok = True; break
            nb = nbr[start[x]:start[x + 1]]; q = P[nb].astype('f8'); st = np.linalg.norm(q - P[x], axis=1); r = q - A0; off = np.linalg.norm(r - np.outer(np.clip(r @ d, 0, L), d), axis=1); gg = g + st * (1 + off / .0012); hh = np.linalg.norm(q - B0, axis=1)
            for y, c, h in zip(nb.tolist(), gg.tolist(), hh.tolist()):
                if y in done or (y != t and (y in own or y in block)) or c > lim * 3: continue
                if c < best.get(y, 1e9): best[y] = c; prev[y] = x; heapq.heappush(Q, (c + h, c, y))
        if not ok: bad(l.face.index, 'no way'); [bad(f.index, 'no way') for f in l.edge.link_faces]; continue
        p = [t]
        while p[-1] != s: p.append(prev[p[-1]])
        p.reverse()
        if np.linalg.norm(np.diff(P[p], axis=0), axis=1).sum() > 1.7 * L + .002: bad(l.face.index, 'detour')
        for x in p[1:-1]: block[x] = l
        paths[l] = p
    return paths, hv, grow
def inside(paths, D):
    "two floods start together, one from the kept side and one from the open side; where they meet without a wall the outline leaks"
    wall = np.zeros(len(he), bool); L = np.zeros(len(F), 'i1'); src = np.full(len(F), -1, 'i4'); seed = []; clash = set()
    for l, p in paths.items():
        for a, b in zip(p, p[1:]): i, j = half(a, b), half(b, a); wall[i] = wall[j] = True; L[i // 3] = 1; src[i // 3] = l.face.index; seed.append((j // 3, l.face.index))
    for t, f in seed:
        if L[t] == 1: clash |= {f, int(src[t])}
        else: L[t] = 2
    for f in bm.faces:
        if f.index in D: continue
        h = onto(f.calc_center_median(), f.normal, .006, .3)
        if h and L[h[2]] == 0: L[h[2]] = 1; src[h[2]] = f.index
    a, b = np.nonzero(L == 1)[0], np.nonzero(L == 2)[0]
    while len(a) or len(b):
        out = []
        for fr, k in ((a, 1), (b, 2)):
            h = (fr[:, None] * 3 + np.arange(3)).ravel(); h = h[~wall[h]]; t = twin[h] // 3; ok = L[t] == 0; t, h = t[ok], h[ok]; L[t] = k; src[t] = src[h // 3]; out.append(np.unique(t))
        a, b = out
    h = np.nonzero(~wall & (np.repeat(L, 3) == 1) & (L[twin // 3] == 2))[0]; leak = {int(x) for x in np.unique(src[h // 3]) if x >= 0}
    return L == 2, (leak | clash) - D, len(h)
D = damaged(); CACHE = os.path.join(V.W, 'cut.json')
if '--fresh' not in sys.argv and os.path.exists(CACHE): D |= set(json.load(open(CACHE)).get('faces', []))
def islands(D, few=12):
    "kept faces cut off from the rest are not worth keeping"
    left = {f.index for f in bm.faces} - D; out = set()
    while left:
        i = left.pop(); st = [i]; c = {i}
        while st:
            for e in bm.faces[st.pop()].edges:
                for g in e.link_faces:
                    if g.index in left: left.discard(g.index); c.add(g.index); st.append(g.index)
        if len(c) < few: out |= c
    return out
# places picked by eye where kept faces bridge a deep seam between two locks: view azimuth, height, sideways offset, radius
for az, z, side, rad in ((-10, .898, -.0165, .013), (-10, .9235, -.008, .006), (-10, .908, -.006, .012), (-10, .906, -.018, .011), (-10, .895, -.004, .009)):
    a = math.radians(az); d = Vector((math.sin(a), -math.cos(a), 0)); q = Vector((math.cos(a), math.sin(a), 0)) * side + Vector((0, 0, z)) + d; h = HB.ray_cast(q, -d); more = {f.index for f in bm.faces if (f.calc_center_median() - h[0]).length < rad}; log('picked spot', [round(c, 3) for c in h[0]], 'faces', len(more - D)); D |= more
def front_off(c): return max(abs(c.x) - .021, c.y + .055, .846 - c.z, c.z - .884, 0)     # distance outside the nose and mouth, which wait for phase 2
torn = {f.index for e in bm.edges if e.is_boundary for v in e.verts for f in v.link_faces}
calm = {f.index for f in bm.faces if front_off(f.calc_center_median()) == 0 and f.index not in torn}; log('nose and mouth faces that are only touching, not torn', len(calm & D), 'torn', len({i for i in torn if front_off(bm.faces[i].calc_center_median()) == 0})); D -= calm
leaks = 0
for turn in range(60):
    D |= islands(D)
    paths, hv, grow = trace(D); add = set().union(*grow.values()) - D if grow else set(); M = None
    if not add: M, add, leaks = inside(paths, D); grow = dict(leak=add)
    elif len(add) < 8: add |= {g.index for i in add for v in bm.faces[i].verts for g in v.link_faces} - D
    log('cut', turn, 'faces', len(D), 'outline', len(paths), 'grow', {k: len(v - D) for k, v in grow.items()}, 'surface to take', None if M is None else int(M.sum()))
    if not add: break
    D |= add; NOTE = [[round(c, 3) for c in bm.faces[i].calc_center_median()] for i in list(add)[:4]]
    if M is not None: log('   leak length', leaks, NOTE)
json.dump(dict(cut=len(D), take=int(M.sum()), faces=sorted(D)), open(CACHE, 'w')); np.save(os.path.join(V.W, 'cut_mask.npy'), M)
# ---- 3b. the kept faces around a cut settle onto the original surface, so that old and new meet without a step
near = {}; fr = {v for i in D for v in bm.faces[i].verts}
for k in range(7):
    for v in fr: near.setdefault(v, k)
    fr = {e.other_vert(v) for v in fr for e in v.link_edges} - set(near)
SHARE = [1, 1, 1, 1, .75, .5, .25]; was = {v: v.co.copy() for v in near}; goal = {}
for v, k in near.items():
    if hv.get(v, -1) >= 0: goal[v] = Vector(P[hv[v]]); continue
    t = min(front_off(v.co) / .014, 1); t = t * t * (3 - 2 * t); h = onto(v.co, v.normal, .0055, .35) if t > 0 else None
    if h: goal[v] = v.co.lerp(h[0], SHARE[k] * t)
fn0 = {f: f.normal.copy() for v in near for f in v.link_faces if f.index not in D}
for v, g in goal.items(): v.co = g; v[MOVED] = 1
for _ in range(12):
    bad = [f for f, n in fn0.items() if fnormal([v.co for v in f.verts]).dot(n) < .35 or fold(f)]; mv = {v for f in bad for v in f.verts if v in goal and hv.get(v, -1) < 0}
    if not mv: break
    for v in mv: v.co = v.co.lerp(was[v], .4)
bm.normal_update(); d = [(v.co - was[v]).length for v in goal]; log('settled', len(goal), 'points, mean %.5f most %.5f' % (np.mean(d), max(d)), 'faces still strained', len(bad))
# ---- 4. simplify the pieces: outline corners stay where the kept mesh has them, everything between follows the surface
corner = {c: v for v, c in hv.items() if c >= 0}; chain = {}
for l, p in paths.items():
    for i, x in enumerate(p[1:-1], 1): chain[x] = l
T = F[M]; ids = np.unique(T); re = np.full(N, -1); re[ids] = np.arange(len(ids)); T = re[T]; m = bpy.data.meshes.new('piece'); m.from_pydata(P[ids].tolist(), [], T.tolist()); q = bpy.data.objects.new('piece', m); bpy.context.scene.collection.objects.link(q)
edge = np.isin(ids, np.array(sorted(set(corner) | set(chain)))); q.vertex_groups.new(name='free').add(np.nonzero(~edge)[0].tolist(), 1., 'ADD'); at = m.attributes.new('hid', 'INT', 'POINT'); at.data.foreach_set('value', np.where(edge, ids, -1).astype('i4'))
want = 60000; dm = q.modifiers.new('d', 'DECIMATE'); dm.vertex_group = 'free'; dm.vertex_group_factor = 1.; dm.ratio = min(1., (want + 2 * edge.sum()) / len(T)); q2 = q.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); hid = np.empty(len(q2.vertices), 'i4'); q2.attributes['hid'].data.foreach_get('value', hid)
got = {int(h) for h in hid if h >= 0}; log('piece', len(T), '->', len(q2.polygons), 'outline points', int(edge.sum()), 'kept', len(got))
X = [v.co.copy() for v in q2.vertices]; H_ = hid.tolist(); fc = {i: list(p.vertices) for i, p in enumerate(q2.polygons) if len(set(p.vertices)) == 3}; vf = [set() for _ in X]
for i, t in fc.items():
    for v in t: vf[v].add(i)
kind = [0 if h < 0 else 2 if h in corner else 1 for h in H_]; by = {h: i for i, h in enumerate(H_) if h >= 0}
for i, k in enumerate(kind):
    if k == 2: X[i] = corner[H_[i]].co.copy()
Qd = [np.zeros((4, 4)) for _ in X]
def fn(t): return (X[t[1]] - X[t[0]]).cross(X[t[2]] - X[t[0]])
for t in fc.values():
    c = fn(t); a = c.length / 2
    if a > 1e-14: u = c.normalized(); pl = np.array([*u, -u.dot(X[t[0]])]); [Qd.__setitem__(v, Qd[v] + a * np.outer(pl, pl)) for v in t]
def ring(v): return {w for i in vf[v] for w in fc[i]} - {v}
def collapse(a, b, pos, strict=.2, dry=False):
    "b into a"
    sh = vf[a] & vf[b]; ap = {w for i in sh for w in fc[i]} - {a, b}
    if not sh or (ring(a) & ring(b)) != ap or len(vf[a]) + len(vf[b]) - 2 * len(sh) < 1: return False
    for v in (a, b):
        for i in vf[v] - sh:
            t = fc[i]; n0 = fn(t); s = [pos if w == v else X[w] for w in t]; n1 = (s[1] - s[0]).cross(s[2] - s[0])
            if n0.length > 1e-13 and strict > -1 and n0.normalized().dot(n1.normalized()) < strict: return False
            if n1.length < 1e-12: return False
    if dry: return True
    X[a] = pos; Qd[a] = Qd[a] + Qd[b]
    for i in sh:
        for w in fc[i]: vf[w].discard(i)
        del fc[i]
    for i in list(vf[b]): fc[i] = [a if w == b else w for w in fc[i]]; vf[a].add(i)
    vf[b].clear(); return True
seq = {}     # what is left of each traced edge
for l, p in paths.items(): seq[l] = [by[x] for x in p if x in by]
def pull(strict):
    n = 0
    for l, s in seq.items():
        while len(s) > 2:
            hit = False
            for k in sorted(range(1, len(s) - 1), key=lambda k: min(k, len(s) - 1 - k)):
                for j in ((k - 1, k + 1) if k < len(s) / 2 else (k + 1, k - 1)):
                    if collapse(s[j], s[k], X[s[j]] if kind[s[j]] == 2 else (X[s[j]] + X[s[k]]) / 2, strict): s.pop(k); hit = True; n += 1; break
                if hit: break
            if not hit: break
    return n
for st in (.5, .2, 0., -.5): log('outline points drawn in', pull(st), 'left', sum(len(s) - 2 for s in seq.values()))
TOL, LONG = float(os.environ.get('TOL', .00045)), .012
def simplify(tol, long, cap):
    def cost(a, b):
        if kind[a] and kind[b]: return None
        if kind[a]: a, b = a, b
        elif kind[b]: a, b = b, a
        L = (X[a] - X[b]).length
        if L > long: return None
        q = Qd[a] + Qd[b]; c = [X[a]] if kind[a] else [(X[a] + X[b]) / 2, X[a], X[b]]; e = [(np.array([*p, 1.]) @ q @ np.array([*p, 1.])) for p in c]; k = int(np.argmin(e)); w = sum(fn(fc[i]).length for v in (a, b) for i in vf[v]) / 6 + 1e-12; d = math.sqrt(max(e[k], 0) / w)
        return (d + .02 * L, d, a, b, c[k]) if d < tol * (.6 if X[a].z > .835 else 1.45) else None
    S = [0] * len(X); Q = []
    def push(v):
        for w in ring(v):
            r = cost(v, w)
            if r: heapq.heappush(Q, (r[0], r[2], r[3], S[r[2]], S[r[3]], tuple(r[4])))
    for v in range(len(X)):
        if vf[v]:
            for w in ring(v):
                if v < w:
                    r = cost(v, w)
                    if r: heapq.heappush(Q, (r[0], r[2], r[3], S[r[2]], S[r[3]], tuple(r[4])))
    n = 0
    while Q and len(fc) > cap:
        _, a, b, sa, sb, p = heapq.heappop(Q)
        if S[a] != sa or S[b] != sb or not vf[a] or not vf[b]: continue
        if len(ring(a) | ring(b)) > 13: continue
        if collapse(a, b, Vector(p)): S[a] += 1; S[b] += 1; n += 1; push(a)
    return n
log('drawn together', simplify(TOL, LONG, 0), 'faces', len(fc))
for st in (.2, 0., -.5): log('outline points drawn in', pull(st), 'left', sum(len(s) - 2 for s in seq.values()))
log('drawn together', simplify(TOL, LONG, 0), 'faces', len(fc))
def pockets():
    "two faces back to back on the same three points enclose nothing: take both away"
    by3 = {}; n = 0
    for i, t in fc.items(): by3.setdefault(tuple(sorted(t)), []).append(i)
    for g in by3.values():
        if len(g) > 1:
            for i in g[:len(g) // 2 * 2]:
                for w in fc[i]: vf[w].discard(i)
                del fc[i]; n += 1
    return n
log('empty pockets removed', pockets(), 'again', pockets())
# ---- 5. put the pieces in
kept = {l: (l.vert, l.link_loop_next.vert, l.face) for l in seq}; todo = [(kept[l], s) for l, s in seq.items() if len(s) > 2]; log('outline edges that keep an extra point', len(todo))
bv = {}
for i, k in enumerate(kind):
    if vf[i]: bv[i] = corner[H_[i]] if k == 2 else bm.verts.new(X[i])
split = {}
for (a, b, f), s in todo: split.setdefault(f, []).append((a, b, [bv[x] for x in s[1:-1]]))
new = []; dead = [bm.faces[i] for i in D]
for f, L_ in split.items():
    r = []; mp = {(a, b): x for a, b, x in L_}
    for l in f.loops: r.append(l.vert); r += mp.get((l.vert, l.link_loop_next.vert), [])
    g = bm.faces.new(r, f); g[TAG] = 2; dead.append(f)
bmesh.ops.delete(bm, geom=dead, context='FACES_ONLY')
twice = 0
for t in fc.values():
    t = [bv[x] for x in t]; g = bm.faces.get(t)
    if g: twice += 1; log('   same corners as a kept face at', [round(c, 3) for c in g.calc_center_median()]); bm.faces.remove(g); continue
    g = bm.faces.new(t); g[TAG] = 1; g.smooth = True; new.append(g)
bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES'); tidy(); state('pieces in')
# ---- 6. even out the triangles of the new pieces and pair them up again
piece = [f for f in bm.faces if f[TAG] == 1]
for _ in range(6):
    n = 0
    for e in bm.edges:
        if len(e.link_faces) != 2 or any(len(f.verts) != 3 or f[TAG] != 1 for f in e.link_faces): continue
        f, g = e.link_faces; a, b = e.verts; c = next(v for v in f.verts if v not in e.verts); d = next(v for v in g.verts if v not in e.verts)
        if c is d or bm.edges.get((c, d)): continue
        ang = lambda x, y, z: (x.co - y.co).angle(z.co - y.co, 0.)
        if ang(a, c, b) + ang(a, d, b) < math.pi + .05 or f.normal.dot(g.normal) < .985: continue
        l = next(l for l in f.loops if l.vert is a); fwd = l.link_loop_next.vert is b; x, y = (a, b) if fwd else (b, a)      # f: x y c, g: y x d
        n1, n2 = fnormal((x.co, d.co, c.co)), fnormal((d.co, y.co, c.co)); m = f.normal + g.normal
        if n1.dot(m) < 1.6 or n2.dot(m) < 1.6: continue
        r_ = bmesh.ops.rotate_edges(bm, edges=[e], use_ccw=False); n += 1
    bm.normal_update()
    if not n: break
piece = [f for f in bm.faces if f[TAG] == 1]; k = len(piece); bmesh.ops.join_triangles(bm, faces=piece, angle_face_threshold=.35, angle_shape_threshold=.7, topology_influence=0., deselect_joined=False); refresh(); log('new faces', k, '->', sum(f[TAG] == 1 for f in bm.faces)); state('paired')
C = A.comps(bm); log('parts', [len(c) for c in C]); small = [f for c in C[1:] if len(c) < 60 for f in c]; bmesh.ops.delete(bm, geom=small, context='FACES') if small else None; refresh()
def unfold():
    fo = [f for f in bm.faces if fold(f)]
    if fo: bmesh.ops.triangulate(bm, faces=fo, quad_method='SHORT_EDGE')
    refresh(); return len(fo)
log('folded quads split', unfold())
# ---- 7. layers that still cut through each other: tiny moves of the points involved, only when they help
def cross2(): refresh(); X = A.crossings(bm); return X, {i for p in X for i in p}
def share(f, g): return any(v in g.verts for v in f.verts)
def hits(T, fs, own):
    "how many faces of the rest do these faces cut (faces that touch are not counted)"
    vs = []; ix = {}; ps = []
    for f in fs:
        for v in f.verts:
            if v not in ix: ix[v] = len(vs); vs.append(v.co)
        ps.append([ix[v] for v in f.verts])
    n = 0; t = BVHTree.FromPolygons(vs, ps)
    for a, b in t.overlap(T):
        if b not in own and not share(fs[a], bm.faces[b]): n += 1
    for a, b in t.overlap(t):
        if a < b and not share(fs[a], fs[b]): n += 1
    return n
def gap(p, n): h = onto(p, n, .006, 0.); return h[3] if h else .006
def untangle(rounds=8, reach=.0032):
    X, F = cross2(); log('  crossing', len(X), 'pairs,', len(F), 'faces')
    for k in range(rounds):
        if not F: break
        T = BVHTree.FromBMesh(bm); mv = 0; done = set(); vs = list({v for i in F for v in bm.faces[i].verts}); np.random.default_rng(k).shuffle(vs)
        for v in vs:
            fs = list(v.link_faces); own = {f.index for f in fs}
            if done & own: continue
            p0 = v.co.copy(); n = v.normal.copy(); b0 = hits(T, fs, own)
            if not b0: continue
            g0 = gap(p0, n); nb = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges); h = onto(p0, n, .004); tr = [p0 + n * s * d for d in (.0003, .0007, .0013, .0021, reach) for s in (1, -1)] + [p0.lerp(nb, t) for t in (.25, .5)]
            if h: tr += [h[0].copy(), h[0] + n * .0004, h[0] - n * .0004]
            best = (b0, 0, p0)
            for q in tr:
                v.co = q; bad = any(f.normal.dot(fnormal([x.co for x in f.verts])) < .3 for f in fs); 
                if bad: continue
                b = hits(T, fs, own)
                if b >= b0: continue
                c = (q - p0).length + 1.5 * max(0, gap(q, n) - g0)
                if c < .0045 and (b, c) < best[:2]: best = (b, c, q.copy())
            v.co = best[2]
            if best[2] is not p0: v[MOVED] = 1; mv += 1; done |= own; [f.normal_update() for f in fs]
        X, F = cross2(); log('  round', k, 'moved', mv, '-> crossing', len(X), 'pairs,', len(F), 'faces')
        if not mv: break
    return F
def shift(rounds=6):
    "the same, but a whole face moves with its corners; for places where one point alone cannot help"
    X, F = cross2()
    for k in range(rounds):
        T = BVHTree.FromBMesh(bm); mv = 0; done = set()
        for i in sorted(F):
            c = bm.faces[i]; grp = list(c.verts); fs = list({f for v in grp for f in v.link_faces}); own = {f.index for f in fs}
            if done & own: continue
            P = [v.co.copy() for v in grp]; N = [v.normal.copy() for v in grp]; b0 = hits(T, fs, own)
            if not b0: continue
            best = (b0, 0, P); g0 = sum(gap(p, n) for p, n in zip(P, N)) / len(P); tr = [[p + c.normal * s * d for p in P] for d in (.0004, .0009, .0016, .0026, .0036) for s in (1, -1)] + [[p + n * s * d for p, n in zip(P, N)] for d in (.0006, .0014, .0026) for s in (1, -1)]
            m = c.calc_center_median(); tr += [[p.lerp(m, t) for p in P] for t in (.15, .35)]
            for Q in tr:
                for v, q in zip(grp, Q): v.co = q
                if any(f.normal.dot(fnormal([x.co for x in f.verts])) < .3 for f in fs): continue
                b = hits(T, fs, own)
                if b >= b0: continue
                cst = max((q - p).length for p, q in zip(P, Q)) + 1.5 * max(0, sum(gap(q, n) for q, n in zip(Q, N)) / len(P) - g0)
                if cst < .006 and (b, cst) < best[:2]: best = (b, cst, Q)
            for v, q in zip(grp, best[2]): v.co = q
            if best[2] is not P: mv += 1; done |= own; [v.__setitem__(MOVED, 1) for v in grp]; [f.normal_update() for f in fs]
        X, F = cross2(); log('  whole faces, round', k, 'moved', mv, '-> crossing', len(X), 'pairs,', len(F), 'faces')
        if not mv: break
    return F

for k in range(3): untangle(10); shift(5)
log('folded quads split', unfold())
for f in bm.faces: f.smooth = True
X_ = crossing(); own = {bm.faces[i][SI] for i in X_ if bm.faces[i][TAG] != 1}; log('faces that still cross', len(X_), 'of them kept faces', len(own)); c = json.load(open(CACHE)); c['faces'] = sorted(set(c['faces']) | own); json.dump(c, open(CACHE, 'w'))
bm.to_mesh(o.data); me = o.data
if 'custom_normal' in me.attributes: me.attributes.remove(me.attributes['custom_normal'])
bpy.data.objects.remove(q); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(V.W, 'ren_stage_b.blend'), copy=True); r = A.audit(me, 'stage b'); json.dump(r, open(os.path.join(V.W, 'audit_b.json'), 'w'), indent=1); print('EB', {k: v for k, v in r.items() if not k.endswith('list')})
