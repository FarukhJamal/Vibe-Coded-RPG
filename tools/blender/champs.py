"""Champion wardrobe. Every outfit is four pieces (t torso, a arms, l legs, f feet) so equipment can mix them on any build."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hero import *
LSD = lambda sg: 'L' if sg > 0 else 'R'
class C(H):
    # ---- garments -------------------------------------------------------------------
    def hang(s, a0, a1, z0, end, slot, pat=0, flare=.12, k=6, amp=.016, off=.03, trim=None, stiff=.35, ragged=0., seed=1, inner=DK, tile=None, dip=0., n=22, m=None):
        """skirt or coat tail between two angles, from height z0 on the torso to `end` on the leg; dip lengthens the middle"""
        B = s.B; q = B.b['leg_r'] ** .6; full = a1 - a0 > TAU - .02; m = m or max(16, int((a1 - a0) * 13)); zt = s.Z(z0); P = []; r = np.random.default_rng(seed); jag = np.convolve(r.uniform(-1, 1, m + 2), [.3, .5, .3], 'valid')
        for i in range(n):
            t = i / (n - 1); row = []
            for j in range(m):
                u = j / m if full else j / (m - 1); a = a0 + (a1 - a0) * u; ze = s.zl(end) - dip * math.sin(u * math.pi) * B.b['leg'] + ragged * jag[j] * (1 if j % 2 else .3); z = zt + (ze - zt) * t; rx, ry, yc = B.ring(max(z, s.zl(1.02)), off); e = 2.3; c, d = math.sin(a), math.cos(a); kk = (abs(c) ** e + abs(d) ** e) ** (-1 / e); fl = flare * q * t ** 1.08; row.append(((rx + fl) * c * kk, yc - (ry + fl) * d * kk, z))
            P.append(row)
        s.wf = s.skirtw(stiff); w = B.b['leg'] * (a1 - a0) * .3; Q, N = s.surf(P, slot, full, folds(n, m, k, amp * q, seed), pat or WEAR, tile or (.34 * q if pat else .3), inner=inner, flip=None if full else False)
        if trim is not None: E = np.vstack([Q[-1], Q[-1][:1]]) if full else np.vstack([Q[:, 0], Q[-1, 1:-1], Q[::-1, -1]]); s.tubew(E, .0065, KP(trim), seg=5, caps=False)
        return Q
    def cloak(s, slot, end=.12, w=1.5, pat=0, ragged=0., inner=DK, trim=None, k=7, amp=.026, flare=.13, z0=.985, seed=3, tile=.42, shoulders=True, off=.045):
        """long cape hanging from the shoulders, moved by the cape bones"""
        B = s.B; J = B.J; s.wf = s.chain('chest', ['cape1', 'cape2', 'cape3'], [J[f'cape{i}'] for i in (1, 2, 3, 4)]); n, m = 28, 46; sh = B.b['sh'] + B.arm_r(0) * .7 + .02 if shoulders else 0; P = []; r = np.random.default_rng(seed); jag = r.uniform(0, 1, m); zt, ze = s.Z(z0), s.zl(end); drop = B.b['tor'] * .16
        for i in range(n):
            t = i / (n - 1); z = zt - drop * min(1, t * 5) ** 1.7 - (zt - drop - ze) * max(0, t - .2) / .8 if t > .2 else zt - drop * (t / .2) ** 1.7; g = min(1, t / .2); row = []
            for j in range(m):
                u = -1 + 2 * j / (m - 1); rx, ry, yc = B.ring(max(z, s.Z(.45)), off); rb, yb, _ = B.ring(s.Z(.8), off); X_ = rx + (max(sh, rb) - rx) * math.sin(g * math.pi / 2); Y_ = ry + (yb - ry) * g; a = math.pi + u * w * (1 - .1 * t); fl = flare * max(0, t - .2) ** 1.1; row.append((math.sin(a) * (X_ + fl), yc - math.cos(a) * (Y_ + fl * 1.5) + .02 * t, z + (ragged * (jag[j] - .4) if i == n - 1 else 0)))
            P.append(row)
        Q, N = s.surf(P, slot, D=folds(n, m, k, amp, seed, .8, start=.12), pat=pat or WEAR, tile=tile, inner=inner, flip=False, thick=.01)
        if trim is not None: s.tubew(np.vstack([Q[:, 0], Q[-1, 1:-1], Q[::-1, -1]]), .008, KP(trim), seg=5)
        return Q
    def furcape(s, L=.10, rows=4, a0=0., z=1.02, slot=FU, n=30, w=.036, off=.03, drop=.055, front=True):
        L *= .62; rows += 3; n = 46; w *= .80; drop *= .62
        """thick fur collar over the shoulders"""
        B = s.B; r = np.random.default_rng(8); q = B.b['limb'] ** .35; sh = B.b['sh'] + B.arm_r(0) * .6
        s.wf = lambda V: [{'chest': 1.} if abs(p[0]) < B.b['sh'] * .7 else {'chest': .65, 'shoulder.' + ('L' if p[0] > 0 else 'R'): .35} for p in V]
        for k in range(rows):
            g = (k + .6) / rows
            for i in range(n):
                a = (i + .5 * (k % 2)) / n * TAU
                if not front and math.cos(a) > .55: continue
                zz = s.Z(z) - drop * q * k; rx, ry, yc = B.ring(s.Z(.99), off); rb, yb, _ = B.ring(s.Z(.82), off); X_, Y_ = rx + (sh - rx) * g ** .8, ry + (yb - ry) * g ** .8; b = A([math.sin(a) * X_, yc - math.cos(a) * Y_, zz]); o = A([math.sin(a), -math.cos(a), 0]); l = L * q * r.uniform(.8, 1.25); dv = A([math.cos(a), math.sin(a), 0]) * r.uniform(-.25, .25); s.lock([b - o * .02, b + (o * .55 + dv * .3 + A([0, 0, .12])) * l, b + (o * .85 + dv - A([0, 0, .45])) * l, b + (o * .8 + dv * 1.4 - A([0, 0, 1.15])) * l], w * q * r.uniform(.85, 1.2), .5, slot, FT, up=o + A([0, 0, .5]), seg=5)
        P = [[(math.sin(a) * (B.ring(s.Z(.99), off)[0] + (sh - B.ring(s.Z(.99), off)[0]) * g ** .8), B.ring(s.Z(.9))[2] - math.cos(a) * (B.ring(s.Z(.99), off)[1] + (B.ring(s.Z(.82), off)[1] - B.ring(s.Z(.99), off)[1]) * g ** .8), s.Z(z) - drop * q * rows * g - .012) for a in np.arange(40) / 40 * TAU if front or True] for g in np.linspace(0, 1, 6)]
        if front: s.surf(P, slot, True, pat=PELT, tile=.2, thick=0, sh=.86)
    def leafcape(s, rows=4, L=.13, slot=CB_, n=22):
        B = s.B; r = np.random.default_rng(4); sh = B.b['sh'] + B.arm_r(0) * .7; s.wf = lambda V: [{'chest': 1.} if abs(p[0]) < B.b['sh'] * .7 else {'chest': .6, 'shoulder.' + ('L' if p[0] > 0 else 'R'): .4} for p in V]
        for k in range(rows):
            g = (k + .4) / rows
            for i in range(n):
                a = (i + .5 * (k % 2)) / n * TAU; rx, ry, yc = B.ring(s.Z(.99), .02); rb, yb, _ = B.ring(s.Z(.8), .03); b = A([math.sin(a) * (rx + (sh - rx) * g), yc - math.cos(a) * (ry + (yb - ry) * g), s.Z(1.0) - .045 * k]); o = A([math.sin(a), -math.cos(a), 0]); l = L * r.uniform(.85, 1.2); dv = A([math.cos(a), math.sin(a), 0]) * r.uniform(-.2, .2); P = [b, b + (o * .4 + A([0, 0, -.1])) * l, b + (o * .7 + dv - A([0, 0, .55])) * l, b + (o * .75 + dv - A([0, 0, 1.05])) * l]; s.lock(P, .040, .16, slot if (i + k) % 3 else CA, slot, up=o + A([0, 0, .5]), seg=6, base=.35); s.tubew(A(P) + (o + A([0, 0, .5])) * .006, [.0028, .0024, .0018, .0008], KP(GO, .8), seg=4)
    def pauldron2(s, sg, slot=LA, n=3, sc=1., trim=GO, spikes=0, pat=0, reach=1.9, wide=1.25, gem=None, sh=1.):
        """layered dome plates over the shoulder"""
        B = s.B; sd = LSD(sg); s.wf = lambda V: [{'upperarm.' + sd: .55, 'shoulder.' + sd: .45}] * len(V); R0 = (B.arm_r(0) * 1.18 + .022) * sc; c = B.arm(sg, .04) - A([sg * .012, 0, .008]); up = nrm(A([-sg * .18, 0, 1])); out = nrm(A([sg, 0, .18])); f = A([0, -1., 0]); d = reach / n
        for i in range(n):
            R = R0 * (1 + .10 * i); P = []
            for t in np.linspace(0, 1, 7):
                ph = -.5 + (i + 1.18 * t) * d if i else -.62 + (d + .12) * t * 1.05; row = []
                for a in np.linspace(-wide, wide, 17): fl = .05 * R0 * t ** 3; row.append(c + (up * math.cos(ph) + out * math.sin(ph) * 1.) * (R + fl) * math.cos(a * .82) ** .55 + f * math.sin(a) * R * 1.12)
                P.append(row)
            s.shell(P, slot, pat, .13, trim, .0062 * sc ** .5, .010, sides=i == 0, sh=sh - .05 * (i % 2))
        if spikes:
            for k in range(spikes):
                a = (-.7 + 1.4 * k / max(1, spikes - 1)) if spikes > 1 else 0; ph = .35; b = c + (up * math.cos(ph) + out * math.sin(ph)) * R0 * math.cos(a * .82) ** .55 + f * math.sin(a) * R0 * 1.1; dv = nrm(up * .8 + out * .75 + f * math.sin(a) * .7); L = .13 * sc * (1.2 - abs(a) * .5); s.tubew(catmull([b - dv * .01, b + dv * L * .5 + out * .012, b + dv * L + up * L * .3], 8), np.linspace(.024, .0015, 8) * sc, KP(HO, 1.), seg=6)
        if gem is not None: b = c + (up * .75 + out * .66) * R0 * 1.03; s.lathe([(.024 * sc, -.002), (.020 * sc, .008), (0, .016)], 'c', KP(gem), b, seg=10, R=frame(up * .75 + out * .66), sharp=False); s.tubew([b + frame(up * .75 + out * .66) @ A([math.cos(a), math.sin(a), .1]) * .027 * sc for a in np.linspace(0, TAU, 15)], .005, KP(GO), seg=5, caps=False)
    def breast(s, slot=ME, off=.028, z0=.30, z1=.92, trim=GO, pat=0, abs_=True, gem=GL, engr=True):
        """smooth metal breastplate with centre ridge, waist plates and gorget"""
        B = s.B; s.wf = s.torso(); m = 72; w = lambda a: (a + math.pi) % TAU - math.pi; Q, N = s.surf([[B.pt(w(a), s.Z(z), off + .010 * math.sin((z - .4) / .55 * math.pi) * (z > .4) + .012 * math.exp(-(w(a) / .16) ** 2)) for a in np.arange(m) / m * TAU] for z in np.linspace(z1, .46, 14)], slot, True, pat=pat, thick=.01); [s.tubew(np.vstack([Q[r], Q[r][:1]]), .008, KP(trim), seg=6, caps=False) for r in (0, -1)]
        if abs_:
            for i in range(2): zz = .47 - .115 * i; Q2, _ = s.surf([[B.pt(w(a), s.Z(z), off - .002 + o + .012 * math.exp(-(w(a) / .16) ** 2)) for a in np.arange(m) / m * TAU] for z, o in ((zz + .02, -.006), (zz - .05, .003), (zz - .115, .010))], slot, True, pat=pat, thick=.008, sh=.95); s.tubew(np.vstack([Q2[-1], Q2[-1][:1]]), .0055, KP(trim), seg=5, caps=False)
        if engr:
            for sg in (-1, 1):
                for a0, a1, za, zb in ((.12, .95, .56, .78), (.16, .62, .52, .56)): P = catmull([B.pt(sg * a0, s.Z(za), off + .019), B.pt(sg * (a0 + a1) / 2, s.Z(za + .02), off + .016), B.pt(sg * a1, s.Z((za + zb) / 2 + .03), off + .013), B.pt(sg * a1 * .9, s.Z(zb), off + .013)], 14); s.tubew(P, np.interp(np.linspace(0, 1, 14), [0, .4, 1], [.002, .005, .0015]), KP(trim), seg=5)
        if gem is not None: p = B.pt(0, s.Z(.70), off + .024); s.lathe([(.024, -.004), (.02, .009), (0, .015)], 'c', KP(gem), p, seg=12, R=frame((0, -1, .1)), sharp=False); s.tubew([p + A([math.cos(a) * .028, -.004, math.sin(a) * .028]) for a in np.linspace(0, TAU, 17)], .006, KP(trim), seg=5, caps=False)
        G_, _ = s.surf([[B.pt(w(a), s.Z(z), o) for a in np.arange(48) / 48 * TAU] for z, o in ((1.06, .020), (1.02, .024), (.96, .026), (.90, .030))], slot, True, pat=pat, thick=.008); s.tubew(np.vstack([G_[0], G_[0][:1]]), .007, KP(trim), seg=6, caps=False)
    def corset(s, slot=LE, z0=.18, z1=.60, off=.022, trim=GO, laces=GO, pat=TOOL):
        s.wf = s.torso(); B = s.B; w = lambda a: (a + math.pi) % TAU - math.pi; Q, _ = s.surf([[B.pt(w(a), s.Z(z + (.05 * math.exp(-(w(a) / .5) ** 2) if z == z1 else 0) - (.05 * math.exp(-(w(a) / .4) ** 2) if z == z0 else 0)), off + .004 * abs(math.cos(a * 6))) for a in np.arange(72) / 72 * TAU] for z in np.linspace(z1, z0, 9)], slot, True, pat=pat, tile=.2, thick=.008)
        if trim is not None: [s.tubew(np.vstack([Q[r], Q[r][:1]]), .0055, KP(trim), seg=5, caps=False) for r in (0, -1)]
        if laces is not None: [s.tubew([B.pt(-.09, s.Z(z), off + .012), B.pt(0, s.Z(z - .02), off + .016), B.pt(.09, s.Z(z - .04), off + .012)], .0035, KP(laces), seg=5) for z in np.linspace(z1 - .03, z0 + .05, 6)]
    def belt2(s, slot=LE, z=.24, h=.055, off=.045, buckle=GO, tilt=0., a=0., pat=TOOL):
        s.wf = s.torso(); P = [s.B.pt(t, s.Z(z) + tilt * math.sin(t), off) for t in np.linspace(-math.pi, math.pi, 57)]; s.ribbon(P, h, .012, slot, A(P) * A([1, 1, 0]), pat, h * 2.2); p = s.B.pt(a, s.Z(z) + tilt * math.sin(a), off + .012); n = A([math.sin(a), -math.cos(a), 0]); x = A([math.cos(a), math.sin(a), 0]); E = [p + x * u * h * .75 + A([0, 0, 1]) * v * h * .68 for u, v in ((-1, -.7), (-.7, -1), (.7, -1), (1, -.7), (1, .7), (.7, 1), (-.7, 1), (-1, .7), (-1, -.7))]; s.tubew(E, h * .11, KP(buckle), seg=6, caps=False); s.tubew([p - x * h * .7 + n * .004, p + x * h * .5 + n * .007], h * .07, KP(buckle), seg=5)
    def pack(s, a, z=.16, sc=1., slot=LE):
        s.wf = s.rig('hips'); p = s.B.pt(a, s.Z(z), .06); R = rotz(a) * sc; q = lambda x, y, zz: p + R @ A([x, y, zz]); sq = lambda hw, hd, zz: [q(hw * abs(math.cos(t)) ** .4 * np.sign(math.cos(t)), hd * abs(math.sin(t)) ** .5 * np.sign(math.sin(t)), zz) for t in np.arange(20) / 20 * TAU]; s.surf([sq(.036, .022, .042), sq(.043, .028, .02), sq(.045, .031, -.03), sq(.038, .026, -.046), sq(.004, .004, -.05)], slot, True, pat=TOOL, tile=.12, thick=0); s.surf([[q(x, -.030 - .002 * math.cos(x * 30), zz) for x in np.linspace(-.046, .046, 7)] for zz in (.046, .03, .005, -.012)] if False else [[q(x * k, y, zz) for x in np.linspace(-.047, .047, 7)] for y, zz, k in ((.02, .047, 1), (-.02, .05, 1), (-.036, .03, 1), (-.037, .0, .9), (-.034, -.016, .55))], slot, pat=TOOL, tile=.1, thick=.006, sh=.86, flip=False); s.lathe([(.008, 0), (.006, .006), (0, .008)], 'c', KP(GO), q(0, -.038, -.006), seg=8, R=frame(R @ A([0, -1, 0])))
    def boot2(s, sg, slot=LE, t0=1.1, cuff=None, sole=DK, laces=None, pat=TOOL, k=4, amp=.006, off=.014, bell=.016, cap_=None):
        """tall fitted boot"""
        B = s.B; n, m = 20, 26; P = []; D = []
        for i in range(n): t = i / (n - 1); u = t0 + (1.97 - t0) * t; c = B.leg(sg, u); r = B.leg_r(u) + off + bell * (1 - t) ** 3; P.append([(c[0] + math.sin(a) * r, c[1] - math.cos(a) * r, c[2]) for a in np.arange(m) / m * TAU]); D.append([amp * math.sin(i * 1.5 + 1.3 * math.sin(a * 2 + i * .3)) * min(1, t * 2) for a in np.arange(m) / m * TAU])
        s.wf = s.legw(sg); Q, N = s.surf(P, slot, True, A(D), pat, .2, thick=.008); s.foot2(sg, slot, sole, pat=pat, cap_=cap_)
        s.wf = s.legw(sg)
        if cuff is not None: Q2, _ = s.surf([[B.leg(sg, u) + A([math.sin(a), -math.cos(a), 0]) * (B.leg_r(u) + o) for a in np.arange(m) / m * TAU] for u, o in ((t0 - .02, off + bell), (t0 - .05, off + bell + .014), (t0 + .10, off + bell + .020), (t0 + .16 + .0, off + bell + .014))], cuff, True, pat=TOOL, thick=.006)
        if laces is not None:
            for u in np.linspace(t0 + .14, 1.9, 7): c = B.leg(sg, u); r = B.leg_r(u) + off + .010; w = .5; s.tubew([c + A([math.sin(a) * r, -math.cos(a) * r, dz]) for a, dz in ((-w, .012), (0, -.004), (w, .012))], .0038, KP(laces), seg=5); s.tubew([c + A([math.sin(a) * r, -math.cos(a) * r, dz]) for a, dz in ((-w, -.012), (0, .004), (w, -.012))], .0038, KP(laces), seg=5)
    def foot2(s, sg, slot=LE, sole=DK, sc=1.05, pat=0, cap_=None, plates=None):
        B = s.B; sd = LSD(sg); q = B.fs() * sc; f = B.J['foot.' + sd]; tz = B.J['toe.' + sd]; s.wf = lambda V: [{'toe.' + sd: min(1, max(0, (tz[1] + .02 - p[1]) / .04)), 'foot.' + sd: 1 - min(1, max(0, (tz[1] + .02 - p[1]) / .04))} for p in V]; x = f[0]; Y = [.088, .078, .05, .0, -.05, -.10, -.15, -.19, -.212, -.218]; W = [.018, .034, .044, .046, .044, .049, .050, .042, .024, .004]; Z = [.07, .10, .118, .122, .100, .076, .058, .044, .030, .02]; h = .014
        P = [[(x + math.sin(a) * W[i] * q * (1 if math.cos(a) > 0 else 1.0), Y[i] * q + .012, h + max(0, Z[i] * q * (.5 - .5 * math.cos(a)) ** .70)) for a in np.arange(20) / 20 * TAU] for i in range(10)]; s.surf(P, slot, True, pat=pat, tile=.2, thick=0); s.surf([[(x + math.sin(a) * W[i] * q * 1.10, Y[i] * q * 1.02 + .012, h + (.010 * (.5 - .5 * math.cos(a)) if math.cos(a) < 0 else -h * .98 * math.cos(a) ** .3) - .004) for a in np.arange(16) / 16 * TAU] for i in range(10)], sole, True, pat=0, thick=0, sh=.8)
        if cap_ is not None: s.shell([[(x + math.sin(a) * (W[i] * q + .004), Y[i] * q + .010, h + Z[i] * q * (.5 - .5 * math.cos(a)) ** .70 + .005) for a in np.linspace(1.35, TAU - 1.35, 13)] for i in (5, 6, 7, 8, 9)], cap_, 0, trim=GO, rt=.0045, th=.004)
        if plates is not None:
            for a0, a1 in ((2, 4), (3.6, 5.6), (5.2, 7.2)): s.shell([[(x + math.sin(a) * (np.interp(i, range(10), W) * q + .006), np.interp(i, range(10), Y) * q + .010, h + np.interp(i, range(10), Z) * q * (.5 - .5 * math.cos(a)) ** .70 + .008) for a in np.linspace(1.45, TAU - 1.45, 13)] for i in np.linspace(a0, a1, 4)], plates, 0, trim=GO, rt=.004, th=.004, sides=False)
    def knee(s, sg, slot=ME, trim=GO, sc=1., gem=None):
        B = s.B; k = B.leg(sg, .99); r = B.leg_r(1) + .03; s.wf = s.legw(sg); P = []
        for t in np.linspace(-1, 1, 7): w = 1.05 * (1 - .75 * abs(t) ** 1.6); P.append([k + A([math.sin(a) * r * 1.02, -math.cos(a) * (r + .022 * (1 - t * t) * math.exp(-(a / .5) ** 2)), t * .085 * sc * B.b['leg_r']]) for a in np.linspace(-w, w, 11)])
        s.shell(P[::-1], slot, 0, trim=trim, rt=.0055, th=.008)
        if gem is not None: s.lathe([(.016, 0), (.012, .008), (0, .013)], 'c', KP(gem), k + A([0, -r - .022, 0]), seg=8, R=frame((0, -1, 0)), sharp=False)
    def garter(s, sg, t=.35, slot=LE): c = s.B.leg(sg, t); r = s.B.leg_r(t) + .006; s.wf = s.legw(sg); P = [c + A([math.sin(a) * r, -math.cos(a) * r, .006 * math.sin(a * 2)]) for a in np.linspace(0, TAU, 29)]; s.ribbon(P, .028, .008, slot, A(P) - c, TOOL, .06)
    def tights(s, slot=DK, t1=1.98, off=.006):
        B = s.B; s.wf = s.torso(); s.surf([[B.pt((a + math.pi) % TAU - math.pi, z, off) for a in np.arange(40) / 40 * TAU] for z in np.linspace(s.Z(.27), s.zl(.95), 6)], slot, True, thick=0)
        for sg in (-1, 1): s.skin_leg(sg, -.1, t1, KP(slot, 1., 0, WEAR), off)
    def cords(s, z=.27, slot=CC, a=-.2, r=.011, off=.056, tails=(.2, .15), t=CO): s.wf = s.torso(); s.rope([s.B.pt(q, s.Z(z) + .006 * math.sin(q * 2), off) for q in np.linspace(0, TAU, 40)], r, slot); p = s.B.pt(a, s.Z(z), off + .01); s.wf = s.skirtw(.45); s.bow(p, (math.sin(a), -math.cos(a), 0), slot, r, .06, tails, t)
    def beads(s, n=20, r=.02, off=.034, low=.72, slot=WD): s.wf = s.torso(); [s.lathe([(0, -r), (r * .8, -r * .55), (r, 0), (r * .8, r * .55), (0, r)], 'c', KP(slot, 1), s.B.pt(a, s.Z(1.0 - (1 - low) * math.cos(a / 2) ** 4), off + .01 * math.cos(a / 2)), seg=9, sharp=False) for a in np.linspace(-math.pi, math.pi, n + 1)[:-1]]
    def bangle(s, sg, limb, t, slot=GO, r=.007, off=.008): B = s.B; arm = limb == 'arm'; c = B.arm(sg, t) if arm else B.leg(sg, t); q = (B.arm_r(t) if arm else B.leg_r(t)) + off; F = frame(ADIR * A([sg, 1, 1]) if arm else A([0, 0, 1.])); s.wf = s.armw(sg) if arm else s.legw(sg); s.tubew([c + F @ A([math.cos(a) * q, math.sin(a) * q, 0]) for a in np.linspace(0, TAU, 19)], r, KP(slot), seg=6, caps=False)
    def cravat(s):
        s.wf = s.torso(); B = s.B
        for i in range(4): P = [[B.pt(a * (1 - .12 * i), s.Z(1.0 - .075 * i - .10 * t), .024 + .012 * t + .006 * i) for a in np.linspace(-.42 + .03 * i, .42 - .03 * i, 13)] for t in np.linspace(0, 1, 6)]; s.surf(P, WH, D=folds(6, 13, 5, .010, i + 2, .4), pat=WEAR, thick=.004, inner=WH, flip=False)
        s.lathe([(.018, 0), (.014, .008), (0, .012)], 'c', KP(GL2), B.pt(0, s.Z(.985), .052), seg=10, R=frame((0, -1, .2)), sharp=False)
    def quiver(s):
        s.wf = s.rig('chest'); c = s.B.pt(math.pi - .5, s.Z(.60), .075); d = nrm(A([.32, .10, .94])); F = frame(d); s.surf([[c + d * h + F @ A([math.cos(a) * r, math.sin(a) * r, 0]) for a in np.arange(18) / 18 * TAU] for h, r in ((.22, .05), (.18, .053), (-.18, .043), (-.24, .036), (-.245, .002))], LE, True, pat=TOOL, tile=.12, thick=0); [s.tubew([c + d * h + F @ A([math.cos(a) * r, math.sin(a) * r, 0]) for a in np.linspace(0, TAU, 19)], .006, KP(GO), seg=5, caps=False) for h, r in ((.215, .054), (-.12, .049))]
        for i in range(8): o = F @ A([math.cos(i * 2.4) * .032 * (i / 8) ** .5, math.sin(i * 2.4) * .032 * (i / 8) ** .5, 0]); s.tubew([c + d * .1 + o, c + d * .36 + o * 1.4], .0036, KP(WD), seg=5); [s.lock([c + d * .29 + o * 1.3, c + d * .33 + o * 1.35, c + d * .385 + o * 1.4], .014, .1, WH, WH, up=F @ A([math.cos(q), math.sin(q), 0]), seg=4) for q in (0, 1.57)]
        Q = catmull([s.B.pt(-.95, s.Z(.96), .045), s.B.pt(-.3, s.Z(.75), .05), s.B.pt(.5, s.Z(.52), .045), s.B.pt(1.3, s.Z(.36), .04), s.B.pt(2.4, s.Z(.40), .04)], 20); s.wf = s.torso(); s.ribbon(Q, .026, .009, LE, Q - A([0, 0, s.Z(.6)]), TOOL, .07)
    def spines(s, sg, limb, t0, t1, n=3, slot=HO, L=.07):
        B = s.B; arm = limb == 'arm'; s.wf = s.armw(sg) if arm else s.legw(sg); o = nrm(A([sg * .8, .1, .6])) if arm else A([sg * .6, -.8, .0]); d = ADIR * A([sg, 1, 1]) if arm else A([0, 0, -1.])
        for u in np.linspace(t0, t1, n): b = (B.arm(sg, u) if arm else B.leg(sg, u)) + o * ((B.arm_r(u) if arm else B.leg_r(u)) + .02); s.tubew([b - o * .01, b + o * L * .5 - d * L * .2, b + o * L * .8 - d * L * .75], [.014, .010, .001], KP(slot), seg=6)
    def talisman(s, a, z, L=.12, off=.075):
        s.wf = s.skirtw(.5); p = s.B.pt(a, s.Z(z), off); x = A([math.cos(a), math.sin(a), 0]); n = A([math.sin(a), -math.cos(a), 0]); s.surf([[p + x * u + A([0, 0, -t * L]) + n * .006 * math.sin(t * 4) for u in np.linspace(-.02, .02, 4)] for t in np.linspace(0, 1, 6)], WH, thick=.003, inner=WH, pat=0, flip=False); [s.tubew([p + x * u - A([0, 0, L * q]) + n * .006, p + x * u2 - A([0, 0, L * (q + .06)]) + n * .008], .0022, KP(DK), seg=4) for q, u, u2 in ((.2, -.01, .012), (.34, .012, -.01), (.5, -.012, .01), (.66, .0, .012), (.8, -.01, .004))]
    def armpiece(s, slot=SK, t0=-.1, t1=2., glove=None): [(s.skin_arm(g, t0, t1), s.hand(g, slot if glove is None else glove)) for g in (-1, 1)]
    def chestskin(s, z0=.0): s.skin_torso(s.Z(z0) if z0 else s.B.b['leg'] - .02)
    def pecs(s):
        """soft muscle relief for bare torsos"""
        B = s.B; s.wf = s.torso(); q = B.b['limb'] ** .5; w = lambda a: (a + math.pi) % TAU - math.pi
        def rel(a, z):
            x = abs(w(a)); o = .016 * math.exp(-((x - .48) / .36) ** 2 - ((z - .74) / .10) ** 2) - .006 * math.exp(-(x / .07) ** 2) * (z > .3) - .007 * math.exp(-((x - .45) / .4) ** 2 - ((z - .605) / .025) ** 2)
            for zz in (.52, .42, .32): o += .007 * math.exp(-((x - .17) / .12) ** 2 - ((z - zz) / .036) ** 2)
            return o * q + .004 * math.exp(-((x - math.pi) / .1) ** 2) * -1
        P = [[B.pt(w(a), s.Z(z), .003 + rel(a, z)) for a in np.arange(80) / 80 * TAU] for z in np.linspace(1.02, .02, 46)]; R = A([[1 + 45 * rel(a, z) for a in np.arange(80) / 80 * TAU] for z in np.linspace(1.02, .02, 46)]); C_ = A([[KP(SK, min(1.14, max(.30, v))) for v in r] for r in R]); s.grid(A(P), 'c', C_, cv=True, flip=False)

# ---- hair ---------------------------------------------------------------------------
def mane(s, part=.12, n=13, hang=.42, w=.032, face=.26, faz=.95, out=.03, wave=.014, k=1.7, chain=True, lift=.014, front=.85, tie=None, tuck=0.):
    """parted hair: locks flow from the part line over the skull and hang"""
    HH = s.B.H; B = s.B; s.cap(1.0, 1.42, 2.1, .006)
    for sg in (-1, 1):
        for i in range(n):
            u = i / (n - 1); az = sg * (faz + (math.pi - faz) * u); ph = front - 1.35 * u; p0 = s.scalp(abs(ph), part + sg * .05 if ph > 0 else math.pi - sg * .05, .006); p1 = s.scalp(.72 + .16 * u, az * (.62 + .34 * u) + part * (1 - u) * .5, lift + .008); p2 = s.scalp(1.12 + .1 * u, az * .97, lift + .008); p3 = s.scalp(1.52 + .3 * u, az, lift + .004); d = A([math.sin(az), -math.cos(az), 0]); sd = A([math.cos(az), math.sin(az), 0]); L = (face + (hang - face) * min(1, max(0, u - .12) * 2.6)) * (.92 + .13 * math.sin(i * 2.3)); P = [p0, p1, p2, p3]
            if tie is not None and u > .2: P = [p0, p1, p2 if u < .7 else (p1 + tie) / 2 + d * .01, tie + d * .006]; s.wf = s.rig('head'); s.lock(catmull(P, 11), w * HH * .95, .42, HA, HA, up=nrm(p2 - B.J['head'] - A([0, 0, .1]) * HH), base=.7); continue
            for j in range(1, 7):
                f = j / 6; q = p3 + (d * out * math.sin(min(1, f * 1.3) * 2.2) + sd * wave * math.sin(j * k + i * 1.3) - A([0, 0, 1]) * L * f) * HH
                if q[2] < s.Z(1.10): rx, ry, yc = B.ring(min(q[2], s.Z(.93)), 0); g = min(1, (s.Z(1.10) - q[2]) / .10); q = q.copy(); q[1] += ((min(q[1], yc - ry - .045 - B.b['bust'] * .8) if u < .27 else max(q[1], yc + ry + .05 + .012 * (i % 2))) - q[1]) * g; lim = .125 if u < .27 else .17; q[0] += (np.clip(q[0], -lim, lim) - q[0]) * g
                P.append(q)
            s.wf = s.chain('head', ['hair1', 'hair2', 'hair3'], [B.J[f'hair{i_}'] for i_ in (1, 2, 3, 4)]) if chain and u >= .27 else s.rig('head'); P = catmull(P, 17); C_ = P.mean(0) - B.J['head'] - A([0, 0, .1]) * HH; s.lock(P, w * HH * (.72 if u < .15 else 1), .40, HA, HT if False else HA, up=nrm(d + A([0, 0, .5])), seg=7, base=.55)
def tailhair(s, tie, n=12, L=.5, w=.03, sp=.05, dr=(0, .10, .03), wave=.02, cord=CO):
    HH = s.B.H; B = s.B; s.wf = s.rig('head'); s.rope([tie + A([math.cos(a) * .02, .012, math.sin(a) * .02]) * HH for a in np.linspace(0, TAU * 2, 21)], .006, cord); b = tie + A([0, .014, .0]) * HH; r = np.random.default_rng(6)
    for i in range(n):
        a = i * 2.4; q = .35 + .65 * ((i * .618) % 1); o = A([math.cos(a) * sp * q, math.sin(a) * sp * .5 * q, 0]); l = L * r.uniform(.8, 1.08); P = [b, b + (A(dr) * .6 + o * .5) * HH, b + (A(dr) + o + A([0, 0, -l * .22])) * HH]
        for f in (.45, .7, 1.): p = b + (A(dr) * (1 - .3 * f) + o * (1.2 + f) + A([wave * math.sin(f * 6 + i), .0, -l * f])) * HH; p[1] = max(p[1], B.ring(min(max(p[2], s.Z(.3)), s.Z(.93)))[1] + .06) if p[2] < s.Z(1.1) else p[1]; P.append(p)
        tuft(s, P, w, .55, chain=True, up=A([0, 1., .2]))
def rosette(s, p, f, r=.03, slot=CO, core=GO, n=5, rings=2):
    F = frame(f, (0, 0, 1))
    for k in range(rings):
        for i in range(n): a = (i + .5 * k) / n * TAU; q = F @ A([math.cos(a), math.sin(a), 0]); R = r * (1 - .38 * k); s.lock([p + q * R * .1 + F[:, 2] * .010 * k, p + q * R * .6 + F[:, 2] * (.008 + .012 * k), p + q * R + F[:, 2] * (.002 + .012 * k)], R * .42, .22, slot, slot, up=F[:, 2], seg=6, base=.45)
    s.lathe([(r * .16, 0), (r * .12, .008), (0, .012)], 'c', KP(core), A(p) + F[:, 2] * .012 * rings, seg=8, R=F, sharp=False)
def braid(s, p, L, r=.017, n=9, slot=HA, tie=GO, dx=0., dy=0.):
    p = A(p, float); st = L / n
    for i in range(n):
        for sg in (-1, 1): c = p + A([dx * i / n + sg * r * .45, dy * i / n, -st * (i + .25 * (sg + 1))]); s.lock([c + A([sg * r * .7, 0, st * .6]), c + A([sg * r * .3, -r * .35, 0]), c + A([-sg * r * .5, -r * .2, -st * .85])], r * (1 - .35 * i / n), .8, slot, slot, up=(0, -1, .1), seg=6, base=.75)
    e = p + A([dx, dy, -L]); s.lathe([(r * .7, -.012), (r * .8, 0), (r * .7, .012)], 'c', KP(tie), e, seg=9, sharp=False); s.lock([e, e - A([0, 0, r * 1.6]), e - A([0, .002, r * 3.4])], r * .8, .8, slot, slot, up=(0, -1, 0))
def hd(s, q): return s.B.J['head'] + A(q) * s.B.H
def h_sylvara(s): mane(s, .10, 13, .50, .033, .30, .95, .03, .014); s.wf = s.rig('head'); braid(s, hd(s, (.082, -.055, .06)), .30 * s.B.H, .0165 * s.B.H, 10, dx=.02, dy=-.02)
def h_seraphine(s): mane(s, .30, 13, .46, .036, .22, .92, .045, .034, 1.35); bangs(s, [(.7, .85, 1.10, .13, .016, .03), (.55, -.75, 1.05, .10, .018, -.03)], .5)
def h_aurelia(s): mane(s, .14, 14, .48, .034, .34, .94, .035, .024, 1.5)
def h_yuki(s): mane(s, .0, 14, .52, .032, .32, 1.0, .03, .012); bangs(s, [(-.05, -.12, 1.06, .040, .024, .01), (-.12, -.36, 1.06, .062, .026, .01), (-.2, -.62, 1.09, .055, .026, .008), (-.3, -.88, 1.14, .10, .024, .004), (.05, .12, 1.06, .050, .024, .012), (.14, .36, 1.07, .068, .026, .012), (.24, .62, 1.10, .056, .026, .01), (.34, .88, 1.15, .105, .024, .004), (.0, .0, 1.0, .064, .016, -.008)], .34)
def h_tailed(s): tie = s.scalp(.62, math.pi, .034); mane(s, .22, 11, .4, .032, .24, .98, .03, .01, tie=tie); tailhair(s, tie, 13, .62, .032, .06)
def h_swept(s):
    """slicked back, ragged at the nape"""
    s.cap(1.0, 1.4, 2.1, .006); HH = s.B.H; r = np.random.default_rng(3)
    for i in range(13): a = (-1 + 2 * i / 12) * 1.25; tuft(s, [s.scalp(1.0, a, .004), s.scalp(.78, a * .95, .028), s.scalp(.35, a * 1.1, .032), s.scalp(.55, math.pi - a * .8, .026), s.scalp(1.15, math.pi - a * .8, .024), s.scalp(1.6, math.pi - a * .85, .05 + .02 * (i % 2))], .027, .45)
    for i in range(15): a = 1.35 + (TAU - 2.7) * i / 14; o = A([math.sin(a), -math.cos(a), 0]); p = s.scalp(1.55, a, .012); l = r.uniform(.07, .13); tuft(s, [s.scalp(.9, a, .016), p, p + (o * .035 - A([0, 0, l * .5])) * HH, p + (o * (.07 + .02 * (i % 2)) - A([0, 0, l])) * HH], .027, .5)
    bangs(s, [(.35, .28, .95, .075, .014, .03), (-.3, -.42, 1.0, .06, .013, -.03)], .4)
def h_ryujin(s):
    h_swept(s); HH = s.B.H; r = np.random.default_rng(9)
    for i in range(18): a = 1.5 + (TAU - 3.0) * i / 17; o = A([math.sin(a), -math.cos(a), 0]); p = s.scalp(1.5, a, .016); l = r.uniform(.24, .44); q = [s.scalp(.8, a, .02), p]; [q.append(p + (o * (.05 + .04 * f + .02 * math.sin(i * 2 + f * 5)) - A([0, 0, l * f])) * HH) for f in (.3, .6, 1.)]; tuft(s, q, .032, .5, chain=True)
    s.wf = s.rig('head'); [braid(s, hd(s, (g * .088, -.03, .05)), .22 * HH, .012 * HH, 8, tie=CO) for g in (-1, 1)]
def h_short(s):
    h = s.B.H; s.cap(1.05, 1.45, 2.1, .007); r = np.random.default_rng(2); bangs(s, [(.22, -.02, 1.03, .045, .019, -.012), (.18, -.26, 1.05, .070, .022, .008), (.08, -.56, 1.08, .060, .024, .012), (-.05, -.88, 1.13, .078, .024, .012), (-.2, -1.14, 1.2, .095, .022, .004), (.30, .22, 1.04, .066, .022, .022), (.38, .5, 1.07, .058, .024, .02), (.5, .82, 1.13, .080, .024, .016), (.6, 1.1, 1.2, .10, .022, .004)], .36)
    for i in range(30): a = 1.25 + (TAU - 2.5) * ((i * .618) % 1); ph = .35 + 1.45 * (i / 30); p = s.scalp(ph, a, .008); o = nrm(p - hd(s, (0, 0, .11))); tuft(s, [s.scalp(max(.1, ph - .45), a, .010), p + o * .012, p + (o * .035 - A([0, 0, .028])) * h, p + (o * (.05 + r.uniform(0, .02)) - A([0, 0, .075])) * h], .028, .5)
def h_kael(s): h_short(s); tailhair(s, s.scalp(1.0, math.pi, .03), 9, .26, .024, .05, (0, .07, .02))
def h_topknot(s):
    s.cap(1.0, 1.4, 2.1, .006); tie = s.scalp(.42, math.pi, .036); swept_back(s, tie, 21, .028, 1.35, .0, .010); HH = s.B.H; s.wf = s.rig('head'); s.rope([tie + A([math.cos(a) * .017, .004, math.sin(a) * .017]) * HH for a in np.linspace(0, TAU * 2, 21)], .006, CO); r = np.random.default_rng(4)
    for i in range(12): a = i * 2.4; x, z = math.cos(a) * ((i * .618) % 1), math.sin(a) * ((i * .37) % 1); tuft(s, [tie, tie + A([x * .02, .03, .035 + z * .02]) * HH, tie + A([x * .07, .075, .06 + z * .05]) * HH * r.uniform(.8, 1.2), tie + A([x * .11, .115, .03 + z * .07]) * HH], .020, .6)
    bangs(s, [(.9, .55, 1.05, .10, .010, .03), (-.9, -.75, 1.1, .12, .010, .02)], .7)
def h_nix(s):
    s.cap(1.0, 1.4, 2.0, .006); HH = s.B.H; r = np.random.default_rng(5); tie = s.scalp(.5, math.pi, .03); swept_back(s, tie, 15, .03, 1.4, .9)
    for i in range(16): a = i * 2.4; q = .4 + .6 * ((i * .618) % 1); x, z = math.cos(a) * q, math.sin(a) * q; tuft(s, [tie, tie + A([x * .04, .04, .05 + z * .03]) * HH, tie + A([x * .10, .085, .075 + z * .08]) * HH, tie + A([x * .14, .12, .05 + z * .12]) * HH], .026, .6)
    bangs(s, [(.2, -.1, .95, .06, .022, .02), (.1, -.5, 1.0, .09, .02, .02), (.3, .3, .97, .05, .022, .02), (.4, .7, 1.05, .10, .02, .01)], .5)
def h_gorath(s):
    h_swept(s); HH = s.B.H; r = np.random.default_rng(9)
    for i in range(16): a = 1.35 + (TAU - 2.7) * i / 15; o = A([math.sin(a), -math.cos(a), 0]); p = s.scalp(1.45, a, .02); l = r.uniform(.16, .26); tuft(s, [s.scalp(.8, a, .024), p, p + (o * .06 - A([0, 0, l * .35])) * HH, p + (o * .11 - A([0, 0, l])) * HH], .036, .5, chain=True)
    s.wf = s.rig('head'); [braid(s, hd(s, (g * .096, -.045, .06)), .26 * HH, .016 * HH, 8, tie=CC) for g in (-1, 1)]
def h_bob(s): mane(s, .22, 13, .12, .032, .13, .48, .03, .004, chain=False)
def h_twin(s):
    mane(s, .0, 11, .1, .032, .20, .86, .02, .0, chain=False); h_yuki.__globals__['bangs'](s, [(-.1, -.2, 1.06, .055, .026, .01), (-.2, -.55, 1.08, .06, .026, .01), (.1, .2, 1.06, .06, .026, .01), (.2, .55, 1.08, .055, .026, .01), (0, 0, 1.02, .05, .018, 0)], .34)
    for g in (-1, 1): t = s.scalp(1.15, g * 2.1, .035); tailhair(s, t, 7, .5, .028, .04, (g * .07, .03, .02))
def h_buns(s):
    h_bob(s); s.wf = s.rig('head')
    for g in (-1, 1): b = s.scalp(.75, g * 1.9, .035); s.lathe([(0, -.036), (.030, -.026), (.042, 0), (.030, .026), (0, .036)], 'c', KP(HA, 1, .3), b, seg=16, sharp=False); s.rope([b + A([math.cos(a) * .037, math.sin(a) * .037, -.020]) for a in np.linspace(0, TAU, 14)], .006, CO)
def h_braids(s): mane(s, .1, 11, .1, .032, .1, .5, .02, .0, chain=False); s.wf = s.rig('head'); [braid(s, hd(s, (g * .092, -.02, .03)), .32 * s.B.H, .02 * s.B.H, 9, tie=CO) for g in (-1, 1)]
def b_bram(s):
    """great moustache and three braids"""
    HH = s.B.H; s.wf = s.rig('head'); r = np.random.default_rng(5)
    for lay in range(3):
        for i in range(17): t = -1 + i / 8; b = hd(s, (t * .072, -.070 + .070 * t * t + .006 * lay, .026 + .070 * t * t - .008)); l = (.13 - .04 * lay) * (1 - .55 * abs(t)) * r.uniform(.85, 1.1); s.lock([b, b + A([t * .014, -.026 + .006 * lay, -.028]) * HH, b + A([t * .004, -.044, -.04 - l * .55]) * HH, b + A([-t * .012, -.052, -.04 - l]) * HH], .020 * HH, .6, HA, HA, up=(0, -1, 0), seg=6)
    for sg in (-1, 1):
        for q, w in ((0, .017), (.010, .012)): b = hd(s, (sg * .004, -.106, .068 - q)); s.lock(catmull([b, b + A([sg * .030, -.016, .004]) * HH, b + A([sg * .066, -.004, -.016]) * HH, b + A([sg * .092, .006, -.052 - q * 2]) * HH, b + A([sg * .098, .004, -.094]) * HH], 10), w * HH, .75, HA, HA, up=(0, -1, .3), base=.7)
        braid(s, hd(s, (sg * .052, -.120, -.075)), .11 * HH, .021 * HH, 5, dx=sg * .01, dy=-.05)
    braid(s, hd(s, (0, -.140, -.09)), .14 * HH, .030 * HH, 5, dy=-.06)
def b_short(s):
    HH = s.B.H; s.wf = s.rig('head'); r = np.random.default_rng(5)
    for i in range(19): t = -1 + i / 9; b = hd(s, (t * .066, -.068 + .070 * t * t, .024 + .070 * t * t)); l = .05 * (1 - .4 * abs(t)) * r.uniform(.8, 1.2); s.lock([b, b + A([t * .010, -.014, -.022]) * HH, b + A([t * .006, -.010, -.02 - l]) * HH], .016 * HH, .5, HA, HA, up=(0, -1, 0))
def b_goatee(s): HH = s.B.H; s.wf = s.rig('head'); [s.lock([hd(s, (x, -.082, .016)), hd(s, (x * 1.1, -.092, -.004)), hd(s, (x * .5, -.084, -.040 + abs(x)))], .010 * HH, .6, HA, HA, up=(0, -1, 0)) for x in (-.014, -.005, .005, .014)]

# ---- horns, ears, ornaments -----------------------------------------------------------
def horn(s, b, P, r, n=26, ridges=1., slot=HO, tip=None):
    HH = s.B.H; s.wf = s.rig('head'); Q = catmull([b + A(p) * HH for p in P], n); t = np.linspace(0, 1, n); R = r * HH * (1 - t) ** .72 * (1 + .08 * ridges * np.where(t < .72, np.sin(t * 70), 0)) + .0008; s.tubew(Q, R, A([[KP(tip if tip is not None and x > .55 else slot, .78 + .4 * x)] * 10 for x in t]), seg=10)
def horns2(s, k):
    for g in (-1, 1):
        f, sd = s.scalp(.80, g * .62, -.004), s.scalp(1.0, g * 1.12, -.006)
        if k == 'oni': horn(s, f, [(0, 0, 0), (g * .016, -.034, .040), (g * .026, -.036, .085), (g * .014, -.014, .13)], .022)
        if k == 'big': horn(s, sd, [(0, 0, 0), (g * .06, -.03, .02), (g * .10, -.07, .08), (g * .085, -.06, .16), (g * .06, -.03, .21)], .032)
        if k == 'demon': horn(s, sd, [(0, 0, -.01), (g * .055, -.02, .010), (g * .095, -.03, .060), (g * .080, -.03, .125), (g * .055, -.03, .17), (g * .075, -.03, .225)], .030, tip=WM)
        if k == 'dragon':
            horn(s, s.scalp(.8, g * .85, -.004), [(0, 0, 0), (g * .035, .02, .055), (g * .055, .055, .105), (g * .035, .085, .16), (g * .055, .10, .21)], .019, slot=HO, ridges=.4); horn(s, s.scalp(.8, g * .85, .02), [(g * .02, .02, .045), (g * .055, -.012, .075), (g * .065, -.018, .115)], .010, 12, 0)
    if k == 'antler':
        for g in (-1, 1): b = s.scalp(.6, g * .8, -.004); horn(s, b, [(0, 0, 0), (g * .06, .03, .09), (g * .13, .03, .17), (g * .12, .0, .29)], .017, ridges=.5); horn(s, b, [(g * .05, .026, .08), (g * .06, -.03, .14), (g * .05, -.05, .19)], .011, 12); horn(s, b, [(g * .115, .03, .15), (g * .19, .03, .19), (g * .21, .01, .25)], .011, 12)
    if k == 'single': horn(s, s.scalp(.90, 0, -.004), [(0, 0, 0), (0, -.045, .04), (0, -.05, .09), (0, -.03, .14)], .024)
def foxears2(s):
    HH = s.B.H; s.wf = s.rig('head')
    for g in (-1, 1):
        b = s.scalp(.50, g * 1.15, -.010); ax = nrm(A([g * .30, .02, 1.])); L = .165 * HH; fr = nrm(A([g * .30, -1, .1])); sd = np.cross(ax, fr); n = 12; P = []; C_ = []
        for i in range(n):
            t = i / (n - 1); w = .052 * HH * (1 - t ** 1.5) ** .8 * (.82 + .3 * math.sin(t * 2.4)) + .0008; c = b + ax * L * t + sd * g * .010 * math.sin(t * 3); dp = .022 * HH * (1 - t); P.append([c + sd * w, c + sd * w * .74 + fr * .004, c - fr * dp * .5 + sd * 0, c - sd * w * .74 + fr * .004, c - sd * w, c - sd * w * .6 - fr * dp * 1.4, c + sd * w * .6 - fr * dp * 1.4]); tip = t > .74; C_.append([KP(FT if tip else FU, 1.05), KP(SK2 if not tip else FT, 1.), KP(SK2 if not tip else FT, .8), KP(SK2 if not tip else FT, 1.), KP(FT if tip else FU, 1.05), KP(FT if tip else FU, .95, 0, PELT), KP(FT if tip else FU, .95, 0, PELT)])
        P = A(P); s.grid(P, 'c', A(C_), cv=True, flip=np.cross(P[1][0] - P[0][0], P[0][1] - P[0][0]) @ fr > 0)
        for j in range(5): q = b + ax * L * (.04 + .05 * j) + sd * (.030 - .015 * j) * HH + fr * .006; s.lock([q, q + ax * L * .16 + fr * .012, q + ax * L * .36 + fr * .010], .009 * HH, .5, FU, FU, up=fr)
def foxtail2(s, n):
    B = s.B; J = B.J; P0 = [J[f'tail{i}'] for i in range(1, 7)]; s.wf = s.chain('hips', [f'tail{i}' for i in range(1, 6)], P0); r = np.random.default_rng(3)
    for i in range(n):
        a = 0 if n == 1 else (-1 + 2 * i / (n - 1)) * 1.05; P = [P0[0] + A([0, -.05, 0])] + [p + A([math.sin(a) * .15 * j ** 1.2, .015 * j, .075 * j * (j * .55) * (.35 + .65 * math.cos(a)) - .02 * abs(a) * j]) for j, p in enumerate(P0)]; m = 30; Q = catmull(P, m); t = np.linspace(0, 1, m); R = np.interp(t, [0, .15, .4, .65, .85, 1], [.020, .045, .098, .118, .078, .003]) * (1 if n < 4 else .82); C_ = A([[KP(FT if x + .03 * math.sin(k * 2.1) > .76 else FU, .9 + .12 * math.sin(k * 1.6 + x * 9), 0, PELT) for k in range(16)] for x in t]); s.tubew(Q, R, C_, seg=16)
        T = np.gradient(Q, axis=0)
        for j in range(64):
            u = 5 + int(j * 22 / 64); b = Q[u]; d = nrm(T[u]); a2 = j * 2.4; F = frame(d); o = F[:, 0] * math.cos(a2) + F[:, 1] * math.sin(a2); L = r.uniform(.07, .13); s.lock([b + o * R[u] * .75, b + o * R[u] * 1.0 + d * L * .45, b + o * R[u] * 1.03 + d * L], .024, .28, FT if t[u] > .72 else FU, FT if t[u] > .60 else FU, up=o, seg=5)
def wings2(s, slot=FE):
    """broad feathered wings in three overlapping layers"""
    J = s.B.J
    for sg, sd in ((1, 'L'), (-1, 'R')):
        a, b, c = J['wing1.' + sd], J['wing2.' + sd], J['wing3.' + sd]; s.wf = s.chain('chest', ['wing1.' + sd, 'wing2.' + sd], [a, b, c + A([sg * .2, 0, -.1])]); arc_ = catmull([a, a + (b - a) * .45 + A([0, .02, .10]), b + A([0, 0, .05]), b + (c - b) * .55 + A([0, 0, .06]), c], 40); s.tubew(arc_, np.interp(np.linspace(0, 1, 40), [0, .5, 1], [.040, .046, .012]), KP(slot, 1.05, 0, PLUME), seg=10)
        for lay, (n, L, w, y, dn) in enumerate(((17, .98, .060, .0, 0), (17, .60, .055, -.018, .0), (16, .34, .048, -.034, .0), (14, .16, .040, -.044, .0))):
            for i in range(n):
                t = (i + .5 * (lay % 2)) / n; p = arc_[int(min(39, t * 39))]; d = nrm(A([sg * (.02 + 1.05 * t ** 2.2), .10, -1 + .80 * t ** 3.])); l = L * (.52 + .62 * math.sin(min(1, t * 1.15) * 2.35 + .25)) * (1 if lay else 1.05); q = A([sg * .05, .03, .0]); Q = catmull([p + A([0, y, .01]), p + d * l * .35 + A([0, y + .004, 0]), p + d * l * .72 + A([0, y + .014, 0]) + q * .3, p + d * l + A([0, y + .03, 0]) + q], 10); prof = np.interp(np.linspace(0, 1, 10), [0, .15, .7, .9, 1], [.45, .85, 1, .72, .06]) * w; u_ = A([0, -1., .15]); R = []; C_ = []; U = []
                for k in range(10): T_ = nrm(np.gradient(Q, axis=0)[k]); x = nrm(np.cross(T_, u_)); R.append([Q[k] - x * prof[k], Q[k] + u_ * .006, Q[k] + x * prof[k], Q[k] - u_ * .003]); C_.append([KP(slot, .82 + .2 * k / 9, 0, 0), KP(slot, 1.12, 0, 0), KP(slot, .92 + .14 * k / 9, 0, 0), KP(slot, .8, 0, 0)]); U.append([(j / 4, k / 9) for j in range(5)])
                s.grid(A(R), 'c', A(C_), cv=True, flip=True, uvs=A(U))
def orn(k):
    def f(s):
        HH = s.B.H; s.wf = s.rig('head')
        if k == 'leaves':
            for i, (a, p, l) in enumerate(((1.05, .95, .075), (1.25, .8, .09), (1.45, .95, .085), (1.3, 1.12, .06), (1.6, .82, .07))): b = s.scalp(p, -a, .022); o = nrm(b - hd(s, (0, 0, .1))); d = nrm(o * .7 + A([0, .55, .55 - .3 * i])); s.lock([b, b + d * l * .45 * HH + o * .008, b + d * l * HH], .024 * HH, .16, CB_, CB_, up=o, base=.35)
            [s.lathe([(0, -.008), (.009, 0), (0, .008)], 'c', KP(GO), s.scalp(.95 + .05 * i, -1.15 - .08 * i, .036), seg=8, sharp=False) for i in range(3)]
        if k == 'rose': b = s.scalp(.92, -1.45, .034); rosette(s, b, b - hd(s, (0, 0, .1)), .052 * HH, CO, CO, 6, 3); [s.lock([b, b + A([-.01 - .02 * i, .03, -.05]) * HH, b + A([-.02 - .03 * i, .05, -.12 - .02 * i]) * HH], .012 * HH, .3, GO if i % 2 else CB_, GO, up=(-1, 0, 0)) for i in range(3)]
        if k == 'plume': b = s.scalp(.98, -1.25, .026); rosette(s, b, b - hd(s, (0, 0, .1)), .036 * HH, WH, GO, 6, 2); [s.lock([b, b + A([-.02, .035 + .01 * i, .035 - .03 * i]) * HH, b + A([-.03, .10 + .012 * i, .07 - .055 * i]) * HH], .013 * HH, .2, WH if i % 2 else CB_, WH, up=(-1, 0, 0)) for i in range(5)]
        if k == 'flower': b = s.scalp(.95, -1.05, .030); rosette(s, b, b - hd(s, (0, 0, .1)), .046 * HH, CO, GO, 5, 2); [s.tassel(b + A([-.012 * i, .01, -.03]) * HH, .06 * HH, GO, .007 * HH) for i in (0, 1)]; b = s.scalp(1.0, 1.15, .028); rosette(s, b, b - hd(s, (0, 0, .1)), .026 * HH, CO, GO, 5, 1)
        if k == 'moon': b = s.scalp(.42, -.5, .03); s.tubew([b + A([math.cos(a) * .075, .0, math.sin(a) * .075 + .06]) * HH for a in np.linspace(-2.4, .9, 24)], np.sin(np.linspace(.05, math.pi - .05, 24)) * .013 * HH + .001, KP(GO), seg=8); [s.tassel(s.scalp(1.2, -1.45, .04) + A([0, .015 * i, .02 * i]) * HH, .06 * HH, WH, .007 * HH) for i in (0, 1, 2)]
        if k == 'goggles': s.ribbon([s.scalp(1.0 + .2 * max(0, -math.cos(a)), a, .026) for a in np.linspace(0, TAU, 37)], .040 * HH, .010, LE, [s.scalp(1., a, .1) - s.scalp(1., a, 0) for a in np.linspace(0, TAU, 37)], TOOL, .07); [(s.lathe([(.027 * HH, -.004), (.030 * HH, .010), (.024 * HH, .018), (.022 * HH, .010)], 'c', KP(ME), s.scalp(.98, g * .33, .036), seg=16, R=frame(s.scalp(.98, g * .33, .1) - s.scalp(.98, g * .33, 0))), s.lathe([(.023 * HH, .008), (0, .012)], 'c', KP(GL, .8), s.scalp(.98, g * .33, .036), seg=14, R=frame(s.scalp(.98, g * .33, .1) - s.scalp(.98, g * .33, 0)))) for g in (-1, 1)]
        if k == 'foxmask':
            c = s.scalp(.80, -.42, .034); f = nrm(s.scalp(.80, -.42, .1) - s.scalp(.80, -.42, 0)); F = frame(f, (0, .2, 1)); q = lambda x, y, z: c + F @ A([x, y, z]) * HH * 1.05; P = []
            for v in np.linspace(-1, 1, 11): w = .062 * (1 - .28 * v * v - .30 * max(0, -v)) ; P.append([q(w * u, .068 * v, .020 * (1 - u * u) + (.034 * math.exp(-(u / .32) ** 2 - ((v + .55) / .42) ** 2))) for u in np.linspace(-1, 1, 13)])
            s.surf(P, WH, pat=0, thick=.006, inner=DK, flip=False)
            for g in (-1, 1): s.lock([q(g * .035, .05, .006), q(g * .048, .085, .004), q(g * .052, .125, -.004)], .020 * HH, .4, WH, WH, up=f, base=.95); s.lock([q(g * .036, .062, .014), q(g * .046, .085, .013), q(g * .050, .108, .006)], .009 * HH, .3, CO, CO, up=f); s.lock([q(g * .012, .004, .030), q(g * .030, .014, .024), q(g * .050, .030, .012)], .007 * HH, .4, DK, DK, up=f); s.lock([q(g * .018, -.030, .030), q(g * .034, -.022, .020), q(g * .048, -.006, .012)], .0045 * HH, .4, CO, CO, up=f)
            s.lathe([(.006 * HH, 0), (0, .006)], 'c', KP(DK), q(0, -.040, .054), seg=8, R=F)
        if k == 'mouthwrap': s.surf([[hd(s, (x_ * math.sin(a) * w_, -math.cos(a) * d_ - .004, z_)) for a in np.linspace(-1.9, 1.9, 33)] for z_, w_, d_, x_ in ((.082, .078, .112, 1), (.06, .076, .106, 1), (.03, .070, .098, 1), (.0, .058, .088, 1), (-.02, .055, .080, 1))], DK, D=folds(5, 33, 3, .003, 2, .2), thick=.004, flip=False)
        if k == 'ribbon': b = s.scalp(.62, math.pi, .05); s.bow(b, (0, 1, .2), CO, .010 * HH, .075 * HH, (0, 0)); [s.ribbon(catmull([b, b + A([g * .05, .05, -.04]) * HH, b + A([g * .07, .08, -.16]) * HH, b + A([g * .06, .07, -.28]) * HH], 12), .030 * HH, .005, CO, (0, 1, .2), 0) for g in (-1, 1)]
        if k == 'rays':
            c = hd(s, (0, .10, .17)); R = .175 * HH; [s.tubew([c + A([math.cos(a) * r, 0, math.sin(a) * r]) for a in np.linspace(0, TAU, 49)], w, KP(GO), seg=7, caps=False) for r, w in ((R, .0075), (R * .90, .003))]
            for i in range(12): a = i / 12 * TAU + .0001; o = A([math.cos(a), 0, math.sin(a)]); L = .10 if i % 3 == 0 else .05; s.tubew([c + o * R, c + o * (R + L * .25), c + o * (R + L)], [.004, .010 if i % 3 == 0 else .007, .0008], KP(GO, 1.05), seg=5)
        if k == 'brokenhalo':
            c = hd(s, (0, .11, .20)); R = .16 * HH; [s.tubew([c + A([math.cos(t) * R, 0, math.sin(t) * R]) for t in np.linspace(a, b, 20)], .006, KP(GO, .8), seg=6) for a, b in ((-.2, 1.2), (1.45, 3.3), (3.6, 4.4))]; [s.tubew([c + A([math.cos(a), 0, math.sin(a)]) * R * .92, c + A([math.cos(a), 0, math.sin(a)]) * R * 1.2], [.007, .001], KP(GO, .8), seg=5) for a in (0, .8, 1.57, 2.3, 3.1)]
        if k == 'earrings': [s.tassel(hd(s, (g * .092, .0, .045)), .055 * HH, CO, .0065 * HH) for g in (-1, 1)]
        if k == 'hood2':
            s.cap(1.0, 1.35, 1.7, .006); bangs(s, [(.22, -.02, 1.03, .050, .019, -.012), (.18, -.26, 1.05, .075, .022, .008), (.08, -.56, 1.08, .070, .024, .012), (-.05, -.88, 1.13, .12, .024, .006), (.30, .22, 1.04, .070, .022, .022), (.38, .5, 1.07, .064, .024, .02), (.5, .82, 1.13, .11, .024, .010)], .36)
            n, m = 24, 44; P = []
            for i in range(n):
                ph = .02 + 2.5 * i / (n - 1); row = []
                for j in range(m): u = -1 + 2 * j / (m - 1); a = math.pi + u * (math.pi - 1.02 + .55 * max(0, 1 - ph / 1.05)); fr = max(0, -math.cos(a)) * 0 + max(0, math.cos(a)); pp = min(ph, 1.02 + .0 * ph) if False else ph; p = s.scalp(min(pp, 2.2), a, .036 + .020 * math.sin(min(ph, 1.6)) + .018 * fr); p[2] -= max(0, pp - 2.2) * .12; row.append(p)
                P.append(row)
            Q, _ = s.surf(P, CA, D=folds(n, m, 5, .010, 3, .7), inner=DK, thick=.01, flip=False); E = np.vstack([Q[::-1, 0], Q[1:, -1]]); s.tubew(E, .009, KP(CA, 1.1), seg=6)
        if k == 'kabuto2':
            Q, _ = s.surf([[s.scalp(ph, a, .030) for a in np.arange(48) / 48 * TAU] for ph in np.linspace(.03, 1.12, 12)], LA, True, pat=0, thick=.006); [s.tubew([s.scalp(p, a, .034) for p in np.linspace(.08, 1.1, 9)], .0035, KP(GO), seg=5) for a in np.arange(12) / 12 * TAU]; s.lathe([(.022, 0), (.014, .012), (0, .02)], 'c', KP(GO), s.scalp(0, 0, .030), seg=12)
            for i in range(4): s.shell([[s.scalp(1.25 + .17 * i + .22 * t, a, .040 + .022 * i + .024 * t) for a in np.linspace(1.12, TAU - 1.12, 25)] for t in np.linspace(0, 1, 4)], LA, PLATE, .12, GO if i == 3 else None, .0055, .006, sides=False)
            for g in (-1, 1): s.shell([[s.scalp(1.18 - .28 * t, g * (1.12 + .3 * v), .046 + .075 * t) for v in np.linspace(-.2, 1, 5)] for t in np.linspace(0, 1, 4)], LA, 0, trim=GO, rt=.005, th=.005)
            s.shell([[s.scalp(1.02 + .20 * t, a, .034 + .055 * t) for a in np.linspace(-1.1, 1.1, 21)] for t in np.linspace(0, 1, 4)], LA, 0, trim=GO, rt=.006, th=.006)
            for g in (-1, 1): b = s.scalp(.92, g * .12, .038); P = catmull([b, b + A([g * .055, -.028, .045]) * HH, b + A([g * .12, -.030, .12]) * HH, b + A([g * .125, -.018, .21]) * HH], 14); s.ribbon(P, np.interp(np.linspace(0, 1, 14), [0, .4, 1], [.018, .034, .004]) * HH, .008, GO, (0, -1, .15), 0)
            s.crest_disc(s.scalp(.94, 0, .048), .024 * HH, s.scalp(.94, 0, .1) - s.scalp(.94, 0, 0))
        if k == 'kabuto3':
            orn('kabuto2')(s); c = s.scalp(.86, 0, .062)
            for g in (-1, 1):
                P = catmull([c, c + A([g * .07, -.030, .03]) * HH, c + A([g * .165, -.030, .11]) * HH, c + A([g * .205, -.012, .23]) * HH, c + A([g * .165, .010, .36]) * HH], 20); s.ribbon(P, np.interp(np.linspace(0, 1, 20), [0, .35, .7, 1], [.030, .062, .046, .004]) * HH, .012, GO, (0, -1, .15), 0)
                s.lock([s.scalp(1.0, g * 1.75, .05), s.scalp(1.0, g * 1.75, .05) + A([g * .07, .03, .05]) * HH, s.scalp(1.0, g * 1.75, .05) + A([g * .13, .07, .14]) * HH], .022 * HH, .3, LA, LA, up=(0, -1, 0), base=.9)
            s.crest_disc(s.scalp(.90, 0, .070), .038 * HH, s.scalp(.94, 0, .1) - s.scalp(.94, 0, 0))
        if k == 'horncrest': s.crest_disc(s.scalp(.94, 0, .04), .02 * HH, (0, -1, .3)); [horn(s, s.scalp(.8, g * .3, .02), [(0, 0, 0), (g * .05, -.03, .07), (g * .09, -.02, .16), (g * .06, .0, .24)], .018, ridges=0, slot=GO) for g in (-1, 1)]
    return f

# ---- outfits ------------------------------------------------------------------------
G2 = (-1, 1)
def nice(s): return s.B.b['bust'] > 0
def big(s): return s.B.b['limb'] > 1.3
def under(s, slot=CC, v=.42, low=.56): s.chest(slot, v, low, .015); s.collar(slot, v, low, .038, .022)
def wrapfeet(s, wrap=WH, strap=LE, t0=1.35, sole=WD): [(s.wraps(g, 'leg', t0, 1.93, wrap, .010, 7), s.barefoot(g), s.sole(g, sole, 1.02, .022, strap)) for g in G2]
SETS = {}
def outfit(name, t, a, l, f): SETS[name] = dict(t=t, a=a, l=l, f=f)
# Ren
def ta(s): under(s); s.robe(CC, .74, .34, .30, .42, .03, 7, .010, off=.024, m=60, n=10, inner=DK); s.robe(CA, .27, 1.015, .50, .46, .19, 10, .026, WAVE, .36, .036, CA, .05, stiff=.3, inner=CB_, seed=5); s.cowl(CC, .15, .03, .013, .034, 2.6, off=.046, top=1.09, low=.955)
def aa_(s): [(s.kimono_sleeve(g, CA, 1.55, .20, .05, .020, WAVE, .27, None, CB_, 5, .013), s.wraps(g, 'arm', 1.28, 1.97, WH, .007, 7), s.skin_arm(g, .9, 1.5), s.hand(g, LE)) for g in G2]
def la_(s): s.hakama2(CB_, .15, .06); s.sash(DK, .25, .17, .036, 3); s.panel(.16, .75, s.Z(.2), .40 * s.B.b['leg'] / .95, CC, PEAK if False else CLOUD, None, .046, .05, None, 2.6, .010, .10, ragged=.012, inner=CB_); s.cords(.27, CO, -.2, .009, .056, (.19, .15)); [s.tassel(s.B.pt(q, s.Z(.10), .075), .09, CO, .012) for q in (.36, .52)]; s.gourd(-.98, .06, .9); s.scabbard()
outfit('ren_a', ta, aa_, la_, wrapfeet)
def tb(s): s.chest(DK, .34, .72, .014); s.collar(DK, .34, .72, .034, .022); s.cuirass2()
def ab(s): [(s.fit_sleeve(g, DK, 1.28, .016, .024), s.sode2(g), s.limb_plate(g, 'arm', 1.02, 1.93, LA, .024, 2.5), s.skin_arm(g, 1.2, 1.9), s.hand(g, DK)) for g in G2]
def lb(s): s.puffs(DK, 1.14, .055); s.hang(1.0, TAU - 1.0, .2, .30, CO, SWIRL, .14, 7, .024, .034, inner=DK, seed=9, ragged=.03); s.hang(.36, TAU - .36, .22, .52, DK, 0, .08, 9, .014, .03, inner=DK); s.kusazuri(LA, 6, 4, .2, .27, .1, .42); s.panel(0, .62, s.Z(.2), .46 * s.B.b['leg'] / .95, LA, CREST, None, .055, .06, GO, 1.2, .003, .06); s.sash(CC, .22, .10, .050, 2); s.cords(.215, CO, .42, .010, .068, (.2, .16))
def fb(s, m=LA):
    for g in G2: s.limb_plate(g, 'leg', 1.06, 1.88, m, .022, 2.2, bell=.02); s.knee(g, m); s.boot2(g, DK, 1.5, pat=0, bell=.0, off=.008); s.foot2(g, DK, WD, 1.07, plates=m); s.wf = s.legw(g); k = s.B.leg(g, 1.12); s.cords_leg = None; [s.rope([k + A([math.cos(a), math.sin(a), 0]) * (s.B.leg_r(1.05) + .034) + A([0, .004, dz]) for a in np.linspace(0, TAU, 20)], .008, CO) for dz in (0, -.015)]; s.bow(k + A([0, -s.B.leg_r(1.05) - .04, -.008]), (0, -1, 0), CO, .007, .035, (.07, .06))
outfit('samurai', tb, ab, lb, fb)
# Sylvara
def syl_t(s): s.chest(CC, .62 if nice(s) else .4, .68, .012); s.collar(CC, .55 if nice(s) else .4, .68, .030, .018); s.corset(LE, .20, .56); s.cowl(CA, .12, .10, .014, .045, 2.2, off=.03, low=.86); s.cloak(CA, .42, 1.55, VINE, .05, CB_, None, 7, .03, .2); s.lathe([(.022, 0), (.016, .008), (0, .012)], 'c', KP(GO), s.B.pt(0, s.Z(.90), .085), seg=6, R=frame((0, -1, .2)))
def syl_a(s): [(s.skin_arm(g, -.1, 2), s.limb_plate(g, 'arm', 1.05, 1.88, LE, .012, 3.0, TOOL, GO, .004, .010), s.hand(g, LE)) for g in G2]
def syl_l(s): s.tights(DK, 1.4); s.hang(0, TAU, .26, .60, CC, 0, .10, 10, .020, .03, seed=4); s.hang(.75, TAU - .5, .27, .40, CA, VINE, .14, 7, .022, .038, None, inner=CB_, dip=.10); s.belt2(LE, .20, .042, .05); s.belt2(LE, .11, .03, .058, tilt=.02); s.pack(-.95, .02, 1.2); [s.garter(g, q) for g, q in ((1, .45), (-1, .55))]; s.quiver()
def syl_f(s): [s.boot2(g, LE, 1.06, LE, DK, GO) for g in G2]
outfit('ranger', syl_t, syl_a, syl_l, syl_f)
def dru_t(s): under(s, CC, .5, .56); s.robe(CC, .24, 1.0, .42, .7, .10, 8, .016, 0, off=.028, stiff=.3, inner=DK); s.corset(LE, .20, .48, .034); s.leafcape(); p = s.B.pt(-.55, s.Z(.93), .085); s.wf = s.torso(); rosette(s, p, (-.5, -1, .3), .042, WH, GO, 6, 2); s.crest_disc(s.B.pt(0, s.Z(.33), .06), .032)
def dru_a(s): [(s.kimono_sleeve(g, CC, 1.72, .30, .07, .016, VINE, .34, None, CB_, 5, .015), s.skin_arm(g, 1.2, 2), s.hand(g)) for g in G2]
def dru_l(s): s.tights(DK); s.hang(0, TAU, .27, .10, CC, VINE, .12, 13, .022, .026, seed=3, tile=.3); s.hang(.62, TAU - .62, .28, .06, CA, VINE, .20, 9, .030, .036, GO, inner=CB_, tile=.42); s.belt2(LE, .22, .05, .05); s.panel(.0, .2, s.Z(.2), .30, CA, FILI, .12, .055, .04, GO, 1, .002, .05); [s.tassel(s.B.pt(q, s.Z(.08), .09), .10, GO, .011) for q in (-.4, .32)]
outfit('druid', dru_t, dru_a, dru_l, syl_f)
# Bram
def bra_t(s): s.chest(CB_, .36, .70, .014, inner=CC); s.collar(CC, .36, .74, .03, .02); s.wf = s.torso(); Q = s.surf([[s.B.pt(a, s.Z(z), .032) for a in np.linspace(-w, w, 25)] for z, w in ((.84, .52), (.72, .62), (.55, .95), (.35, 1.2), (.15, 1.25))], LE, pat=TOOL, tile=.4, D=folds(5, 25, 3, .004, 2), thick=.01, flip=False)[0]; [s.ribbon(P + U * .0, .036, .010, LE, U, TOOL, .09) for g in G2 for P, U in (s.over(g * s.B.b['tx'][5] * .55, .80, .5, .036),)]; [s.studs([s.B.pt(g * .45, s.Z(.80), .046)], (0, -1, 0), .012) for g in G2]
def bra_a(s): [(s.skin_arm(g, .4, 2), s.fit_sleeve(g, CC, .82, .02, .05, 5, .010, CC), s.limb_plate(g, 'arm', 1.08, 1.92, LE, .014, 3.0, TOOL, None, .0, .012, ties=DK), s.bangle(g, 'arm', .32, CO, .014, .045), s.bangle(g, 'arm', .42, GO, .006, .05), s.hand(g, LE)) for g in G2]
def bra_l(s): s.puffs(CB_, 1.25, .05); s.hang(-1.25, 1.25, .2, .20, LE, PEAK, .06, 3, .010, .046, GO, inner=DK, tile=.36, stiff=.4); s.hang(1.3, 1.9, .2, .42, CO, 0, .08, 4, .016, .045); s.hang(-1.95, -1.4, .2, .45, WH, SWIRL, .08, 4, .016, .045, tile=.2); s.belt2(LE, .20, .07, .06); s.pack(.32, -.10, 1.7); s.wf = s.rig('hips'); [s.tubew([s.B.pt(q, s.Z(.18), .075), s.B.pt(q, s.Z(-.10), .095)], [.007, .009], KP(ME), seg=6) for q in (-.45, -.55, -.72)]
def bra_f(s): [(s.boot2(g, LE, 1.2, LE, WD, None, cap_=ME), [s.wraps(g, 'leg', 1.45, 1.8, LE, .022, 3)]) for g in G2]
outfit('smith', bra_t, bra_a, bra_l, bra_f)
def brb_t(s): s.chest(DK, .0, .6, .014); s.cuirass2(LA, emblem=False, cords=None); s.furcape(.13, 4); s.wf = s.torso(); p = s.B.pt(-.45, s.Z(.80), .085); s.crest_disc(p, .036); s.tassel(p - A([0, 0, .04]), .13, CO, .014)
def brb_a(s): [(s.fit_sleeve(g, DK, 1.2, .016, .02), s.sode2(g, sc=.9), s.limb_plate(g, 'arm', 1.0, 1.93, LA, .022, 2.6, PLATE), s.skin_arm(g, 1.2, 1.9), s.hand(g, DK)) for g in G2]
def brb_l(s): s.puffs(CB_, 1.2, .05); s.kusazuri(LA, 6, 5, .2, .36, .08, .45, off=.044); s.hang(-.5, .5, .2, .30, CO, 0, .10, 6, .018, .036); s.panel(0, .42, s.Z(.2), .36, LA, CREST, None, .066, .06, GO, 1.2, .003, .05); s.belt2(LE, .20, .07, .062); s.crest_disc(s.B.pt(0, s.Z(.20), .09), .046); s.tassel(s.B.pt(-.5, s.Z(.10), .10), .12, CO, .013); s.cloak(FU, .34, 1.5, PELT, .10, DK, None, 8, .03, .12)
outfit('warden', brb_t, brb_a, brb_l, fb)
# Nix
def nix_t(s): s.chestskin(.1); s.chest(LE, .0, .5, .012, .02, .82, pat=TOOL); [s.ribbon(P, .026, .009, LE, U, TOOL, .07) for g in G2 for P, U in (s.over(g * s.B.b['tx'][5] * .55, .78, .7, .016),)]; s.corset(DK, .18, .42, .018, LE, None); s.cowl(CO, .14, .06, .014, .034, 2.6, off=.03, low=.92); s.wf = s.chain('chest', ['cape1', 'cape2', 'cape3'], [s.B.J[f'cape{i}'] for i in (1, 2, 3, 4)]); b = s.B.pt(2.75, s.Z(.97), .06); [s.ribbon(catmull([b, b + A([g * .04, .07, -.05]), b + A([g * .10, .13, -.17]), b + A([g * .13, .15, -.36])], 14), .085, .008, CO, (0, 1, .2), 0, taper=[.6, 1, 1.05, .7]) for g in G2]
def nix_a(s): [(s.skin_arm(g, -.1, 2), s.limb_plate(g, 'arm', 1.05, 1.9, LE, .010, 3.0, TOOL, None, .0, .008), s.bangle(g, 'arm', .45, CC, .008), s.hand(g, LE)) for g in G2]
def nix_l(s): s.puffs(CB_, 1.12, .05); s.hang(-1.0, .25, .24, .34, CA, SWIRL, .10, 5, .018, .034, GO, inner=DK, tile=.26, ragged=.03, dip=.10); s.hang(.3, 1.2, .24, .50, CC, FLAME, .08, 4, .014, .036, tile=.2, ragged=.03); s.hang(2.2, 4.4, .24, .45, CA, SWIRL, .08, 5, .016, .034, tile=.26, ragged=.04); s.cords(.24, CC, .5, .009, .05, (.13, .1), CC); s.pack(-.95, .10, 1.15)
def nix_f(s): wrapfeet(s, LE, LE, 1.3, WD)
outfit('assassin', nix_t, nix_a, nix_l, nix_f)
def nib_t(s): s.chest(LE, .0, .5, .012, .02, 1.0, pat=TOOL); s.corset(DK, .18, .42, .018, LE, None); s.robe(CO, 0, .99, 0, 0, .13, 9, .022, SWIRL, .34, .032, None, z1=s.Z(.34), waist=1.2, inner=DK, ragged=.04); s.cowl(CC, .12, .06, .013, .036, 2.6, off=.04, low=.92)
def nib_l(s): s.puffs(CB_, 1.1, .055); s.hang(-1.4, 1.4, .24, .44, CA, SWIRL, .10, 8, .018, .034, tile=.22, ragged=.05); s.belt2(LE, .20, .05, .05); s.cords(.26, CO, .3, .008, .05, (.12, .1)); s.pack(1.0, .10, 1.); s.wf = s.rig('hips'); [(s.lathe([(0, -.05), (.018, -.048), (.019, .04), (.008, .048), (.007, .06), (0, .062)], 'c', KP(CO if i % 2 else WH), s.B.pt(q, s.Z(.08), .075), seg=10), s.bangle) for i, q in enumerate((-1.15, -.85, -.55, .62))]
outfit('trapper', nib_t, nix_a, nib_l, nix_f)
# Kurogane
def kur_t(s): s.chest(DK, .3, .8, .014, inner=CC); s.cuirass2(LA, pat=0, cords=CO); s.cowl(CC, .05, .02, .010, .022, 1.8, off=.03, top=1.08, low=.97)
def kur_a(s): [(s.skin_arm(g, .1, 2), s.pauldron2(g, LA, 3, 1.25), s.limb_plate(g, 'arm', 1.0, 1.95, LA, .018, 2.7), s.hand(g, DK), s.wf.__class__, setattr(s, 'wf', s.rig('chest')), s.tassel(s.B.pt(g * .72, s.Z(.80), .085), .13, CO, .013)) for g in G2]
def kur_l(s): s.puffs(CB_, 1.14, .055); s.hang(1.1, TAU - 1.1, .2, .26, CO, 0, .15, 7, .024, .034, inner=CO, ragged=.02); s.kusazuri(LA, 6, 3, .2, .27, .08, .40, pat=0, off=.044); s.panel(.14, .5, s.Z(.2), .46 * s.B.b['leg'] / .95, CC, SWIRL, .22, .058, .07, CO, 2.2, .010, .03); s.hang(-.35, -.1, .2, .42, CO, 0, .07, 2, .010, .05); s.sash(CO, .23, .13, .046, 3); s.cords(.235, CC, .15, .012, .070, (.22, .17), CC)
outfit('guard', kur_t, kur_a, kur_l, fb)
def kub_t(s): under(s, CO, .42, .60); s.robe(CA, .16, 1.02, .42, .34, .20, 9, .026, SWIRL, .40, .038, CB_, .05, inner=CO, stiff=.3); s.wf = s.torso(); Q, N = s.surf([[s.B.pt(a, s.Z(z), o) for a in np.linspace(.62, TAU - .62, 33)] for z, o in ((.98, .045), (1.04, .046), (1.12, .060), (1.20, .085))], CA, thick=.01, inner=CO); s.tubew(np.vstack([Q[:, 0][::-1], Q[-1], Q[:, -1]]) if False else Q[-1], .006, KP(GO), seg=5)
def kub_a(s): [(s.kimono_sleeve(g, CA, 1.25, .12, .03, .022, 0, .3, None, CO, 4, .012), s.pauldron2(g, LA, 2, 1.15), s.limb_plate(g, 'arm', 1.05, 1.95, LA, .014, 2.8), s.skin_arm(g, .8, 2), s.hand(g, DK), setattr(s, 'wf', s.rig('chest')), s.tassel(s.B.pt(g * .72, s.Z(.80), .095), .13, CO, .013)) for g in G2]
def kub_l(s): s.hakama2(CB_, .16, .05); s.sash(CO, .27, .14, .040, 3); s.cords(.25, CC, .2, .012, .062, (.2, .16), CC); s.pack(-1.2, .06, 1.2)
outfit('general', kub_t, kub_a, kub_l, lambda s: [(s.boot2(g, LA, 1.2, None, WD, pat=0), s.sole(g, WD, 1.06, .02, LE)) for g in G2])
# Gorath
def gor_t(s): s.pecs(); s.furcape(.15, 5, front=False, drop=.06); s.beads(46, .017, .034, .68, CC); s.cloak(FU, .30, 1.35, PELT, .16, DK, None, 7, .03, .13)
def gor_a(s): [(s.skin_arm(g, -.1, 2), s.hand(g), [s.bangle(g, 'arm', q, WD, .020, .010) for q in (1.68, 1.86)]) for g in G2]
def gor_l(s): s.puffs(DK, 1.2, .03); s.hang(0, TAU, .2, .40, CB_, 0, .11, 10, .022, .036, ragged=.07); s.hang(-.95, .95, .2, .22, CA, PEAK, .10, 5, .020, .044, inner=DK, tile=.42, ragged=.03); s.hang(-1.6, -.9, .2, .46, CC, 0, .09, 4, .016, .05, ragged=.05); s.sash(CC, .20, .17, .04, 2); s.wf = s.torso(); [s.rope([s.B.pt(a, s.Z(z) + .02 * math.sin(a + z * 9), .062) for a in np.linspace(0, TAU, 40)], .020, WD) for z in (.17, .25)]; s.cords(.2, CO, -.1, .010, .078, (.2, .16)); s.wf = s.rig('hips'); [s.rock(s.B.pt(q, s.Z(.06), .09), (.045, .04, .05), 'c', KP(ME, .9), seed=3, sub=2) for q in (.85, -1.0)]
def gor_f(s): [(s.barefoot(g), s.sole(g, WD, 1.05, .03, None), s.wf.__class__, setattr(s, 'wf', s.legw(g)), [s.rope([s.B.leg(g, t) + A([math.cos(a), math.sin(a), 0]) * (s.B.leg_r(t) + .012) for a in np.linspace(0, TAU, 22)], .013, CC) for t in (1.55, 1.66, 1.78, 1.9)]) for g in G2]; [s.skin_leg(g, 1.0, 2) for g in G2]
outfit('berserker', gor_t, gor_a, gor_l, gor_f)
def gob_t(s): s.pecs(); s.breast(LA, .030, z1=.76, gem=CO); [s.ribbon(P, .06, .012, LA, U, FILI, .06) for g in G2 for P, U in (s.over(g * s.B.b['tx'][5] * .62, .72, .7, .022),)]; s.cloak(CO, .20, 1.3, 0, .08, CO, None, 7, .03, .13); p = s.B.pt(-.55, s.Z(.80), .06); s.crest_disc(p, .05); s.rope([p, s.B.pt(-.2, s.Z(.76), .05), s.B.pt(.2, s.Z(.77), .05), s.B.pt(.55, s.Z(.80), .05)], .009, CO); [s.tassel(s.B.pt(q, s.Z(.74), .06), .13, CO, .013) for q in (-.4, .5)]
def gob_a(s): [(s.skin_arm(g, -.1, 2), s.pauldron2(g, LA, 3, 1.2, pat=FILI), s.limb_plate(g, 'arm', 1.05, 1.92, LA, .020, 2.6, bell=.02), s.hand(g)) for g in G2]
def gob_l(s): s.puffs(DK, 1.18, .05); s.kusazuri(LA, 6, 3, .2, .34, .08, .42, pat=PLATE, off=.05); s.panel(.12, .34, s.Z(.2), .42, CC, FLAME, .16, .062, .07, CO, 1.5, .006, .04); s.panel(-.15, .36, s.Z(.2), .48, LA, PEAK, None, .056, .06, GO, 1.2, .003, .04); s.sash(CC, .22, .13, .05, 2); s.cords(.22, CO, .1, .012, .075, (.24, .18)); s.cords(.25, CC, -.35, .012, .07, (.2, .15), CC)
outfit('sentinel', gob_t, gob_a, gob_l, lambda s: ([(s.limb_plate(g, 'leg', 1.08, 1.85, LA, .024, 2.4, bell=.02), s.knee(g, LA), s.skin_leg(g, 1., 2), s.barefoot(g), s.sole(g, WD, 1.05, .03, LE)) for g in G2]))
# Seraphine
def ser_t(s): s.chest(DK, .0, .6, .012); s.corset(LA, .12, .66, .020, GO, GO, FILI if False else TOOL); s.robe(CA, .60, 1.02, .34, 1.05, .10, 6, .014, 0, off=.032, stiff=.3, inner=CB_, tw=.045, trim=CA, tpat=FILI, z1=s.Z(.18), waist=.4); s.cravat(); s.wf = s.torso(); Q, _ = s.surf([[s.B.pt(a, s.Z(z), o) for a in np.linspace(.45, TAU - .45, 33)] for z, o in ((.99, .036), (1.05, .034), (1.12, .040))], LA, thick=.008, inner=LA); s.tubew(Q[-1], .005, KP(GO), seg=5)
def ser_a(s): [(s.fit_sleeve(g, CA, 1.32, .020, .030, 5, .010, GO), s.fit_sleeve_low(g) if hasattr(s, 'fit_sleeve_low') else None, s.skin_arm(g, 1.2, 2), s.wraps(g, 'arm', 1.36, 1.7, WH, .010, 4), s.limb_plate(g, 'arm', 1.62, 1.98, LA, .012, 2.9, FILI, GO, 0, .012, ties=None), s.hand(g, DK)) for g in G2]
def ser_l(s): s.tights(DK); s.hang(1.0, TAU - 1.0, .24, .10, CA, SWIRL if False else CLOUD, .26, 8, .036, .034, GO, inner=CO, tile=.44, dip=.05); s.hang(.8, 1.9, .24, .42, CA, CLOUD, .16, 4, .022, .042, GO, inner=CO, tile=.34); s.hang(-1.9, -.8, .24, .42, CA, CLOUD, .16, 4, .022, .042, GO, inner=CO, tile=.34); s.belt2(LE, .19, .042, .045); s.belt2(LE, .10, .030, .05, tilt=.02); s.garter(-1, .42, LE)
def ser_f(s): [(s.boot2(g, LA, 1.02, None, DK, GO), s.bangle(g, 'leg', 1.03, GO, .006, .03)) for g in G2]
outfit('spellblade', ser_t, ser_a, ser_l, ser_f)
def seb_t(s): s.chest(CC, .5, .64, .012); s.collar(CA, .46, .62, .036, .018, FILI); s.corset(CA, .22, .52, .022, GO, None, 0); s.crest_disc(s.B.pt(0, s.Z(.40), .045), .026); s.wf = s.torso(); Q, _ = s.surf([[s.B.pt(a, s.Z(z), o) for a in np.arange(40) / 40 * TAU] for z, o in ((1.16, .014), (1.05, .012), (.985, .02))], LA, True, thick=.006); s.tubew(np.vstack([Q[0], Q[0][:1]]), .005, KP(GO), seg=5, caps=False)
def seb_a(s): [(s.skin_arm(g, -.1, 2), s.kimono_sleeve(g, CC, 1.8, .34, .08, .020, CLOUD, .36, GO, CA, 5, .016, t0=.42), s.bangle(g, 'arm', .44, GO, .006, .03), s.hand(g)) for g in G2]
def seb_l(s): [s.skin_leg(g) for g in G2]; s.hang(.55, TAU - .1, .26, .05, CC, CLOUD, .20, 11, .030, .030, GO, inner=CA, tile=.42, dip=.02); s.hang(1.4, TAU - 1.4, .27, .02, CA, VINE, .26, 9, .034, .040, GO, inner=DK, tile=.42); s.panel(-.18, .32, s.Z(.22), .52, CA, VINE, .2, .046, .05, GO, 1.4, .006, .05); s.belt2(LE, .22, .045, .046); [s.garter(-1, q) for q in (.4,)]
def seb_f(s): [(s.skin_leg(g, 1., 2), s.barefoot(g), s.sole(g, DK, 1.03, .026, DK), [s.garter(g, q, DK) for q in (1.25, 1.45, 1.65)]) for g in G2]
outfit('priest', seb_t, seb_a, seb_l, seb_f)
# Akuma
def aku_t(s): s.pecs(); s.robe(CA, .14, 1.02, .62, .55, .24, 9, .030, SWIRL, .42, .036, GO, .03, inner=CO, stiff=.25, seed=8); s.wf = s.torso(); Q, N = s.surf([[s.B.pt(a, s.Z(z), o) for a in np.linspace(.72, TAU - .72, 33)] for z, o in ((.95, .046), (1.04, .046), (1.13, .066), (1.22, .100))], CA, thick=.012, inner=LA); s.tubew(Q[-1], .007, KP(GO), seg=5)
def aku_a(s): [(s.skin_arm(g, .2, 2), s.kimono_sleeve(g, CA, 1.05, .10, .03, .022, 0, .3, GO, CO, 4, .012), s.limb_plate(g, 'arm', 1.12, 1.95, LA, .014, 2.8, 0, GO), s.hand(g, SK)) for g in G2]; s.pauldron2(-1, LA, 3, 1.15, pat=FILI)
def aku_l(s): s.puffs(CB_, 1.24, .04); s.hang(-.9, -.1, .22, .44, CO, FLAME, .08, 4, .016, .038, GO, tile=.2); s.hang(.2, .55, .2, .34, CB_, PEAK, .06, 2, .008, .044, GO, tile=.2); s.belt2(LA, .22, .06, .05); s.crest_disc(s.B.pt(0, s.Z(.22), .072), .034); s.tassel(s.B.pt(.35, s.Z(-.02), .10), .14, CC, .013)
outfit('prince', aku_t, aku_a, aku_l, ser_f)
def akb_t(s): s.chest(LA, .3, .8, .014, inner=SK); s.breast(LA, .024, trim=GO, gem=GL, engr=False); s.wf = s.torso(); [s.shell([[s.B.pt(g * (a + .15 * t), s.Z(z - .16 * t), .040 + .010 * t) for a in np.linspace(.06, .95 - .1 * i, 9)] for t in np.linspace(0, 1, 4)], LA, 0, trim=HO, rt=.005, th=.008) for i, z in enumerate((.86, .72, .58)) for g in G2]
def akb_a(s): [(s.skin_arm(g, .2, 2), s.pauldron2(g, LA, 3, 1.3, HO, 3), s.limb_plate(g, 'arm', 1.0, 1.95, LA, .018, 2.7, 0, HO), s.spines(g, 'arm', 1.1, 1.7, 3), s.hand(g, DK)) for g in G2]
def akb_l(s): s.puffs(DK, 1.05, .02); s.hang(0, TAU, .2, .20, CO, FLAME, .17, 12, .030, .034, inner=DK, ragged=.13, tile=.4); s.hang(.8, TAU - .8, .22, .14, CB_, 0, .20, 8, .030, .042, inner=CO, ragged=.16); s.kusazuri(LA, 7, 2, .2, .20, .02, .1, HO, None, pat=0, off=.05); s.belt2(LA, .21, .05, .058)
def akb_f(s): [(s.limb_plate(g, 'leg', 1.04, 1.9, LA, .020, 2.6, 0, HO, .02, .02, ties=None), s.knee(g, LA, HO, 1.3, GL), s.spines(g, 'leg', 1.15, 1.6, 2, L=.05), s.boot2(g, LA, 1.4, pat=0, bell=0, off=.008), s.foot2(g, LA, DK, 1.08, plates=LA)) for g in G2]
outfit('infernal', akb_t, akb_a, akb_l, akb_f)
# Aurelia
def aur_t(s): s.chest(CC, .55 if nice(s) else .35, .66, .012); s.collar(GO, .5 if nice(s) else .35, .66, .018, .02); s.corset(CB_, .24, .54, .022, GO, None, 0); s.crest_disc(s.B.pt(0, s.Z(.36), .05), .030); s.wf = s.torso(); s.surf([[s.B.pt(a, s.Z(z), o) for a in np.arange(48) / 48 * TAU] for z, o in ((1.10, .014), (1.03, .02), (.95, .026), (.89, .03))], CB_, True, pat=FILI, tile=.1, thick=.007)
def aur_a(s): [(s.skin_arm(g, -.1, 2), s.kimono_sleeve(g, CC, 1.8, .32, .08, .020, CLOUD, .36, GO, CB_, 5, .016, t0=.40), s.bangle(g, 'arm', .42, GO, .006, .03), s.limb_plate(g, 'arm', 1.5, 1.95, GO, .010, 2.6, ties=None), s.hand(g)) for g in G2]
def aur_l(s): s.tights(WH) if not nice(s) else [s.skin_leg(g) for g in G2]; s.hang(.6, TAU - .6, .26, .08, CB_, VINE, .22, 9, .032, .032, GO, inner=CC, tile=.42); s.hang(-1.4, .42, .27, .22, CC, CLOUD, .14, 7, .024, .040, GO, inner=CB_, tile=.40, dip=.10); s.hang(1.0, 2.6, .27, .20, CC, CLOUD, .17, 6, .024, .042, GO, inner=CB_, tile=.40); s.panel(.05, .30, s.Z(.24), .44, CB_, CREST, None, .052, .05, GO, 1.2, .004, .08); s.belt2(GO, .24, .035, .052); [s.tassel(s.B.pt(q, s.Z(.08), .09), .10, CB_ if q > 0 else CC, .012) for q in (-.55, .5)]
def aur_f(s): [(s.limb_plate(g, 'leg', 1.1, 1.92, CC, .016, 2.7, 0, GO, .008, .014, ties=None), s.boot2(g, CC, 1.3, pat=0, bell=0, off=.008), s.foot2(g, CC, GO, 1.06, plates=CC)) for g in G2]
outfit('mage', aur_t, aur_a, aur_l, aur_f)
def aub_t(s): s.chest(DK, .0, .6, .012); s.breast(ME, .024)
def aub_a(s): [(s.fit_sleeve(g, CB_, 1.1, .014, .01), s.pauldron2(g, GO if False else ME, 3, 1.25, gem=GL), s.limb_plate(g, 'arm', .35, .85, ME, .016, 2.2, ties=None), s.limb_plate(g, 'arm', 1.02, 1.95, ME, .016, 2.8), s.hand(g, ME)) for g in G2]
def aub_l(s): s.tights(CB_, 1.3, .010); s.hang(1.2, TAU - 1.2, .22, .06, CB_, VINE, .20, 8, .034, .036, GO, inner=CC, tile=.44); s.hang(0, TAU, .24, .62, CB_, 0, .10, 12, .018, .030, GO, inner=DK); s.kusazuri(ME, 6, 2, .22, .24, .06, .30, pat=0, cords=None, off=.046); s.panel(.0, .34, s.Z(.22), .32, CC, CREST, None, .058, .05, GO, 1.1, .003, .06); s.belt2(LE, .22, .045, .060); [s.limb_plate(g, 'leg', .45, .9, ME, .014, 1.9, ties=None) for g in G2]
def aub_f(s): [(s.limb_plate(g, 'leg', 1.04, 1.9, ME, .018, 2.8, 0, GO, .012, .016, ties=None), s.knee(g, ME, GO, 1.35, GL), s.boot2(g, ME, 1.4, pat=0, bell=0, off=.008), s.foot2(g, ME, GO, 1.07, plates=ME)) for g in G2]
outfit('paladin', aub_t, aub_a, aub_l, aub_f)
# Yuki
def yuk_t(s): s.chest(CC, .62 if nice(s) else .4, .66, .012); s.collar(CC, .55 if nice(s) else .4, .66, .034, .018); s.collar(CA, .72, .60, .034, .026); s.sash(DK, .36, .24, .026, 3)
def yuk_a(s): [(s.skin_arm(g, -.1, 2), s.kimono_sleeve(g, CA, 1.86, .40, .08, .022, BLOOM, .42, CC, CC, 5, .016, t0=.40), s.bangle(g, 'arm', .42, CC, .012, .030), s.hand(g)) for g in G2]
def yuk_l(s): [s.skin_leg(g) for g in G2]; s.hang(-.25, TAU - .75, .27, .10, CC, 0, .13, 9, .024, .026, inner=CA); s.hang(.62, TAU - .95, .28, .04, CA, BLOOM, .20, 9, .032, .036, None, inner=CC, tile=.44); s.cords(.36, CO, -.15, .009, .048, (.2, .15), CC); s.pack(.75, .12, 1.25); s.gourd(-.8, .10, .7)
def yuk_f(s): [(s.skin_leg(g, 1., 1.6), s.wraps(g, 'leg', 1.45, 1.97, WH, .008, 5), s.barefoot(g, WH), s.sole(g, DK, 1.03, .034, CO)) for g in G2]
outfit('kimono', yuk_t, yuk_a, yuk_l, yuk_f)
def yub_t(s): s.chest(CC, .42, .70, .012); s.collar(CC, .42, .70, .030, .018); s.sash(DK, .36, .22, .026, 3); s.wf = s.torso(); Q, _ = s.surf([[s.B.pt(a, s.Z(z), o) for a in np.linspace(.35, TAU - .35, 33)] for z, o in ((.95, .034), (1.03, .034), (1.12, .05), (1.18, .075))], DK, thick=.010, inner=CA); s.tubew(Q[-1], .005, KP(GO), seg=5)
def yub_a(s): [(s.skin_arm(g, -.1, 2), s.fit_sleeve(g, CC, 1.2, .022, .05, 5, .012, CA), s.limb_plate(g, 'arm', 1.12, 1.95, DK, .012, 2.9, FILI, GO), s.bangle(g, 'arm', .35, DK, .012, .03), s.hand(g, DK)) for g in G2] if False else [(s.skin_arm(g, -.1, 2), s.kimono_sleeve(g, CC, 1.2, .06, .03, .024, 0, .3, None, CA, 4, .014, t0=.45), s.bangle(g, 'arm', .45, DK, .013, .024), s.limb_plate(g, 'arm', 1.1, 1.95, DK, .012, 2.9, FILI, GO), s.hand(g, DK)) for g in G2]
def yub_l(s): s.tights(DK, .5, .004); [s.skin_leg(g, .4, 2) for g in G2]; s.hang(.55, TAU - .1, .27, .24, CC, WAVE, .14, 8, .026, .030, CA, inner=CA, tile=.40, dip=.05); s.hang(1.2, TAU - 1.0, .27, .18, CA, SWIRL, .18, 7, .028, .036, None, inner=DK, tile=.36); s.hang(-.6, .0, .27, .62, CA, 0, .07, 3, .012, .04); s.cords(.30, CO, .2, .009, .048, (.18, .14)); s.gourd(-.7, .08, .9); s.garter(1, .45, DK)
def yub_f(s): [(s.limb_plate(g, 'leg', 1.12, 1.88, DK, .014, 2.8, FILI, GO, .006), s.boot2(g, DK, 1.15, pat=0, bell=.004, off=.006), s.sole(g, DK, 1.05, .032, CO)) for g in G2]
outfit('hunter', yub_t, yub_a, yub_l, yub_f)
# Ryujin
def ryu_t(s): s.pecs(); s.robe(CC, .40, 1.0, .75, .95, .13, 7, .022, WAVE, .4, .030, CA, .04, inner=CA, seed=6, stiff=.3); s.wf = s.torso(); s.beads(64, .010, .024, .66, CO)
def ryu_a(s): s.kimono_sleeve(1, CC, 1.6, .26, .06, .020, WAVE, .34, None, CA, 5, .014); s.skin_arm(1, .9, 2); s.skin_arm(-1, -.1, 2); s.shell([[s.B.arm(-1, u) + (A([0, -1., 0]) * math.cos(a) + np.cross(ADIR * A([-1, 1, 1]), A([0, -1., 0])) * math.sin(a)) * (s.B.arm_r(u) + .005) for a in np.linspace(.2, TAU - .9, 25)] for u in np.linspace(-.05, 1.0, 12)], SC, SCALE, .10, None, th=.003); [(s.hand(g), s.limb_plate(g, 'arm', 1.5, 1.95, LE, .010, 3., TOOL, GO, 0, .006, ties=None)) for g in G2]
def ryu_l(s): s.hakama2(CA, .10, .10, WAVE, .44, 8); s.hang(1.4, 3.0, .24, .22, CC, 0, .12, 5, .022, .036, inner=CA); s.sash(CO, .26, .17, .038, 3); s.cords(.26, CC, .1, .014, .060, (.26, .2), CC); s.gourd(-.8, .06, 1.); s.gourd(-1.15, .10, .8, SC)
def ryu_f(s): [(s.barefoot(g), s.skin_leg(g, 1.2, 2), s.sole(g, DK, 1.04, .024, CA), [s.garter(g, q, CA) for q in (1.7, 1.85)]) for g in G2]
outfit('monk', ryu_t, ryu_a, ryu_l, ryu_f)
def ryb_t(s): s.pecs(); s.chest(CB_, .55, .52, .016); s.collar(CB_, .5, .52, .036, .024, FILI); s.furcape(.15, 4); s.cloak(CA, .16, 1.4, WAVE, .06, CB_, None, 8, .032, .16)
def ryb_a(s): [(s.fit_sleeve(g, CB_, 1.15, .016, .02), s.skin_arm(g, 1., 2), s.sode2(g, sc=1.05), s.limb_plate(g, 'arm', 1.0, 1.94, LA, .018, 2.7), s.hand(g, DK)) for g in G2]
def ryb_l(s): s.hakama2(DK, .28, .03); s.hang(.3, TAU - .3, .2, .30, CA, WAVE, .14, 9, .026, .034, GO, inner=DK, tile=.44); s.kusazuri(LA, 6, 4, .2, .34, .10, .62, off=.05); s.panel(0, .4, s.Z(.2), .5, CC, WAVE, .24, .05, .07, GO, 1.6, .008, .04); s.sash(CC, .23, .12, .046, 2); s.cords(.23, CC, .3, .013, .066, (.24, .18), CC); s.crest_disc(s.B.pt(0, s.Z(.23), .085), .046)
outfit('knight', ryb_t, ryb_a, ryb_l, fb)
# Kael
def kae_t(s): under(s, CC, .4, .58); s.robe(CB_, .30, 1.0, .46, .50, .12, 8, .020, SWIRL, .34, .032, CB_, .04, inner=DK, ragged=.08); s.cowl(CA, .20, .16, .018, .06, 2.4, off=.044, low=.80); s.cloak(CA, .20, 1.65, 0, .20, DK, None, 8, .034, .15); s.crest_disc(s.B.pt(.1, s.Z(.80), .115), .024)
def kae_a(s): [(s.skin_arm(g, .8, 2), s.kimono_sleeve(g, CA, 1.35, .16, .045, .022, 0, .3, None, DK, 5, .014, ragged=.03), s.wraps(g, 'arm', 1.1, 1.95, WH, .007, 8), s.hand(g)) for g in G2]
def kae_l(s): s.hakama2(DK, .30, .05); s.hang(0, TAU, .24, .24, DK, SWIRL, .13, 11, .024, .03, ragged=.10, tile=.4); s.hang(-1.1, -.3, .24, .26, CB_, 0, .11, 4, .018, .04, ragged=.08); s.sash(CB_, .25, .15, .036, 3); s.belt2(LE, .22, .034, .054); s.pack(-1.0, .10, 1.1); s.talisman(-.35, .12, .16); s.talisman(.55, .10, .12); s.scabbard()
def kae_f(s): wrapfeet(s, WH, DK, 1.3, DK)
outfit('necromancer', kae_t, kae_a, kae_l, kae_f)
def kab_t(s): s.chest(DK, .3, .8, .014, inner=DK); s.cuirass2(LA, emblem=False, cords=None); s.cowl(CB_, .06, .05, .012, .022, 2., off=.03, low=.95); s.talisman(-.3, .80, .13, .08)
def kab_a(s): [(s.fit_sleeve(g, DK, 1.2, .016, .02), s.sode2(g), s.kimono_sleeve(g, CB_, 1.2, .22, .05, .026, 0, .3, None, DK, 5, .016, ragged=.06, t0=.3), s.limb_plate(g, 'arm', 1.0, 1.94, LA, .018, 2.7), s.skin_arm(g, 1., 2), s.hand(g, DK)) for g in G2]
def kab_l(s): s.puffs(DK, 1.12, .03); s.hang(0, TAU, .22, .20, CB_, SWIRL, .16, 12, .028, .034, ragged=.15, tile=.4); s.hang(.9, TAU - .9, .22, .12, CA, 0, .22, 8, .032, .044, ragged=.18); s.kusazuri(LA, 6, 3, .2, .28, .1, .40, off=.05); s.sash(CC, .22, .10, .052, 2); s.cords(.215, CC, -.2, .013, .072, (.22, .16), CC); [s.talisman(q, .10, .17, .10) for q in (.12, .5, -.7)]
outfit('hollow', kab_t, kab_a, kab_l, fb)
# everyday folk
def vil_t(s): under(s, CC, .42, .60); s.robe(CA, .58, 1.0, .40, .30, .06, 7, .014, 0, off=.030, inner=CB_, stiff=.3, trim=CB_, tw=.04)
outfit('villager', vil_t, lambda s: [(s.kimono_sleeve(g, CA, 1.45, .12, .035, .018, 0, .3, None, CB_, 5, .012), s.skin_arm(g, .9, 2), s.hand(g)) for g in G2], lambda s: (s.puffs(CB_, 1.25, .03), s.sash(CB_, .26, .15, .040, 2), s.cords(.26, CO, .2, .007, .055, (.12, .1))), wrapfeet)
def nob_t(s): under(s, CC, .42, .60); s.robe(CB_, .10, 1.0, .40, .22, .12, 8, .018, BLOOM, .4, .028, CO, .036, inner=DK, tpat=FILI); s.robe(CA, .06, 1.01, .62, .72, .20, 9, .024, CLOUD, .44, .042, GO, .03, inner=CB_, seed=7)
outfit('noble', nob_t, lambda s: [(s.kimono_sleeve(g, CA, 1.86, .34, .08, .022, CLOUD, .40, GO, CB_, 5, .015), s.skin_arm(g, 1.2, 2), s.hand(g)) for g in G2], lambda s: (s.tights(DK), s.sash(CC, .32, .22, .044, 3), s.cords(.32, GO, .1, .008, .060, (.2, .15))), yuk_f)
def sov_t(s): s.chest(DK, .3, .7, .014, inner=DK); s.breast(LA, .026, trim=GO, gem=GL, pat=0); s.furcape(.13, 4, front=False); s.cloak(CA, .0, 1.5, CLOUD, .10, CB_, GO, 9, .036, .24, tile=.5)
def sov_a(s): [(s.fit_sleeve(g, DK, 1.2, .016, .02), s.pauldron2(g, LA, 4, 1.5, GO, 3, gem=GL), s.limb_plate(g, 'arm', 1.0, 1.95, LA, .022, 2.8), s.spines(g, 'arm', 1.1, 1.7, 3, GO), s.skin_arm(g, 1., 2), s.hand(g, DK)) for g in G2]
def sov_l(s): s.puffs(DK, 1.1, .03); s.hang(0, TAU, .22, .04, CB_, CLOUD, .22, 12, .032, .034, GO, inner=DK, tile=.46); s.hang(.7, TAU - .7, .24, .02, CA, FLAME, .27, 9, .034, .044, GO, inner=CB_, tile=.46); s.kusazuri(LA, 7, 5, .2, .42, .08, .30, off=.052); s.panel(0, .5, s.Z(.2), .62, CB_, CREST, None, .066, .10, GO, 1.2, .003, .08); s.belt2(GO, .22, .05, .07); s.crest_disc(s.B.pt(0, s.Z(.22), .098), .05)
outfit('sovereign', sov_t, sov_a, sov_l, akb_f)
# the Fallen Shogun: lamellar lord under a torn mantle
def sho_t(s): s.chest(DK, .3, .8, .014, inner=DK); s.cuirass2(LA, pat=PLATE, cords=CO); s.furcape(.17, 5, front=False, drop=.07); s.cloak(CA, .04, 1.55, SWIRL, .22, CB_, None, 10, .036, .22, tile=.5); s.cords(.42, CC, .5, .012, .06, (.2, .14), CC)
def sho_a(s): [(s.fit_sleeve(g, DK, 1.2, .016, .02), s.sode2(g, sc=1.2), s.pauldron2(g, LA, 4, 1.55, GO, 3), s.limb_plate(g, 'arm', 1.0, 1.95, LA, .022, 2.8, PLATE), s.spines(g, 'arm', 1.1, 1.7, 3, LA), s.skin_arm(g, 1., 2), s.hand(g, DK)) for g in G2]
def sho_l(s): s.puffs(DK, 1.14, .04); s.hang(0, TAU, .22, .10, CB_, SWIRL, .20, 13, .030, .034, inner=DK, ragged=.20, tile=.46); s.hang(.9, TAU - .9, .24, .04, CA, 0, .26, 10, .034, .044, inner=CB_, ragged=.24, seed=5); s.kusazuri(LA, 7, 5, .2, .40, .10, .52, pat=PLATE, off=.052); s.sash(CO, .23, .13, .050, 3); s.cords(.235, CC, .15, .013, .074, (.24, .19), CC); s.crest_disc(s.B.pt(0, s.Z(.22), .098), .045)
outfit('shogun', sho_t, sho_a, sho_l, fb)
outfit('fort', lambda s: (s.chest(DK, .0, .6, .012), s.breast(ME, .028), s.cloak(CO, .14, 1.4, CLOUD, .12, DK, None, 8, .032, .16)), lambda s: [(s.fit_sleeve(g, DK, 1.1, .014, .014), s.pauldron2(g, ME, 4, 1.45, gem=CO, pat=FILI), s.limb_plate(g, 'arm', 1.0, 1.95, ME, .020, 2.8), s.skin_arm(g, 1., 2), s.hand(g, ME)) for g in G2], lambda s: (s.puffs(DK, 1.1, .02), s.kusazuri(ME, 6, 4, .2, .36, .06, .30, pat=SCALE, off=.05), s.panel(0, .42, s.Z(.2), .54, CO, BLOOM, .26, .06, .08, GO, 1.4, .006, .04), s.belt2(LE, .21, .05, .062), s.cords(.21, CO, 0, .012, .08, (.2, .16))), aub_f)
del SETS['ren_a']['t']; SETS['ren_a']['t'] = ta
ONLY = dict(sovereign=['masc'], trapper=['small'], prince=['masc'], infernal=['masc'], knight=['masc'], hollow=None, shogun=['masc', 'brute'])
HAIRS = dict(ren=h_ren, ponytail=h_tailed, sylvara=h_sylvara, long=h_sylvara, seraphine=h_seraphine, aurelia=h_aurelia, hime=h_yuki, swept=h_swept, ryujin=h_ryujin, short=h_short, kael=h_kael, topknot=h_topknot, spiky=h_nix, wild=h_gorath, bob=h_bob, twin=h_twin, buns=h_buns, braids=h_braids)
HATS = ['leaves', 'rose', 'plume', 'flower', 'moon', 'goggles', 'foxmask', 'mouthwrap', 'ribbon', 'rays', 'brokenhalo', 'earrings', 'hood2', 'kabuto2', 'kabuto3', 'horncrest']
def allparts(b):
    P = heads(); P['head'] = lambda s: s.head()
    for k in ('human', 'elf', 'short', 'goblin'): P['ears_' + k] = lambda s, k=k: s.ears(k)
    P['ears_fox'] = foxears2; P['wings_feather'] = lambda s: wings2(s)
    for k, f in HAIRS.items(): P['hair_' + k] = f
    P['beard_braid'] = P['beard_full'] = b_bram; P['beard_short'] = b_short; P['beard_goatee'] = b_goatee
    for k in ('oni', 'big', 'demon', 'dragon', 'antler', 'single'): P['horns_' + k] = lambda s, k=k: horns2(s, k)
    for n in (1, 3, 5, 9): P[f'tail_fox{n}'] = lambda s, n=n: foxtail2(s, n)
    for k in HATS: P['hat_' + k] = orn(k)
    P['hat_kabuto'] = orn('kabuto2'); P['hat_hood'] = orn('hood2'); P['hat_halo'] = orn('rays')
    for k, d in SETS.items():
        o = ONLY.get(k)
        if o and b not in o: continue
        for sl, f in d.items(): P[f'out_{k}_{sl}'] = f
    for k in ('beast', 'golem', 'f_molten', 'f_titan', 'f_runes', 'f_blood'): P['out_' + k] = OUT[k]
    if b == 'brute': import bosses; P['out_rootbound'] = bosses.o_warden; P['out_behemoth'] = bosses.o_behemoth
    P['out_pack'] = x_pack; return P
if __name__ == '__main__':
    import time
    a = sys.argv[sys.argv.index('--') + 1:]; names = [x for x in a if x in BUILDS] or list(BUILDS); only = [x[1:] for x in a if x.startswith('=')]
    for b in names:
        reset(); t0 = time.time(); B = Body(b); arm = armature(B); obs = []; big_ = []
        for k, f in allparts(b).items():
            if only and not any(o in k for o in only) and k != 'head': continue
            c = C(B, len(k)); f(c); c.bake(ao=.62, dist=.2, rays=14, ground=False); o = skinned(c, k, arm); obs.append(o); big_.append((len(o.data.polygons), k))
        export(obs, 'Char/char_' + b, arm)
        if not only: save_blend('char_' + b)
        print(f'EB champs {b} {time.time() - t0:.0f}s parts {len(obs)} heaviest', sorted(big_)[-6:])
