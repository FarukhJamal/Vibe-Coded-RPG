"""Two guardians with bodies of their own, on the brute skeleton: the Rootbound Warden and the Ironbound Behemoth."""
from champs import *
def along(s, g, limb, t0, t1):
    f = s.B.arm if limb == 'arm' else s.B.leg; a, b = f(g, t0), f(g, t1); return a, b, frame(b - a), np.linalg.norm(b - a)
def bundle(s, A_, B_, r0, r1, n, th, slot, seed, twist=1.6, bulge=.0, m=16, pat=TWIST, over=.0):
    """a rope of roots between two points"""
    F = frame(B_ - A_); L = np.linalg.norm(B_ - A_); rr = np.random.default_rng(seed)
    for i in range(n):
        a0 = i / n * TAU + rr.uniform(-.2, .2); P = []; R = []; tw = twist * (1 if i % 3 else -.7); k = rr.uniform(.8, 1.25)
        for t in np.linspace(-over, 1 + over, m):
            a = a0 + tw * t + .16 * math.sin(t * 9 + i); r = (r0 + (r1 - r0) * t + bulge * math.sin(max(0, min(1, t)) * math.pi)) * (1 + .1 * math.sin(t * 7 + i * 2)); P.append(A_ + F @ A([math.cos(a) * r, math.sin(a) * r, t * L])); R.append(th * k * (1 + .22 * math.sin(t * 11 + i * 1.7)) * (1 - .35 * max(0, t - .8) / .2))
        s.tubew(P, R, KP(slot if i % 4 else WD, .82 + .3 * rr.random(), 0, pat), seg=7)
def tufts(s, c, n, r, L, slot, seed, up=A([0, 0, 1.]), droop=.6):
    rr = np.random.default_rng(seed)
    for i in range(n):
        a = i / n * TAU + rr.uniform(-.3, .3); e = rr.uniform(.2, 1.1); d = nrm(A([math.cos(a) * math.sin(e), math.sin(a) * math.sin(e), math.cos(e)])); p = c + d * r * .8; l = L * rr.uniform(.7, 1.3)
        s.lock([p, p + d * l * .55, p + d * l * .95 + A([0, 0, -l * droop])], r * .3, .3, slot, slot if i % 3 else CC, up=tuple(up))
