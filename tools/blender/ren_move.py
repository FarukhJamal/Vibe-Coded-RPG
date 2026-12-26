"""Ren performs clips of the game's move library: solved for his proportions, with hair and cloth. args: out.mp4|sheet.jpg view[,view] clip[*times][+clip...] [frames for a sheet]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim, bpy, math, numpy as np, ren_bones as R, ren_cloth as K
from mathutils import Matrix, Vector
A = np.array; W_ = 'Work/Ren/rig/'; R.load(W_+'chains.npy'); ORDER, PAR, JJ = R.bones()
class Ren:
    J = R.J; b = dict(arm=np.linalg.norm(R.J['forearm.L']-R.J['upperarm.L']), fore=np.linalg.norm(R.J['hand.L']-R.J['forearm.L']), leg=.93); zs = 1.345
    def hs(s): return 1.12
anim.clip('run', .64, fn=anim.gait(1.22, .36, .26, .055, 13, .42, .05, elbow=.30), loop=True, spd=4.9); anim.clip('sprint', .52, fn=anim.gait(1.34, .3, .36, .06, 24, .52, .09, elbow=.36, tw=12), loop=True, spd=7.4)   # sleeves this wide need lower elbows
def stance(P):
    """his feet stand wider than the other bodies' and his legs are straighter"""
    P = dict(P); P['LF'] = (P['LF'][0]+.036, *P['LF'][1:]); P['RF'] = (P['RF'][0]-.036, *P['RF'][1:]); P['LT'] = (P['LT'][0]-8, *P['LT'][1:]); P['RT'] = (P['RT'][0]+8, *P['RT'][1:]); 
    for k, s in (('LH', 1), ('RH', -1)): x, y, z = P[k]; w = R.sm(-z, .5, .8)*(1-R.sm(y, .35, .65))*(1-R.sm(-x*s, -.2, .1)); P[k] = (x+s*.075*float(w), y, z)      # hands clear of the wide coat
    P['H'] = (P['H'][0], P['H'][1], P['H'][2]+.007); return P
class RenSolver(anim.Solver):
    def solve(s, P):
        """as the other bodies, then the grip is rolled round the handle until the wrist bends no more than it can"""
        P = stance(P); tot = dict(L=0., R=0.)
        for it in range(3):
            q, hips, root = super().solve(P); Rw = {'root': root}
            if it == 2: return q, hips, root
            for b in s.bones[1:]: Rw[b] = Rw[anim.PARENT[b]]@A(q[b].to_matrix())
            for sd, sg in (('R', -1), ('L', 1)):
                m = A([sg, 1, 1]); H = Rw['hand.'+sd]; f = H@A([0, -1., 0]); d = H@(R.HAND*m); a = Rw['forearm.'+sd]@K.nrm((R.J['hand.L']-R.J['forearm.L'])*m); ap = a-f*(a@f); k = float(R.sm(np.linalg.norm(ap), .25, .6)); d = K.nrm(d-f*(d@f)); ap = K.nrm(ap); th = math.degrees(math.atan2(np.cross(d, ap)@f, d@ap))
                go = max(0, abs(th)-28)*k*np.sign(th); go = max(-55, min(55, tot[sd]+go))-tot[sd]; tot[sd] += go; v = Rw['chest'].T@(rot(f, math.radians(go))@d); P['RE' if sd == 'R' else 'LE'] = (v[0], -v[1], v[2]) if abs(go) > .01 else P['RE' if sd == 'R' else 'LE']
def solver(): anim.ADIR = R.HAND; s = RenSolver(Ren()); anim.ADIR = R.UPARM; return s
def rot(ax, a): return A(Matrix.Rotation(a, 3, Vector(ax.tolist())))
def grip(Rl, sd, g):
    """close a hand: 0 relaxed .. 1 round a handle"""
    s = 1 if sd == 'L' else -1; m = lambda v: A(v)*A([s, 1, 1]); hinge = K.nrm(m([.0, 1., -.07]))*s
    for f, (a, b, c) in dict(index=(66, 88, 50), middle=(72, 90, 52), ring=(76, 90, 52), pinky=(80, 88, 50)).items():
        rl = dict(index=(8, 14, 8), middle=(12, 18, 10), ring=(16, 22, 12), pinky=(20, 24, 14))[f]
        for i, (x, y) in enumerate(zip((a, b, c), rl)): Rl[f'{f}{i+1}.{sd}'] = rot(hinge, math.radians(y+(x-y)*g))
    B = np.eye(3)                                                       # the thumb goes round the handle and lies on the fingers
    for i, t in enumerate(((-.40, -.24, -.88), (.02, -.34, -.94), (.62, -.22, -.75))):
        a = K.nrm(A(R.FINGERS['thumb'][i+1])-A(R.FINGERS['thumb'][i])); w = K.swing(m(a), m(K.nrm(a*(1-g)+K.nrm(A(t, float))*g))); Rl[f'thumb{i+1}.{sd}'] = B.T@w; B = w
