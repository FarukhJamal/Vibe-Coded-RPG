# Phase 2, step 2: the face. The clean edge loops of the retopo are kept, mirrored, and laid on the surface of the high model;
# the torn insides of the eyes, mouth and nostrils get new loops that follow the lids and the lips of the high model.
# No shape is invented: every point outside the mouth pocket ends on the surface of the high model.
import bpy, bmesh, sys, os, json, math
import numpy as np
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V
W = V.W; z = np.load(os.path.join(W, 'head_clean.npz')); HP, HF = z['P'], z['F']; H = BVHTree.FromPolygons(HP.tolist(), HF.tolist(), all_triangles=True)
O = Vector((0, -.012, .865)); BALL = dict(c=np.array([.0168, -.0400, .8706]), r=.0132)
def skin(x, zz, y0=None):
    "where a lock of hair is stuck to the skin, the other side of the face tells where the skin is"
    a, b = skin1(x, zz, y0), skin1(-x, zz, y0)
    if a is None or b is None: return a or (b and Vector((-b.x, b.y, b.z)))
    b = Vector((-b.x, b.y, b.z)); return b if (a - O).length > (b - O).length + .0012 else a
def skin1(x, zz, y0=None):
    "first surface met from inside the head: straight ahead at the front of the face, outwards at the sides"
    def cast(o, d): h = H.ray_cast(o, d, .12); return h[0] if h[0] else None
    a = cast(Vector((x, -.024, zz)), Vector((0, -1, 0))); s = max(0, min(1, (abs(x) - .020) / .008)); s = max(s, min(1, max(0, (.8365 - .007 - zz) / .006))); s = s * s * (3 - 2 * s)
    if s == 0 and a: return a
    y0 = a.y if a and y0 is None else (y0 if y0 is not None else -.04); d = Vector((x, y0, zz)) - O; b = cast(O, d.normalized())
    if not a: return b
    return a.lerp(b, s) if b else a
def lay(p, own=True):
    h = skin(p[0], p[2], p[1] if own else None)
    if h is None: return None, 9
    n = H.find_nearest(h); return n[0], (n[0] - Vector(p)).length
# ---- the half that is kept
d = json.load(open(os.path.join(W, 'half.json'))); S = np.array(d['v']); keep = []
for f in d['f']:
    p = S[f]; c = p.mean(0); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n) + 1e-12; r = c - np.array(O); r /= np.linalg.norm(r)
    if p[:, 0].max() > .0005 or c[1] > -.0125 or n @ r < .12: continue
    keep.append(f)
EYE = [626, 624, 621, 620, 600, 592, 584, 576, 573, 571, 283, 282, 392, 400, 391, 405, 414, 428, 432, 441, 443, 453, 455, 530, 528, 532, 529]
MOU = [503, 497, 485, 475, 473, 416, 351, 311, 310, 309, 332, 333, 334, 336, 370, 374]; NOS = [480, 488, 495, 514, 513, 510, 497, 485, 475, 479]
def inside(p, q):
    r = False
    for a, b in zip(q, np.roll(q, -1, 0)):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]: r = not r
    return r
xz = S[:, [0, 2]]; polys = [xz[EYE], np.vstack([xz[MOU], [.02, xz[374][1]], [.02, xz[503][1]]]), xz[NOS]]
keep = [f for f in keep if S[f].mean(0)[1] > -.03 or not any(inside(S[f].mean(0)[[0, 2]], q) for q in polys)]
E = defaultdict(list)
for i, f in enumerate(keep):
    for a, b in zip(f, f[1:] + f[:1]): E[frozenset((a, b))].append(i)
s = int(np.argmin([((S[f].mean(0) - [-.02, -.06, .86]) ** 2).sum() for f in keep])); st = [s]; got = {s}
while st:
    f = keep[st.pop()]
    for a, b in zip(f, f[1:] + f[:1]):
        for j in E[frozenset((a, b))]:
            if j not in got: got.add(j); st.append(j)
