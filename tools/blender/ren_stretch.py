"""Stretch test of the rig over a set of moves: how far does any face get pulled apart. Changes nothing."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ren_move as M, bpy, numpy as np, math
A = np.array; z = np.load(M.W_+'rig.npz'); W, P, B = z['W'], z['P'], list(z['bones']); bpy.ops.wm.open_mainfile(filepath=os.path.abspath('BlenderSource/Ren/Ren_Rig.blend')); o = bpy.data.objects['Ren_Body']; me = o.data
F = [tuple(p.vertices) for p in me.polygons]; E = A([(f[i-1], f[i]) for f in F for i in range(len(f))]); fi = A([k for k, f in enumerate(F) for _ in f]); cen = A([P[list(f)].mean(0) for f in F]); L0 = np.linalg.norm(P[E[:, 0]]-P[E[:, 1]], axis=1); worst = np.zeros(len(E))
use = [np.nonzero(W[:, k] > 0)[0] for k in range(len(B))]
def skin(G, Rw):
    V = np.zeros_like(P)
    for k, b in enumerate(B): u = use[k]; V[u] += W[u, k:k+1]*((P[u]-M.JJ[b])@Rw[b].T+G[b])
    return V
if __name__ == '__main__':
    cnt = 0
    for q in ('walk', 'run*2', 'sprint', 'kat_1+kat_2+kat_3', 'dodge', 'jump', 'great_3', 'staff_h', 'npc_kneel', 'fist_4', 'strafe_l', 'leap'):
        for G, Rw, _ in M.play(M.parse(q), warm=10)[::3]: V = skin(G, Rw); L = np.linalg.norm(V[E[:, 0]]-V[E[:, 1]], axis=1); worst = np.maximum(worst, (L-L0)*(L/np.maximum(L0, .004) > 1.7)); cnt += 1
    w_ = np.zeros(len(F)); np.maximum.at(w_, fi, worst); worst = w_; cand = np.nonzero(worst > .025)[0]; H, xe = np.histogram(cen[cand][:, 2], bins=np.arange(.2, 1.9, .1)); print('EB poses', cnt, 'faces', len(F), 'pulled more than 25 mm', len(cand), 'worst mm', round(1000*worst.max()), 'by height', dict(zip(np.round(xe, 1).tolist(), H.tolist())))