def world(s, P, gr=(1, 1)):
    q, hips, _ = s.solve(P); Rl = {b: np.eye(3) for b in ORDER}
    for b, v in q.items(): Rl[b] = A(v.to_matrix())
    grip(Rl, 'L', gr[0]); grip(Rl, 'R', gr[1]); G = {'root': A([0, 0, 0.])}; Rw = {'root': Rl['root']}
    for b in ORDER[1:]: p = PAR[b]; G[b] = hips if b == 'hips' else G[p]+Rw[p]@(JJ[b]-JJ[p]); Rw[b] = Rw[p]@Rl[b]
    return G, Rw
def hold(c, P):
    """how far the left and right hand are closed"""
    two = P['LG'][0] > .5; free = c.startswith(('npc', 'pose_calm', 'interact', 'rest', 'hover')) or c in ('idle', 'walk', 'run', 'sprint', 'walk_b', 'strafe_l', 'strafe_r'); return (1 if two or 'dual' in c or 'fist' in c else .15, .15 if free else 1)
def play(seq, fps=30, warm=30, blend=.10):
    """list of world poses with cloth; the body travels as in the game"""
    s = solver(); fr = []; pos = A([0, 0, 0.]); prev = None
    for c, times in seq:
        L, f = anim.CL[c]; me = anim.META[c]; nf = max(1, round(L*times*fps))
        for i in range(nf):
            t = i/fps; P = f(t % L if me['loop'] else min(L, t))
            if prev is not None and t < blend: k = t/blend; P = anim.unflat(anim.flat(prev)*(1-k)+anim.flat(P)*k)
            last = P; v = me['spd'] if me['loop'] else (me['move']/L if me['move'] else 0); side = {'strafe_l': (1, 0), 'strafe_r': (-1, 0), 'walk_b': (0, 1)}.get(c, (0, -1)); pos = pos+A([side[0]*v, side[1]*v, 0])/fps
            fr.append((P, pos.copy(), hold(c, P)))
        prev = last
    cl = K.Cloth(ORDER, PAR, JJ); out = []
    def at(P, pos, g): G, Rw = world(s, P, g); return {b: v+pos for b, v in G.items()}, Rw
    G, Rw = at(*fr[0]); cl.reset(G, Rw)
    for _ in range(warm*2): cl.step(G, Rw, 1/60)
    G0, R0 = at(*fr[0]); pf = fr[0]
    for F in fr:
        for h in (.5, 1): m = (anim.unflat(anim.flat(pf[0])*(1-h)+anim.flat(F[0])*h), pf[1]*(1-h)+F[1]*h, F[2]); G, Rw = at(*m); cl.step(G, Rw, .5/fps)
        cl.pose(G, Rw); out.append((G, Rw, F[1])); pf = F
    return out
def key(rig, poses):
    """write the poses on the rig as keyframes"""
    rig.animation_data_clear()
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    act = bpy.data.actions.new('ren'); rig.animation_data_create(); rig.animation_data.action = act; slot = act.slots.new('OBJECT', 'Rig'); rig.animation_data.action_slot = slot; bag = anim.anim_utils.action_ensure_channelbag_for_slot(act, slot); m = len(poses); x = np.arange(m, dtype=float); Q = {b: np.zeros((m, 4)) for b in ORDER}; Lc = {b: np.zeros((m, 3)) for b in ORDER}
    for i, (G, Rw, pos) in enumerate(poses):
        for b in ORDER:
            p = PAR.get(b)
            if p is None: Q[b][i] = anim.q2(Rw[b]); Lc[b][i] = pos
            else: Q[b][i] = anim.q2(Rw[p].T@Rw[b]); Lc[b][i] = Rw[p].T@(G[b]-G[p])-(JJ[b]-JJ[p])
    def cur(path, k, v): c = bag.fcurves.new(path, index=k); c.keyframe_points.add(m); c.keyframe_points.foreach_set('co', np.stack([x, v], 1).ravel()); c.keyframe_points.foreach_set('interpolation', [1]*m)
    for b in ORDER:
        q = Q[b]
        for i in range(1, m):
            if q[i]@q[i-1] < 0: q[i] *= -1
        for k in range(4): cur(f'pose.bones["{b}"].rotation_quaternion', k, q[:, k])
        if np.abs(Lc[b]).max() > 1e-5: [cur(f'pose.bones["{b}"].location', k, Lc[b][:, k]) for k in range(3)]