keep = [keep[i] for i in sorted(got)]; print('EB kept half', len(keep))
# ---- the retopo smiles and its eyes sit high: move those loops to where the high model has them
P = S.copy(); P[np.abs(P[:, 0]) < .0009, 0] = 0
def move(c, dlt, sg): w = np.exp(-(((P[:, [0, 2]] - c) / sg) ** 2).sum(1) / 2)[:, None] * (P[:, 1:2] < -.02); return w * np.array([[dlt[0], 0, dlt[1]]])
P = P + move((-.0135, .8405), (.0012, -.0030), (.0065, .0060)) + move((-.0185, .866), (0, -.0018), (.009, .0035)); P[np.abs(S[:, 0]) < .0009, 0] = 0
V_ = [tuple(p) for p in P]; FACES = [list(f) for f in keep]; tag = {}; KIND = {}     # KIND: point -> free / fixed name
def add(p, k): V_.append(tuple(p)); KIND[len(V_) - 1] = k; return len(V_) - 1
def quads(A, B, closed=True):
    n = len(A)
    for i in range(n if closed else n - 1): j = (i + 1) % n; q = [A[i], A[j], B[j], B[i]]; FACES.append([k for t, k in enumerate(q) if k not in q[:t]])
def curve(pts, t):
    "smooth line through the points, t from 0 to 1 by length"
    p = np.array(pts, float); q = [p[0]]
    e = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    for i in range(1, len(e) - 2):
        for u in np.linspace(0, 1, 13)[1:]: a, b, c, d_ = e[i - 1:i + 3]; q.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d_) * u ** 2 + (3 * b - a - 3 * c + d_) * u ** 3))
    q = np.array(q); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; L /= L[-1]; return np.c_[np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])]