def o_warden(s):
    B = s.B; J = B.J; ch, sp, hp = s.rig('chest'), s.rig('spine'), s.rig('hips'); torso = s.torso(); rr = np.random.default_rng(7)
    s.wf = torso; s.lathe([(.0, 0), (.20, .02), (.20, .3), (.26, .55), (.25, .72), (.1, .82)], 'c', K(DK), A([0, .02, s.Z(-.05)]), seg=14, sharp=False)
    for i in range(17):                                                     # the trunk
        a0 = i / 17 * TAU; P = []; R = []; tw = 1.1 * (1 if i % 2 else -.8); k = rr.uniform(.85, 1.3)
        for t in np.linspace(0, 1, 20):
            a = a0 + tw * (t - .5) + .1 * math.sin(t * 8 + i); w = .17 + .16 * math.sin(min(1, t * 1.15) * math.pi * .62) ** 1.6 + (.02 if i % 3 else .05); front = max(0, math.cos(a)); hole = math.exp(-((t - .68) / .15) ** 2) * front ** 4
            P.append(A([math.sin(a) * w * 1.28 + (math.copysign(.10, math.sin(a)) * hole), -math.cos(a) * w * .98 + .03 + .05 * hole, s.Z(-.16 + 1.12 * t)])); R.append(.042 * k * (1 + .2 * math.sin(t * 10 + i)) * (.75 + .45 * math.sin(t * math.pi)))
        s.tubew(P, R, KP(LA if i % 4 else WD, .8 + .3 * rr.random(), 0, TWIST), seg=8)
    s.wf = ch; c = A([0, -.27, s.Z(.6)]); s.lathe([(0, -.11), (.055, -.03), (.066, .03), (0, .12)], 'c', K(GL), c, seg=6); [s.lathe([(0, -.05), (.024, 0), (0, .06)], 'c', K(GL2), c + A([x, .02, z]), seg=5, R=roty(q)) for x, z, q in ((.09, .05, .5), (-.085, -.03, -.4), (.06, -.1, .8), (-.07, .1, -.7))]
    [s.tubew([c + A([math.cos(a) * .15, .02, math.sin(a) * .17]) for a in np.linspace(q, q + 2.6, 12)], np.linspace(.03, .012, 12), KP(WD, 1.05, 0, TWIST), seg=6) for q in (.2, 2.3, 4.4)]
    s.wf = torso; s.rope([A([math.sin(a) * .43, -math.cos(a) * .37 + .03, s.Z(.24) + .05 * math.sin(a)]) for a in np.linspace(0, TAU, 40)], .034, WH, 1.4, 2)          # someone once tied a blessing round it
    for a in (-.9, -.35, .35, .95, 2.2, -2.2):
        p = A([math.sin(a) * .47, -math.cos(a) * .41 + .03, s.Z(.24) + .05 * math.sin(a) - .03]); f = rotz(a)
        for j in range(3): s.box(p + f @ A([.018 * (j % 2), -.006 * j, -.045 - .062 * j]), (.052, .006, .066), 'c', K(WH, 1 - .06 * j), R=f, bev=.002)
    for g, sd in ((1, 'L'), (-1, 'R')):
        a, b, F, L = along(s, g, 'arm', .0, 1.); s.wf = s.rig('upperarm.' + sd); bundle(s, a - (b - a) * .1, b, .075, .06, 8, .05, LA, 11 + g, 1.5, .03)
        c = a + A([g * .02, .02, .06]); s.rock(c, (.2, .2, .17), 'c', KP(WD, .8, 0, TWIST), seed=5 + g, sub=2, cut=6, rough=.1); s.rock(c + A([g * .01, .01, .07]), (.215, .215, .12), 'c', K(CB_), seed=15 + g, sub=3, cut=4, rough=.16); tufts(s, c + A([0, 0, .07]), 16, .16, .17, CB_, 21 + g)
        if g > 0:
            for x, y, h, q in ((.08, .02, .2, .3), (-.04, .08, .28, -.1), (.0, -.09, .15, .1)): R = roty(q) @ rotx(-.2); s.lathe([(.05, 0), (.043, h), (.036, h + .006), (0, h + .006)], 'c', KP(LA, 1, 0, TWIST), c + A([x, y, .08]), seg=9, R=R); s.lathe([(.034, 0), (0, .004)], 'c', K(HO), c + A([x, y, .08]) + R @ A([0, 0, h + .007]), seg=9, R=R)
        else:
            for x, y, z in ((.05, .03, .15), (-.06, -.03, .13), (.12, -.05, .08), (-.01, .1, .12)): s.lathe([(.012, 0), (.012, .05)], 'c', K(WH), c + A([x, y, z]), seg=6); s.lathe([(.05, .045), (.036, .075), (0, .09)], 'c', K(GL2), c + A([x, y, z]), seg=8, sharp=False)
        a, b, F, L = along(s, g, 'arm', 1.0, 1.95); s.wf = s.rig('forearm.' + sd); bundle(s, a, b, .065, .115, 10, .054, LA, 31 + g, 1.9, .035, over=.04); m = (a + b) / 2; s.rock(m + F @ A([0, .0, .02]), (.10, .10, .14), 'c', K(DK), seed=3, sub=2); tufts(s, a, 7, .09, .1, CB_, 41 + g)
        s.wf = s.rig('hand.' + sd); h = B.arm(g, 2.); d = nrm(b - a); s.rock(h + d * .07, (.12, .11, .12), 'c', KP(WD, .85, 0, TWIST), seed=8 + g, sub=2, cut=6)
        for q in range(4): e = F @ A([math.cos(q * 1.35 - .6) * .075, math.sin(q * 1.35 - .6) * .075, 0]); s.tubew([h + d * .08 + e, h + d * .2 + e * 1.7, h + d * .3 + e * 1.35, h + d * .36 + e * .5], [.044, .038, .028, .008], KP(LA, .95, 0, TWIST), seg=7)
        a, b, F, L = along(s, g, 'leg', .02, 1.); s.wf = s.rig('thigh.' + sd); bundle(s, a, b, .10, .08, 9, .056, LA, 51 + g, 1.4, .03, over=.06)
        a, b, F, L = along(s, g, 'leg', 1., 1.95); s.wf = s.rig('shin.' + sd); bundle(s, a, b, .078, .10, 9, .054, LA, 61 + g, 1.5, .03, over=.05); s.rock(a + A([0, -.09, 0]), (.09, .07, .1), 'c', K(CB_), seed=9 + g, sub=2, cut=5, rough=.12)
        s.wf = s.rig('foot.' + sd); f = J['foot.' + sd]
        for q in range(8): z = q / 8 * TAU; d = A([math.cos(z), math.sin(z) * 1.1, 0]); s.tubew([f + A([0, -.02, .05]) + d * .05, f * A([1, 1, 0]) + d * .15 + A([0, -.03, .06]), f * A([1, 1, 0]) + d * .25 + A([0, -.03, .024]), f * A([1, 1, 0]) + d * .33 + A([0, -.03, .004])], [.055, .046, .03, .008], KP(LA if q % 3 else WD, .9, 0, TWIST), seg=7)
    s.wf = s.rig('head'); h = J['head'] + A([0, -.10, .06])                    # a mask somebody carved with great care
    rows = []
    for z, w, y, dp in ((.21, .035, .02, .05), (.17, .105, -.005, .08), (.11, .13, -.03, .09), (.05, .118, -.055, .09), (-.01, .085, -.085, .08), (-.07, .06, -.115, .07), (-.13, .046, -.13, .055), (-.165, .02, -.12, .03)): rows.append([h + A([math.sin(q) * w, y - math.cos(q) * dp, z]) for q in np.linspace(-1.75, 1.75, 17)])
    s.shell(rows, WH, 0, .2, WD, .010, .012); [s.tubew([h + A([x * .028, -.10 - .05 * t, .16 - .22 * t]) for t in np.linspace(0, 1, 6)], .006, K(CC), seg=5) for x in (-1, 1)]
    for g in (-1, 1): s.lathe([(0, 0), (.034, .006), (.03, .014), (0, .02)], 'c', K(DK), h + A([g * .062, -.118, .055]), seg=10, R=rotx(math.pi / 2) @ roty(g * .35)); s.lathe([(0, 0), (.021, .008), (0, .026)], 'c', K(GL), h + A([g * .062, -.128, .055]), seg=8, R=rotx(math.pi / 2)); s.tubew([h + A([g * .02, -.135, .105]), h + A([g * .07, -.12, .125]), h + A([g * .115, -.07, .112])], [.012, .014, .005], KP(WD, 1.1), seg=6)
    s.rock(J['head'] + A([0, .03, .07]), (.12, .13, .15), 'c', KP(LA, .8, 0, TWIST), seed=2, sub=2); tufts(s, J['head'] + A([0, .05, .12]), 18, .13, .16, CB_, 71, droop=1.2)
    for g in (-1, 1):                                                       # antlers that are still growing
        P = [h + A([g * x, y, z]) for x, y, z in ((.06, .08, .17), (.17, .11, .28), (.27, .10, .42), (.29, .05, .58), (.24, .0, .72))]; s.tubew(catmull(A(P), 14), np.linspace(.034, .010, 14), KP(HO, 1, 0, TWIST), seg=7)
        for b, e, w in ((1, (.20, .02, .10), .02), (2, (.17, .06, .12), .018), (2, (-.02, -.14, .13), .016), (3, (.13, .06, .11), .014), (3, (-.08, .08, .13), .012)): p = P[b]; q = A(e) * A([g, 1, 1]); s.tubew([p, p + q * .55 + A([0, 0, .0]), p + q + A([0, 0, .05])], [w, w * .75, .004], KP(HO, 1.05, 0, TWIST), seg=6); tufts(s, p + q + A([0, 0, .04]), 5, .035, .055, CC if b % 2 else CB_, 81 + b)
    s.wf = s.chain('chest', ['cape1', 'cape2', 'cape3'], [J[f'cape{i}'] for i in (1, 2, 3, 4)])             # hanging moss
    for i in range(22): x = -.42 + .84 * i / 21; L = rr.uniform(.5, .95); y = .30 - .22 * abs(x) ** 1.5; z = s.Z(.98) - .25 * x * x; s.lock([A([x, y - .06, z + .03]), A([x * 1.05, y + .06, z - L * .3]), A([x * 1.1, y + .09, z - L * .7]), A([x * 1.1 + rr.uniform(-.03, .03), y + .06, z - L])], rr.uniform(.024, .045), .35, CB_, CC if i % 3 == 0 else CB_, up=(0, 1, 0))
