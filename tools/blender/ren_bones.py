"""Ren's joints (metres, body 1.78 m, facing -Y, his left = +X) and the list of loose chains.
The first 22 bones have the names and the axis-aligned rest pose of the game's other bodies, so every clip can be solved for him.
Plain numpy: shared by the rig, the clip solver and the cloth preview."""
import numpy as np, math
A = np.array
AXIS = A([0, -.025])                                     # centre line of the skirts
def mir(p): return A(p, float) * A([-1, 1, 1])
J = {'root': (0, 0, 0), 'hips': (0, 0, .96), 'spine': (0, 0, 1.07), 'chest': (0, .005, 1.21), 'neck': (0, .012, 1.43), 'head': (0, -.005, 1.50)}
PARENT = {'hips': 'root', 'spine': 'hips', 'chest': 'spine', 'neck': 'chest', 'head': 'neck'}
LEFT = {'shoulder': ((.035, .0, 1.385), 'chest'), 'upperarm': ((.150, 0, 1.345), 'shoulder'), 'forearm': ((.292, -.028, 1.135), 'upperarm'), 'hand': ((.422, -.053, .945), 'forearm'),
        'thigh': ((.09, -.01, .93), 'hips'), 'shin': ((.128, -.030, .50), 'thigh'), 'foot': ((.165, -.008, .10), 'shin'), 'toe': ((.180, -.130, .03), 'foot')}
FINGERS = {'thumb': ((.420, -.080, .915), (.430, -.103, .872), (.431, -.109, .850), (.433, -.120, .827)),
           'index': ((.462, -.088, .864), (.471, -.0915, .834), (.474, -.0945, .800), (.476, -.095, .779)),
           'middle': ((.470, -.070, .866), (.478, -.0715, .832), (.482, -.0735, .788), (.484, -.075, .766)),
           'ring': ((.469, -.049, .864), (.478, -.048, .832), (.480, -.050, .798), (.484, -.053, .774)),
           'pinky': ((.463, -.030, .860), (.471, -.0285, .832), (.471, -.029, .805), (.470, -.028, .785))}
for sd, m in (('L', lambda p: A(p, float)), ('R', mir)):
    for b, (p, pa) in LEFT.items(): J[f'{b}.{sd}'] = m(p); PARENT[f'{b}.{sd}'] = pa if pa in ('chest', 'hips') else f'{pa}.{sd}'
    for f, ps in FINGERS.items():
        for i in range(3): J[f'{f}{i+1}.{sd}'] = m(ps[i]); PARENT[f'{f}{i+1}.{sd}'] = f'hand.{sd}' if i == 0 else f'{f}{i}.{sd}'
    J['eye.' + sd] = m((.029904, -.0712, 1.549668)); PARENT['eye.' + sd] = 'head'
J = {k: A(v, float) for k, v in J.items()}
CORE = ['root', 'hips', 'spine', 'chest', 'neck', 'head'] + [f'{n}.{q}' for q in 'LR' for n in ('shoulder', 'upperarm', 'forearm', 'hand', 'thigh', 'shin', 'foot', 'toe')]
HAND = A([.46, -.06, -.885]); HAND = HAND / np.linalg.norm(HAND)      # wrist to knuckles
UPARM = J['forearm.L'] - J['upperarm.L']; UPARM = UPARM / np.linalg.norm(UPARM)
# ---- loose parts: name, parent, joints (one more than there are bones), kind
COAT_A = [0, 33, 66, 99, 130]; COAT_Z = [.84, .75, .66, .575]
TAB_X = [-.085, 0, .085]
CH = {}                                                  # name -> dict(parent, pts, kind)
def chain(n, parent, pts, kind, **k): CH[n] = dict(parent=parent, pts=A(pts, float), kind=kind, **k)
def skirts(hit):
    """hit(angle from the back in degrees, + = his left; z; layer) -> surface point. Called by the rig once, then kept in a file."""
    for a in sorted(set(COAT_A + [-x for x in COAT_A])): chain(f'coat{"LR"[a < 0] if a else "B"}{COAT_A.index(abs(a))}_', 'hips', [hit(a, z, 'coat') for z in COAT_Z], 'coat', ang=a)
chain('tabC_', 'hips', [(0, -.193, .86), (0, -.210, .765), (0, -.225, .67), (0, -.238, .575)], 'tab')
for sd, s in (('L', 1), ('R', -1)):
    chain(f'tab{sd}_', 'hips', [(.085*s, -.175, .875), (.089*s, -.185, .80), (.094*s, -.194, .728), (.098*s, -.203, .655)], 'tab')
    chain(f'sleeve{sd}_', f'forearm.{sd}', [(.275*s, -.02, 1.10), (.255*s, -.02, 1.02), (.232*s, -.02, .93)], 'sleeve')
    for fb, y0, y1 in (('F', -.105, -.118), ('B', .068, .078)): chain(f'tas{fb}{sd}_', 'chest', [(.127*s, y0, 1.325), (.130*s, y1, 1.215)], 'tassel')
chain('gourd_', 'hips', [(-.075, -.160, 1.03), (-.120, -.165, .90)], 'gourd')
TIE = A([-.02, .035, 1.68]); TIEN = A([-.2, .65, .73]); TIEN = TIEN / np.linalg.norm(TIEN)
def sm(x, a, b): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def legs(X, Z):
    """how the trousers follow the legs at a rest place: columns hips, thigh.L, shin.L, thigh.R, shin.R"""
    X, Z = np.asarray(X, float), np.asarray(Z, float); w = np.interp(Z, [.50, .55, .95], [.010, .05, .18]); l = np.clip(.5+X/w, 0, 1); l = l*l*(3-2*l); th = 1-sm(Z, .72, .985); sh = 1-sm(Z, .425, .565)
    return np.stack([1-th, l*th*(1-sh), l*th*sh, (1-l)*th*(1-sh), (1-l)*th*sh], -1)
LEGB = ['hips', 'thigh.L', 'shin.L', 'thigh.R', 'shin.R']
def bones():
    """all bones: names in order, parent, joint"""
    P = dict(PARENT); Q = dict(J)
    for n, c in CH.items():
        for i in range(len(c['pts']) - 1): P[f'{n}{i+1}'] = c['parent'] if i == 0 else f'{n}{i}'; Q[f'{n}{i+1}'] = c['pts'][i]
    order = ['root']; left = [b for b in P]
    while left:
        for b in list(left):
            if P[b] in order: order.append(b); left.remove(b)
    return order, P, Q
def save(f): np.save(f, A([CH], object), allow_pickle=True)
def load(f): CH.clear(); CH.update(np.load(f, allow_pickle=True)[0]); return CH