def stage(engine='WORKBENCH'):
    s = bpy.context.scene; s.render.engine = 'BLENDER_WORKBENCH'; sh = s.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_shadows = True; sh.show_cavity = True; sh.background_type = 'VIEWPORT'; sh.background_color = (.55, .56, .6); s.view_settings.view_transform = 'Standard'; s.render.film_transparent = False
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=30); fl = bpy.context.object; fl.name = 'floor'; m = bpy.data.materials.new('floor'); m.diffuse_color = (.35, .36, .40, 1); fl.data.materials.append(m); w = fl.modifiers.new('w', 'WIREFRAME'); w.thickness = .012; w.use_replace = True
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); s.camera = o; c.lens = 60; return o
def handle(rig):
    """a stand-in sword where the game puts one"""
    sd = 'R'; H = JJ['hand.R']; d = R.HAND*A([-1, 1, 1]); m = A([-d[2], 0, d[0]]); c = H+d*HOLD[0]+m*HOLD[1]+A([0, HOLD[2], 0])
    for r, y0, y1, col in ((.0125, .12, -.14, (.5, .1, .1, 1)), (.03, -.14, -.148, (.6, .5, .2, 1)), (.009, -.148, -.85, (.8, .82, .88, 1))):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=y0-y1, location=c+A([0, (y0+y1)/2, 0]), rotation=(math.pi/2, 0, 0)); o = bpy.context.object; mt = bpy.data.materials.new('h'); mt.diffuse_color = col; o.data.materials.append(mt); o.data.transform(o.matrix_world); o.matrix_world.identity(); o.vertex_groups.new(name='hand.R').add(range(len(o.data.vertices)), 1, 'REPLACE'); o.modifiers.new('a', 'ARMATURE').object = rig
HOLD = (.074, .024, 0)
VIEW = dict(fist=(-20, 0, .75), fist2=(60, 0, .75), fist3=(150, 0, .75), sh=(50, 1.3, 1.1), belt=(5, .82, 1.3), hem=(40, .65, 1.4), front=(0, .95, 4.1), back=(180, .95, 4.1), left=(90, .95, 4.1), right=(-90, .95, 4.1), three=(35, .95, 4.1), three_r=(-35, .95, 4.1), back3=(145, .95, 4.1), head=(35, 1.55, 1.3), head_b=(150, 1.6, 1.4), hand=(-60, 1.0, 1.0), low=(20, .5, 2.2), up=(35, 1.2, 2.2))
def look(cam, v, pos, G=None):
    a, z, d = VIEW[v]; d *= float(os.environ.get("ZOOM", 1)); a = math.radians(a); t = Vector((pos[0], pos[1], z)) if z else Vector(G['hand.R']+A([0, 0, -.03])); cam.location = t+Vector((math.sin(a)*d, -math.cos(a)*d, .25*d/4)); cam.rotation_euler = (t-cam.location).to_track_quat('-Z', 'Y').to_euler()
def parse(q): return [(x.split('*')[0], float(x.split('*')[1]) if '*' in x else 1) for x in q.split('+')]
if __name__ == '__main__':
    out, views, seq = sys.argv[sys.argv.index('--')+1:][:3]; want = [int(x) for x in sys.argv[-1].split(',')] if out.endswith('.jpg') else None
    poses = play(parse(seq)); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('BlenderSource/Ren/Ren_Rig.blend')); rig = bpy.data.objects['Rig']; key(rig, poses); cam = stage(); handle(rig); s = bpy.context.scene; s.render.resolution_x = int(os.environ.get("RW", 540)); s.render.resolution_y = int(os.environ.get("RH", 720)); D = os.path.abspath(W_+'fr')+'/'; os.makedirs(D, exist_ok=True); [os.remove(D+f) for f in os.listdir(D) if f.endswith('.png')]
    for k, v in enumerate(views.split(',')):
        for i in want or range(len(poses)):
            i = min(i, len(poses)-1); s.frame_set(i); look(cam, v, poses[i][2], poses[i][0]); s.render.filepath = f'{D}{k}_{i:04d}.png'; bpy.ops.render.render(write_still=True)
    print('EB frames', len(poses))
