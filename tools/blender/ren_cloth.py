"""Hair and cloth: chains of joints pulled to their rest shape, held back by inertia, turned by gravity, pushed out by legs, body and head.
Same steps as RenCloth.cs in the game; this copy drives the Blender previews."""
import numpy as np, ren_bones as R
A = np.array; UP = A([0, 0, 1.])
def nrm(v): return v/max(1e-9, np.linalg.norm(v))
def swing(a, b):
    """shortest rotation from direction a to b"""
    a, b = nrm(a), nrm(b); v = np.cross(a, b); c = a@b
    if c < -.9999: return np.diag([-1., 1, -1])
    K = A([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+c)
#            pull  keep  gravity  follow leg   largest angle   (pull per second, keep = speed kept per 1/60 s)
KIND = dict(coat=(34, .90, 7.0, .45, 85), tab=(30, .88, 8.0, .80, 105), sleeve=(12, .88, 9.8, 0, 100), tassel=(20, .93, 9.8, 0, 50), gourd=(22, .93, 9.8, 0, 35), pony=(38, .90, 4.0, 0, 55))
SK = ('coat', 'tab')
class Cloth:
    def __init__(s, order, P, J):
        s.P, s.J = P, J; s.ch = []
        for n, c in R.CH.items():
            pts = c['pts']; m = len(pts)-1; pull, keep, grav, fol, mx = KIND[c['kind']]
            s.ch.append(dict(n=n, k=c['kind'], par=c['parent'], r=pts, m=m, L=np.linalg.norm(np.diff(pts, axis=0), axis=1), pull=pull, keep=keep, grav=grav, fol=fol, mx=np.radians(mx), lw=R.legs(pts[:, 0], pts[:, 2]), p=None, ang=c.get('ang', 0)))
        for c in s.ch:                                               # places of the trousers below each joint, and the way out
            if c['k'] not in SK: continue
            c['n_'] = []; c['S'] = []
            for i, p in enumerate(c['r']):
                o = p[:2]-R.AXIS; r = np.linalg.norm(o); a = np.arctan2(o[0], o[1]); half = np.radians(12 if c['k'] == 'coat' else 7); n = A([*(o/r), 0]) if c['k'] == 'coat' else A([0, -1., 0])
                q = A([[R.AXIS[0]+np.sin(a+d)*r, R.AXIS[1]+np.cos(a+d)*r, p[2]-e] for d in (-half, 0, half) for e in (0, .03)]); c['n_'].append(n); c['S'].append((q, R.legs(q[:, 0], q[:, 2])))
        s.by = {c['n']: c for c in s.ch}; s.links = []
        for k in ('coat',):
            g = sorted([c for c in s.ch if c['k'] == k], key=lambda c: c['ang'])
            for a, b in zip(g, g[1:]):
                s.links.append((a, b, np.linalg.norm(a['r']-b['r'], axis=1)))
        for x in 'LR': a, b = s.by['tabC_'], s.by[f'tab{x}_']; s.links.append((a, b, np.linalg.norm(a['r']-b['r'], axis=1)))
    def at(s, c, z, p):
        """point of a chain at a rest height"""
        k = np.interp(-z, -c['r'][:, 2], range(c['m']+1)); i = min(int(k), c['m']-1); return p[i]+(p[i+1]-p[i])*(k-i)
    def sag(s, c, i, G, Rw):
        """how far the middle front cloth may sink between knees that stand apart sideways"""
        if c['n'] != 'tabC_': return 0
        a, b = 'shin.L', 'shin.R'; return min(max(.5*((G[a]-G[b])@Rw['hips'][:, 0]-(s.J[a]-s.J[b])[0]), 0), .10)*i/c['m']
    def goals(s, G, Rw):
        for c in s.ch:
            pa = c['par']; T = lambda b, q: G[b]+Rw[b]@(q-s.J[b]); c['g'] = [T(pa, q) for q in c['r']]; c['g0'] = c['g']
            if c['k'] in SK: e = [sum(w*T(b, q) for b, w in zip(R.LEGB, l) if w > 0) for q, l in zip(c['r'], c['lw'])]; e = [v-nrm(sum(w*(Rw[b]@A([0, -1., 0])) for b, w in zip(R.LEGB, l)))*s.sag(c, i, G, Rw) for i, (v, l) in enumerate(zip(e, c['lw']))]; d = e[0]-c['g'][0]; c['g'] = [(1-c['fol'])*(g+d)+c['fol']*v if i else v for i, (g, v) in enumerate(zip(c['g'], e))]
    def reset(s, G, Rw):
        s.goals(G, Rw)
        for c in s.ch: c['p'] = [g.copy() for g in c['g']]; c['q'] = [g.copy() for g in c['g']]
    def step(s, G, Rw, dt, wind=np.zeros(3)):
        s.goals(G, Rw); s.under(G, Rw); k60 = dt*60
        for c in s.ch:
            down = -UP-Rw[c['par']]@(-UP); ms = c['m']; c['p'][0] = c['g'][0].copy()
            for i in range(1, ms+1):
                p, q = c['p'][i], c['q'][i]; v = (p-q)*c['keep']**k60; c['q'][i] = p.copy(); f = c['pull']*(1.25-.5*i/ms); p = p+v+(down*c['grav']+wind*(.3+.7*i/ms))*dt*dt*1.0; c['p'][i] = p+(c['g'][i]-p)*(1-np.exp(-f*dt*.30))
        for it in range(2):
            for a, b, L in s.links:
                for i in range(1, len(L)):
                    d = b['p'][i]-a['p'][i]; l = np.linalg.norm(d); t = min(max(l, L[i]*.72), L[i]*1.18); e = d/max(l, 1e-6)*(l-t)*.5; a['p'][i] = a['p'][i]+e; b['p'][i] = b['p'][i]-e
            for c in s.ch:
                s.collide(c, G, Rw)
                for i in range(1, c['m']+1):
                    d = nrm(c['p'][i]-c['p'][i-1]); rest = Rw[c['par']]@nrm(c['r'][i]-c['r'][i-1]) if c['k'] not in SK else nrm(c['g'][i]-c['g'][i-1]); a = np.arccos(np.clip(d@rest, -1, 1)); lim = c['mx']*(.6 if c['k'] in SK else 1)
                    if a > lim: k = lim/a; d = nrm(rest*np.sin((1-k)*a)+d*np.sin(k*a))
                    c['p'][i] = c['p'][i-1]+d*c['L'][i-1]
    def under(s, G, Rw):
        """planes of the trousers' surface below every skirt joint: a point and the way out, moved as the trousers move there"""
        M_ = [(Rw[b], G[b]-Rw[b]@s.J[b]) for b in R.LEGB]
        for c in s.ch:
            if c['k'] in SK:
                c['pl'] = []
                for i, ((q, w), n, r) in enumerate(zip(c['S'], c['n_'], c['r'])): h = s.sag(c, i, G, Rw); c['pl'].append([(sum(a*(m@r+t) for a, (m, t) in zip(v, M_))-o*h, o) for v in w for o in (nrm(sum(a*(m@n) for a, (m, t) in zip(v, M_))),)])
    def collide(s, c, G, Rw):
        k = c['k']
        if k in SK:
            H = Rw['hips']; tab = s.by.get('tab'+c['n'][4]+'_') if c['n'].startswith(('coatL4', 'coatR4')) else None
            for i in range(1, c['m']+1):
                p = c['p'][i]
                for e, n in c['pl'][i]:
                    d = (e-p)@n
                    if d > -(air := .014 if k == 'tab' else .004): p = p+n*(d+air)
                if tab:
                    n = H@c['n_'][i]; h = c['r'][i][2]; d = (s.at(tab, h, tab['p'])-s.at(tab, h, tab['g0'])-(p-c['g0'][i]))@n
                    if d > 0: p = p+n*d
                c['p'][i] = p
        elif k == 'pony':
            for i in range(1, c['m']+1):
                for ce, r in ((G['head']+Rw['head']@A([0, -.012, .095]), .112), (G['chest']+Rw['chest']@A([0, .005, .165]), .135)):
                    o = c['p'][i]-ce; l = np.linalg.norm(o); rd = r
                    if l < rd: c['p'][i] = ce+o/max(l, 1e-6)*rd
        elif k == 'sleeve':
            for i in range(1, 3):
                L_ = Rw['spine'].T@(c['p'][i]-G['spine']); x, y, z = L_; e = np.hypot(x/.175, (y+.01)/.135)                # out of the body
                if e < 1 and -.35 < z < .30: L_ = A([x/max(e, .05), (y+.01)/max(e, .05)-.01, z]); c['p'][i] = G['spine']+Rw['spine']@L_
        elif k in ('tassel', 'gourd'):
            L_ = Rw[c['par']].T@(c['p'][1]-G[c['par']]); r = c['r'][1]-s.J[c['par']]; f = np.sign(r[1])
            if L_[1]*f < r[1]*f: L_[1] = r[1]; c['p'][1] = G[c['par']]+Rw[c['par']]@L_
    def pose(s, G, Rw):
        """world rotation of every chain bone"""
        for c in s.ch:
            B = Rw[c['par']]
            for i in range(c['m']):
                r = B@(c['r'][i+1]-c['r'][i]); Q = swing(r, c['p'][i+1]-c['p'][i])@B; n = f"{c['n']}{i+1}"; Rw[n] = Q; G[n] = c['p'][i]
