"""Skeleton and skin weights for the finished Ren. Reads BlenderSource/Ren/Ren_Final.blend (never changed), writes BlenderSource/Ren/Ren_Rig.blend and Work/Ren/rig/rig.npz."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np, ren_bones as R
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = np.array; W_ = 'Work/Ren/rig/'
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('BlenderSource/Ren/Ren_Final.blend')); body = bpy.data.objects['Ren_Body']; me = body.data; n = len(me.vertices)
P = np.empty(n*3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); N = np.empty(n*3); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
E = np.empty(len(me.edges)*2, 'i4'); me.edges.foreach_get('vertices', E); E = E.reshape(-1, 2); F = [tuple(p.vertices) for p in me.polygons]; bvh = BVHTree.FromPolygons([Vector(p) for p in P], F)
mats = [m.name for m in me.materials]; z = np.load(W_+'mesh.npz'); T, Ct, mt = z['T'], z['C'], z['mt']; assert len(z['P']) == n
col = np.zeros((n, 3)); cnt = np.zeros(n); vm = np.full(n, 0); hair = np.zeros(n); face = np.zeros(n)
for k in range(3): np.add.at(col, T[:, k], Ct); np.add.at(cnt, T[:, k], 1); np.add.at(hair, T[:, k], mt == mats.index('Ren_Hair')); np.add.at(face, T[:, k], mt == mats.index('Ren_Face'))
col /= np.maximum(cnt, 1)[:, None]; hair = hair/cnt > .5; face = (face/cnt > .34) & ~hair; X, Y, Z = P.T; ax = np.abs(X); sgn = np.where(X >= 0, 1, -1)
def sm(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def seg(p, pts):
    """nearest place on a polyline: position in bone lengths (runs on past the end), distance"""
    best = np.full(len(p), 9.); t = np.zeros(len(p))
    for i in range(len(pts)-1):
        d = pts[i+1]-pts[i]; k = (p-pts[i])@d/(d@d); kk = np.clip(k, -9 if i == 0 else 0, 1); e = np.linalg.norm(p-pts[i]-np.clip(kk, 0, 1)[:, None]*d, axis=1); g = e < best-1e-9; best[g] = e[g]; t[g] = i+kk[g]
    return t, best
def along(t, m, h=.33):
    """shares of [parent, bone 1..m] at t"""
    s = [sm(t, k-h, k+h) for k in range(m)]; return np.stack([1-s[0]]+[s[j]-s[j+1] if j < m-1 else s[j] for j in range(m)], 1)
order, PAR, JJ = None, None, None
# ---- which garment is a vertex on: count the solids between it and the outside -------------------------------------
c2 = np.c_[X-R.AXIS[0], Y-R.AXIS[1]]; rad = np.linalg.norm(c2, axis=1); dr = np.c_[c2/np.maximum(rad, 1e-6)[:, None], np.zeros(n)]; ang = np.degrees(np.arctan2(c2[:, 0], c2[:, 1]))
xarm = np.where(Z < 1.02, .175+(1.02-Z)*.38, np.where(Z < 1.26, np.interp(Z, [1.02, 1.08], [.175, .155]), .155-(Z-1.26)*.10)); arm = ax > xarm; low = (Z < 1.0) & (Z > .3) & ~arm
nout = np.zeros(n, int); thick = np.full(n, 9.)
def ray(o, d, far=.6):
    h = []; o = Vector(o); d = Vector(d); L = 0
    while len(h) < 24:
        q = bvh.ray_cast(o, d, far-L)
        if q[0] is None: return h
        L += q[3]; x_ = abs(q[0].x); z_ = q[0].z; sl_ = (z_ > .92 and x_ > .175+max(0, 1.02-z_)*.38) or (z_ > .74 and x_ > .36); h.append((L, 0 if sl_ else q[1].dot(d))); o = q[0]+d*4e-4; L += 4e-4
    return h
for i in np.nonzero(low)[0]:
    d = dr[i]; H = ray(P[i]+d*6e-4+N[i]*3e-4, d); outs = sum(1 for q in H if q[1] > 0); nd = N[i]@d
    if nd < 0: thick[i] = H[0][0] if H else 9; outs -= 1
    else: q = ray(P[i]-d*6e-4-N[i]*3e-4, -d, .4); thick[i] = q[0][0] if q else 9
    nout[i] = max(0, outs)
HAK, COAT, PANEL, TAB = 0, 1, 2, 3; lab = np.zeros(n, int); sheet = thick < .03
tabw = np.where(Z > .558, np.where(Z > .645, .078+(1-Z)*.10, .072), 0); front = Y < -.10
tan_ = (col.mean(1) > .36) & (col[:, 0]-col[:, 2] < .22); is_tab = front & ((ax < tabw) | (tan_ & (ax < np.where(Z > .63, .135, .085)) & (Z > .55))); is_coat = (Z > .555) & ((Y > -.05) | (ax > .1+(1-Z)*.135-.004)); ep = np.interp(Z, [.33, .6, .65, 1], [.126, .098, .085, .075]); eb = np.interp(Z, [.33, .6], [.130, .095])
is_pan = np.where(Y < -.03, ax > ep, ax > eb) & (Z > .325)
top = nout == 0; lab[low & top & is_pan] = PANEL; lab[low & top & is_coat] = COAT; lab[low & top & is_tab] = TAB
inn = low & ~top; lab[inn & sheet & is_pan] = PANEL; lab[inn & sheet & is_tab] = TAB
cuff = (Z < .345) & (ax > .05) & (np.hypot(ax-.142, Y+.025) < .088); lab[cuff] = HAK
print('EB labels', {k: int(((lab == v) & low).sum()) for k, v in dict(hakama=0, coat=1, panel=2, tab=3).items()})
# ---- chains on the real surface --------------------------------------------------------------------------------------
def hit(a, zz, layer):
    d = A([math.sin(math.radians(a)), math.cos(math.radians(a)), 0]); h = ray(A([0, R.AXIS[1], zz+.012])+d*.02, d); outs = [q[0] for q in h if q[1] > 0]
    r = (outs[-1] if layer == 'coat' or len(outs) < 2 or zz < .56 else outs[-2])+.02 if outs else .25; return A([0, R.AXIS[1], zz])+d*(r-.004)
R.skirts(hit)
# ---- ponytail: everything behind the tie, in four bundles --------------------------------------------------------------
s = (P-R.TIE)@R.TIEN; pony = hair & (((s > .010) & (Y > -.02)) | (Y > np.interp(Z, [1.48, 1.55, 1.62, 1.66], [.070, .080, .088, .080]))); q = P-R.TIE; rr = np.linalg.norm(q, axis=1); u = q/np.maximum(rr, 1e-6)[:, None]
K = 4; g = pony & (rr > .07); C0 = A([[-.1, .55, .8], [-.75, .5, .3], [-.55, .75, -.4], [0, .7, -.7]], float); C0 /= np.linalg.norm(C0, axis=1)[:, None]
for _ in range(30):
    k = (u[g]@C0.T).argmax(1); C0 = np.stack([u[g][k == j].mean(0) for j in range(K)]); C0 /= np.linalg.norm(C0, axis=1)[:, None]
for j in range(K):
    v = np.nonzero(g)[0][k == j]; pts = [R.TIE+R.TIEN*.008]; rm = np.quantile(rr[v], .97)
    for f in (.38, .70, 1.0): w = np.abs(rr[v]-rm*f) < .02; pts.append(P[v][w].mean(0) if w.sum() > 3 else R.TIE+C0[j]*rm*f)
    R.chain('pony%d_' % j, 'head', pts, 'pony'); print('EB pony', j, len(v), np.round(rm, 3), np.round(pts[-1], 3))
R.save(W_+'chains.npy'); order, PAR, JJ = R.bones(); ix = {b: i for i, b in enumerate(order)}; WT = np.zeros((n, len(order)))
def put(sel, b, w): WT[sel, ix[b]] += w
# ---- weights ------------------------------------------------------------------------------------------------------------
def torso(z_): a, b = sm(z_, 1.01, 1.13), sm(z_, 1.15, 1.27); return dict(hips=1-a, spine=a-b, chest=b)
def torso_into(sel, w): [put(sel, k, v*w) for k, v in torso(Z[sel]).items()]
def field(sel, w): v = R.legs(X[sel], Z[sel]); [put(sel, b, v[:, k]*w) for k, b in enumerate(R.LEGB)]
done = np.zeros(n, bool)
hd = hair | face; i = np.nonzero(hd)[0]; t = Z[i]+np.maximum(0, -Y[i]-.055)*2; h = np.where(hair[i], 1, sm(t, 1.445, 1.495)); nk = sm(Z[i], 1.395, 1.435)*(1-h); put(i, 'head', h); put(i, 'neck', nk); put(i, 'chest', 1-h-nk); done[i] = 1
i = np.nonzero(pony)[0]; WT[i] = 0; a = np.exp((u[i]@C0.T-1)*14); a /= a.sum(1)[:, None]; a = np.where(a < .12, 0, a); a /= a.sum(1)[:, None]
for j in range(K):
    t, _ = seg(P[i], R.CH['pony%d_' % j]['pts']); w = along(np.maximum(t, 0), 3); put(i, 'head', w[:, 0]*a[:, j]); [put(i, 'pony%d_%d' % (j, b), w[:, b]*a[:, j]) for b in (1, 2, 3)]
# arms, sleeves, hands
for sd, sg in (('L', 1), ('R', -1)):
    side = (sgn == sg) & ~hd; p = P*A([sg, 1, 1]); S_, E_, H_ = (R.J[f'{b}.L'] for b in ('upperarm', 'forearm', 'hand')); wide = np.interp(Z, [1.02, 1.09, 1.26, 1.40], [.0015, .028, .040, .050]); x_ = p[:, 0]-xarm; ar = np.where(Z > 1.02, sm(x_, -wide, wide*1.3), arm*1.)
    i = np.nonzero(side & (ar > 0) & (Z > .74))[0]; q = p[i]; a = ar[i]; d = (H_-S_)/np.linalg.norm(H_-S_); e = A([d[2], 0, -d[0]]); e = e/np.linalg.norm(e); h = (q-S_)@e; t = (q-S_)@d
    fo = sm((q-E_)@((H_-E_)/np.linalg.norm(H_-E_)+(E_-S_)/np.linalg.norm(E_-S_))/2, -.05, .05); _, da = seg(q, [E_, H_]); inner = (da < .046) & (q[:, 2] < 1.09) & (q[:, 0] > .325+(1.0-q[:, 2])*.55); sl = np.where(inner, 0, sm(h, .045, .125)*sm(t, .10, .28))*(q[:, 2] > .915); fo = np.where(inner, 1, fo)
    w2 = sm(h, .085, .145); wr = np.where(q[:, 2] < 1.0, sm((q-H_)@R.HAND, -.018, .018), 0)*(sl < .01)
    put(i, 'upperarm.'+sd, a*(1-sl)*(1-fo)); put(i, 'forearm.'+sd, a*(1-sl)*fo*(1-wr)); put(i, f'sleeve{sd}_1', a*sl*(1-w2)); put(i, f'sleeve{sd}_2', a*sl*w2); hw = a*(1-sl)*wr; fin = np.zeros(len(i))
    hz = hw > .5; D = np.stack([seg(q, A(R.FINGERS[f], float))[1] for f in R.FINGERS], 1); D[:, 0] *= np.where(q[:, 1] < -.088, .8, 1.6); D[(q[:, 0] < .447) & (q[:, 1] < -.095), 1:] = 9; D[(q[:, 0] > .452) & (q[:, 2] < .868), 0] = 9; near = D.argmin(1)
    for m, f in enumerate(R.FINGERS):
        g = hz & (near == m) & (q[:, 2] < (.93 if m == 0 else .885)) & (D[:, m] < (.022 if m == 0 else .05)); t, _ = seg(q[g], A(R.FINGERS[f], float)); w = along(t, 3, .30 if m else .4)
        for b in (1, 2, 3): put(i[g], f'{f}{b}.{sd}', w[:, b]*hw[g])
        fin[g] = 1-w[:, 0]
    put(i, 'hand.'+sd, hw*(1-fin)); j = np.nonzero(side & (Z > 1.0))[0]; r_ = (1-ar[j]); c = sm(ax[j], .05, .125)*sm(Z[j], 1.20, 1.33)*.55; put(j, 'shoulder.'+sd, r_*c); torso_into(j, r_*(1-c)); done[i] = 1; done[j] = 1
# collar moves a little with the neck
i = np.nonzero(~hd & (Z > 1.415) & (ax < .09) & (col.mean(1) < .33))[0]; k = .35*sm(Z[i], 1.415, 1.45); WT[i] *= (1-k)[:, None]; put(i, 'neck', k)
# legs and trousers
i = np.nonzero(~hd & ~done & ((lab == HAK) | (lab == PANEL)))[0]; zz = Z[i]; w = np.interp(zz, [.50, .55, .95], [.010, .05, .18]); l = np.clip(.5+X[i]/w, 0, 1); l = l*l*(3-2*l); th = 1-sm(zz, .72, .985); sh = 1-sm(zz, .425, .565); fo = 1-sm(zz, .075, .125); to = (1-sm(Y[i], -.150, -.110))*(zz < .075)
put(i, 'hips', 1-th)
for sd, a in (('L', l), ('R', 1-l)): put(i, 'thigh.'+sd, a*th*(1-sh)); put(i, 'shin.'+sd, a*th*sh*(1-fo)); put(i, 'foot.'+sd, a*th*sh*fo*(1-to)); put(i, 'toe.'+sd, a*th*sh*fo*to)
# coat and side panels: between two chains round the body, between two bones along them
for lb, As, Zs, nm in ((COAT, R.COAT_A, R.COAT_Z, 'coat'),):
    i = np.nonzero(~hd & ~done & (lab == lb))[0]; t = np.interp(-Z[i], [-v for v in Zs], range(len(Zs))); t = np.where(Z[i] > Zs[0], (Zs[0]-Z[i])/(Zs[0]-Zs[1]), t); w = along(t, len(Zs)-1); a = np.abs(ang[i]); f = np.interp(a, As, range(len(As))); f0 = np.minimum(f.astype(int), len(As)-2); fr = f-f0; fr = fr*fr*(3-2*fr)
    k = sm(Z[i], .985, 1.01); torso_into(i, w[:, 0]*k); field(i, w[:, 0]*(1-k))
    for m in range(len(As)):
        share = np.where(f0 == m, 1-fr, np.where(f0+1 == m, fr, 0))
        for sd, sg in (('L', 1), ('R', -1)):
            g = (sgn[i] == sg) & (share > 0); c = 'coatB0_' if nm == 'coat' and m == 0 else f'{nm}{sd}{m}_'
            for b in range(1, len(Zs)): put(i[g], f'{c}{b}', (w[:, b]*share)[g])
# front cloth: left, middle, right
i = np.nonzero(~hd & ~done & (lab == TAB))[0]; m = np.clip(ax[i]/.085, 0, 1); m = sm(m, .55, 1.0); red = (col[i, 0]-col[i, 1] > .14) & (col[i, 0] < .62) & (Y[i] < -.17); rb = np.zeros(n, bool); rb[i[red]] = 1
for _ in range(2): b_ = np.zeros(n, bool); b_[E[rb[E[:, 0]], 1]] = 1; b_[E[rb[E[:, 1]], 0]] = 1; rb |= b_
m = np.where(rb[i] & (ax[i] < .075), 0, m)                                # knot, cords and tassels lie on the middle cloth
for c, sh_ in (('tabC_', 1-m), ('tabL_', m*(X[i] > 0)), ('tabR_', m*(X[i] <= 0))):
    w = along(np.interp(-Z[i], -R.CH[c]['pts'][:, 2], range(4))-np.maximum(0, Z[i]-R.CH[c]['pts'][0, 2])*9, 3); field(i, w[:, 0]*sh_); [put(i, f'{c}{b}', w[:, b]*sh_) for b in (1, 2, 3)]
done[i] = 1; rest = np.nonzero(WT.sum(1) < 1e-6)[0]; torso_into(rest, 1.); print('EB unassigned', len(rest))
# hanging things on belt and shoulders
brown = (col[:, 0]-col[:, 2] > .16) & (col[:, 0] > .38) & (col[:, 0] < .80) & ~hd
i = np.nonzero(brown & (X < -.055) & (X > -.19) & (Y < -.10) & (Z > .86) & (Z < 1.045))[0]; w = 1-sm(Z[i], .995, 1.035); WT[i] *= (1-w)[:, None]; put(i, 'gourd_1', w); ng = len(i)
i = np.nonzero(brown & (ax > .10) & (ax < .165) & (Z > 1.19) & (Z < 1.33))[0]; w = 1-sm(Z[i], 1.285, 1.325); WT[i] *= (1-w)[:, None]
for sd, sg in (('L', 1), ('R', -1)):
    for fb, f in (('F', Y[i] < 0), ('B', Y[i] >= 0)): g = f & (sgn[i] == sg); put(i[g], f'tas{fb}{sd}_1', w[g])
print('EB gourd', ng, 'tassels', len(i))
# ---- even out the borders (not on hands, face, hair), four bones a vertex -------------------------------------------------
WT /= WT.sum(1)[:, None]; free = ~hd & (Z > .30) & ~((Z < .99) & (ax > .36)); deg = np.zeros(n); np.add.at(deg, E.ravel(), 1); lock = np.zeros(n, bool); lock[np.nonzero(WT[:, [ix['gourd_1']]].sum(1) > .5)[0]] = 1; free &= ~lock
diff = lambda i, j: np.abs(WT[i]-WT[j]).sum(1)/2
G_ = np.where(low, np.array([0, 1, 0, 2])[lab], 0)                       # garments: trousers with body, coat, front cloth
tie = (diff(E[:, 0], E[:, 1]) > .3) & (G_[E[:, 0]] != G_[E[:, 1]]) & free[E[:, 0]] & free[E[:, 1]] & (Z[E].mean(1) < 1.30) & (Z[E].mean(1) > .34)       # edges that glue two garments together
Es = E[~tie]; deg = np.zeros(n); np.add.at(deg, Es.ravel(), 1); print('EB glued edges', int(tie.sum()))
for _ in range(4):
    S2 = np.zeros_like(WT); np.add.at(S2, Es[:, 0], WT[Es[:, 1]]); np.add.at(S2, Es[:, 1], WT[Es[:, 0]]); S2 = np.where(deg[:, None] > 0, S2/np.maximum(deg, 1)[:, None], WT); WT[free] = .55*WT[free]+.45*S2[free]
k = np.argsort(-WT, 1)[:, 4:]; np.put_along_axis(WT, k, 0, 1); WT[WT < .012] = 0; WT /= WT.sum(1)[:, None]
# ---- a face across two garments goes with one of them: its other corners become points of their own, so nothing stretches between layers
import bmesh
from collections import defaultdict
tied = {tuple(sorted(e)) for e in E[tie].tolist()}; nb = defaultdict(set); [(nb[a].add(b), nb[b].add(a)) for a, b in Es.tolist()]; CN = np.empty(len(me.loops)*3, 'f4'); me.corner_normals.foreach_get('vector', CN); CN = CN.reshape(-1, 3)
b = bmesh.new(); b.from_mesh(me); la = b.loops.layers.float_vector.new('cn'); b.faces.ensure_lookup_table(); li = 0; sep = []; newW = []; done_ = {}
for f in b.faces:
    for l in f.loops: l[la] = CN[l.index] if l.index >= 0 else CN[li]; li += 1
ga = (1+5**.5)/2; DR = A([[math.cos(2*math.pi*i/ga)*math.sqrt(1-h*h), math.sin(2*math.pi*i/ga)*math.sqrt(1-h*h), h] for i, h in ((i, 1-1.25*(i+.5)/140) for i in range(140))])
def seen(f):
    """from how many places beside and above can the face be seen in the rest pose"""
    vs = [v.index for v in f.verts]; c_ = 0
    for i in range(1, len(vs)-1):
        t = P[[vs[0], vs[i], vs[i+1]]]; m_ = np.cross(t[1]-t[0], t[2]-t[0]); m_ /= max(1e-12, np.linalg.norm(m_))
        for w in ((1/3, 1/3, 1/3), (.8, .1, .1), (.1, .8, .1), (.1, .1, .8)): o_ = Vector(w@t+m_*3e-4); c_ += sum(1 for d in DR[DR@m_ > .05] if bvh.ray_cast(o_, Vector(d))[0] is None)
    return c_/(len(vs)-2)
# cream paint of the front cloth that lies on the trousers below it: those faces borrow the picture of a plain trouser face near by
uv_ = b.loops.layers.uv.active; tone = np.zeros(len(b.faces)); fc = A([f.calc_center_median() for f in b.faces]); gou = WT[:, ix['gourd_1']] > .02; same = A([not gou[[v.index for v in f.verts]].any() and low[(vs := [v.index for v in f.verts])].all() and ((lab[vs] == 0).all() or (np.isin(lab[vs], (0, PANEL)).all() and P[vs][:, 1].max() < -.08 and P[vs][:, 2].min() > .54 and ax[vs].max() < .19)) for f in b.faces]); im_ = {}
def pix(f):
    m_ = me.materials[f.material_index]
    if m_.name not in im_: nd = next(x for x in m_.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node; im = nd.image; px = np.empty(im.size[0]*im.size[1]*4, 'f4'); im.pixels.foreach_get(px); im_[m_.name] = px.reshape(im.size[1], im.size[0], 4)[..., :3]
    I_ = im_[m_.name]; u = A([l[uv_].uv for l in f.loops]); c_ = u.mean(0); q = np.vstack([c_]+[(u*a_+np.roll(u, 1, 0)*(1-a_))*r_+c_*(1-r_) for r_ in (.35, .65, .93) for a_ in (0, .33, .67)]); return I_[np.clip((q[:, 1]*I_.shape[0]).astype(int), 0, I_.shape[0]-1), np.clip((q[:, 0]*I_.shape[1]).astype(int), 0, I_.shape[1]-1)].mean(1)
cand = [f for f in b.faces if same[f.index] and .40 < fc[f.index][2] < .97]; light = {f.index: pix(f) for f in cand}; plain = [i for i, v in light.items() if v.max() < .30]; pc = fc[plain]; nd_ = 0
def plainly(f):
    global nd_
    for j in A(plain)[np.argsort(((pc-fc[f.index])**2).sum(1))[:40]]:
        g_ = b.faces[int(j)]
        if len(g_.loops) == len(f.loops) and g_.material_index == f.material_index: [setattr(l[uv_], 'uv', k_[uv_].uv.copy()) for l, k_ in zip(f.loops, g_.loops)]; nd_ += 1; break
for f in cand:
    if light[f.index].max() > .36: plainly(f)
TR = np.median(A([im_['Ren_Body'][int(np.clip(l[uv_].uv[1], 0, .9999)*im_['Ren_Body'].shape[0]), int(np.clip(l[uv_].uv[0], 0, .9999)*im_['Ren_Body'].shape[1])] for j in plain for l in b.faces[int(j)].loops]), 0); print('EB trouser colour', np.round(TR, 3))
# the inside of the front cloth is painted dark: it borrows the cream of the outside, so a fold never looks like a hole
def rgb(f): pix(f); I_ = im_[me.materials[f.material_index].name]; u = A([l[uv_].uv for l in f.loops]).mean(0); return I_[int(np.clip(u[1], 0, .9999)*I_.shape[0]), int(np.clip(u[0], 0, .9999)*I_.shape[1])]
tabf = [f for f in b.faces if (G_[(vs := [v.index for v in f.verts])] == 2).sum()*2 > len(vs) and not gou[vs].any() and .5 < fc[f.index][2] < .93]; tone_ = {f.index: (pix(f), rgb(f)) for f in tabf}; cream = [i for i, (q, c) in tone_.items() if q.min() > .55 and c[0]-c[2] < .25]; cc = fc[cream]; ni_ = 0
for f in tabf:
    q, c = tone_[f.index]
    if q.min() > .42 or c[0]-c[1] > .10 or (rb[[v.index for v in f.verts]].any() and q.max() < .5): continue
    if q.max() > .55 and N[[v.index for v in f.verts], 1].mean() < -.3 and f.normal.y < -.5 and q.mean() > .5: continue       # gold pattern on the outside stays
    for j in A(cream)[np.argsort(((cc-fc[f.index])**2).sum(1))[:60]]:
        g_ = b.faces[int(j)]
        if len(g_.loops) == len(f.loops) and g_.material_index == f.material_index: [setattr(l[uv_], 'uv', k_[uv_].uv.copy()) for l, k_ in zip(f.loops, g_.loops)]; ni_ += 1; break
print('EB cream faces', len(cream), 'inside painted', ni_, 'of', len(tabf))
drop = []
for f in list(b.faces):
    vs = [v.index for v in f.verts]; m = len(vs)
    if not any(tuple(sorted((vs[i], vs[i-1]))) in tied for i in range(m)):
        if low[vs].all() and (G_[vs] == 0).all() and .56 < P[vs][:, 2].min() and P[vs][:, 2].max() < .97 and seen(f) < 14: drop.append(f)      # ragged remains below coat and front cloth: the lining takes over
        continue
    D_ = G_[vs][:, None] == G_[vs][None]; sn = seen(f)
    if sn < 14: drop.append(f); continue
    gs = G_[vs]; o_ = 2 if (gs == 2).any() and col[vs].mean() > .33 else 1 if (gs == 1).mean() > .6 and sn > 60 else 0 if (gs == 0).any() else 1; own = int(np.nonzero(gs == o_)[0][0]) if (gs == o_).any() else 0
    if o_ == 0 and not gou[vs].any() and ((lab[vs] != PANEL).all() or P[vs][:, 2].min() > .54) and P[vs][:, 1].mean() < .02 and pix(f).max() > .36: plainly(f)
    for i, l in enumerate(list(f.loops)):
        if D_[own, i]: continue
        sep.append((l, vs[i], [vs[k] for k in range(m) if D_[own, k]]))
print('EB cream paint on the trousers', nd_); b.verts.ensure_lookup_table(); P2 = list(P)
for l, v, keep in sep:
    w = WT[keep].mean(0); near_ = [k for k in nb[v] | {q for a in keep for q in nb[a]} | set(keep) if G_[k] == G_[keep[0]]]; near_ = near_ or keep; g = 1/np.maximum(1e-4, np.linalg.norm(P[near_]-P[v], axis=1))**2; w = (WT[near_]*g[:, None]).sum(0)/g.sum(); old = l.vert; nv = bmesh.utils.loop_separate(l) if len(old.link_loops) > 1 else old
    newW.append((nv, w))
b.verts.index_update(); W2 = np.zeros((len(b.verts), len(order))); b.verts.ensure_lookup_table(); W2[:n] = WT
idx = [(nv.index, w) for nv, w in newW]
for k, w in idx: W2[k] = w
bmesh.ops.delete(b, geom=drop, context='FACES_ONLY'); left = set(b.faces); dust = []                                           # specks left over between the layers
while left:
    st = [left.pop()]; isl = [st[0]]
    while st:
        for e in st.pop().edges:
            for g_ in e.link_faces:
                if g_ in left: left.remove(g_); st.append(g_); isl.append(g_)
    if len(isl) < 14 and .4 < isl[0].calc_center_median().z < 1.0: dust += isl
bmesh.ops.delete(b, geom=dust, context='FACES_ONLY'); print('EB specks', len(dust)); b.to_mesh(me); b.free(); print('EB hidden glue faces dropped', len(drop), 'split corners', len(idx), 'points', n, '->', len(me.vertices)); n = len(me.vertices); P = np.empty(n*3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); k = np.argsort(-W2, 1)[:, 4:]; np.put_along_axis(W2, k, 0, 1); W2 /= W2.sum(1)[:, None]; WT = W2
cn = np.empty(len(me.loops)*3, 'f4'); me.attributes['cn'].data.foreach_get('vector', cn); me.normals_split_custom_set(cn.reshape(-1, 3).tolist()); me.attributes.remove(me.attributes['cn'])
# ---- plain dark lining inside the trousers, so an opening never shows through him
def lining():
    V, Fc = [], []; zs = np.linspace(.365, .965, 17); na = 28; cx = lambda z_: np.interp(z_, [.22, .50, .93], [.156, .128, .088])
    for sd in (1, -1):
        Rr = np.full((len(zs), na), np.nan)
        for i, z_ in enumerate(zs):
            for k in range(na):
                a = 2*math.pi*k/na; d = Vector((math.sin(a), math.cos(a), 0)); o_ = Vector((cx(z_)*sd, -.022, z_)); q = bvh.ray_cast(o_, d, .3); x_ = q[3] if q[0] is not None else .12; x_ -= .030 if q[0] is not None and (G_[list(F[q[2]])] == 2).any() else .013 if q[0] is not None and (G_[list(F[q[2]])] == 1).any() else .004 if z_ > .53 else 0; lim = (cx(z_)-.002)/max(1e-6, -d.x*sd) if d.x*sd < 0 else 9; Rr[i, k] = min(x_, lim, .150)
        for _ in range(3): Rr = np.minimum(Rr, (np.roll(Rr, 1, 1)+np.roll(Rr, -1, 1)+2*Rr)/4); u_ = np.vstack([Rr[:1], Rr, Rr[-1:]]); Rr = np.minimum(Rr, (u_[:-2]+u_[2:]+2*Rr)/4)
        Rr = np.maximum(Rr-.005, .02); o0 = len(V)
        for i, z_ in enumerate(zs):
            for k in range(na): a = 2*math.pi*k/na; V.append((cx(z_)*sd+math.sin(a)*Rr[i, k], -.022+math.cos(a)*Rr[i, k], z_))
        for i in range(len(zs)-1):
            for k in range(na): k2 = (k+1) % na; f_ = (o0+i*na+k, o0+(i+1)*na+k, o0+(i+1)*na+k2, o0+i*na+k2); Fc.append(f_ if sd else f_)
    m_ = bpy.data.meshes.new('Ren_Lining'); m_.from_pydata(V, [], Fc); m_.update(); [setattr(p_, 'use_smooth', True) for p_ in m_.polygons]; o_ = bpy.data.objects.new('Ren_Lining', m_); bpy.context.scene.collection.objects.link(o_)
    navy = np.median(col[(lab == PANEL) & low & (col.mean(1) < .25)], 0); navy = TR; lin_ = tuple(((navy+.055)/1.055)**2.4)+(1,); print('EB lining colour', np.round(navy, 3)); mt_ = bpy.data.materials.new('Ren_Lining'); mt_.diffuse_color = lin_; mt_.use_nodes = True; bs = mt_.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value = lin_; bs.inputs['Roughness'].default_value = 1; m_.materials.append(mt_)
    v_ = A(V); w_ = R.legs(v_[:, 0], v_[:, 2]); gp = [o_.vertex_groups.new(name=x) for x in R.LEGB]; [gp[k].add([i], float(w_[i, k]), 'REPLACE') for i in range(len(V)) for k in range(5) if w_[i, k] > .01]; print('EB lining', len(V), len(Fc)); return o_
lin = lining()
np.savez(W_+'rig.npz', W=WT, P=P, bones=A(order))
# ---- armature -----------------------------------------------------------------------------------------------------------------
a = bpy.data.armatures.new('Rig'); rig = bpy.data.objects.new('Rig', a); bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
for b in order:
    e = a.edit_bones.new(b); e.head = JJ[b]; e.tail = JJ[b]+A([0, .08 if b in R.CORE else .02, 0]); e.roll = 0
    if b != 'root': e.parent = a.edit_bones[PAR[b]]
bpy.ops.object.mode_set(mode='OBJECT')
for nm, w in ((o.name, {'Ren_Eye_L': 'eye.L', 'Ren_Eye_R': 'eye.R'}.get(o.name, 'head')) for o in list(bpy.data.objects) if o.name.startswith(('Ren_Eye', 'Ren_Lash'))):
    o = bpy.data.objects[nm]; o.data.transform(o.matrix_world); o.matrix_world.identity(); o.vertex_groups.new(name=w).add(range(len(o.data.vertices)), 1, 'REPLACE'); o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig
for b in order:
    v = np.nonzero(WT[:, ix[b]] > 0)[0]
    if len(v): g = body.vertex_groups.new(name=b); [g.add([int(j)], float(WT[j, ix[b]]), 'REPLACE') for j in v]
lin.parent = rig; lin.modifiers.new('Armature', 'ARMATURE').object = rig; body.parent = rig; body.modifiers.new('Armature', 'ARMATURE').object = rig
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('BlenderSource/Ren/Ren_Rig.blend'), relative_remap=False); print('EB bones', len(order), 'unused', [b for b in order if WT[:, ix[b]].max() <= 0])
