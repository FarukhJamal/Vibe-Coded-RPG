# Phase 2, step 0: weld the high model and mark the head: everything reached from the crown without passing the neck.
import bpy, sys, os, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ren_view as V
T0=time.time(); log=lambda *a: print('EB %4.0fs'%(time.time()-T0),*a,flush=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(V.W, 'ren_sources.blend')); me = bpy.data.objects['REN_HIGH'].data
co = np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); f=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',f)
P, inv = np.unique(np.round(co.reshape(-1,3),7), axis=0, return_inverse=True); inv=inv.reshape(-1); F=inv[f].reshape(-1,3).astype('i8'); N=len(P); np.savez(os.path.join(V.W,'high_weld.npz'),P=P,F=F); log('weld',N)
he=np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2); key=he[:,0]*N+he[:,1]; so=np.argsort(key); sk=key[so]; rk=he[:,1]*N+he[:,0]; twin=so[np.searchsorted(sk,rk)]//3; T=twin.reshape(-1,3); log('twins')
c=P[F].mean(1); lim=lambda c: .803+np.clip((c[:,1]+.045)/.075,0,1)*.020
r=np.hypot(c[:,0],c[:,1]+.005); neck=(c[:,2]<lim(c))&(r<.05)&(c[:,2]>.78)
L=np.zeros(len(F),bool); a=np.array([np.argmax(c[:,2])]); L[a]=True; n=0; log('top',c[a[0]])
while len(a):
    t=T[a].ravel(); t=t[~L[t]&~neck[t]]; t=np.unique(t); L[t]=True; a=t; n+=1
log('steps',n,'wet',L.sum(),'of',len(F)); h=np.histogram(c[L,2],bins=np.arange(0,1.03,.05)); print('EB',[(round(float(b),2),int(v)) for v,b in zip(*h)]); np.save(os.path.join(V.W,'head_wet.npy'),L)
