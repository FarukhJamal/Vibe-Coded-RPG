# Phase 2, step 1 (plain Python): the head of the high model as its own piece, with the saw-tooth noise along the hair seams smoothed away.
# Works on a copy; Ren.glb is only read. Input: Work/Ren/high_weld.npz (points and faces) and head_wet.npy (faces above the neck).
import numpy as np, scipy.sparse as S, os
W = os.path.join('Work', 'Ren'); z = np.load(f'{W}/high_weld.npz'); P, F = z['P'].astype('f8'), z['F']; wet = np.load(f'{W}/head_wet.npy'); T = F[wet]; ids = np.unique(T); re = np.full(len(P), -1); re[ids] = np.arange(len(ids)); T = re[T]; X = P[ids]; n = len(X)
e = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); c = np.bincount(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1) @ np.array([n, 1])if False else np.zeros(1, int))
A = S.coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)); A = (A + A.T).tocsr(); D = S.diags(1 / np.asarray(A.sum(1)).ravel()); M = D @ A
k = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, q = np.unique(k, axis=0, return_counts=True); rim = np.unique(u[q == 1]); X0 = X.copy()
for i in range(14):
    for s in (.5, -.52): d = M @ X - X; d[rim] = 0; X = X + s * d
m = np.linalg.norm(X - X0, axis=1); print('head points', n, 'faces', len(T), 'rim', len(rim), 'moved mean %.6f p99 %.6f most %.6f' % (m.mean(), np.quantile(m, .99), m.max()))
np.savez(f'{W}/head_clean.npz', P=X.astype('f4'), F=T, ids=ids, rim=rim)