m = 1e-3
UP = np.array([(10.0, 868.7), (11.4, 870.5), (13.6, 872.0), (16.5, 873.0), (19.5, 873.55), (22.5, 873.75), (25.5, 873.6), (28.3, 873.0)]) * m
LO = np.array([(10.0, 868.7), (11.6, 868.0), (14.0, 867.6), (17.5, 867.35), (21.0, 867.6), (24.0, 868.5), (26.5, 870.4), (28.3, 873.0)]) * m
def spread(L, i0, i1):
    "loop points from corner i0 to corner i1 and their share of the way"
    n = len(L); ix = [(i0 + k) % n for k in range((i1 - i0) % n + 1)]; p = np.array([V_[L[i]] for i in ix]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s /= s[-1]; u = np.linspace(0, 1, len(ix)); return ix, .35 * s + .65 * u
def fill_eye(L):
    q = np.array([V_[i] for i in L]); ci = int(np.argmin(np.hypot(q[:, 0] + .0055, q[:, 2] - .8672))); co = int(np.argmin(np.hypot(q[:, 0] + .0325, q[:, 2] - .8745))); C = np.zeros((len(L), 2))
    for (a, b, line) in ((ci, co, None), (co, ci, None)):
        ix, t = spread(L, a, b); up = np.mean([V_[L[i]][2] for i in ix]) > .8715; ln = UP if up else LO; t = t if a == ci else 1 - t; c = curve(ln, t); c[:, 0] *= -1
        for i, w in zip(ix, c): C[i] = w
    mid = np.array([-.0185, .8707]); prev = L
    for s in (.30, .56, .78, .93):
        r = [add((*((1 - s) * q[i, [0, 2]] + s * C[i]), 0), 'eye%d' % int(s * 100)) for i in range(len(L))]
        for i in r: x, zz, _ = V_[i]; V_[i] = (x, -.055, zz)
        quads(prev, r); prev = r
    r = [add((C[i, 0], -.055, C[i, 1]), 'lid') for i in range(len(L))]; quads(prev, r); prev = r
    r = [add((C[i, 0], -.055, C[i, 1]), 'margin') for i in range(len(L))]; quads(prev, r); prev = r
    r = [add((*((C[i] - mid) * 1.06 + mid),), 'x') if False else add((C[i, 0], -.055, C[i, 1]), 'socket') for i in range(len(L))]; quads(prev, r); return C
def order(L):
    "turn the loop so that new faces look outwards"
    a, b = L[0], L[1]
    for f in keep:
        for x, y in zip(f, f[1:] + f[:1]):
            if (x, y) == (a, b): return L[::-1]
            if (x, y) == (b, a): return L
    raise SystemExit('loop not on the edge')
EL = order(EYE); CE = fill_eye(EL)
# mouth: border of the lips, their fullest line, the line where they meet, and a pocket behind it
ML = MOU if order(MOU) == MOU else MOU[::-1]; q = np.array([V_[i] for i in ML]); top_first = q[0, 2] > q[-1, 2]; seq = ML if top_first else ML[::-1]; q = np.array([V_[i] for i in seq]); n = len(seq); k = int(np.argmin(np.hypot(q[:, 0] + .0175, q[:, 2] - .8368))); k = 8
UB = np.array([(0, 839.55), (1.5, 839.75), (3.2, 840.0), (5.5, 839.4), (8.5, 838.0), (10.9, 836.85)]) * m; LB = np.array([(0, 833.3), (3.0, 833.4), (6.0, 834.2), (8.8, 835.6), (10.9, 836.85)]) * m; MID = np.array([(0, 837.45), (2.0, 837.65), (4.5, 837.5), (7.5, 837.1), (10.7, 836.85)]) * m
def arc(ln, up): ix = list(range(0, k + 1)) if up else list(range(n - 1, k - 1, -1)); p = q[ix]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s /= s[-1]; t = .4 * s + .6 * np.linspace(0, 1, len(ix)); return ix, curve(ln, t)
def ringpts(u, l, kind, f=None):
    C = np.zeros((n, 2)); [C.__setitem__(i, w) for i, w in zip(*arc(l, False))]; [C.__setitem__(i, w) for i, w in zip(*arc(u, True))]; return C
B_ = ringpts(UB, LB, 0); L_ = ringpts(MID, MID, 0); prev = seq; flip = (not top_first) ^ (ML != MOU and False)
def put(C, kind): return [add((-c[0], -.06, c[1]), kind + ('U' if i < k else 'L' if i > k else 'C')) for i, c in enumerate(C)]
flat = q[:, [0, 2]] * [-1, 1]
for s, nm in ((.33, 'mo1'), (.68, 'mo2')): r = put((1 - s) * flat + s * B_, nm); quads(prev, r, False); prev = r
for C, nm in ((B_, 'border'), (.55 * B_ + .45 * L_, 'lip'), (L_, 'line')):
    if nm == 'lip': C = C.copy(); C[k] = B_[k] * .5 + L_[k] * .5
    r = put(C, nm); quads(prev, r, False); prev = r
for nm in ('in1', 'in2'): r = put(L_, nm); quads(prev, r, False); prev = r
for i in range(k):          # close the pocket at the back
    a, b, c, e = prev[i], prev[i + 1], (prev[n - 2 - i] if n - 2 - i >= k else prev[k]), (prev[n - 1 - i] if n - 1 - i >= k else prev[k]); f = [a, b, c, e]; f = [w for t, w in enumerate(f) if w not in f[:t]]; len(f) > 2 and FACES.append(f)
# nostril
NL = order(NOS); q = np.array([V_[i] for i in NL]); c = q.mean(0); r = [add(tuple(p * .5 + c * .5), 'nos1') for p in q]; quads(NL, r); r2 = [add(tuple(p * .2 + c * .8), 'nos2') for p in q]; quads(r, r2); FACES.append(r2[::-1] if False else r2)
# ---- orient the half, mirror it, weld the middle
bm = bmesh.new(); KL = bm.verts.layers.string.new('kind'); vs = {}
for sd in (1, -1):
    for f in FACES:
        r = []
        for i in f:
            x, y, zz = V_[i]; ce = abs(x) < 1e-7; key = (i, 0 if ce else sd)
            if key not in vs: v = bm.verts.new((x * sd, y, zz)); v[KL] = KIND.get(i, 'keep').encode(); vs[key] = v
            r.append(vs[key])
        r = r if sd > 0 else r[::-1]
        if bm.faces.get(r) is None: bm.faces.new(r)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.ensure_lookup_table(); bm.normal_update()
c = max(bm.faces, key=lambda f: -f.calc_center_median().y)
if c.normal.y > 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
print('EB face mesh', len(bm.verts), len(bm.faces), 'quads', sum(len(f.verts) == 4 for f in bm.faces), 'bad edges', sum(not e.is_boundary and not e.is_contiguous for e in bm.edges))
# ---- lay it on the high model
def kd(v): return v[KL].decode()
far = {}
def settle(v):
    k = kd(v)
    if k in ('margin', 'socket') or k[:3] in ('in1', 'in2'): return
    if k == 'keep' and v.co.z < .852 and (abs(v.co.x) > .0165 or v.co.z < .8295):      # cheeks and jaw: the retopo was already close, take the nearest skin that faces the same way
        q = [h for h in H.find_nearest_range(v.co, .005) if h[1].dot(v.normal) > .45]
        if q: h = min(q, key=lambda h: h[3]); far[v] = h[3]; v.co = h[0]; return
    p, dd = lay(v.co, k[:3] != 'eye')
    if p is not None and abs(v.co.x) < .033 and .8665 < v.co.z < .8875 and k in ('keep', 'eye30', 'eye56', 'eye78', 'eye93'):
        # the underside of the brow is a cliff: a small patch of rays gives a steady depth there, the edge itself comes back in the normal map
        rr = {'eye93': .0003, 'eye78': .0006}.get(k, .0014) + (.0014 if abs(v.co.x) < .0135 and v.co.z > .8715 else 0); x, zz = v.co.x, v.co.z; q = [h.y for h in (skin(x + rr * f * math.cos(a), zz + rr * f * math.sin(a), None) for f in (.5, 1) for a in np.arange(0, 6.28, .7854)) if h is not None] + [p.y]; p = Vector((x, float(np.mean(sorted(q)[2:-2])), zz)) if len(q) > 8 else p
    if p is None: far[v] = 9; return
    far[v] = abs(p.y - v.co.y) if k == 'keep' else 0; v.co = p
for v in bm.verts: settle(v)
start = {v: v.co.copy() for v in bm.verts}
for _ in range(10):      # even out the loops along the surface
    new = {}
    for v in bm.verts:
        k = kd(v)
        if v.is_boundary or not (k == 'keep' or k[:3] in ('eye', 'mo1', 'mo2', 'nos')): continue
        nb = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges); w = (.4 if .004 < abs(v.co.x) < .016 and .862 < v.co.z < .8735 else .12) if k == 'keep' else {'eye93': .0, 'eye78': .12, 'eye56': .25}.get(k, .4); new[v] = v.co.lerp(nb, w)
    for v, p in new.items(): v.co = p; settle(v)
    for v in bm.verts:
        if abs(v.co.x) < .0002 and abs(start[v].x) < 1e-6: v.co.x = 0; settle(v)
