# Phase 2, step 3: put the head together. Hair, ears and neck come from the high model in one piece and are simplified;
# the face of ren_face.py goes into the opening; the head is joined to the repaired body inside the collar.
import bpy, bmesh, sys, os, math, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V, ren_face as Fc, ren_audit as A, ren_locks
T0 = time.time(); log = lambda *a: print('EB %4.0fs' % (time.time() - T0), *a, flush=True); W = V.W; H, HP, HF, O = Fc.H, Fc.HP, Fc.HF, Fc.O; HAIR = int(os.environ.get('HAIR', 24000))
face = Fc.bm; face.verts.index_update(); FT = BVHTree.FromBMesh(face)
# ---- which part of the high surface the face replaces: seen from inside the head and close to the face
c = HP[HF].mean(1); fn = np.cross(HP[HF[:, 1]] - HP[HF[:, 0]], HP[HF[:, 2]] - HP[HF[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-20; near = np.nonzero((c[:, 1] < .004) & (c[:, 2] < .908) & (np.abs(c[:, 0]) < .045))[0]; take = np.zeros(len(HF), bool); vis = np.zeros(len(HF), bool)
def first(p, n):
    for o in (O, Vector((p.x * .5, -.02, min(max(p.z, .835), .9))), Vector((p.x * .8, -.03, min(p.z + .02, .905))), Vector((p.x * .8, -.03, max(p.z - .012, .84)))):
        d = p - o; L = d.length; h = H.ray_cast(o, d / L, L + .001)
        if h[0] and h[3] > L - .0009: return True
    return False
for i in near:
    p = Vector(c[i]); h = FT.find_nearest(p, .006)
    side = abs(p.x) > .021 and p.z < .872; near_ = .0013 if side else .0034
    if h[0] and (h[1].dot(Vector(fn[i])) > -.2) and (not side or h[3] < .0016) and first(p, fn[i]): vis[i] = True; take[i] |= h[3] < near_ and p.z > .85
    if abs(p.x) < .0285 and .84 < p.z < .8975 and p.y < -.044 and not side and not take[i] and first(p, fn[i]): take[i] = vis[i] = True
    if h[0] and h[1].dot(Vector(fn[i])) > .25 and (h[3] < near_ and first(p, fn[i]) or h[3] < .0013 and p.z < .85): take[i] = True
e = np.sort(np.stack([HF, np.roll(HF, -1, 1)], 2).reshape(-1, 2), 1); key = e[:, 0].astype('i8') * len(HP) + e[:, 1]; so = np.argsort(key, kind='stable'); k = key[so]; pair = np.nonzero(k[1:] == k[:-1])[0]; tw = np.full(len(key), -1); tw[so[pair]] = so[pair + 1]; tw[so[pair + 1]] = so[pair]; tw = np.where(tw >= 0, tw // 3, -1).reshape(-1, 3)
def grown(M, n, ok=None):
    for _ in range(n): t = tw[M].ravel(); t = t[t >= 0]; M = M.copy(); t = t if ok is None else t[ok[t]]; M[t] = True
    return M
def biggest(M):
    left = M.copy(); best = None
    while left.any():
        a = np.array([np.argmax(left)]); C = np.zeros(len(M), bool); C[a] = True
        while len(a): t = tw[a].ravel(); t = np.unique(t[t >= 0]); t = t[M[t] & ~C[t]]; C[t] = True; a = t
        left &= ~C
        if best is None or C.sum() > best.sum(): best = C
        if best.sum() > left.sum(): break
    return best
def fill(take):
    "islands inside the taken part belong to it, unless they stand away from the face: those are locks that only hang on this skin"
    rest = biggest(~take); left = ~take & ~rest; locks = np.zeros(len(take), bool)
    while left.any():
        q = biggest(left); ix = np.nonzero(q)[0]; far = max((FT.find_nearest(Vector(c[i]))[3] for i in ix[::max(1, len(ix) // 150)]), default=0)
        if len(ix) > 250 and far > .0045: locks |= q; log('lock on the skin', len(ix), c[q].mean(0).round(3), 'stands off', round(far, 4))
        left &= ~q
    return ~rest & ~locks, locks
take, L1 = fill(biggest(take)); take = grown(take, 9, vis | take) & ~L1; take = ~grown(~take & ~L1, 7) & ~L1; take, L2 = fill(biggest(take)); take &= ~L1; facing = np.einsum('ij,ij->i', fn, c - np.array(O)) > 0; take = grown(take, 3, facing & ~(L1 | L2)); take = ~biggest(~grown(take, 2, facing)) if False else take
lk = ren_locks.mask(HP, ren_locks.FLAT, .8, 4.); lk = lk[HF].all(1); log('locks lying on the cheeks', int(lk.sum()), 'of them already hair', int((lk & ~take).sum())); take &= ~lk; take = biggest(take)
pieces = ~take; rest = biggest(pieces); left = pieces & ~rest
while left.any():       # a lock that only hangs on the replaced skin stays as a piece of its own
    q = biggest(left); m_ = c[q].mean(0); face_part = abs(m_[0]) < .0285 and .84 < m_[2] < .8975 and first(Vector(c[np.nonzero(q)[0][0]]), None); log('loose piece', int(q.sum()), m_.round(3), 'part of the old face' if face_part else 'kept')
    if q.sum() < 250: break
    if not face_part: rest = rest | q
    left &= ~q
bpy_dbg = [(round(float(a), 3), round(float(b), 3), round(float(z_), 3)) for a, b, z_ in c[rest & (np.abs(c[:, 0]) < .028) & (c[:, 1] < -.044) & (c[:, 2] > .85) & (c[:, 2] < .89) & vis][::60]][:12]; log('left over inside the face', bpy_dbg); log('high faces replaced by the new face', int((~rest).sum()), 'left for hair, ears, neck', int(rest.sum()))
ids = np.unique(HF[rest]); re = np.full(len(HP), -1); re[ids] = np.arange(len(ids)); m = bpy.data.meshes.new('rest'); m.from_pydata(HP[ids].tolist(), [], re[HF[rest]].tolist()); ob = bpy.data.objects.new('rest', m); bpy.context.scene.collection.objects.link(ob)
# points where two openings touch in one corner are pulled apart, small openings (a lock that rested on the face) are closed
bm = bmesh.new(); bm.from_mesh(m)
for _ in range(4):
    bad = [v for v in bm.verts if sum(e.is_boundary for e in v.link_edges) > 2]
    if not bad: break
    bmesh.ops.delete(bm, geom=list({f for v in bad for f in v.link_faces}), context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
def rims(bm):
    left = {e for e in bm.edges if e.is_boundary}; out = []
    while left:
        e = left.pop(); l = e.link_loops[0]; s = l.vert; v = l.link_loop_next.vert; r = [s, v]
        while v is not s:
            n = next((x for x in v.link_edges if x in left), None)
            if n is None: break
            left.discard(n); v = n.other_vert(v); r.append(v)
        out.append(r[:-1] if r[-1] is r[0] else r)
    return out
R = sorted(rims(bm), key=len, reverse=True); log('openings', [(len(r), [round(float(q), 3) for q in np.mean([v.co[:] for v in r], 0)]) for r in R[:12]], len(R))
neck = min(R[:4], key=lambda r: np.mean([v.co.z for v in r])); hole = max((r for r in R if r is not neck), key=len); NLOOSE = len(R)
for r in R:
    if r is neck or r is hole: continue
    for _ in range(25):
        q = [v.co.copy() for v in r]
        for k_, v in enumerate(r): v.co = v.co.lerp((q[k_ - 1] + q[(k_ + 1) % len(r)]) / 2, .5)
    m_ = bm.verts.new(sum((v.co for v in r), Vector()) / len(r))
    for a_, b_ in zip(r, r[1:] + r[:1]):
        e = bm.edges.get((a_, b_))
        if e and e.is_boundary: l = e.link_loops[0]; bm.faces.new([l.link_loop_next.vert, l.vert, m_])
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
rimv = [v for r in (neck, hole) for v in r]; nbr = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in rimv}      # the rims are saw-toothed from the cut
for k in range(60):
    new = {v: v.co.lerp((n[0].co + n[1].co) / 2, .5) for v, n in nbr.items() if len(n) == 2}
    for v, p in new.items(): h = H.find_nearest(p) if k % 5 == 4 else None; v.co = h[0] if h and h[0] else p
bm.to_mesh(m); bm.free()
d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = HAIR / len(m.polygons); q = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); hb = bmesh.new(); hb.from_mesh(q); log('hair, ears and neck', len(m.polygons), '->', len(hb.faces))
def drop_bow():
    for _ in range(6):
        bad = [v for v in hb.verts if sum(e.is_boundary for e in v.link_edges) > 2]
        if not bad: break
        bmesh.ops.delete(hb, geom=list({f for v in bad for f in v.link_faces}), context='FACES')
drop_bow()
# the two long rims are saw-toothed from the cut: smooth them and draw their short edges together
def calm(bm, short, rounds=30):
    for _ in range(2):
        new = {}
        for v in bm.verts:
            r = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(r) == 2: new[v] = v.co.lerp((r[0] + r[1]) / 2, .5)
        for v, p in new.items():
            h = H.find_nearest(p); v.co = h[0] if h[0] and h[3] < .002 else p
    for _ in range(rounds):
        used = set(); pick = []
        for e in sorted((e for e in bm.edges if e.is_boundary and e.calc_length() < short), key=lambda e: e.calc_length()):
            a, b = e.verts
            if a in used or b in used: continue
            c = {x.other_vert(a) for x in a.link_edges} & {x.other_vert(b) for x in b.link_edges}
            if len(c) != 1 or any(x.is_boundary for x in next(iter(c)).link_edges): continue
            pick.append(e); used |= {a, b} | {x.other_vert(w) for w in (a, b) for x in w.link_edges}
        if not pick: break
        bmesh.ops.collapse(bm, edges=pick, uvs=False)
    drop_bow()
calm(hb, .0026); hb.normal_update()
def flat(p):
    d = (p - O).normalized(); a = math.acos(max(-1, min(1, -d.y))); s = math.hypot(d.x, d.z) or 1e-9; return Vector((a * d.x / s, a * d.z / s))
def inside(p, q):
    r = False
    for a, b in zip(q, q[1:] + q[:1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x: r = not r
    return r
# faces of the new face that reach past the opening (under a lock, behind the ear) go; a small gap stays for the joint
hr = sorted(rims(hb), key=len, reverse=True)[:3]; hl0 = max(hr, key=lambda r: np.mean([v.co.z for v in r])); Q = [flat(v.co) for v in hl0]; q = np.array([[*p] for p in Q]); q2 = np.roll(q, -1, 0)
def clear(p):
    p = np.array(p); d = q2 - q; t = np.clip(((p - q) * d).sum(1) / ((d * d).sum(1) + 1e-12), 0, 1); return np.linalg.norm(q + d * t[:, None] - p, axis=1).min()
free = {v: inside(flat(v.co), Q) and clear(flat(v.co)) > .03 for v in face.verts if Fc.kd(v)[:3] not in ('mar', 'soc', 'in1', 'in2', 'lin')}
bmesh.ops.delete(face, geom=[f for f in face.faces if not all(free.get(v, True) for v in f.verts)], context='FACES')
for _ in range(3):
    lone = [f for f in face.faces if sum(e.is_boundary for e in f.edges) >= len(f.verts) - 1 and all(Fc.kd(v) == 'keep' for v in f.verts)]; bmesh.ops.delete(face, geom=lone, context='FACES')
bow = [v for v in face.verts if sum(e.is_boundary for e in v.link_edges) > 2]; bmesh.ops.delete(face, geom=list({f for v in bow for f in v.link_faces}), context='FACES')
bmesh.ops.delete(face, geom=[v for v in face.verts if not v.link_faces], context='VERTS'); big = max(A.comps(face), key=len); bmesh.ops.delete(face, geom=[f for f in face.faces if f not in set(big)], context='FACES'); bmesh.ops.delete(face, geom=[v for v in face.verts if not v.link_faces], context='VERTS'); log('face kept', len(face.faces))
# ---- one mesh: face + rest
ME = bpy.data.meshes.new('t'); hb.to_mesh(ME); G = bmesh.new(); G.from_mesh(ME); PART = G.faces.layers.int.new('part'); [f.__setitem__(PART, 2) for f in G.faces]; n0 = len(G.verts)      # part: 1 face, 2 hair ears neck, 3 joint, 0 body
KD = G.verts.layers.string.new('kind'); mp = {}
for v in face.verts: mp[v] = G.verts.new(v.co); mp[v][KD] = Fc.kd(v).encode()
for f in face.faces: g = G.faces.new([mp[v] for v in f.verts]); g[PART] = 1
G.verts.index_update(); G.normal_update()
back = {v: k for k, v in mp.items()}; allr = rims(G); fr = [r for r in allr if all(v in back for v in r)]; fr = [r for r in fr if not all(Fc.kd(back[v]) == 'socket' for v in r)]; outer = max(fr, key=len); hr = [r for r in allr if not any(v in back for v in r)]; nk = min((r for r in hr if len(r) > 6), key=lambda r: np.mean([v.co.z for v in r])); hl = max((r for r in hr if r is not nk), key=len); log('rims: face', len(outer), 'opening', len(hl), 'neck', len(nk), 'others', [len(r) for r in allr if r not in (outer, hl, nk)])
PA, PB = [flat(v.co) for v in outer], [flat(v.co) for v in hl]; log('face rim outside the opening', sum(not inside(p, PB) for p in PA)); na, nb = len(PA), len(PB)
co, ed, fa, ov, oe, of = delaunay_2d_cdt(PA + PB, [(i, (i + 1) % na) for i in range(na)] + [(na + i, na + (i + 1) % nb) for i in range(nb)], [], 0, 1e-7); log('extra crossings in the joint', len(co) - na - nb); vv = outer + hl; nv = []
for i, p in enumerate(co): nv.append(vv[ov[i][0]] if ov[i] else None)
n = 0; jt = []
for t in fa:
    if any(nv[i] is None for i in t): continue
    p = sum((co[i] for i in t), Vector((0, 0))) / 3
    if inside(p, PB) and not inside(p, PA):
        w = [nv[i] for i in t]; a, b, c_ = (co[i] for i in t); jt.append(w if (b - a).cross(c_ - a) > 0 else w[::-1])
sgn = sum(math.copysign(1, (w[1].co - w[0].co).cross(w[2].co - w[0].co).dot(w[0].co + w[1].co + w[2].co - O * 3)) for w in jt)
for w in jt:
    w = w if sgn > 0 else w[::-1]
    if G.faces.get(w) is None: g = G.faces.new(w); g[PART] = 3; n += 1
log('joint faces', n)
# ---- the body without its old head
bpy.ops.object.select_all(action='DESELECT') if bpy.context.object else None
with bpy.data.libraries.load(os.path.join(W, 'ren_phase1.blend')) as (a, b): b.objects = ['REN_REPAIRED']
lo = b.objects[0]; B = bmesh.new(); B.from_mesh(lo.data); lim = lambda c: .803 + min(1, max(0, (c.y + .045) / .075)) * .020 - .0025
def low_neck(f): c = f.calc_center_median(); return math.hypot(c.x, c.y + .005) < .05 and c.z > .765 and c.z < lim(c)
s = max(B.faces, key=lambda f: f.calc_center_median().z); got = {s}; st = [s]
while st:
    for e in st.pop().edges:
        for g in e.link_faces:
            if g not in got and not low_neck(g): got.add(g); st.append(g)
log('old head faces', len(got), 'of', len(B.faces), 'lowest', round(min(f.calc_center_median().z for f in got), 3)); assert len(got) < .7 * len(B.faces)
bmesh.ops.delete(B, geom=list(got), context='FACES'); rb = sorted(rims(B), key=len); log('body openings', [len(r) for r in rb]); ring = rb[-1]
UL = B.loops.layers.uv.active; tm = {}; keepm = G.faces.layers.int.new('mat'); UG = G.loops.layers.uv.new('UVMap'); SRCF = G.faces.layers.int.new('old_uv')
for v in B.verts: tm[v] = G.verts.new(v.co)
for f in B.faces:
    g = G.faces.new([tm[v] for v in f.verts]); g[PART] = 0; g[keepm] = f.material_index; g[SRCF] = 1
    for l, k_ in zip(g.loops, f.loops): l[UG].uv = k_[UL].uv
# ---- join at the neck: walk round both rings by angle
ang = lambda v: math.atan2(v.co.x, -(v.co.y + .008)); a, b = [v for v in nk], [tm[v] for v in ring]
def turn(r):
    s = sum(((ang(y) - ang(x) + math.pi) % (2 * math.pi)) - math.pi for x, y in zip(r, r[1:] + r[:1])); r = r if s > 0 else r[::-1]; i = min(range(len(r)), key=lambda i: abs(ang(r[i]))); return r[i:] + r[:i]
a, b = turn(a), turn(b); i = j = 0; pa = pb = 0.; da = [((ang(y) - ang(x) + math.pi) % (2 * math.pi)) - math.pi for x, y in zip(a, a[1:] + a[:1])]; db = [((ang(y) - ang(x) + math.pi) % (2 * math.pi)) - math.pi for x, y in zip(b, b[1:] + b[:1])]; off = ang(b[0]) - ang(a[0]); n = 0; nt = []
while i < len(a) or j < len(b):
    x, y = a[i % len(a)], b[j % len(b)]
    if j >= len(b) or i < len(a) and pa + da[i] <= pb + off + db[j]: w = [x, y, a[(i + 1) % len(a)]]; pa += da[i]; i += 1
    else: w = [x, y, b[(j + 1) % len(b)]]; pb += db[j]; j += 1
    nt.append(w)
sgn = 0
for w in nt: mid = (w[0].co + w[1].co + w[2].co) / 3; sgn += math.copysign(1, (w[1].co - w[0].co).cross(w[2].co - w[0].co).dot(Vector((mid.x, mid.y + .008, 0))))
for w in nt:
    w = w if sgn > 0 else w[::-1]
    if G.faces.get(w) is None: g = G.faces.new(w); g[PART] = 3; n += 1
log('neck joint', n)
# ---- creases that the reduction folded over themselves: the shortest edge of the folded sliver closes
def folded(): G.normal_update(); return [e for e in G.edges if len(e.link_faces) == 2 and all(f[PART] >= 2 and len(f.verts) == 3 for f in e.link_faces) and e.link_faces[0].normal.dot(e.link_faces[1].normal) < -.55]
log('folded creases', len(folded()))
for _ in range(14):
    n = 0; seen = set()
    for e in folded():
        if not e.is_valid or any(v in seen for f in e.link_faces for v in f.verts): continue
        f = min(e.link_faces, key=lambda f: f.calc_area()); done = False
        for c in sorted(f.edges, key=lambda x: x.calc_length()):
            a, b = c.verts; na, nb = {x.other_vert(a) for x in a.link_edges}, {x.other_vert(b) for x in b.link_edges}
            if c.calc_length() > .0042 or len(na & nb) != 2 or any(x.is_boundary for v in (a, b) for x in v.link_edges) or any(g[PART] < 2 for v in (a, b) for g in v.link_faces): continue
            seen |= na | nb; bmesh.ops.pointmerge(G, verts=[a, b], merge_co=(a.co + b.co) / 2); done = True; break
        n += done
    if not n: break
for _ in range(25):      # what cannot be closed is combed flat
    vs = {v for e in folded() for f in e.link_faces for v in f.verts if not v.is_boundary and all(g[PART] >= 2 for g in v.link_faces)}
    if not vs: break
    q = {v: sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges) for v in vs}
    for v, c in q.items(): v.co = v.co.lerp(c, .4)
log('folded creases left', len(folded()))
# ---- pair triangles into quads, tidy
G.normal_update(); bmesh.ops.join_triangles(G, faces=[f for f in G.faces if f[PART] in (2, 3)], angle_face_threshold=.40, angle_shape_threshold=.75, topology_influence=0., deselect_joined=False)
bmesh.ops.delete(G, geom=[v for v in G.verts if not v.link_faces], context='VERTS'); G.normal_update()
for f in G.faces: f.smooth = True
# the throat: the neck runs into the collar opening without a step
th = [v for v in G.verts if .789 < v.co.z < .817 and v.co.y < -.018 and abs(v.co.x) < (v.co.z - .787) * .60 and not v.is_boundary]; ts = {v for v in th}; log('throat points', len(th))
for _ in range(16):
    q = [(v, sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges)) for v in th]
    for v, c in q: v.co = v.co.lerp(c, .5)
G.normal_update()
bmesh.ops.remove_doubles(G, verts=[v for v in G.verts if not v.link_faces or all(f[PART] >= 0 for f in v.link_faces)], dist=4e-6); bmesh.ops.delete(G, geom=[e for e in G.edges if not e.link_faces], context='EDGES')
# what is still open and is not an eye socket is closed; edges shared by three faces lose the extra one
for _ in range(4):
    ex = [e for e in G.edges if len(e.link_faces) > 2 or len(e.link_faces) == 2 and not e.is_contiguous]
    if ex: bmesh.ops.delete(G, geom=list({min((f for f in e.link_faces if f[PART] in (2, 3)), key=lambda f: f.calc_area(), default=None) for e in ex} - {None}), context='FACES')
    bmesh.ops.delete(G, geom=[v for v in G.verts if not v.link_faces], context='VERTS')
    left = [r for r in rims(G) if not all(v[KD] == b'socket' for v in r)]; log('still open', [(len(r), [round(float(q), 3) for q in np.mean([v.co[:] for v in r], 0)]) for r in left])
    if not left: break
    for r in left:
        n = bmesh.ops.holes_fill(G, edges=list({e for v in r for e in v.link_edges if e.is_boundary and e.other_vert(v) in r}), sides=0)['faces']
        if not n and len(r) < 60:
            m_ = G.verts.new(sum((v.co for v in r), Vector()) / len(r)); n = []
            for a_, b_ in zip(r, r[1:] + r[:1]):
                e = G.edges.get((a_, b_)); l = e.link_loops[0] if e and e.link_loops else None
                if l and e.is_boundary: n.append(G.faces.new([l.link_loop_next.vert, l.vert, m_]))
        for f in n: f[PART] = 3
        bmesh.ops.triangulate(G, faces=[f for f in n if len(f.verts) > 4])
G.normal_update()
for f in G.faces: f.smooth = True
for k_ in ('open', '3+'): log(k_, [[round(q, 3) for q in e.verts[0].co] for e in G.edges if (e.is_boundary and not all(v[KD] == b'socket' for v in e.verts) if k_ == 'open' else len(e.link_faces) > 2)][:10])
G.normal_update()
for a_, b_ in bmesh.ops.find_doubles(G, verts=G.verts, dist=3e-6)['targetmap'].items(): a_.co += a_.normal * 2e-5; b_.co += b_.normal * 2e-5; log('two points of different locks lay on each other: moved apart')
C = A.comps(G); log('parts', [len(x) for x in C][:10]); log('faces', len(G.faces), 'tris', sum(len(f.verts) - 2 for f in G.faces), 'quads', sum(len(f.verts) == 4 for f in G.faces), 'open', sum(e.is_boundary for e in G.edges), '3+', sum(len(e.link_faces) > 2 for e in G.edges), 'flipped pairs', sum(len(e.link_faces) == 2 and not e.is_contiguous for e in G.edges), 'tris per part', [sum(len(f.verts) - 2 for f in G.faces if f[PART] == k) for k in range(4)])
out = bpy.data.meshes.new('REN'); G.to_mesh(out); [out.materials.append(x) for x in lo.data.materials]; o = bpy.data.objects.new('REN', out); bpy.context.scene.collection.objects.link(o); mi = np.empty(len(out.polygons), 'i4'); out.attributes['mat'].data.foreach_get('value', mi); out.polygons.foreach_set('material_index', mi)
for x in list(bpy.data.objects):
    if x is not o: bpy.data.objects.remove(x)
for sd, nm in ((1, 'L'), (-1, 'R')): bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=Fc.BALL['r'], location=(Fc.BALL['c'][0] * sd, *Fc.BALL['c'][1:]), rotation=(math.pi / 2, 0, 0)); bpy.context.object.name = 'EYE_' + nm; bpy.ops.object.shade_smooth()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, 'ren_head.blend')); D = bpy.data.objects
V.setup(samples=24); P_ = os.path.join(W, 'renders', 'wip'); w = V.wire_copy(o, .00014); ey = [D['EYE_L'], D['EYE_R']]
V.VIEWS.update(nk1=(60, .845, .09, 1.3, 0), nk2=(-60, .845, .09, 1.3, 0), nk3=(30, .875, .09, 1.3, 0), nk4=(-30, .875, .09, 1.3, 0))
for v in ('nk1', 'nk2', 'nk3', 'nk4') + (('head_front', 'head_three', 'head_side', 'head_back', 'head_right') if '--all' in sys.argv else ()):
    V.shoot(o, v, f'{P_}/h_{v}_c.png', V.clay(), res=800, extra=ey); V.shoot(w, v, f'{P_}/h_{v}_w.png', None, res=800, extra=ey)