def rivets(s, P, n, r=.012, slot=GO):
    P = A(P); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; [s.rock([np.interp(x, d, P[:, c]) for c in range(3)], (r, r, r), 'c', K(slot), seed=1, sub=1, cut=0, rough=0) for x in np.linspace(0, d[-1], n, endpoint=False)]
def drum(s, c, F, prof, slot, bands=(), seg=18, pat=WEAR, riv=10):
    s.lathe(prof, 'c', KP(slot, 1, 0, pat), c, seg=seg, R=F, sharp=True)
    for r, z in bands: s.lathe([(r - .004, z - .022), (r + .014, z - .022), (r + .014, z + .022), (r - .004, z + .022)], 'c', KP(LA, 1, 0, WEAR), c, seg=seg, R=F); rivets(s, [c + F @ A([math.cos(a) * (r + .016), math.sin(a) * (r + .016), z]) for a in np.linspace(0, TAU, 40)], riv, .0095)
def piston(s, a, b, r=.03):
    F = frame(b - a); L = np.linalg.norm(b - a); s.lathe([(0, 0), (r, 0), (r, L * .55), (r * 1.25, L * .55), (r * 1.25, L * .62), (r * .55, L * .62), (r * .55, L), (0, L)], 'c', K(ME, 1.1), a, seg=10, R=F); [s.lathe([(0, -.03), (r * 1.5, -.02), (r * 1.5, .02), (0, .03)], 'c', K(LA), p, seg=8, R=roty(math.pi / 2)) for p in (a, b)]
