"""Reports closed lofts whose normals point inward (run after editing chars.py / outfits.py)."""
import sys,os,inspect,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from outfits import *
bad=collections.Counter(); orig=MB.grid
def grid(s,P,mat,col,cu=False,cv=False,flip=False,uv=.5,uvs=None,two=False):
    P=np.asarray(P,float)
    if cv and not two:
        n0=sum(len(v) for v in s.V); orig(s,P,mat,col,cu,cv,flip,uv,uvs,two); V=np.vstack(s.V)[n0:];N=np.vstack(s.N)[n0:]; c=np.repeat(P.mean(1),P.shape[1]+1,0)[:len(V)]; k=(N*(V-c)).sum(1).mean()
        k/=max(1e-9,np.linalg.norm(V-c,axis=1).mean())
        if k<-.25:
            fr=inspect.stack(); f=[x for x in fr if x.filename.endswith(('chars.py','outfits.py'))]; bad[(f[0].function,f[0].lineno,f[1].function if len(f)>1 else '',flip)]+=1
        return
    return orig(s,P,mat,col,cu,cv,flip,uv,uvs,two)
MB.grid=grid
for b in ('masc','fem'):
    B=Body(b)
    for k,f in list(heads().items())+list(OUT.items()): f(G(B,1))
for k,v in sorted(bad.items(),key=lambda x:x[0][1]): print('EB inward',k,v)