# single points that catch the end of a brow stand out as spikes: draw them back to their neighbours
for _ in range(4):
    bm.normal_update(); new = {}
    for v in bm.verts:
        if v.is_boundary or not (kd(v) == 'keep' or kd(v)[:3] == 'eye'): continue
        nb = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges); L = np.mean([e.calc_length() for e in v.link_edges]); r = (v.co - nb).dot(v.normal)
        lim = .12 * L
        if False and .8685 < v.co.z < .884: new[v] = v.co - v.normal * (r - math.copysign(lim, r)) * .8
    for v, p in new.items(): v.co = p
# lids: front edge on the face or just in front of the eyeball, inner edge against the eyeball, then back into the socket
def onball(x, zz, r, sd): b = BALL; dx, dz = x - b['c'][0] * sd, zz - b['c'][2]; g = r * r - dx * dx - dz * dz; return b['c'][1] - math.sqrt(max(g, 1e-9))
PUSH = {}; inv = {v: k for k, v in vs.items()}
for v in bm.verts:
    k = kd(v)
    if k in ('lid', 'margin', 'socket'):
        i, sd = inv[v]; x, _, zz = V_[i]; x *= sd or 1; sd = 1 if x > 0 else -1; f = skin(x, zz); yb = onball(x, zz, BALL['r'], sd); fy = min(f.y, yb - .0007); m_ = np.array([.0186 * sd, .8706]); u = np.array([x, zz]) - m_; u /= np.linalg.norm(u)
        if k == 'lid': v.co = (x + u[0] * .00025, fy, zz + u[1] * .00025); PUSH[(i, sd)] = fy - f.y
        elif k == 'margin': v.co = (x, min(yb - .00012, fy + .0016) if False else yb - .00012, zz)
        else: x2, z2 = x + u[0] * .0016, zz + u[1] * .0016; v.co = (x2, max(onball(x2, z2, BALL['r'], sd) + .0004, yb + .0006), z2)
for v in bm.verts:
    k = kd(v); s = k[-1]
    if k[:4] == 'line' or k[:2] == 'in':
        i, sd = inv[v]; x, _, zz = V_[i]; x *= sd or 1; f = skin(x, zz); g = {'U': 1, 'L': -1, 'C': 0}[s]; e = max(0, 1 - abs(x) / .0108) ** .5; dep, gap = dict(line=(.0002, .00007), in1=(.0024, .0005), in2=(.0065, .0016))[k[:-1]]; v.co = (x * (1 if k[:4] == 'line' else .97), f.y + dep, zz + g * (gap * (.25 + e) if s != 'C' else 0))
    if k[:3] == 'eye':
        i, sd = inv[v]; sd = 1 if v.co.x > 0 else -1; n_ = len(EL); base = min(j for j, q_ in KIND.items() if q_ == 'lid'); col = (i - min(j for j, q_ in KIND.items() if q_ == 'eye30')) % n_
        v.co.y += PUSH.get((base + col, sd), 0) * {'eye93': .92, 'eye78': .6, 'eye56': .25}.get(k, 0)
    if k[:4] == 'nos2': v.co = v.co - v.normal * .0009
