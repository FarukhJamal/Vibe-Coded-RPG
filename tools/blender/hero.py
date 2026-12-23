"""Hero kit: sculpted heads, folded cloth with thickness, painted patterns, plates, ropes and shaped hair.
Everything is built on the bones from chars.py, so all animation keeps working. Vertex alpha carries the pattern id
(see tools/textures/gen_patterns.py): ids 1..8 are used once upwards from a hem, 9 and above tile."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outfits import *
WAVE, SWIRL, VINE, BLOOM, FLAME, PEAK, CLOUD, CREST, PLATE, SCALE, PLUME, PELT, FILI, TOOL, WICKER, TWIST, WEAR = range(1, 18)
def KP(slot, sh=1., aux=0., pat=0): return A([slot / 31, sh * .8, aux, 1 - pat / 31])
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def ell(p, c, r):
    q = (p - A(c)) / A(r); k0 = np.linalg.norm(q, axis=-1); k1 = np.linalg.norm(q / A(r), axis=-1); return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def cap3(p, a, b, ra, rb):
    a, b = A(a, float), A(b, float); d = b - a; h = np.clip(((p - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(p - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)
def catmull(P, n):
    P = A(P, float)
    if len(P) < 3: t = np.linspace(0, 1, n)[:, None]; return P[0] * (1 - t) + P[-1] * t
    if len(P) >= n: u = np.linspace(0, len(P) - 1, n); return np.stack([np.interp(u, np.arange(len(P)), P[:, k]) for k in range(3)], 1)
    return resample(P, n)

def folds(n, m, k, amp, seed=0, rise=1.2, sharp=.7, drift=.6, start=0.):
    """vertical drapery ridges that deepen towards the hem; n rows top to bottom, m columns"""
    r = np.random.default_rng(seed); p = r.uniform(0, TAU, 4); j = np.arange(m) / m * TAU; o = []
    for i in range(n):
        t = i / (n - 1); u = max(0, (t - start) / (1 - start)); x = j * k + .8 * np.sin(j * 2 + p[0]) + .5 * np.sin(j * 3 + p[1]) + drift * np.sin(t * 2.2 + p[2] + j); w = (.5 + .5 * np.cos(x)) ** sharp * 2 - 1
        o.append(amp * u ** rise * (w * (.75 + .25 * np.sin(j * 2 + p[3])) + .22 * np.cos(x * 2.3 + p[2])))
    return A(o)

class H(G):
    # ---- surfaces -------------------------------------------------------------------
    def surf(s, P, slot, closed=False, D=None, pat=WEAR, tile=.3, thick=.007, inner=DK, sh=1., flip=None, uvs=None, cav=.34, rim=True, across=False):
        """cloth or plate from a grid of points, rows running down to the hem. Adds folds, painted cavities, lining and a turned edge."""
        P = A(P, float); n, m = P.shape[:2]
        def normals(Q):
            du = np.gradient(Q, axis=0); dv = (np.roll(Q, -1, 1) - np.roll(Q, 1, 1)) / 2 if closed else np.gradient(Q, axis=1); N = np.cross(du, dv); return N / np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        N = normals(P)
        if flip is None: flip = float((N * (P - P.mean(1, keepdims=True))).sum()) < 0
        if flip: N = -N
        S = np.full((n, m), sh, float)
        if D is not None:
            P = P + N * D[..., None]; a = np.abs(D).max() + 1e-9; S = S * (1 + cav * np.clip(D / a, -1, 1))
        N2 = normals(P); N2 = -N2 if flip else N2
        if uvs is None:
            w = np.linalg.norm(np.diff(P[-1], axis=0, append=P[-1][:1]), axis=1); u = np.concatenate([[0], np.cumsum(w)]); L = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1); v = np.concatenate([[0], np.cumsum(L)]); v = v[-1] - v; mm = m + 1 if closed else m
            if closed: u = u / u[-1] * max(1, round(u[-1] / tile)) * tile
            uvs = np.stack(np.meshgrid(u[:mm] / tile, v / tile), 2)
            if across: uvs = uvs[..., ::-1]
        t = np.linspace(0, 1, n); C = A([[KP(slot, min(1.24, max(.3, S[i, j])), t[i], pat) for j in range(m)] for i in range(n)]); s.grid(P, 'c', C, cv=closed, flip=flip, uvs=uvs)
        if thick:
            I = P - N2 * thick; s.grid(I, 'c', KP(inner, .62), cv=closed, flip=not flip)
            if rim: s.grid(A([P[-1], P[-1] - N2[-1] * thick]), 'c', KP(slot, 1.08), cv=closed, flip=flip)
        return P, N2
    def ribbon(s, path, w, th, slot, up, pat=0, tile=.12, seg=None, taper=None, sh=1.):
        """flat band swept along a path. up = facing direction, one vector or one per point; v runs across the band"""
        path = A(path, float); n = len(path); T = np.gradient(path, axis=0); up = np.broadcast_to(A(up, float), path.shape); W = np.broadcast_to(A(w, float), (n,)) * (1 if taper is None else np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(taper)), taper)); R = []; q = [(-.5, 0), (-.44, .5), (-.2, .62), (.2, .62), (.44, .5), (.5, 0), (.44, -.5), (-.44, -.5)]
        for i in range(n): t = nrm(T[i]); sd = nrm(np.cross(t, up[i])); u = np.cross(sd, t); R.append([path[i] + sd * a * W[i] + u * b * th for a, b in q])
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]) / tile; va = [0, .06, .3, .7, .94, 1, .94, .06, 0]; s.grid(A(R), 'c', KP(slot, sh, 0, pat), cv=True, flip=True, uvs=A([[(L[i], v) for v in va] for i in range(n)]))
        for i, fl in ((0, False), (-1, True)): s.grid(A([[R[i][0], R[i][1], R[i][2], R[i][3], R[i][4], R[i][5]], [R[i][0], R[i][7], R[i][7], R[i][6], R[i][6], R[i][5]]]), 'c', KP(slot, .8), flip=fl)
    def rope(s, path, r, slot, twist=1., strands=2):
        path = A(path, float); L = np.linalg.norm(np.diff(path, axis=0), axis=1).sum(); n = max(8, int(L / (r * 1.1))); P = catmull(path, n); T = np.gradient(P, axis=0); a = np.linspace(0, L / (r * 4.2) * TAU * twist, n); sd = frame(T[0])[:, 0]; X = []
        for i in range(n): t = nrm(T[i]); sd = nrm(sd - t * (sd @ t)); X.append((sd, np.cross(t, sd)))
        for k in range(strands): s.tube(A([P[i] + (X[i][0] * math.cos(a[i] + k * TAU / strands) + X[i][1] * math.sin(a[i] + k * TAU / strands)) * r * .5 for i in range(n)]), r * .6, 'c', KP(slot, 1.05, 0, 0), seg=6)
    def tassel(s, p, L=.09, slot=CO, r=.013, cap=GO, d=(0, 0, -1)):
        R = frame(-A(d, float)); s.lathe([(0, r * .9), (r * .7, r * .6), (r * .95, 0), (r * .7, -r * .7)], 'c', KP(cap), p, seg=10, R=R, sharp=False); s.lathe([(r * .62, -r * .6), (r * .95, -L * .35), (r * 1.25, -L * .85), (r * 1.2, -L), (0, -L * .94)], 'c', KP(slot, 1., 0, PELT), p, seg=12, R=R, sharp=False)
    def bow(s, p, f, slot=CO, r=.012, w=.075, tails=(.2, .16), tslot=None):
        """soft knot facing f with two loops and two tasselled tails"""
        f = nrm(f); x = nrm(np.cross((0, 0, 1), f)); z = A([0, 0, 1.]); p = A(p, float)
        for sg in (-1, 1): s.rope([p, p + x * sg * w * .5 + z * w * .34 + f * .012, p + x * sg * w + z * w * .06 + f * .014, p + x * sg * w * .62 - z * w * .3 + f * .012, p + f * .006], r, slot)
        s.tube([p - x * r * 1.5 + f * .012, p + f * .02, p + x * r * 1.5 + f * .012], r * 1.35, 'c', KP(slot, 1.1), seg=8)
        for sg, L in zip((-1, 1), tails):
            if L: e = p + x * sg * .03 - z * L + f * .012; s.rope([p, p + x * sg * .016 - z * L * .35 + f * .02, e], r * .75, slot); s.tassel(e, .075, tslot if tslot is not None else slot, r * 1.05)
    def studs(s, pts, up, r=.006, slot=GO):
        for p, u in zip(pts, np.broadcast_to(A(up, float), A(pts).shape)): s.lathe([(r, 0), (r * .8, r * .5), (0, r * .8)], 'c', KP(slot, 1.1), p, seg=7, R=frame(u), sharp=False)
    def panel(s, a, w, z0, L, slot, pat=0, tile=None, off=.03, flare=.05, trim=None, k=1.5, amp=.006, tip=0., stiff=.4, ragged=0., taper=1., seed=0, inner=DK):
        """hanging strip of cloth (sash end, tabard, coat tail) at angle a around the hips"""
        B = s.B; n, m = 14, 13; P = []; r = np.random.default_rng(seed + int(a * 100) % 97)
        for i in range(n):
            t = i / (n - 1); row = []
            for j in range(m):
                u = -1 + 2 * j / (m - 1); z = z0 - L * t; rx, ry, yc = B.ring(max(z, s.zl(1.02)), off); b = a + u * w * .5 * (1 + (taper - 1) * t); fl = flare * t ** 1.2; dz = (tip * (1 - abs(u)) * L if i == n - 1 else 0) + (ragged * r.uniform(-1, 1) if i == n - 1 else 0)
                row.append((math.sin(b) * (rx + fl), yc - math.cos(b) * (ry + fl), z - dz * t))
            P.append(row)
        s.wf = s.skirtw(stiff); W = np.linalg.norm(A(P[-1])[-1] - A(P[-1])[0]); Q, N = s.surf(P, slot, D=folds(n, m, k, amp, seed), pat=pat or WEAR, tile=tile or (W if pat else .3), flip=False if False else None, inner=inner)
        if trim is not None: E = np.vstack([Q[:, 0], Q[-1, 1:-1], Q[::-1, -1]]); s.tubew(E + np.vstack([N[:, 0], N[-1, 1:-1], N[::-1, -1]]) * .002, .0065, KP(trim), seg=5)
        return Q
    # ---- body -----------------------------------------------------------------------
    def sculpt(s, c, sdf, dirs, r0=.3, it=46):
        """outermost surface of a distance field along rays from c"""
        r = np.full(dirs.shape[:-1], r0)
        for _ in range(it): r = np.maximum(r - sdf(A(c) + dirs * r[..., None]) * .72, .002)
        return A(c) + dirs * r[..., None]
    HEADS = dict(masc=dict(jaw=.92, chin=.98, brow=1.1, cheek=.94, eye=.86, nose=1.05, lip=.95, w=.955), fem=dict(jaw=.92, chin=.86, brow=.55, cheek=1.02, eye=1., nose=.82, lip=1.05, w=.985), brute=dict(jaw=1.38, chin=1.6, brow=2., cheek=1.12, eye=.8, nose=1.5, lip=1.1, w=1.04), stout=dict(jaw=1.2, chin=1.25, brow=1.6, cheek=1.1, eye=.84, nose=1.45, lip=1., w=1.04), small=dict(jaw=1.0, chin=1.0, brow=.9, cheek=1.06, eye=1.12, nose=1.35, lip=1.2, w=1.))
    def head(s, race=0):
        """sculpted head: skull, cheekbones, brow, sockets, nose, lips and jaw blended together; planar face UVs for the painted features"""
        B = s.B; HH = B.H; o = B.J['head'] - A([0, 0, .012]); q = s.HEADS[B.name]; j, ch, br, ck, ey, no, lp, w = [q[k] for k in ('jaw', 'chin', 'brow', 'cheek', 'eye', 'nose', 'lip', 'w')]
        def sdf(p):  # x side, y forward, z up, in head units
            x = np.abs(p[..., 0]) / w; p = np.stack([x, p[..., 1], p[..., 2]], -1)
            d = ell(p, (0, -.012, .160), (.0785, .1, .0925)); d = smin(d, ell(p, (0, .024, .112), (.0665, .0625, .082)), .03); d = smin(d, ell(p, (0, .032, .052), (.0455 * j, .045, .042)), .03); d = smin(d, ell(p, (.040 * j, .0, .058), (.016 * j, .026, .024)), .032)
            d = smin(d, ell(p, (0, .069, .018), (.0165 * ch, .0135 * ch, .0135)), .024); d = smin(d, ell(p, (.043 * ck, .049, .094), (.021, .020, .016)), .026)
            d = smin(d, cap3(p, (0, .0755, .1375), (.044, .063, .1385), .0085 * br + .002, .007 * br + .002), .02)
            sock = ell(p, (.0335, .094, .1165), (.0235, .017, .0125)); d = -smin(-d, sock, .016); d = smin(d, ell(p, (.0335, .0585, .1155), (.0205 * ey ** .3, .0205, .0175)), .006)
            d = smin(d, cap3(p, (0, .0765, .128), (0, .0955 + .006 * (no - 1), .0855), .0052, .0072 * no), .012); d = smin(d, ell(p, (.0085 * no, .0865, .0805), (.0072 * no, .0085, .006)), .006)
            d = smin(d, ell(p, (0, .0815, .0585), (.0185 * lp, .0085, .0048 * lp)), .007); d = smin(d, ell(p, (0, .0800, .0500), (.0145 * lp, .0085, .0052 * lp)), .006); return d
        nl, m = 74, 72; lat = np.linspace(0, 1, nl); lat = math.pi * (lat + .055 * np.sin(lat * TAU)); lon = np.arange(m) / m * TAU; lon = lon - .42 * np.sin(lon); D = np.stack([np.sin(lat)[:, None] * np.sin(lon)[None], np.sin(lat)[:, None] * np.cos(lon)[None], np.repeat(np.cos(lat)[:, None], m, 1)], 2)
        P = s.sculpt((0, .012, .112), sdf, D, .2); P[0] = P[1].mean(0); P[-1] = P[-2].mean(0); P[..., 1] *= -1; s.wf = s.rig('head'); front = P[..., 1] < -.012
        uv = np.stack([np.where(front, (P[..., 0] + .0925) / .185, 3 + P[..., 0]), np.where(front, (P[..., 2] - .005) / .185, 3.)], 2); uv = np.concatenate([uv, uv[:, :1]], 1); s.grid(P * HH + o, 'c', KP(FACE), cv=True, flip=False, uvs=uv)
        s.wf = s.torso(); J = B.J; r1, r2 = B.b['tx'][6], B.b['tx'][7]; nk = J['neck']; hd = J['head']; Q = catmull([nk - A([0, -.004, .075]), nk - A([0, -.006, .02]), (nk + hd) / 2 + A([0, .010, .0]), hd + A([0, .010, .035])], 9); s.tubew(Q, np.interp(np.linspace(0, 1, 9), [0, .28, .6, 1], [r1 * 1.55, r1 * 1.0, r2 * .98, r2 * 1.02]), SK, seg=18)
    def ears(s, kind):
        HH = s.B.H; o = s.B.J['head']; s.wf = s.rig('head')
        L, up, wd, out = dict(human=(.052, .022, .021, .45), elf=(.135, .072, .027, .95), short=(.085, .044, .027, .95), goblin=(.205, .03, .052, 1.05))[kind]
        for sg in (-1, 1):
            b = o + A([sg * .0765, .006, .092]) * HH; dr = nrm(A([sg * out, .42 if kind != 'human' else .75, up / L * 1.3 + (.7 if kind == 'human' else 0)])); wv = nrm(np.cross(dr, A([sg * .35, -1., 0.])));  wv = wv if wv[2] > 0 else -wv; fr = nrm(np.cross(wv, dr)); fr = fr if fr[1] < 0 else -fr; n = 12; P = []; C = []
            for i in range(n):
                t = i / (n - 1); c = b + (dr * L * t + A([0, 0, up * .35 * t * t - .1 * L * math.sin(t * math.pi)])) * HH; ww = wd * HH * min(1, .52 + t * 2.2) * (1 - t ** 1.6) ** .75 + .0006; dp = .010 * HH * (1 - t); P.append([c + wv * ww, c + wv * ww * .62 + fr * dp * .15, c + wv * ww * .1 - fr * dp * .55, c - wv * ww * .5 + fr * dp * .1, c - wv * ww + fr * dp * .3, c - wv * ww * .5 - fr * dp * 1.3 - fr * .003, c + wv * ww * .4 - fr * dp * 1.5 - fr * .003]); C.append([KP(SK, 1.06), KP(SK2, .96), KP(SK2, .78), KP(SK2, .92), KP(SK, 1.02), KP(SK, .95), KP(SK, .95)])
            P = A(P); N = np.cross(P[4][0] - P[3][0], P[3][2] - P[3][0]); s.grid(P, 'c', A(C), cv=True, flip=(N @ fr) < 0 if False else sg < 0)
    # ---- clothing -------------------------------------------------------------------
    def coatw(s, stiff=.35):
        a, b = s.torso(), s.skirtw(stiff); z = s.B.J['hips'][2]
        return lambda V: [w if p[2] > z else q for p, w, q in zip(V, a(V), b(V))]
    def robe(s, slot, end=.3, top=1.0, open0=.3, open1=.35, flare=.12, k=9, amp=.016, pat=0, tile=.34, off=.024, trim=None, tw=.05, waist=.3, n=30, m=84, stiff=.35, inner=DK, seed=1, ragged=0., tpat=0, z1=None, flap=0., back=0.):
        """open or closed robe body from neck to hem in one sheet. open0/open1 = half angle of the front gap at the top and hem"""
        B = s.B; zt = s.Z(top); ze = s.zl(end) if z1 is None else z1; zw = s.Z(waist); P = []; q = B.b['leg_r'] ** .6; r = np.random.default_rng(seed); jag = r.uniform(0, 1, m); closed = open0 == 0 and open1 == 0
        for i in range(n):
            t = i / (n - 1); z = zt + (ze - zt) * t; g = max(0, (zw - z) / max(1e-6, zw - ze)); a0 = open0 + (open1 - open0) * min(1, t * 1.15); rx, ry, yc = B.ring(max(z, s.zl(1.02)), off + .004 * math.sin(min(1, t * 3) * math.pi)); row = []
            for j in range(m):
                a = (j / m if closed else j / (m - 1)); a = a * TAU if closed else a0 + (TAU - 2 * a0) * a; e = 2.3; c, d = math.sin(a), math.cos(a); kk = (abs(c) ** e + abs(d) ** e) ** (-1 / e); fl = flare * q * g ** 1.05; bk = back * g * max(0, -d); zz = z + (ragged * (jag[j] - .3) * (i == n - 1 or i == n - 2) if ragged else 0)
                pt = A([(rx + fl) * c * kk, yc - (ry + fl) * d * kk + bk, zz]);
                if B.b['bust'] and z > zw: pt[1] = min(pt[1], B.pt(a, z, off)[1]) if d > 0 else pt[1]
                row.append(pt)
            P.append(row)
        s.wf = s.coatw(stiff); Q, N = s.surf(P, slot, closed=closed, D=folds(n, m, k, amp, seed, start=max(0, (zt - zw) / (zt - ze) * .8)), pat=pat or WEAR, tile=tile, inner=inner)
        if trim is not None:
            if not closed: [s.ribbon(Q[:, c] + N[:, c] * .005, tw, .012, trim, N[:, c], tpat, tw * 2.2) for c in (1, -2)]
            else: s.tubew(np.vstack([Q[-1], Q[-1][:1]]), .008, KP(trim), seg=5, caps=False)
        return Q, N
    def collar(s, slot, v=.42, low=.5, w=.042, off=.026, pat=0, cross=True, th=.014, up=1.045, layers=1, end=.24):
        """kimono neckband: wraps the neck and crosses over the chest, left over right"""
        s.wf = s.torso(); B = s.B
        for sg in (-1, 1):
            q = [(math.pi, up), (2.5, up + .004), (1.8, up - .004), (1.15, up - .03), (v * 1.25, .955), (v * .95, .88), (v * .62, (.88 + low) / 2 + .02), (.05, low), (-.38 if cross else .04, low - .15), (-.62 if cross else .06, max(end, low - .27))]; o = off + (.007 if sg < 0 else 0); P = catmull([B.pt(sg * a, s.Z(z), o) for a, z in q], 34); C = A([[0, .01, p[2]] for p in P]); U = P - C; U[:, 2] = .25 * np.linalg.norm(U, axis=1); s.ribbon(P, w, th, slot, U, pat, w * 2.4)
    def chest(s, slot, v=.4, low=.5, off=.014, z0=.02, z1=1.0, inner=SK, k=5, amp=.0035, pat=0, tile=.3):
        """shirt body with a skin V at the neck"""
        B = s.B; n, m = 26, 60; P = []; C = []; zl, zn = s.Z(low), s.Z(1.0)
        for i in range(n):
            z = s.Z(z0 + (z1 - z0) * (1 - i / (n - 1))); P.append([B.pt((j / m * TAU + math.pi) % TAU - math.pi, z, off) for j in range(m)])
        P = A(P); s.wf = s.torso(); D = folds(n, m, k, amp, 3, .6, start=.2); Q, N = s.surf(P, slot, True, D, pat=pat or WEAR, tile=tile, thick=0)
        if v:
            G_ = [];
            for z in np.linspace(low - .02, 1.03, 12): vv = v * 1.5 * max(.04, (z - low) / (1 - low)) ** .9; G_.append([B.pt(a, s.Z(z), off + .0045) for a in np.linspace(-vv, vv, 9)])
            s.grid(A(G_), 'c', KP(inner, .97), flip=True)
    def kimono_sleeve(s, sg, slot, t1=1.72, drop=.17, wide=.035, off=.016, pat=0, tile=.3, trim=None, inner=CB_, k=4, amp=.008, ragged=0., t0=0., seed=2):
        """square-cut hanging sleeve"""
        B = s.B; d = ADIR * A([sg, 1, 1]); f = A([0, -1., 0]); p = nrm(np.cross(d, f)); p = p if p[2] < 0 else -p; n, m = 24, 40; P = []; r = np.random.default_rng(seed)
        for i in range(n):
            t = t0 + (t1 - t0) * i / (n - 1); c = B.arm(sg, t); e = min(1, max(0, (t - .12) / .75)); e = e * e * (3 - 2 * e); rr = B.arm_r(t) + off; row = []
            if t < .16 and t0 == 0: rr *= .55 + .45 * (t / .16) ** .5
            for j in range(m): a = j / m * TAU; ca, sa = math.cos(a), math.sin(a); dn = rr + drop * e if sa > 0 else rr; kk = (abs(ca) ** 3 + abs(sa) ** 3) ** (-1 / 3) if sa > 0 else 1; row.append(c + f * ca * (rr * .95 + wide * e) * (1 if sa < 0 else 1 - .25 * sa * e) * min(kk, 1.18) + p * sa * dn * min(kk, 1.12) + d * (ragged * r.uniform(-1, 1) if i == n - 1 else 0))
            P.append(row)
        s.wf = s.armw(sg); Q, N = s.surf(P, slot, True, folds(n, m, k, amp, seed + (sg > 0), .7, start=.05), pat=pat or WEAR, tile=tile, inner=inner, thick=.008)
        if trim is not None: s.tubew(np.vstack([Q[-1], Q[-1][:1]]), .007, KP(trim), seg=5, caps=False)
    def fit_sleeve(s, sg, slot, t1=1.1, off=.014, puff=.02, k=5, amp=.006, cuff=None, pat=0, seed=4):
        """close sleeve with bunched folds"""
        B = s.B; n, m = 22, 26; d = ADIR * A([sg, 1, 1]); f = A([0, -1., 0]); p = np.cross(d, f); P = []; D = []
        for i in range(n):
            t = t1 * i / (n - 1); c = B.arm(sg, t); rr = B.arm_r(t) + off + puff * math.sin(min(1, i / (n - 1)) * math.pi) ** .8 * B.b['limb'] ** .5; rr *= (.55 + .45 * min(1, t / .16) ** .5); P.append([c + (f * math.cos(j / m * TAU) + p * math.sin(j / m * TAU)) * rr for j in range(m)]); D.append([amp * math.sin(i * 1.35 + 1.4 * math.sin(j / m * TAU + seed) + seed) * (.6 + .4 * math.sin(j / m * TAU * 2 + i * .4)) for j in range(m)])
        s.wf = s.armw(sg); Q, _ = s.surf(P, slot, True, A(D), pat=pat or WEAR, thick=.006)
        if cuff is not None: s.tubew(np.vstack([Q[-1], Q[-1][:1]]), .009, KP(cuff), seg=6, caps=False)
    def sash(s, slot=CC, z=.26, h=.16, off=.034, layers=3, pat=0):
        """wrapped cloth belt in uneven layers"""
        s.wf = s.torso(); r = np.random.default_rng(7); B = s.B
        for i in range(layers):
            zc = z - h / 2 + h * (i + .5) / layers; hh = h / layers * .66; tilt = r.uniform(-.012, .012); P = [[B.pt(a, s.Z(zc) + s.B.b['tor'] * hh * q + tilt * math.sin(a), off + o + .003 * math.sin(a * 3 + i)) for a in np.arange(48) / 48 * TAU] for q, o in ((1, -.012), (.8, .001), (.2, .006), (-.5, .004), (-1, -.01))]; s.surf(P, slot, True, pat=pat or WEAR, thick=0, sh=1 - .07 * (i % 2))
    def hakama2(s, slot, end=.17, w=.075, pat=0, tile=.42, k=7, top=.27, trim=None):
        """pleated wide trousers"""
        B = s.B; q = B.b['leg_r']; zt = s.Z(top); zc = s.zl(.9); s.wf = s.skirtw(.35); s.surf([[B.pt(a, z, o) for a in np.arange(56) / 56 * TAU] for z, o in ((zt, .012), ((zt + zc) / 2, .022), (zc, .03))], slot, True, thick=0)
        for sg in (-1, 1):
            n, m = 24, 60; P = []; D = []
            for i in range(n):
                t = i / (n - 1); z = zc + .03 + (s.zl(end) - zc) * t; c = B.leg(sg, min(2, max(0, (1 - z / s.zl(1.)) * 2.02))); r = (.1 + w * t ** 1.1) * q; row = []; dr = []
                for j in range(m): a = j / m * TAU; row.append((c[0] + math.sin(a) * r + sg * .014 * t, c[1] - math.cos(a) * r * 1.14, z)); x = (a * k / TAU + .1 * math.sin(a * 2)) % 1; dr.append(((x if x < .8 else (1 - x) * 4) - .45) * .034 * q * min(1, .25 + t))
                P.append(row); D.append(dr)
            s.wf = s.legw(sg); Q, _ = s.surf(P, slot, True, A(D), pat=pat or WEAR, tile=tile, inner=DK, thick=.008)
            if trim is not None: s.tubew(np.vstack([Q[-1], Q[-1][:1]]), .007, KP(trim), seg=5, caps=False)
    def puffs(s, slot, t1=1.12, puff=.075, k=6, off=.02, pat=0):
        """trousers gathered below the knee"""
        B = s.B; q = B.b['leg_r'] ** .8; s.wf = s.torso(); s.surf([[B.pt(a, z, o) for a in np.arange(44) / 44 * TAU] for z, o in ((s.Z(.27), .012), (s.Z(.12), .02), (s.zl(.93), .03))], slot, True, thick=0)
        for sg in (-1, 1):
            n, m = 24, 36; P = []
            for i in range(n):
                t = i / (n - 1); u = -.1 + (t1 + .1) * t; c = B.leg(sg, u); r = B.leg_r(max(-.1, u)) + off + puff * q * math.sin(min(1, t ** 1.7) * math.pi) ** .7; sag = -.03 * math.sin(t * math.pi) * t; P.append([(c[0] + math.sin(a) * r, c[1] - math.cos(a) * r * 1.05, c[2] + sag) for a in np.arange(m) / m * TAU])
            D = folds(n, m, k, .013 * q, 5 + sg, .35, drift=1.2) * np.sin(np.linspace(.15, 1, n) * math.pi)[:, None] ** .5; s.wf = s.legw(sg); s.surf(P, slot, True, D, pat=pat or WEAR, thick=0)
    # ---- armour ---------------------------------------------------------------------
    def shell(s, rows, slot, pat=PLATE, tile=.16, trim=GO, rt=.0075, th=.012, sides=True, sh=1., flip=None, tpat=0):
        """curved plate with real thickness and a raised metal border"""
        Q, N = s.surf(rows, slot, pat=pat, tile=tile, thick=th, inner=DK, sh=sh, flip=flip)
        if trim is not None: E = np.vstack([Q[:, 0], Q[-1, 1:-1], Q[::-1, -1]] + ([Q[0, ::-1]] if sides else [])); M = np.vstack([N[:, 0], N[-1, 1:-1], N[::-1, -1]] + ([N[0, ::-1]] if sides else [])); s.tubew(E + M * .001, rt, KP(trim, 1.05), seg=6)
        return Q, N
    def limb_plate(s, sg, limb, t0, t1, slot=LA, off=.017, arc=2.3, pat=0, trim=GO, ridge=.012, bell=.012, face=None, ties=CO):
        """bracer or greave: a shell over the front of the limb with a ridge, borders and ties"""
        B = s.B; arm = limb == 'arm'; c0 = (lambda t: B.arm(sg, t)) if arm else (lambda t: B.leg(sg, t) + A([0, .006, 0])); rr = B.arm_r if arm else B.leg_r; d = ADIR * A([sg, 1, 1]) if arm else A([0, 0, -1.]); f = A([0, -1., 0]) if face is None else nrm(face);
        if arm: f = nrm(A([sg * .75, -.45, .55])); f = nrm(f - d * (f @ d))
        p = np.cross(d, f); s.wf = s.armw(sg) if arm else s.legw(sg); n, m = 11, 17; P = []
        for i in range(n):
            t = i / (n - 1); u = t0 + (t1 - t0) * t; r = rr(u) + off + bell * (1 - t) ** 3; P.append([c0(u) + (f * math.cos(a) + p * math.sin(a)) * (r + ridge * math.exp(-(a / .28) ** 2)) for a in np.linspace(-arc, arc, m)])
        s.shell(P, slot, pat or 0, .1, trim, .0065 * (rr(1) / .05) ** .4)
        if ties is not None:
            for t in (.22, .78): u = t0 + (t1 - t0) * t; r = rr(u) + off + .006; s.tubew([c0(u) + (f * math.cos(a) + p * math.sin(a)) * r for a in np.linspace(arc - .1, TAU - arc + .1, 7)], .006, KP(ties), seg=5)
    def cuirass2(s, slot=LA, z0=.2, z1=.84, off=.034, trim=GO, emblem=True, cords=CO, pat=PLATE):
        B = s.B; s.wf = s.torso(); m = 72; Z_ = np.linspace(z1, z0, 16); P = [[B.pt(a, s.Z(z), off + .012 * math.sin((z - z0) / (z1 - z0) * math.pi) + .010 * math.exp(-(((a + math.pi) % TAU - math.pi) / .3) ** 2)) for a in np.arange(m) / m * TAU] for z in Z_]; Q, N = s.surf(P, slot, True, pat=pat, tile=.17, thick=.01)
        for r, rr in ((0, .0105), (-1, .009)): s.tubew(np.vstack([Q[r], Q[r][:1]]), rr, KP(trim), seg=7, caps=False)
        # smooth breastplate over the lamellar rows
        F = []
        for z in np.linspace(z1 - .015, .46, 9): hw = np.interp(z, [.46, .56, z1 - .015], [.34, .66, .80]); F.append([B.pt(a, s.Z(z), off + .020 + .010 * math.exp(-(a / .3) ** 2)) for a in np.linspace(-hw, hw, 17)])
        s.shell(F, slot, 0, trim=trim, rt=.007, sh=1.04)
        if emblem: p = B.pt(0, s.Z(.665), off + .040); s.crest_disc(p, .036 * B.b['limb'] ** .4)
        for sg in (-1, 1):
            S_, U_ = s.over(sg * .096, z1 - .05, z1 - .05, off + .016); s.ribbon(S_, .046, .012, LA, U_, 0, .1); s.ribbon(S_ + U_ * .012, .014, .010, GO, U_, 0); s.studs([S_[2]], U_[2], .011)
            if cords is not None: p = B.pt(sg * .56, s.Z(z1 - .03), off + .045); s.bow(p, p * A([.6, 1, 0]), cords, .007, .032, (.07, .09))
    def crest_disc(s, p, r, f=(0, -1, 0), petals=5, slot=GO):
        """raised metal flower crest"""
        F = frame(f, (0, 0, 1)); s.lathe([(r, -.004), (r, .004), (r * .9, .007), (r * .86, .004), (0, .003)], 'c', KP(slot, .95), p, seg=28, R=F)
        for k in range(petals): a = k * TAU / petals + math.pi / 2; q = F @ A([math.cos(a), math.sin(a), 0]); n = F[:, 2]; s.lock([A(p) + q * r * .16 + n * .006, A(p) + q * r * .5 + n * .009, A(p) + q * r * .84 + n * .006], r * .30, .3, slot, slot, up=n)
        s.lathe([(0, .0), (r * .14, .006), (0, .013)], 'c', KP(slot, 1.2), p, seg=8, R=F, sharp=False)
    def sode2(s, sg, slot=LA, rows=5, H_=.25, W=.125, off=.05, trim=GO, cords=CO, pat=PLATE, sc=1., flare=.07, cap_=True):
        """large shoulder guard hanging from the shoulder point: laced rows, metal edges"""
        B = s.B; q = B.b['limb'] ** .5 * sc; sd = 'L' if sg > 0 else 'R'; s.wf = lambda V: [{'upperarm.' + sd: .55, 'shoulder.' + sd: .45}] * len(V); c = B.arm(sg, 0) + A([sg * .0, 0, B.arm_r(0) * .62]); d = nrm(A([sg * .42, 0, -.91])); o = nrm(A([sg * .91, 0, .42])); f = A([0, -1., 0])
        def pt(u, h, a): return c + d * (u * H_ * q) + o * ((B.arm_r(.1) * .62 + off * q + h + flare * u * q) - (1 - math.cos(a)) * W * q * .85) + f * math.sin(a) * W * q
        for i in range(rows):
            u0, u1 = i / rows, (i + 1.16) / rows; s.shell([[pt(u0 + (u1 - u0) * t, .013 * t, a) for a in np.linspace(-1.12, 1.12, 15)] for t in np.linspace(0, 1, 5)], slot, pat, .15, trim if i in (0, rows - 1) else None, .0058, .009, sides=i == 0, sh=1 - .05 * (i % 2), flip=None)
            if 0 < i < rows and cords is not None:
                for a in (-.62, 0, .62): p, r = pt(u0 + .02, .012, a), pt(u0 + .09, .018, a); s.ribbon([p, (p + r) / 2 + o * .002, r], .014, .006, cords, o, 0)
        if cap_: P = [pt(-.05, -.004 - .035 * t * t, a * (1 - .15 * t)) - d * .05 * q * t for t in (0,) for a in np.linspace(-1.12, 1.12, 9)]; s.tubew(P, .0075, KP(trim), seg=7)
    def kusazuri(s, slot=LA, n=6, rows=4, z=.2, L=.3, gap=.12, a0=.36, trim=GO, cords=CO, off=.036, flare=.085, pat=PLATE):
        """skirt of hanging armour panels, open at the front"""
        B = s.B; s.wf = s.skirtw(.35); q = B.b['leg']; w = (TAU - 2 * a0) / n
        for k in range(n):
            c = a0 + w * (k + .5)
            for i in range(rows):
                P = []
                for t in np.linspace(0, 1, 4): u = (i + 1.14 * t) / rows; zz = s.Z(z) - L * q * u; rx, ry, yc = B.ring(max(zz, s.zl(1.02)), off + flare * u + .010 * t); P.append([(math.sin(a) * rx, yc - math.cos(a) * ry, zz) for a in np.linspace(c - w * (1 - gap) / 2, c + w * (1 - gap) / 2, 8)])
                s.shell(P, slot, pat, .15, trim if i == rows - 1 else None, .0065, .008, sides=False, sh=1 - .05 * (i % 2))
                if i and cords is not None:
                    for b in (c - w * .24, c + w * .24): p = [(math.sin(b) * (B.ring(max(s.Z(z) - L * q * v, s.zl(1.02)), off + flare * v + .014)[0]), B.ring(max(s.Z(z) - L * q * v, s.zl(1.02)))[2] - math.cos(b) * B.ring(max(s.Z(z) - L * q * v, s.zl(1.02)), off + flare * v + .014)[1], s.Z(z) - L * q * v) for v in ((i - .06) / rows, (i + .16) / rows, (i + .36) / rows)]; s.ribbon(p, .012, .005, cords, (math.sin(b), -math.cos(b), .2), 0)
    # ---- small things ---------------------------------------------------------------
    def over(s, x, z0, z1, off, n=30):
        """path across the shoulder at a fixed x, from height z0 in front to z1 behind, lying on the body"""
        B = s.B; F = []; K_ = []; zz = s.Z(z0); e = 2.35
        for lst, zb, sg in ((F, z0, -1), (K_, z1, 1)):
            for z in np.linspace(s.Z(zb), s.Z(1.06), 40):
                rx, ry, yc = B.ring(z, off)
                if rx <= abs(x) * 1.02: break
                lst.append((x, yc + sg * ry * (1 - (abs(x) / rx) ** e) ** (1 / e), z))
        P = A(F + K_[::-1]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = np.linspace(0, L[-1], n); P = np.stack([np.interp(u, L, P[:, k]) for k in range(3)], 1)
        for _ in range(3): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        U = P - A([x * .6, 0, s.Z(.72)]); return P, U
    def cowl(s, slot=CO, front=.17, back=.04, amp=.014, puff=.05, k=2.3, pat=0, off=.02, top=1.05, seed=0, low=.93):
        """loose scarf or hood collar: one sheet draped around the neck with slanting folds"""
        s.wf = s.torso(); B = s.B; n, m = 26, 64; P = []; D = []
        for i in range(n):
            t = i / (n - 1); row = []; dr = []
            for j in range(m):
                a = (j / m) * TAU; f = (.5 + .5 * math.cos(a)) ** 1.6; z = top - .03 * f - (top - low + front * f + back * (1 - f)) * t; o = off + puff * math.sin(min(1, t * 1.05) ** .62 * math.pi) * (1 + .25 * f); row.append(B.pt((a + math.pi) % TAU - math.pi, s.Z(z), o)); x = t * k * TAU + .9 * math.cos(a) + .55 * math.sin(3 * a + seed) + .3 * math.sin(5 * a); dr.append(amp * ((.5 + .5 * math.cos(x)) ** .7 * 2 - 1) * min(1, t * 5) * (1 - .35 * t))
            P.append(row); D.append(dr)
        return s.surf(P, slot, True, A(D), pat=pat or WEAR, tile=.3, inner=slot, thick=.01, cav=.42)
    def neckwrap(s, slot=CO, r=.042, n=3, tail=None, off=.03, pat=0):
        """thick loose scarf"""
        B = s.B; s.wf = s.torso()
        for k in range(n):
            P = [B.pt(a, s.Z(.955 + .055 * k) + .014 * math.sin(a + k * 2) - .022 * math.cos(a) * (1 - k * .3), off + .020 - .012 * k) for a in np.linspace(-math.pi, math.pi, 41)]; R = [r * (1 - .16 * k) * (1 + .13 * math.sin(a * 3 + k)) for a in np.linspace(-math.pi, math.pi, 41)]; T = np.linspace(-math.pi, math.pi, 41); C = A([[KP(slot, 1.02 + .16 * math.sin(j / 12 * TAU * 2 + a * 2.5 + k), 0, pat or WEAR) for j in range(12)] for a in T]); s.tubew(P, R, C, seg=12, caps=False, flat=.82)
        if tail:
            s.wf = s.chain('chest', ['cape1', 'cape2', 'cape3'], [B.J[f'cape{i}'] for i in (1, 2, 3, 4)]); b = B.pt(2.75, s.Z(.97), .055)
            for sg, L in ((-1, tail), (1, tail * .8)): P = catmull([b, b + A([sg * .03, .06, -.06]), b + A([sg * .06, .09, -L * .45]), b + A([sg * .05, .10, -L])], 14); s.ribbon(P, .085, .009, slot, (0, 1, .2), pat, taper=[.6, 1, 1.05, .9])
    def wraps(s, sg, limb, t0, t1, slot=WH, off=.008, turns=6):
        """bandage winding"""
        B = s.B; arm = limb == 'arm'; c = (lambda t: B.arm(sg, t)) if arm else (lambda t: B.leg(sg, t)); r = B.arm_r if arm else B.leg_r; s.wf = s.armw(sg) if arm else s.legw(sg); T = np.linspace(t0, t1, 12); s.tubew([c(t) for t in T], [r(t) + off * .6 for t in T], KP(slot, .82, 0, WEAR), seg=14); d = ADIR * A([sg, 1, 1]) if arm else A([0, 0, -1.]); F = frame(d); n = turns * 12; P = []; U = []
        for i in range(n + 1): u = i / n; t = t0 + (t1 - t0) * u; a = u * turns * TAU; o = F[:, 0] * math.cos(a) + F[:, 1] * math.sin(a); P.append(c(t) + o * (r(t) + off)); U.append(o)
        L = np.linalg.norm(c(t1) - c(t0)); s.ribbon(P, L / turns * .82, .006, slot, U, 0)
    def sole(s, sg, slot=WD, sc=1., h=.022, straps=CO):
        """sandal: shaped sole and crossing straps"""
        B = s.B; sd = 'L' if sg > 0 else 'R'; q = B.fs() * sc; f = B.J['foot.' + sd]; tz = B.J['toe.' + sd]; s.wf = lambda V: [{'toe.' + sd: min(1, max(0, (tz[1] + .02 - p[1]) / .04)), 'foot.' + sd: 1 - min(1, max(0, (tz[1] + .02 - p[1]) / .04))} for p in V]; Y = [.082, .05, 0, -.06, -.12, -.17, -.205, -.215]; W = [.026, .042, .043, .046, .052, .05, .032, .008]
        s.grid(A([[(f[0] + x * W[i] * q, Y[i] * q + .012, z) for x, z in ((-1, 0), (-1.03, h * .5), (-1, h), (0, h), (1, h), (1.03, h * .5), (1, 0), (0, 0))] for i in range(8)]), 'c', KP(slot, 1, 0, TWIST), cv=True, flip=True, uv=6.)
        if straps is not None:
            y = lambda v: v * q + .012
            for a, b, z in ((-.045, -.125, .062), (.0, -.09, .082)): s.ribbon(catmull([(f[0] - .047 * q, y(a), h), (f[0] - .034 * q, y((a + b) / 2), z * q * .92), (f[0], y(b * .8 + a * .2), z * q + .006), (f[0] + .034 * q, y((a + b) / 2), z * q * .92), (f[0] + .047 * q, y(a), h)], 11), .02 * q, .007, straps, (0, -.4, 1))
    def barefoot(s, sg, slot=SK, sc=1.):
        """foot with separate toes"""
        B = s.B; sd = 'L' if sg > 0 else 'R'; q = B.fs() * sc; f = B.J['foot.' + sd]; tz = B.J['toe.' + sd]; s.wf = lambda V: [{'toe.' + sd: min(1, max(0, (tz[1] + .02 - p[1]) / .04)), 'foot.' + sd: 1 - min(1, max(0, (tz[1] + .02 - p[1]) / .04))} for p in V]; x = f[0]; h = .018; Y = [.074, .05, .005, -.05, -.105, -.15, -.165]; W = [.020, .035, .034, .036, .043, .043, .034]; Z = [.052, .088, .104, .078, .052, .034, .024]
        s.grid(A([[(x + math.sin(a) * W[i] * q + sg * .003 * i * q, Y[i] * q + .012, h + max(0, Z[i] * q * (.5 - .5 * math.cos(a)) ** .72)) for a in np.arange(16) / 16 * TAU] for i in range(7)]), 'c', KP(slot), cv=True, flip=True)
        for i in range(5): u = -1 + i / 2; L = [.05, .046, .041, .035, .028][i] * q; r = [.0135, .0098, .0094, .009, .0085][i] * q; b = A([x - sg * u * -.033 * q * -1 + sg * .016 * q, -.150 * q + .012 + (.004 * i) * q, h + r * 1.05]); s.tubew([b + A([0, .012 * q, .004 * q]), b - A([0, L * .5, -.003 * q]), b - A([0, L * .85, 0]), b - A([0, L, .003 * q])], [r * .95, r, r * .95, r * .5], KP(slot), seg=8)
    def scabbard(s, slot=DK, wrap=CO, a=1.25, L=.86, z=.2, trim=GO):
        """sheath on the left hip"""
        s.wf = s.rig('hips'); p = s.B.pt(a, s.Z(z), .045); d = nrm(A([.16, .93, -.42])); P = [p - d * .17 + A([0, 0, .0]), p, p + d * L * .4 - A([0, 0, .010]), p + d * L * .72 + A([0, 0, .004])]; Q = catmull(P, 16); s.tubew(Q, .019, KP(slot, 1.1), seg=10, flat=.62, up=(1, 0, 0));
        for t in (0, 5, 15): s.tubew([Q[t] - d * .012, Q[t] + d * .012], .0225, KP(trim), seg=10, flat=.66, up=(1, 0, 0))
        s.rope([Q[4] + A([.02, 0, .01]), Q[4] + A([.05, .0, -.05]), Q[5] + A([.03, .02, -.09]), Q[6] + A([.02, 0, 0])], .007, wrap)
    def gourd(s, a=-.95, z=.14, sc=1., slot=GO):
        s.wf = s.rig('hips'); p = s.B.pt(a, s.Z(z), .075 * sc); s.lathe([(0, -.075), (.035, -.068), (.05, -.04), (.043, -.01), (.022, .012), (.031, .034), (.024, .055), (.009, .064), (.011, .082), (0, .085)], 'c', KP(slot, .92), p, seg=16, R=np.eye(3) * sc, sharp=False); s.rope([p + A([.024, 0, .012]) * sc, p + A([0, -.024, .012]) * sc, p + A([-.024, 0, .012]) * sc, p + A([0, .024, .012]) * sc, p + A([.024, 0, .012]) * sc], .005 * sc, CO); s.rope([p + A([0, 0, .05]) * sc, s.B.pt(a, s.Z(z + .13), .035)], .005 * sc, CO)
    def basket(s, z=.62):
        """wicker travel pack with a cloth lid and straps"""
        s.wf = s.rig('chest'); B = s.B; y = B.ring(s.Z(z))[1] + .115; c = A([0, y, s.Z(z)])
        def bx(zs, hw, hd, slot, pat, tile, cen=c): s.surf([[cen + A([hw * k * (abs(math.cos(a)) ** .35) * np.sign(math.cos(a)), hd * k * (abs(math.sin(a)) ** .35) * np.sign(math.sin(a)), dz]) for a in np.arange(36) / 36 * TAU] for dz, k in zs], slot, True, pat=pat, tile=tile, thick=0)
        bx([(.205, .97), (.1, 1.02), (-.1, 1.02), (-.215, .93), (-.222, .1)], .125, .072, WD, WICKER, .11); bx([(.262, .1), (.258, .8), (.235, 1.04), (.17, 1.09), (.165, 1.0)], .125, .074, LE, TOOL, .14)
        for x in (-.06, .06): s.ribbon([c + A([x, .080, .23]), c + A([x, .092, .1]), c + A([x, .088, -.05]), c + A([x, .080, -.19])], .022, .008, LE, (0, 1, 0), TOOL, .06)
        s.tubew([c + A([-.14, -.02, .285]), c + A([.14, -.02, .285])], .036, KP(CB_, 1.05, 0, WEAR), seg=12)
        for sg in (-1, 1): P, U = s.over(sg * .098, .56, .45, .058); s.ribbon(P, .036, .010, LE, U, TOOL, .09); Q = catmull([P[0], B.pt(sg * 1.15, s.Z(.46), .06), B.pt(sg * 1.9, s.Z(.40), .055), B.pt(sg * 2.6, s.Z(.40), .05)], 12); s.ribbon(Q, .03, .009, LE, Q - A([0, 0, s.Z(.45)]), TOOL, .09)

# ---- hair ---------------------------------------------------------------------------
def tuft(s, pts, w, th=.5, slot=HA, up=None, chain=False, seg=6):
    s.wf = s.chain('head', ['hair1', 'hair2', 'hair3'], [s.B.J[f'hair{i}'] for i in (1, 2, 3, 4)]) if chain else s.rig('head'); P = catmull(pts, 11); c = s.B.J['head'] + A([0, .01, .12]) * s.B.H; u = nrm(P.mean(0) - c) if up is None else up; s.lock(P, w * s.B.H, th, slot, up=u, seg=seg)
def bangs(s, spec, root=.5, off=.016):
    """front locks. spec rows: root azimuth, tip azimuth, brow lift, length below the hairline, width, flick"""
    HH = s.B.H
    for a0, a1, ph, L, w, fl in spec:
        d = A([math.sin(a1), -math.cos(a1), 0]); sd = A([math.cos(a1), math.sin(a1), 0]) * np.sign(a1 or 1); p2 = s.scalp(ph, a1 * .92, off + .017); tuft(s, [s.scalp(root, a0, off * .6), s.scalp((root + ph) / 2, a0 + (a1 - a0) * .45, off + .014), p2, p2 + (d * .006 + sd * fl * .35 - A([0, 0, 1]) * L * .55) * HH, p2 + (-d * .004 + sd * fl - A([0, 0, 1]) * L) * HH], w)
def swept_back(s, tie, n=15, w=.03, lo=1.75, a0=1.12, off=.012):
    """hair combed from the hairline to a tie point"""
    for i in range(n): a = a0 + (TAU - 2 * a0) * i / (n - 1); e = lo + .32 * max(0, -math.cos(a)); q = s.scalp(e, a, off * .5); m1 = s.scalp(e * .68, a + (math.pi - a) * .18, off + .012); m2 = (m1 + tie) / 2 + nrm((m1 + tie) / 2 - s.B.J['head'] - A([0, 0, .12]) * s.B.H) * .012; s.wf = s.rig('head'); s.lock(catmull([q, m1, m2, tie], 11), w * s.B.H, .42, HA, HA, up=nrm(m1 - s.B.J['head'] - A([0, 0, .1]) * s.B.H), base=.75)
def h_ren(s):
    """messy high tail, loose fringe with a side part"""
    HH = s.B.H; s.cap(1.12, 1.5, 2.12, .008); tie = s.scalp(.62, math.pi, .034); swept_back(s, tie, 17, .031)
    bangs(s, [(.22, -.02, 1.04, .050, .017, -.012), (.20, -.20, 1.05, .086, .019, -.004), (.16, -.42, 1.06, .058, .020, .014), (.10, -.62, 1.10, .098, .020, .012), (.02, -.86, 1.14, .080, .022, .016), (-.1, -1.08, 1.2, .140, .021, .006), (.30, .20, 1.03, .078, .020, .022), (.34, .42, 1.06, .050, .020, .026), (.42, .64, 1.10, .092, .021, .018), (.52, .88, 1.15, .076, .021, .020), (.62, 1.1, 1.22, .150, .020, .004), (.26, .08, .98, .106, .012, -.020), (.12, -.52, 1.0, .118, .012, .022)], .36)
    for sg in (-1, 1): p = s.scalp(1.3, sg * 1.32, .014); tuft(s, [s.scalp(.9, sg * 1.25, .014), p, p + A([sg * .006, -.008, -.07]) * HH, p + A([-sg * .004, -.016, -.135]) * HH], .017)
    s.wf = s.rig('head'); s.rope([tie + A([math.cos(a) * .019, .010 + .0 * a, math.sin(a) * .019]) * HH for a in np.linspace(0, TAU * 2, 25)], .006, CO); r = np.random.default_rng(3); b = tie + A([0, .012, .008]) * HH
    for i in range(17): a = i * 2.4; sp = .35 + .65 * ((i * .618) % 1); x, z = math.cos(a) * sp, math.sin(a) * sp; L = r.uniform(.8, 1.15); tuft(s, [b, b + A([x * .035, .050, .048 + z * .03]) * HH, b + A([x * .095, .105 + .02 * z, .062 + z * .055]) * HH * L, b + A([x * .150, .150, -.005 + z * .085]) * HH * L, b + A([x * .180, .165, -.085 + z * .09]) * HH * L], .027, .6, chain=True)
    for i in range(6): a = 1.9 + i * .47; p = s.scalp(2.0, a, .004); s.wf = s.rig('head'); s.lock([p, p + A([math.sin(a) * .012, -math.cos(a) * .012, -.022]) * HH, p + A([math.sin(a) * .016, -math.cos(a) * .018, -.055]) * HH], .017 * HH, .5, up=(math.sin(a), -math.cos(a), 0))

# ---- outfits ------------------------------------------------------------------------
def hands(s, slot=SK, glove=None):
    for g in (-1, 1): s.hand(g, slot if glove is None else glove)
def o_ren_a(s):
    """Ren, traveller: indigo haori with wave hems over a cream robe"""
    s.chest(CC, .42, .56, .015); s.collar(CC, .42, .56, .038, .022); s.robe(CC, .42, .34, .30, .42, .05, 7, .010, off=.026, m=60, n=16, inner=DK)
    s.hakama2(CB_, .15, .06); s.sash(DK, .25, .17, .036, 3); s.wf = s.torso(); s.rope([s.B.pt(a, s.Z(.27) + .006 * math.sin(a * 2), .052) for a in np.linspace(0, TAU, 40)], .010, CO); p = s.B.pt(-.22, s.Z(.27), .06); s.wf = s.skirtw(.45); s.bow(p, (-.2, -1, 0), CO, .010, .06, (.19, .15), CO); [s.tassel(s.B.pt(a, s.Z(.10), .062), .09, CO, .012) for a in (.36, .52)]
    s.robe(CA, .27, 1.015, .50, .46, .19, 10, .026, WAVE, .36, .036, CA, .05, stiff=.3, inner=CB_, seed=5)
    for g in (-1, 1): s.kimono_sleeve(g, CA, 1.55, .20, .05, .020, WAVE, .27, None, CB_); s.wraps(g, 'arm', 1.28, 1.97, WH, .007, 7); s.wraps(g, 'leg', 1.35, 1.93, WH, .010, 7); s.barefoot(g); s.sole(g, WD, 1.02, .022, LE)
    s.bare((.9, 1.5), hands=False); hands(s, LE); s.cowl(CC); s.gourd(-.98, .06, .9); s.scabbard()
def x_pack(s): s.basket()
def o_ren_b(s):
    """Ren, clan armour: black lacquer laced in crimson with gold edges"""
    s.chest(DK, .34, .72, .014); s.collar(DK, .34, .72, .034, .022); [s.fit_sleeve(g, DK, 1.28, .016, .03) for g in (-1, 1)]; s.puffs(DK, 1.14, .062)
    s.robe(CO, .30, .22, .55, .62, .12, 8, .018, SWIRL, .3, .030, None, stiff=.25, m=70, n=16, inner=DK, seed=9)
    s.panel(0, .62, s.Z(.2), .44, LA, CREST, None, .055, .06, GO, 1.2, .003, .06); s.kusazuri(LA, 6, 4, .2, .27, .1, .42); s.cuirass2(); s.sash(CC, .22, .10, .050, 2); s.wf = s.torso(); s.rope([s.B.pt(a, s.Z(.215), .066) for a in np.linspace(0, TAU, 40)], .010, CO); p = s.B.pt(.42, s.Z(.215), .074); s.wf = s.skirtw(.45); s.bow(p, (.35, -1, 0), CO, .011, .062, (.2, .16))
    for g in (-1, 1): s.sode2(g); s.limb_plate(g, 'arm', 1.02, 1.93, LA, .024, 2.5); s.limb_plate(g, 'leg', 1.06, 1.88, LA, .022, 2.2, bell=.02); s.wf = s.legw(g); k = s.B.leg(g, 1.08); [s.rope([k + A([math.cos(a), math.sin(a), 0]) * (s.B.leg_r(1.05) + .034) + A([0, .004, dz]) for a in np.linspace(0, TAU, 20)], .009, CO) for dz in (0, -.016)]; s.boot(g, DK, 1.6); s.sole(g, DK, 1.05, .02, None)
    s.bare((1.2, 1.9), hands=False); hands(s, DK)
HERO_OUT = dict(ren_a=o_ren_a, ren_b=o_ren_b, pack=x_pack)
HERO_HAIR = dict(ren=h_ren)
def parts(old=True):
    P = heads() if old else {}; P.update({'out_' + k: f for k, f in OUT.items()} if old else {}); P['head'] = lambda s: s.head()
    for k in ('human', 'elf', 'short', 'goblin'): P['ears_' + k] = lambda s, k=k: s.ears(k)
    for k, f in HERO_HAIR.items(): P['hair_' + k] = f
    for k, f in HERO_OUT.items(): P['out_' + k] = f
    return P
if __name__ == '__main__':
    import time
    a = sys.argv[sys.argv.index('--') + 1:]; quick = 'quick' in a; names = [x for x in a if x in BUILDS] or list(BUILDS)
    for b in names:
        reset(); t0 = time.time(); B = Body(b); arm = armature(B); obs = []; tris = 0
        for k, f in parts(not quick).items(): c = H(B, len(k)); f(c); c.bake(ao=.62, dist=.2, rays=16, ground=False); obs.append(skinned(c, k, arm))
        export(obs, 'Char/char_' + b, arm)
        if not quick: save_blend('char_' + b)
        print(f'EB hero {b} {time.time() - t0:.0f}s')