def o_behemoth(s):
    B = s.B; J = B.J; torso = s.torso(); ch = s.rig('chest'); UP = np.eye(3); LY = lambda g: roty(g * math.pi / 2)
    s.wf = ch; o = A([0, .05, s.Z(.24)]); H = s.Z(1.0) - s.Z(.24); prof = [(.27, 0), (.36, .05), (.425, .16), (.43, H * .62), (.38, H * .86), (.26, H * 1.02), (.16, H * 1.06), (0, H * 1.06)]; drum(s, o, UP, prof, ME, ((.425, .17), (.43, H * .6), (.375, H * .87)), 22, WEAR, 18)
    f = o + A([0, -.415, H * .37]); FR = rotx(math.pi / 2)                   # the furnace door
    s.lathe([(0, .0), (.155, .0)], 'c', K(GL), f + A([0, .02, 0]), seg=20, R=FR); s.lathe([(.15, -.03), (.205, -.03), (.205, .045), (.165, .06), (.15, .03)], 'c', KP(LA, 1, 0, WEAR), f, seg=20, R=FR); rivets(s, [f + A([math.cos(a) * .185, -.058, math.sin(a) * .185]) for a in np.linspace(0, TAU, 40)], 12, .012)
    [s.box(f + A([x, -.03, 0]), (.022, .03, 2 * math.sqrt(max(.001, .15 ** 2 - x * x))), 'c', K(LA, .9), bev=.006) for x in (-.10, -.05, 0, .05, .10)]; s.box(f + A([0, -.045, 0]), (.31, .02, .028), 'c', K(LA), bev=.006); s.box(f + A([.215, -.04, 0]), (.05, .05, .1), 'c', K(GO), bev=.01)
    for i, (x, z, w) in enumerate(((-.27, .56, .11), (.27, .56, .11))): p = o + A([x, -.31, H * z]); s.lathe([(0, .012), (.05, .012), (.05, 0), (.064, 0), (.064, .03), (.05, .03)], 'c', K(GO), p, seg=14, R=FR); s.lathe([(0, .016), (.046, .016)], 'c', K(WH), p, seg=12, R=FR); s.tubew([p + A([0, -.018, 0]), p + A([.02 * (1 if i else -1), -.018, .034])], .004, K(CO), seg=4)
    s.box(o + A([0, -.40, H * .70]), (.2, .02, .075), 'c', K(GO), R=rotx(-.18), bev=.006); [s.box(o + A([x, -.412, H * .70]), (.012, .012, .05), 'c', K(DK), R=rotx(-.18), bev=.002) for x in (-.03, .0, .03)]
    for g in (-1, 1):                                                       # chimneys and pipes
        c = o + A([g * .2, .30, H * .62]); R = rotx(-.22) @ roty(g * .10); s.lathe([(.085, 0), (.08, .5), (.10, .5), (.10, .58), (.07, .58), (.07, .5)], 'c', KP(LA, 1, 0, WEAR), c, seg=14, R=R); s.lathe([(0, .53), (.07, .53)], 'c', K(GL), c, seg=12, R=R); [s.lathe([(.082, z), (.095, z), (.095, z + .03), (.082, z + .03)], 'c', K(GO), c, seg=14, R=R) for z in (.08, .3)]
        s.tubew(catmull(A([o + A([g * .30, -.26, H * .22]), o + A([g * .40, -.26, H * .36]), o + A([g * .41, -.18, H * .66]), o + A([g * .30, .06, H * .95])]), 14), .026, K(GO, .9), seg=8)
    s.box(o + A([0, .40, H * .4]), (.34, .14, .42), 'c', KP(LA, 1, 0, WEAR), bev=.03); [s.box(o + A([0, .475, H * .4 + z]), (.26, .012, .03), 'c', K(GL2), bev=.004) for z in (-.12, -.05, .02, .09)]
    s.wf = s.rig('spine'); [s.lathe([(.215 - .012 * abs(i - 1), 0), (.245 - .012 * abs(i - 1), .03), (.215 - .012 * abs(i - 1), .06)], 'c', K(DK, 1.15), A([0, .03, s.Z(.03) + i * .062]), seg=18) for i in range(4)]
    s.wf = s.rig('hips'); c = A([0, .02, s.Z(-.02)]); s.lathe([(.2, -.17), (.29, -.13), (.31, .0), (.24, .05)], 'c', KP(ME, .9, 0, WEAR), c, seg=8, phase=.39); [s.box(c + A([math.sin(a) * .30, -math.cos(a) * .30, -.10]), (.17, .035, .26), 'c', KP(LA, 1, 0, WEAR), R=rotz(a) @ rotx(.16), bev=.014) for a in (0, .95, -.95, math.pi, 2.2, -2.2)]; rivets(s, [c + A([math.sin(a) * .325, -math.cos(a) * .325, .0]) for a in np.linspace(0, TAU, 40)], 14, .013)
    for g, sd in ((1, 'L'), (-1, 'R')):
        a, b, F, L = along(s, g, 'arm', 0., 1.); s.wf = s.rig('upperarm.' + sd); sh = a + A([g * .03, .02, .03]); S_ = frame(nrm(A([g * .75, 0, .75])))
        s.lathe([(.245, -.10), (.265, -.09), (.265, -.05), (.25, .02), (.2, .12), (.11, .18), (0, .20)], 'c', KP(ME, 1, 0, WEAR), sh, seg=20, R=S_, sharp=False); s.lathe([(.245, -.10), (.285, -.10), (.285, -.045), (.255, -.045)], 'c', KP(LA, 1, 0, WEAR), sh, seg=20, R=S_); rivets(s, [sh + S_ @ A([math.cos(q) * .288, math.sin(q) * .288, -.07]) for q in np.linspace(0, TAU, 50)], 16, .012); s.lathe([(.05, .185), (.045, .23), (0, .24)], 'c', K(GO), sh, seg=8, R=S_)
        s.tubew([a, b], .075, K(DK, 1.2), seg=12); [s.lathe([(.078, z * L), (.092, z * L + .015), (.078, z * L + .03)], 'c', K(LA), a, seg=12, R=F) for z in (.45, .6, .75)]; piston(s, a + F @ A([0, .12, L * .2]), b + F @ A([0, .10, .02]))
        s.lathe([(0, -.13), (.085, -.13), (.10, -.10), (.10, .10), (.085, .13), (0, .13)], 'c', K(LA), b, seg=14, R=LY(1)); s.lathe([(0, .132), (.055, .132)], 'c', K(GL), b, seg=12, R=LY(1)); s.lathe([(0, .132), (.055, .132)], 'c', K(GL), b, seg=12, R=LY(-1))
        a, b, F, L = along(s, g, 'arm', 1.08, 1.98); s.wf = s.rig('forearm.' + sd); drum(s, a, F, [(0, 0), (.10, 0), (.15, .05), (.185, L * .55), (.195, L * .95), (.16, L), (0, L)], ME, ((.165, L * .28), (.193, L * .82)), 18, WEAR, 12); [s.box(a + F @ (rotz(q) @ A([.182, 0, L * .55])), (.02, .05, .11), 'c', K(GL), R=F @ rotz(q), bev=.004) for q in np.arange(6) / 6 * TAU]
        s.wf = s.rig('hand.' + sd); h = B.arm(g, 2.); d = nrm(b - a); s.lathe([(0, .02), (.12, .02), (.14, .06), (.14, .13), (.10, .16), (0, .16)], 'c', KP(LA, 1, 0, WEAR), h, seg=8, R=F)
        for q in range(4):
            e = F @ (rotz(q * 1.18 - 1.78) @ A([.105, 0, 0])); R2 = F @ rotz(q * 1.18 - 1.78); s.box(h + e + d * .20, (.05, .07, .13), 'c', KP(ME, 1, 0, WEAR), R=R2, bev=.012); s.box(h + e * .8 + d * .30, (.045, .06, .10), 'c', KP(LA, 1, 0, WEAR), R=R2 @ roty(-.5), bev=.012, taper=.7)
        a, b, F, L = along(s, g, 'leg', .06, 1.); s.wf = s.rig('thigh.' + sd); drum(s, a, F, [(0, 0), (.12, 0), (.145, .04), (.13, L * .85), (0, L * .85)], DK, ((.14, L * .3),), 14, WEAR, 10); piston(s, a + A([g * .15, 0, -.02]), b + A([g * .12, .0, .05]), .032)
        s.lathe([(0, -.12), (.09, -.12), (.105, -.09), (.105, .09), (.09, .12), (0, .12)], 'c', K(LA), b, seg=14, R=LY(1)); [s.lathe([(0, .122), (.06, .122)], 'c', K(GL), b, seg=12, R=LY(q)) for q in (1, -1)]
        a, b, F, L = along(s, g, 'leg', 1.04, 1.9); s.wf = s.rig('shin.' + sd); drum(s, a, F, [(0, 0), (.115, 0), (.14, .05), (.155, L * .5), (.185, L), (0, L)], ME, ((.143, L * .22), (.178, L * .82)), 16, WEAR, 12); s.box(a + F @ A([0, 0, L * .5]) + A([0, -.155, 0]), (.12, .03, .22), 'c', KP(LA, 1, 0, WEAR), bev=.012)
        s.wf = s.rig('foot.' + sd); f = J['foot.' + sd] * A([1, 1, 0]); s.box(f + A([0, -.05, .06]), (.27, .36, .11), 'c', KP(LA, 1, 0, WEAR), bev=.03); [s.box(f + A([x, -.26, .045]), (.075, .12, .08), 'c', KP(ME, 1, 0, WEAR), R=rotx(.12), bev=.018) for x in (-.085, 0, .085)]; s.box(f + A([0, .16, .05]), (.14, .1, .09), 'c', K(ME), bev=.02)
        s.wf = s.rig('forearm.' + sd); w = B.arm(g, 1.9); [s.lathe([(.022, -.008), (.03, 0), (.022, .008), (.014, 0), (.022, -.008)], 'c', K(HO), w + A([g * .02, .17, -.03 - .055 * i]), seg=8, R=rotx(math.pi / 2 * (i % 2)) @ roty(.2)) for i in range(6)]
    s.wf = s.rig('head'); h = J['head'] + A([0, -.06, .02])                     # a small, worried head behind a big collar
    s.lathe([(.15, -.07), (.16, .0), (.155, .09), (.12, .17), (.05, .205), (0, .21)], 'c', KP(ME, 1.05, 0, WEAR), h, seg=18, sharp=False); s.lathe([(.158, .055), (.178, .055), (.178, .085), (.158, .085)], 'c', KP(LA, 1, 0, WEAR), h, seg=18); rivets(s, [h + A([math.cos(q) * .18, math.sin(q) * .18, .07]) for q in np.linspace(0, TAU, 40)], 12, .009)
    [s.lathe([(0, .0), (.034, .0), (.034, .02), (.045, .02), (.045, -.02)], 'c', K(GO), h + A([g * .062, -.148, .02]), seg=12, R=FR) for g in (-1, 1)]; [s.lathe([(0, .006), (.034, .006)], 'c', K(GL), h + A([g * .062, -.15, .02]), seg=12, R=FR) for g in (-1, 1)]; [s.box(h + A([0, -.155, -.035 - .02 * i]), (.12 - .015 * i, .012, .009), 'c', K(DK), bev=.002) for i in range(3)]
    s.lathe([(.03, .2), (.025, .27), (.045, .29), (0, .31)], 'c', K(GO), h, seg=8); s.wf = ch; s.lathe([(.17, 0), (.25, .02), (.26, .09), (.235, .10), (.2, .05)], 'c', KP(LA, 1, 0, WEAR), A([0, .0, s.Z(1.0) - .03]), seg=18)