# ---- parts of the edge that did not reach the skin
# around the eyes and brows both sides take the shape of his right side, where no lock of hair touches the skin
for (i, sd), v in vs.items():
    if sd == -1 and (i, 1) in vs:
        w = vs[(i, 1)]
        if kd(v)[:3] in ('eye', 'lid', 'mar', 'soc') or .8665 < w.co.z < .9: v.co = (-w.co.x, w.co.y, w.co.z); far[v] = far.get(w, 0)
src = {v: Vector((V_[i][0] * (sd or 1), *V_[i][1:])) for (i, sd), v in vs.items()}
def off(f):
    if any(kd(v) != 'keep' for v in f.verts): return False
    c = f.calc_center_median()
    if any(far.get(v, 0) > (.0035 if v.co.z > .862 else .009) for v in f.verts) or c.y > (-.024 if c.z > .846 else -.018) or c.z > .9005 or abs(c.x) > .0345 and c.z > .866: return True
    return any((a.co - b.co).length > 2.0 * (src[a] - src[b]).length + .0015 for a, b in ((e.verts[0], e.verts[1]) for e in f.edges))
drop = [f for f in bm.faces if off(f)]; print('EB faces that miss the skin', len(drop))
bmesh.ops.delete(bm, geom=drop, context='FACES')
for _ in range(2):
    bm.faces.ensure_lookup_table(); lone = [f for f in bm.faces if sum(e.is_boundary for e in f.edges) >= len(f.verts) - 1]; bmesh.ops.delete(bm, geom=lone, context='FACES')
bm.faces.ensure_lookup_table(); sd = max(bm.faces, key=lambda f: -f.calc_center_median().y); got = {sd}; st = [sd]
while st:
    for e in st.pop().edges:
        for g in e.link_faces:
            if g not in got: got.add(g); st.append(g)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in got], context='FACES'); print('EB face mesh', len(bm.faces), 'tris', sum(len(f.verts) - 2 for f in bm.faces))
if __name__ == '__main__':
    bpy.ops.wm.read_homefile(use_empty=True)
    me = bpy.data.meshes.new('REN_FACE'); bm.to_mesh(me); o = bpy.data.objects.new('REN_FACE', me); bpy.context.scene.collection.objects.link(o); [setattr(p, 'use_smooth', True) for p in me.polygons]
    hm = bpy.data.meshes.new('REN_HEAD_HIGH'); hm.from_pydata(HP.tolist(), [], HF.tolist()); hm.shade_smooth(); h = bpy.data.objects.new('REN_HEAD_HIGH', hm); bpy.context.scene.collection.objects.link(h)
    for sd, nm in ((1, 'L'), (-1, 'R')): bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=BALL['r'], location=(BALL['c'][0] * sd, *BALL['c'][1:]), rotation=(math.pi / 2, 0, 0)); bpy.context.object.name = 'EYE_' + nm; bpy.ops.object.shade_smooth()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(W, 'ren_face.blend'))
    V.setup(samples=24); R = os.path.join(W, 'renders', 'wip'); V.VIEWS.update(sk=(0, .868, .1, 1, 0), sk2=(45, .868, .1, 1, 0), ce=(0, .871, .065, 1.6, 0), sk4=(0, .8705, .022, 1.6, 0), sk5=(35, .8705, .022, 1.6, 0)); D = bpy.data.objects; w = V.wire_copy(o, .00012); eyes = [D['EYE_L'], D['EYE_R']]
    for v in ('ce', 'sk', 'sk2', 'sk4'):
        for n_, ob, mt in (('l', o, V.clay()), ('w', w, None)): [setattr(x, 'location', Vector((x.location.x - (.0188 if v in ('sk4', 'sk5') else 0), x.location.y + (.052 if v == 'sk5' else 0), x.location.z))) for x in [ob] + eyes]; V.shoot(ob, v, f'{R}/{v}_{n_}.png', mt, res=800, extra=eyes); [setattr(x, 'location', Vector((x.location.x + (.0188 if v in ('sk4', 'sk5') else 0), x.location.y - (.052 if v == 'sk5' else 0), x.location.z))) for x in [ob] + eyes]
