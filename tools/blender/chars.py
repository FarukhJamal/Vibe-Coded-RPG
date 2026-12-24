"""Modular characters. Five body builds share one bone layout; every garment is lofted from
the same body function so it fits each build. Vertex colour carries (palette slot, shade, aux)."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eb_mesh import *
from mathutils import Matrix
SK,SK2,HA,HT,CA,CB_,CC,LE,ME,GO,WH,DK,GL,HO,FU,FT,WM,FE,SC,GL2,WD,BL,CO,LA,FACE=range(25)
def K(slot,sh=1.,aux=0.): return A([slot/31,sh*.8,aux,1.])
def lerpv(xs,ys,x): return np.interp(x,xs,ys)

BUILDS=dict(
 masc =dict(leg=.95,tor=.55,sh=.192,hip=.098,arm=.285,fore=.262,head=1.05,limb=1.12,leg_r=1.08,tx=[.126,.148,.126,.166,.196,.150,.058,.050],ty=[.102,.112,.096,.120,.130,.102,.058,.052],bust=0,neck=.06),
 fem  =dict(leg=.93,tor=.49,sh=.150,hip=.092,arm=.255,fore=.236,head=1.03,limb=.80,leg_r=1.0,tx=[.130,.158,.104,.124,.142,.116,.046,.040],ty=[.102,.12,.082,.094,.102,.082,.05,.046],bust=.042,neck=.06),
 brute=dict(leg=.88,tor=.70,sh=.305,hip=.14,arm=.37,fore=.34,head=1.14,limb=1.95,leg_r=1.62,tx=[.2,.245,.255,.29,.31,.25,.13,.115],ty=[.17,.215,.24,.225,.21,.17,.125,.115],bust=0,neck=.055),
 stout=dict(leg=.60,tor=.50,sh=.228,hip=.112,arm=.25,fore=.225,head=1.10,limb=1.42,leg_r=1.35,tx=[.165,.2,.205,.215,.226,.185,.09,.08],ty=[.135,.165,.175,.165,.16,.13,.088,.08],bust=0,neck=.045),
 small=dict(leg=.60,tor=.40,sh=.128,hip=.075,arm=.235,fore=.23,head=1.10,limb=.78,leg_r=.76,tx=[.095,.112,.09,.108,.124,.1,.045,.04],ty=[.076,.088,.078,.088,.092,.072,.045,.042],bust=0,neck=.05))
ADIR=nrm((math.cos(math.radians(48)),0,-math.sin(math.radians(48))))
class Body:
    def __init__(s,name):
        s.name=name;b=s.b=BUILDS[name];L=b['leg'];T=b['tor'];s.z0=L+.03; zs=s.zs=L+T-.035
        J=s.J={'root':A([0,0,0.]),'hips':A([0,0,s.z0]),'spine':A([0,0,L+T*.25]),'chest':A([0,.008,L+T*.55]),'neck':A([0,.012,L+T]),'head':A([0,.0,L+T+b['neck']])}
        for sd,sg in (('L',1),('R',-1)):
            m=A([sg,1,1]); sh=A([b['sh'],.008,zs]); J['shoulder.'+sd]=A([.045,.01,zs+.005])*m; J['upperarm.'+sd]=sh*m; el=sh+ADIR*b['arm']+A([0,.012,0]); J['forearm.'+sd]=el*m; wr=el+ADIR*b['fore']+A([0,-.018,0]); J['hand.'+sd]=wr*m; J['handend.'+sd]=(wr+ADIR*.1*s.hs())*m
            J['thigh.'+sd]=A([b['hip'],0,L])*m; J['shin.'+sd]=A([b['hip']*1.08,-.012,L*.545])*m; J['foot.'+sd]=A([b['hip']*1.12,.014,.095*s.fs()])*m; J['toe.'+sd]=A([b['hip']*1.15,-.13*s.fs(),.03])*m; J['toeend.'+sd]=A([b['hip']*1.16,-.2*s.fs(),.03])*m
        h=J['head'];c=J['chest'];HS=s.H=b['head']
        for i in range(4): J[f'hair{i+1}']=h+A([0,.105,.12-.16*i])*HS
        for i in range(6): J[f'tail{i+1}']=A([0,b['ty'][1]*.8+.13*i,s.z0+.02-.05*i])
        for i in range(4): J[f'cape{i+1}']=A([0,b['ty'][4]+.035+.02*i,zs+.0-(L+T-.25)*i/3.])
        for sd,sg in (('L',1),('R',-1)): J['wing1.'+sd]=A([sg*.06,b['ty'][4]*.95,zs-.08]); J['wing2.'+sd]=A([sg*.55,b['ty'][4]+.22,zs+.33]); J['wing3.'+sd]=A([sg*1.15,b['ty'][4]+.25,zs+.1])
    def hs(s): return s.b['limb']**.55
    def fs(s): return s.b['leg_r']**.6
    def ring(s,z,off=0.):
        """torso half-extents at height z: (rx, ry, y centre)"""
        L=s.b['leg'];T=s.b['tor']; ks=[L-.05,L+T*.08,L+T*.32,L+T*.56,L+T*.78,L+T*.93,L+T*1.0,L+T+s.b['neck']*1.2]
        return lerpv(ks,s.b['tx'],z)+off,lerpv(ks,s.b['ty'],z)+off,lerpv(ks,[0,.004,0,.0,.004,.01,.012,.004],z)
    def pt(s,a,z,off=0.):
        """torso surface; a=0 front, +90deg = left side"""
        rx,ry,yc=s.ring(z,off); e=2.35; c,q=math.sin(a),math.cos(a); k=(abs(c)**e+abs(q)**e)**(-1/e); p=A([rx*c*k,yc-ry*q*k,z]); bu=s.b['bust']
        if bu:
            zb=s.b['leg']+s.b['tor']*.69; f=math.exp(-((z-zb)/.058)**2); 
            for sg in (-1,1): d=(a-sg*.52)/.36; p[1]-=bu*f*math.exp(-d*d)*1.05
        return p
    def arm(s,sg,t):
        """t 0..1 shoulder-elbow, 1..2 elbow-wrist"""
        sd='L' if sg>0 else 'R'; J=s.J; a,b_=(J['upperarm.'+sd],J['forearm.'+sd]) if t<=1 else (J['forearm.'+sd],J['hand.'+sd]); return a+(b_-a)*(t if t<=1 else t-1)
    def arm_r(s,t): return s.b['limb']*lerpv([0,.25,.6,1,1.3,1.7,2],[.056,.058,.05,.04,.045,.035,.028],t)
    def leg(s,sg,t):
        sd='L' if sg>0 else 'R'; J=s.J; a,b_=(J['thigh.'+sd],J['shin.'+sd]) if t<=1 else (J['shin.'+sd],J['foot.'+sd]); return a+(b_-a)*(t if t<=1 else t-1)
    def leg_r(s,t): return s.b['leg_r']*lerpv([-.1,.15,.6,1,1.35,1.75,2],[.09,.09,.074,.054,.06,.04,.036],t)

def resample(P,m):
    n=len(P)
    if n<3 or m<=n: return P
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for x in np.linspace(0,n-1,m): i=min(n-2,int(x)); t=x-i; a,b,c,d=Q[i:i+4]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return A(o)
class CB(MB):
    """character builder: palette-slot colours + skin weights"""
    def __init__(s,B,seed=1): super().__init__(seed); s.B=B; s.W=[]; s.wf=s.rig('chest')
    def vary(s,c,a=.08): c=A(c,float).copy(); c[1]=min(1,c[1]*(1+s.r.uniform(-a,a))); return c
    def hi(s,c): c=A(c,float).copy(); c[...,1]=np.minimum(1,c[...,1]*1.25); return c
    def aomul(s,C,i,f): C[i,1]*=f
    def add(s,V,N,C,U,F,mat): V=np.asarray(V,float).reshape(-1,3); s.W+=s.wf(V); super().add(V,N,C,U,F,'char')
    def merge(s,o,*a,**k): s.W+=o.W if isinstance(o,CB) else [{'head':1.}]*o.n; return super().merge(o,*a,**k)
    # weight functions -------------------------------------------------
    def rig(s,b): return lambda V:[{b:1.}]*len(V)
    def torso(s):
        J=s.B.J; zs=[J['hips'][2],J['spine'][2],J['chest'][2],J['neck'][2]-.01,J['head'][2]]; nm=['hips','spine','chest','neck','head']; mids=[-9]+[(zs[i]+zs[i+1])/2+.02 for i in range(4)]
        def f(V):
            o=[]
            for p in V:
                w={}
                for i in range(4):
                    k=min(1,max(0,(p[2]-zs[i])/(zs[i+1]-zs[i]))); k=k*k*(3-2*k)
                    if zs[i]<=p[2]<=zs[i+1]: w={nm[i]:1-k,nm[i+1]:k}
                if p[2]<zs[0]: w={'hips':1.}
                if p[2]>zs[4]: w={'head':1.}
                o.append(w)
            return o
        return f
    def armw(s,sg):
        sd='L' if sg>0 else 'R'; J=s.B.J; a,b,c=J['upperarm.'+sd],J['forearm.'+sd],J['hand.'+sd]; L1=np.linalg.norm(b-a);L2=np.linalg.norm(c-b); d1=(b-a)/L1; d2=(c-b)/L2
        def f(V):
            o=[]
            for p in V:
                t=(p-a)@d1; u=(p-b)@d2; k=min(1,max(0,.5+u/.11)); w={}
                if t<.05: q=min(1,max(0,(t+.05)/.1)); w={'shoulder.'+sd:(1-q)*.6,'chest':(1-q)*.4,'upperarm.'+sd:q}
                elif k<1: w={'upperarm.'+sd:1-k,'forearm.'+sd:k}
                else: q=min(1,max(0,.5+(u-L2)/.05)); w={'forearm.'+sd:1-q,'hand.'+sd:q}
                o.append({n:v for n,v in w.items() if v>.001})
            return o
        return f
    def legw(s,sg):
        sd='L' if sg>0 else 'R'; J=s.B.J; zt=J['thigh.'+sd][2];zk=J['shin.'+sd][2];za=J['foot.'+sd][2]
        def f(V):
            o=[]
            for p in V:
                z=p[2]
                if z>zt-.1: q=min(1,max(0,(zt+.05-z)/.15)); w={'hips':1-q,'thigh.'+sd:q}
                elif z>zk+.06: w={'thigh.'+sd:1.}
                elif z>zk-.06: q=(zk+.06-z)/.12; w={'thigh.'+sd:1-q,'shin.'+sd:q}
                elif z>za+.03: w={'shin.'+sd:1.}
                elif z>za-.03: q=(za+.03-z)/.06; w={'shin.'+sd:1-q,'foot.'+sd:q}
                else: w={'foot.'+sd:1.}
                o.append({n:v for n,v in w.items() if v>.001})
            return o
        return f
    def skirtw(s,stiff=.35):
        J=s.B.J; zt=J['hips'][2];zk=J['shin.L'][2]
        def f(V):
            o=[]
            for p in V:
                q=min(1,max(0,(zt+.02-p[2])/(zt-zk)*1.25))*(1-stiff); l=min(1,max(0,.5+p[0]/.16)); w={'hips':1-q,'thigh.L':q*l,'thigh.R':q*(1-l)}
                if p[2]<zk+.05: r=min(1,(zk+.05-p[2])/.3)*.45; w={k:v*(1-r) for k,v in w.items()}; w['shin.L']=r*l; w['shin.R']=r*(1-l)
                o.append({n:v for n,v in w.items() if v>.001})
            return o
        return f
    def chain(s,base,names,pts):
        """weights along a chain by projected distance"""
        P=A(pts); cum=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
        def f(V):
            o=[]
            for p in V:
                best=(9,0)
                for i in range(len(P)-1): d=P[i+1]-P[i]; k=min(1,max(0,(p-P[i])@d/(d@d))); e=np.linalg.norm(P[i]+d*k-p); best=min(best,(e,i+k))
                t=best[1]; i=int(min(t,len(names)-1)); fr=t-i; w={names[i]:1.} if i>=len(names)-1 else {names[i]:1-max(0,fr-.5),names[i+1]:max(0,fr-.5)}
                if t<.35: q=t/.35; w={base:1-q,names[0]:q}
                o.append({n:v for n,v in w.items() if v>.001})
            return o
        return f
    # body -------------------------------------------------------------
    def skin_torso(s,z0=None,z1=None,slot=SK,off=0.,n=12,seg=24,uv=2.):
        B=s.B; z0=B.b['leg']-.05 if z0 is None else z0; z1=B.J['head'][2]+.03 if z1 is None else z1; s.wf=s.torso(); s.grid(A([[B.pt(a,z,off) for a in np.arange(seg)/seg*math.tau] for z in np.linspace(z0,z1,n)]),'c',K(slot),cv=True,flip=True,uv=uv)
    def tubew(s,path,rad,slot,seg=12,**k): s.tube(path,rad,'c',K(slot) if np.isscalar(slot) else slot,seg=seg,**k)
    def skin_arm(s,sg,t0=-.1,t1=2.,slot=SK,off=0.):
        s.wf=s.armw(sg); T=np.linspace(max(t0,0),t1,11); P=[s.B.arm(sg,t) for t in T]; R=[s.B.arm_r(t)+off for t in T]
        if t0<0: P=[P[0]-ADIR*A([sg,1,1])*s.B.arm_r(0)*.75]+P; R=[R[0]*.62]+R
        s.tubew(P,R,slot,seg=12)
    def skin_leg(s,sg,t0=-.1,t1=2.,slot=SK,off=0.):
        s.wf=s.legw(sg); T=np.linspace(t0,t1,12); P=[s.B.leg(sg,t)+A([0,.008*math.sin(max(0,t-1)*math.pi),0]) for t in T]; s.tubew(P,[s.B.leg_r(t)+off for t in T],slot,seg=12)
    def hand(s,sg,slot=SK,cuff=None):
        B=s.B; sd='L' if sg>0 else 'R'; s.wf=s.rig('hand.'+sd); q=B.hs(); w=B.J['hand.'+sd]; d=nrm(B.J['handend.'+sd]-w); f=A([0,-1.,0]); f=nrm(f-d*(f@d)); m=np.cross(d,f)*(-sg); m=nrm(m)*1. ; m=m if m[0]*sg<0 else -m
        P=[w-d*.012*q,w+d*.03*q,w+d*.065*q,w+d*.088*q]; R=[]
        for p,(a,b) in zip(P,((.026,.02),(.036,.021),(.04,.02),(.037,.015))): R.append([p+f*math.cos(t)*a*q+m*math.sin(t)*b*q for t in np.arange(10)/10*math.tau])
        s.grid(A(R),'c',K(slot),cv=True,flip=(np.cross(f,m)@d)>0); 
        for i in range(4):
            o=(1.5-i)*.0195*q; k=w+d*.083*q+f*o; L=[.03,.034,.032,.026][i]*q; pth=[k,k+d*L*.75+m*.006*q,k+d*L*.95+m*.024*q,k+d*L*.35+m*.04*q,k-d*L*.15+m*.036*q]; s.tube(pth,A([.0115,.0115,.0108,.01,.007])*q,'c',K(slot),seg=6)
        k=w+d*.028*q+f*.03*q+m*.004*q; s.tube([k,k+f*.02*q+d*.02*q+m*.012*q,k+f*.018*q+d*.045*q+m*.028*q,k+f*.006*q+d*.055*q+m*.042*q],A([.014,.0135,.012,.008])*q,'c',K(slot),seg=6)
    def foot(s,sg,slot=LE,sole=DK,sc=1.,off=0.):
        B=s.B; sd='L' if sg>0 else 'R'; q=B.fs()*sc; f=B.J['foot.'+sd]; tz=B.J['toe.'+sd]
        def w(V): return [{'toe.'+sd:min(1,max(0,(tz[1]+.02-p[1])/.04)),'foot.'+sd:1-min(1,max(0,(tz[1]+.02-p[1])/.04))} for p in V]
        s.wf=w; x=f[0]; Y=[.075,.05,.0,-.06,-.12,-.17,-.2]; W=[.018,.036,.04,.042,.046,.036,.012]; H=[.05,.085,.1,.075,.055,.04,.02]
        s.grid(A([[(x+math.sin(a)*(W[i]*q+off),Y[i]*q+.012,max(.004,(H[i]*q+off)*(.5-.5*math.cos(a))**.8 if True else 0)) for a in np.arange(12)/12*math.tau] for i in range(7)]),'c',K(slot),cv=True,flip=True)
        s.grid(A([[(x+k*(W[i]*q+off+.006),Y[i]*q+.012,z) for k,z in ((-1,.022),(-1,0),(1,0),(1,.022))] for i in range(7)]),'c',K(sole,.8),flip=False)
    def head(s,race=0):
        """anime head: soft jaw, small nose; planar face UVs for the painted face"""
        B=s.B;H=B.H;o=B.J['head']-A([0,0,.012]); s.wf=s.rig('head')
        z=A([0,.008,.022,.045,.075,.108,.14,.172,.2,.225,.242,.25]); w=A([.006,.02,.035,.0545,.069,.0785,.083,.0845,.079,.062,.036,.0]); fr=A([.064,.075,.0845,.0885,.0885,.088,.087,.088,.08,.06,.035,0]); bk=A([.03,.02,.0,-.026,-.06,-.092,-.105,-.107,-.097,-.075,-.045,0])
        if B.name=='brute': w=w*A([2.6,1.9,1.5,1.28,1.14,1.05,1,1,1,1,1,1]); fr=fr+A([.01,.012,.01,.006,0,0,0,0,0,0,0,0])
        if B.name=='stout': w=w*A([2.2,1.6,1.3,1.16,1.08,1.03,1,1,1,1,1,1])
        if B.name=='masc': w=w*A([1.7,1.3,1.14,1.07,1.02,1,1,1,1,1,1,1])
        Z=np.concatenate([np.linspace(0,.03,5)[:-1],np.linspace(.03,.17,18)[:-1],np.linspace(.17,.25,9)]); n=40; P=[];U=[]
        cs=lambda y,q:float(np.interp(q,z,y)); sm=lambda y,q:(cs(y,q-.008)+2*cs(y,q)+cs(y,q+.008))/4 if .01<q<.24 else cs(y,q)
        for q in Z:
            W,F,Bk=sm(w,q),sm(fr,q),sm(bk,q); cy=(F+Bk)/2;ry=(F-Bk)/2; row=[]
            for j in range(n):
                a=j/n*math.tau; a=a-.32*math.sin(a); c,sn=math.sin(a),math.cos(a); e=2.0+.35*max(0,sn); k=(abs(c)**e+abs(sn)**e)**(-1/e); x=W*c*k; y=cy+ry*sn*k
                if sn>0: # face front details
                    y+=.0155*math.exp(-(x/.0085)**2-((q-.083)/.0095)**2)+.007*math.exp(-(x/.007)**2-((q-.1)/.022)**2)
                    y-=.0052*math.exp(-((abs(x)-.036)/.02)**2-((q-.124)/.017)**2); y+=.002*math.exp(-(x/.018)**2-((q-.052)/.006)**2)
                row.append((x,-y,q))
            P.append(row)
        P=A(P); s.grid(P*H+o,'c',K(FACE),cv=True,flip=True,uvs=A([[((p[0]+.0925)/.185,(p[2]-.005)/.185) if p[1]<-.0 else (3+p[0],3) for p in np.vstack([r,r[:1]])] for r in P]))
        s.wf=s.torso(); r=[B.ring(B.J['neck'][2]+t)[0] for t in (0,.05)]; J=B.J; s.tubew([J['neck']-(0,-.0,.05),J['neck']+(0,0,.02),J['head']+(0,.012,.03)],[B.b['tx'][6]*1.05,B.b['tx'][7]*1.0,B.b['tx'][7]*.98],SK,seg=14)
    def ears(s,kind):
        H=s.B.H;o=s.B.J['head']; s.wf=s.rig('head')
        for sg in (-1,1):
            b=o+A([sg*.083,.008,.098])*H
            if kind=='human': s.tube([b+A([0,.0,-.022])*H,b+A([sg*.009,.008,0])*H,b+A([sg*.007,.013,.026])*H],A([.009,.015,.011])*H,'c',K(SK),seg=8,flat=1.7)
            else:
                L,up,wd=dict(elf=(.125,.08,.036),short=(.07,.045,.028),goblin=(.18,.035,.055))[kind]; n=8; P=[]
                for i in range(n): t=i/(n-1); c=b+A([sg*L*t,.045*t+.03*t*t,up*t*t+.012*math.sin(t*3)])*H; ww=wd*math.sin(min(1,t*1.15+.32)*math.pi*.98)**.8*H; P.append([c+A([sg*.0,.0,ww]),c+A([sg*.004,-.012*(1-t),ww*.2])*1,c+A([0,0,-ww*1.05]),c+A([0,.014*(1-t)*H+.004,0])])
                s.grid(A(P),'c',A([[K(SK),K(SK2,.9),K(SK),K(SK)]]*n),cv=True,flip=sg>0)
    def lock(s,P,w,th=.45,slot=HA,tip=HT,up=(0,0,1),seg=6,base=.6):
        """tapered hair lock; uv.y runs root->tip for the painted highlight"""
        P=resample(A(P,float),max(len(P),min(13,2*len(P)+1))); n=len(P); t=np.linspace(0,1,n); prof=(base+(1-base)*np.sin(np.minimum(t*2.2,1)*math.pi/2))*(1-t**2.6)**.9; prof[-1]=.02; T=np.gradient(P,axis=0); R=[]
        for i in range(n): d=nrm(T[i]); u=nrm(A(up)-d*(A(up)@d)); sd=np.cross(d,u); R.append([P[i]+(sd*math.cos(a)+u*math.sin(a)*th)*w*prof[i] for a in np.arange(seg)/seg*math.tau])
        C=A([[K(slot,.9+.1*math.sin(a),t[i]) for a in np.arange(seg)/seg*math.tau] for i in range(n)]); s.grid(A(R),'c',C,cv=True,flip=False,uvs=A([[(j/seg,t[i]) for j in range(seg+1)] for i in range(n)]))
    def scalp(s,phi,az,off=.0):
        H=s.B.H; return s.B.J['head']+A([(.0905+off)*math.sin(phi)*math.sin(az),.007-(.1015+off)*math.sin(phi)*math.cos(az),.122+(.129+off)*math.cos(phi)])*H
    def cap(s,front=1.02,side=1.75,back=2.15,off=.007,slot=HA):
        n=108; P=[]; rag=np.random.default_rng(7).uniform(.25,1,n)
        for i in range(10):
            row=[]
            for j in range(n): a=j/n*math.tau; c=math.cos(a); m=front+(side-front)*(1-max(0,c))**.8 if c>0 else side+(back-side)*(-c)**.7; m+=(.085*rag[j]*max(0,c+.35)*(1 if j%3==1 else -.25) if i==9 else 0); row.append(s.scalp(m*i/9+.001,a,off))
            P.append(row)
        s.wf=s.rig('head'); C=A([[K(slot,.85,i/12) for j in range(n)] for i in range(10)]); s.grid(A(P),'c',C,cv=True,flip=False,uvs=A([[(j/n*6,i/12) for j in range(n+1)] for i in range(10)]))
    def strand(s,az,p0,p1,hang,w,out=.0,sweep=0.,off=.016,curl=0.,th=.42,chain=False,n=6,slot=HA):
        H=s.B.H; pts=[s.scalp(p0+(p1-p0)*t,az+sweep*t*t,off+.006*math.sin(t*3)) for t in np.linspace(0,1,n)]; ups=[]; d=A([math.sin(az+sweep),-math.cos(az+sweep),0]); e=pts[-1]
        if hang>0:
            for k in np.linspace(0,1,5)[1:]: pts.append(e+(d*(out*k-curl*k*k*k)+A([0,0,-1])*hang*k)*H)
        s.wf=s.chain('head',['hair1','hair2','hair3'],[s.B.J[f'hair{i}'] for i in (1,2,3,4)]) if chain else s.rig('head'); s.lock(pts,w*H,th,slot,up=nrm(d+A([0,0,.6])))
    def hair(s,k):
        r=np.random.default_rng(hash(k)%999 if False else sum(map(ord,k))); U=r.uniform
        def fringe(n=7,p1=1.33,w=.024,spread=.95,sw=.0,part=0.):
            for i in range(n): t=-1+2*i/(n-1); a=t*spread+part; s.strand(a,.45,p1+.1*abs(t)+U(-.04,.05),.0,w,sweep=sw+.16*t+U(-.05,.05),off=.02)
        def sides(h=.09,w=.022,a=1.18,p=1.55):
            for sg in (-1,1): s.strand(sg*a,.5,p,h,w,out=.012,sweep=sg*.05,off=.018); s.strand(sg*(a+.3),.5,p,h*.75,w*1.05,out=.018,off=.015)
        def back(n,p1,hang,w,out=.03,curl=0.,chain=False,a0=1.55,jit=.03,off=.018):
            for i in range(n): t=-1+2*i/(n-1) if n>1 else 0; a=math.pi+t*(math.pi-a0); s.strand(a,.35,p1+U(-.06,.06),hang*U(.86,1.1),w,out=out+U(-jit,jit),curl=curl,chain=chain,off=off)
        if k=='bald': return
        if k=='mohawk':
            s.wf=s.rig('head')
            for i in range(9): p=-.75+i*.33; b=s.scalp(abs(p),0 if p<0 else math.pi,.0); d=nrm(b-s.scalp(0,0,-.13)); s.lock([b-d*.01,b+d*.06*s.B.H,b+(d*.14+A([0,.035,.0]))*s.B.H],.032*s.B.H,.5,up=(1,0,0))
            return
        s.cap()
        if k=='short': fringe(7,1.3,.026); sides(.03,.022); back(11,2.0,.05,.03,.02); [s.strand(U(0,6.28),.05,.7+U(0,.3),0,.028,off=.026) for _ in range(9)]
        if k=='spiky':
            fringe(6,1.24,.026,.8,.15); sides(.045,.022)
            for ring,cnt,ln in ((.5,7,.075),(1.0,10,.085),(1.5,10,.08),(1.95,8,.07)):
                for i in range(cnt):
                    a=i/cnt*math.tau+ring; 
                    if math.cos(a)>.45 and ring>.8: continue
                    b=s.scalp(ring,a,.004); d=nrm(s.scalp(ring,a,.1)-b+A([0,.03,.035])); s.wf=s.rig('head'); s.lock([b-d*.012,b+d*ln*.5*s.B.H,b+(d*ln+A([0,.022,-.012]))*s.B.H],.03*s.B.H,.5,up=(0,0,1))
        if k=='bob': fringe(8,1.36,.024,1.); sides(.12,.028,1.22); back(13,2.0,.085,.034,.035,.05)
        if k=='hime': fringe(9,1.33,.022,.9); sides(.17,.03,1.16); back(13,1.9,.46,.034,.03,0.,True)
        if k=='ponytail':
            fringe(6,1.32,.025,.85,.2); sides(.1,.02); back(11,1.9,.0,.032); s.wf=s.rig('head'); b=s.scalp(.95,math.pi,.02); s.tube([b,b+A([0,.03,.012])],.026,'c',K(CO),seg=8); s.wf=s.chain('head',['hair1','hair2','hair3'],[s.B.J[f'hair{i}'] for i in (1,2,3,4)])
            for i in range(8): o=A([U(-.03,.03),U(-.012,.03),U(-.015,.015)]); s.lock([b+A([0,.02,.01]),b+A([0,.075,.022])+o,b+A([0,.1,-.09])+o*1.6,b+A([0,.09,-.25])+o*2.2,b+A([0,.075,-.42*U(.85,1.1)])+o*1.5],.03,.7,up=(0,1,0))
        if k=='twin':
            fringe(8,1.35,.024,1.); sides(.08,.02); back(9,1.9,0,.032)
            for sg in (-1,1):
                b=s.scalp(1.25,math.pi-sg*1.0 if sg>0 else math.pi+1.0,.02); s.wf=s.rig('head'); s.tube([b,b+A([sg*.025,.01,.004])],.022,'c',K(CO),seg=8); s.wf=s.chain('head',['hair1','hair2','hair3'],[s.B.J[f'hair{i}'] for i in (1,2,3,4)])
                for i in range(5): o=A([U(-.02,.02),U(-.02,.02),0]); s.lock([b,b+A([sg*.07,.02,.005])+o,b+A([sg*.1,.03,-.12])+o,b+A([sg*.085,.03,-.27])+o*2,b+A([sg*.1,.035,-.42*U(.85,1.1)])+o],.028,.7,up=(sg,0,0))
        if k=='long': fringe(5,1.42,.028,.95,.0,.25); sides(.24,.028,1.2); back(13,1.85,.36,.036,.05,-.02,True); [s.strand(U(0,6.28),.05,.8,0,.03,off=.024) for _ in range(6)]
        if k=='swept':
            for i in range(9): t=-1+2*i/8; s.strand(math.pi+t*2.6,1.35 if abs(t)>.7 else .9,.2,0,.03,off=.026,sweep=0) if False else None
            for i in range(11): a=(-1+2*i/10)*1.15; b0=s.scalp(1.08,a,.01); s.wf=s.rig('head'); s.lock([b0,s.scalp(.62,a*.9,.035),s.scalp(.1,0,.035)+A([math.sin(a)*.05,.02,0]),s.scalp(.9,math.pi-a*.7,.03),s.scalp(1.6,math.pi-a*.75,.03),s.scalp(2.0,math.pi-a*.75,.05)],.028*s.B.H,.45,up=(0,0,1))
            back(9,2.05,.12,.032,.04); sides(.02,.02,1.35,1.4)
        if k=='topknot':
            back(11,2.0,.05,.03,.01); sides(.05,.018); fringe(4,1.2,.018,.7); b=s.scalp(.35,math.pi,.015); s.wf=s.rig('head'); s.tube([b-A([0,0,.01]),b+A([0,.012,.04])],.02,'c',K(CO),seg=8); [s.lock([b+A([0,.01,.035]),b+A([math.sin(a)*.03,.02+math.cos(a)*.02,.085]),b+A([math.sin(a)*.06,.05+math.cos(a)*.03,.12]),b+A([math.sin(a)*.085,.1+math.cos(a)*.03,.1])],.02,.6,up=(0,0,1)) for a in np.arange(6)/6*math.tau]
        if k=='buns':
            fringe(8,1.34,.023,.95); sides(.13,.022); back(11,1.95,.02,.03); 
            for sg in (-1,1): b=s.scalp(.85,sg*1.75,.035); s.wf=s.rig('head'); s.lathe([(0,-.034),(.03,-.026),(.041,0),(.03,.026),(0,.034)],'c',K(HA),b,seg=12,sharp=False); s.tube([b+A([math.cos(t)*.036,math.sin(t)*.036,-.022]) for t in np.linspace(0,math.tau,13)],.008,'c',K(CO),seg=5)
        if k=='braids':
            fringe(6,1.36,.025,.9,-.15); sides(.05,.02); back(9,1.95,.02,.032)
            for sg in (-1,1):
                b=s.scalp(1.75,sg*1.9,.02); s.wf=s.rig('chest') if False else s.rig('head')
                for i in range(9): c=b+A([sg*(.012+.01*math.sin(i)),-.012*i*.6,-.036*i]); s.lathe([(0,-.024),(.021,-.012),(.024,.004),(.012,.022),(0,.024)],'c',K(HA if i<8 else CO,1,i/9),c,seg=7,sharp=False)
        if k=='wild': 
            for i in range(30): a=i*2.4; ph=.35+1.75*math.sqrt((i+1)/30); 
            fringe(5,1.28,.03,.9,.2)
            for i in range(26):
                a=1.0+(math.tau-2.0)*((i*.618)%1); ph=.5+1.5*((i*.37)%1); b=s.scalp(ph,a,.0); d=nrm(s.scalp(ph,a,.1)-b+A([0,.05,-.02])); s.wf=s.rig('head'); s.lock([b,b+d*.07*s.B.H,b+(d*.13+A([0,.04,-.05]))*s.B.H,b+(d*.16+A([0,.07,-.14]))*s.B.H],.036*s.B.H,.55,up=(0,0,1))
    def beard(s,k):
        H=s.B.H;o=s.B.J['head']; s.wf=s.rig('head'); r=np.random.default_rng(5)
        n,L=dict(full=(15,.2),braid=(11,.12),short=(13,.055))[k]
        for i in range(n): t=-1+2*i/(n-1); b=o+A([t*.068,-.078+.062*t*t,.03+.062*t*t])*H; l=L*(1-.6*abs(t))*r.uniform(.85,1.1); s.lock([b,b+A([t*.012,-.022,-.03])*H,b+A([-t*.01,-.018,-.03-l*.6])*H,b+A([-t*.02,.0,-.03-l])*H],.024*H,.6,up=(0,-1,0))
        for sg in (-1,1): b=o+A([sg*.006,-.096,.06])*H; s.lock([b,b+A([sg*.026,-.012,.002])*H,b+A([sg*.055,.002,-.022])*H,b+A([sg*.066,.01,-.055])*H],.013*H,.8,up=(0,-1,0))
        if k=='braid': [s.lathe([(0,-.022),(.02,-.01),(.022,.004),(.01,.02),(0,.022)],'c',K(HA if i<5 else GO),o+A([0,-.088+.004*i,-.06-.034*i])*H,seg=8,sharp=False) for i in range(6)]
    def horns(s,k):
        H=s.B.H; s.wf=s.rig('head'); 
        def hn(b,p,r,n=10):
            P=[b+A(q)*H for q in p]; t=np.linspace(0,1,len(P)); tt=np.linspace(0,1,n); Q=A([[np.interp(x,t,[q[c] for q in P]) for c in range(3)] for x in tt]); Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4; s.tube(Q,[r*H*(1-x)**.8*(1+.09*((i%2)*2-1)*(x<.7))+.001 for i,x in enumerate(tt)],'c',A([[K(HO,.75+.35*x)]*8 for x in tt]),seg=8)
        for sg in (-1,1):
            f=s.scalp(.78,sg*.55,-.004); sd=s.scalp(1.0,sg*1.15,-.006)
            if k=='oni': hn(f,[(0,0,0),(sg*.012,-.03,.045),(sg*.012,-.028,.1)],.02)
            if k=='big': hn(f,[(0,0,0),(sg*.05,-.05,.05),(sg*.085,-.06,.13),(sg*.06,-.03,.22)],.032,14)
            if k=='demon': hn(sd,[(0,0,0),(sg*.07,.0,.035),(sg*.105,.03,.1),(sg*.07,.05,.18),(sg*.03,.04,.21)],.027,14)
            if k=='dragon': hn(s.scalp(.8,sg*.95,-.004),[(0,0,0),(sg*.03,.06,.05),(sg*.05,.15,.075),(sg*.05,.23,.13)],.024,12); hn(s.scalp(1.2,sg*1.5,-.004),[(0,0,0),(sg*.03,.05,.005),(sg*.04,.1,.02)],.013)
            if k=='antler': 
                b=s.scalp(.6,sg*.8,-.004); hn(b,[(0,0,0),(sg*.06,.03,.09),(sg*.13,.03,.17),(sg*.12,.0,.29)],.017,12); hn(b,[(sg*.05,.026,.08),(sg*.06,-.03,.14),(sg*.05,-.05,.19)],.011); hn(b,[(sg*.115,.03,.15),(sg*.19,.03,.19),(sg*.21,.01,.25)],.011); hn(b,[(sg*.125,.02,.2),(sg*.08,.02,.26)],.008)
        if k=='single': hn(s.scalp(.95,0,-.004),[(0,0,0),(0,-.04,.05),(0,-.05,.13)],.024)
    def foxears(s,big=1.):
        H=s.B.H; s.wf=s.rig('head')
        for sg in (-1,1):
            b=s.scalp(.52,sg*1.25,-.012); tip=b+A([sg*.035,.004,.135*big])*H
            for (sl,wd,f) in ((FU,.05*big,0),(SK2,.03*big,-.011)):
                P=[];C=[]
                for i in range(6): t=i/5; c=b+(tip-b)*t+A([sg*.012*math.sin(t*3),f*(1-t),0])*H; w=wd*(1-t)**.75*H+.0008; P.append([c+A([math.cos(a)*w,-math.sin(a)*w*(.45 if f==0 else .25),0]) for a in np.arange(8)/8*math.tau]); C.append([K(FT if (sl==FU and t>.7) else sl,1 if f==0 else .95)]*8)
                Cc=A(C); 
                if sl==FU: Cc[:,:,0]=A(K(FU))[0]
                s.grid(A(P),'c',Cc,cv=True,flip=False)
    # accessories on the head
    def headgear(s,k):
        H=s.B.H;o=s.B.J['head']; s.wf=s.rig('head')
        if k=='halo': c=o+A([0,.1,.2])*H; s.tube([c+A([math.cos(t)*.2,0,math.sin(t)*.2]) for t in np.linspace(0,math.tau,33)],.0085,'c',K(GL),seg=6,caps=False); [s.lathe([(.009,-.03),(.013,.0),(0,.075)],'c',K(GL),c+A([math.cos(t)*.21,0,math.sin(t)*.21]),seg=5,R=frame((math.cos(t),0,math.sin(t)))) for t in np.arange(12)/12*math.tau]
        if k=='sunhalo': c=o+A([0,.12,.16])*H; [s.tube([c+A([math.cos(t)*r,0,math.sin(t)*r]) for t in np.linspace(0,math.tau,41)],w,'c',K(g),seg=6,caps=False) for r,w,g in ((.24,.014,GO),(.3,.006,GL))]; [s.lathe([(.016,0),(.024,.05),(0,.2 if i%2==0 else .11)],'c',K(GO if i%2==0 else GL),c+A([math.cos(t)*.25,0,math.sin(t)*.25]),seg=4,R=frame((math.cos(t),0,math.sin(t)))) for i,t in enumerate(np.arange(16)/16*math.tau)]
        if k=='broken': c=o+A([0,.1,.22])*H; [s.tube([c+A([math.cos(t)*.21,0,math.sin(t)*.21]) for t in np.linspace(a,b,12)],.011,'c',K(g),seg=6) for a,b,g in ((-.3,1.35,GL),(1.6,3.5,GL2))]; [s.rock(c+A([math.cos(t)*.225,0,math.sin(t)*.225]),(.016,.012,.02),'c',K(GL2),seed=i,sub=1) for i,t in enumerate((1.42,1.55,3.65,3.9,-.5))]
        if k=='kasa': s.lathe([(.27*H,.155*H),(.18*H,.21*H),(.08*H,.262*H),(0,.285*H)],'c',K(WD),o,seg=22,sharp=False); s.lathe([(0,.27*H),(.08*H,.25*H),(.27*H,.148*H)],'c',K(DK),o,seg=22,sharp=False); s.tube([o+A([math.cos(t)*.27,math.sin(t)*.27,.151])*H for t in np.linspace(0,math.tau,25)],.006,'c',K(CC),seg=5,caps=False)
        if k=='kabuto':
            s.cap(.95,1.5,1.9,.026,LA); [s.lock([s.scalp(.02,a,.03),s.scalp(.5,a,.036),s.scalp(1.0,a,.036),s.scalp(1.35,a,.034)],.006,1.,GO,GO,seg=4) for a in np.arange(10)/10*math.tau]
            for i in range(4): R=[(1.0+.5*i/3,1.62+.12*i)]; s.grid(A([[s.scalp(1.55+.14*i+.14*j,a,.034+.02*i+.016*j) for a in np.linspace(1.0,math.tau-1.0,18)] for j in (0,1)]),'c',K(LA,.85+.1*(i%2)),flip=True,two=True)
            s.grid(A([[s.scalp(1.0+j*.12,a,.03+j*.05) for a in np.linspace(-1.05,1.05,12)] for j in (0,1)]),'c',K(LA),flip=True,two=True)
            for sg in (-1,1): b=s.scalp(.95,sg*.2,.035); s.lock([b,b+A([sg*.05,-.02,.08])*H,b+A([sg*.12,-.02,.17])*H,b+A([sg*.13,-.01,.27])*H],.022*H,.3,GO,GO,up=(0,-1,0))
            s.lathe([(0,-.006),(.03*H,-.006),(.03*H,.006),(0,.006)],'c',K(GO),s.scalp(.98,0,.042),seg=14,R=rotx(math.pi/2-.3))
        if k=='hood':
            P=[];n=22
            for j in range(9):
                ph=2.45*j/8+.05; P.append([s.scalp(ph if abs(a-math.pi)<2.0 else ph*.0+min(ph,.98+.0),a,.034+.012*math.sin(ph)) for a in np.linspace(.62,math.tau-.62,n)])
            s.grid(A(P),'c',K(CA),flip=True,two=True); E=[s.scalp(p,a,.04) for p,a in [(2.45-.18*i,.62) for i in range(9)]]+[s.scalp(.9,a,.045) for a in np.linspace(.55,-.55,7)]+[s.scalp(1.0+.18*i,-.62,.04) for i in range(9)]; s.tube(E,.014,'c',K(CC),seg=6)
        if k=='crown': s.tube([s.scalp(1.0,a,.018) for a in np.linspace(0,math.tau,25)],.007,'c',K(GO),seg=6,caps=False); [s.lathe([(.013,0),(.017,.02),(0,.07+.05*math.cos(a)**2)],'c',K(GO),s.scalp(.97,a,.018),seg=5) for a in np.linspace(-1.4,1.4,7)]; s.lathe([(0,-.018),(.012,0),(0,.018)],'c',K(GL),s.scalp(1.0,0,.028),seg=6)
        if k=='wreath': [s.lock([s.scalp(1.0+.06*(i%2),a,.014),s.scalp(.95,a+.12,.03),s.scalp(.9,a+.24,.04)],.017*H,.25,CB_,CB_) for i,a in enumerate(np.linspace(0,math.tau,22)[:-1])]; [s.lathe([(0,0),(.011,.006),(0,.014)],'c',K(GL2),s.scalp(1.0,a,.028),seg=6) for a in np.linspace(0,math.tau,8)[:-1]]
        if k=='band': s.tube([s.scalp(1.1 if math.cos(a)>0 else 1.3,a,.016) for a in np.linspace(0,math.tau,25)],.012,'c',K(CO),seg=6,caps=False,flat=.5); [s.lock([s.scalp(1.3,math.pi,.02),s.scalp(1.3,math.pi,.05)+A([sg*.03,.03,-.05])*H,s.scalp(1.3,math.pi,.05)+A([sg*.05,.07,-.16])*H],.016*H,.2,CO,CO,up=(0,1,0)) for sg in (-1,1)]
        if k in('mask_oni','mask_hollow','mask_fox'):
            P=[]
            for i in range(11):
                q=.012+.158*i/10; W=np.interp(q,[0,.03,.075,.12,.17],[.028,.052,.076,.088,.09]); P.append([o+A([W*math.sin(a),-(.104+(.028 if k=='mask_fox' else .008)*math.exp(-(a/.28)**2-((q-.07)/.03)**2))*math.cos(a)**.75+.0,q])*H for a in np.linspace(-1.32,1.32,15)])
            sl={'mask_oni':LA,'mask_hollow':WH,'mask_fox':WH}[k]; s.grid(A(P),'c',K(sl),flip=False,two=True)
            for sg in (-1,1): e=o+A([sg*.035,-.104,.118])*H; s.lathe([(0,0),(.016*H,0),(.012*H,.006),(0,.007)],'c',K(DK,.4),e,seg=10,R=rotx(math.pi/2)@A([[1.4,0,0],[0,.55,0],[0,0,1]])); s.lathe([(0,0),(.007*H,.002),(0,.01)],'c',K(GL),e+A([0,-.004,0]),seg=8,R=rotx(math.pi/2))
            if k=='mask_oni': 
                for sg in (-1,1): b=o+A([sg*.028,-.115,.03])*H; s.lathe([(.009*H,0),(.006*H,.02),(0,.045*H)],'c',K(HO),b,seg=6); b=o+A([sg*.04,-.1,.16])*H; s.lock([b,b+A([sg*.02,-.03,.04])*H,b+A([sg*.03,-.02,.1])*H],.018*H,.9,HO,HO,up=(0,-1,0)); s.lock([o+A([sg*.008,-.116,.128])*H,o+A([sg*.035,-.118,.15])*H,o+A([sg*.066,-.1,.17])*H],.011*H,.7,DK,DK,up=(0,-1,0))
                s.box(o+A([0,-.112,.04])*H,(.06*H,.012,.016*H),'c',K(WH),bev=.003)
            if k=='mask_hollow': s.box(o+A([.0,-.115,.09])*H,(.007,.006,.13*H),'c',K(GL2),R=roty(.25),bev=.001); s.box(o+A([.022,-.107,.07])*H,(.005,.006,.07*H),'c',K(GL2),R=roty(-.5),bev=.001)
            if k=='mask_fox':
                for sg in (-1,1): b=o+A([sg*.05,-.085,.165])*H; s.lathe([(.024*H,0),(.016*H,.04*H),(0,.085*H)],'c',K(WH),b,seg=4,R=roty(sg*.3)); s.lock([o+A([sg*.02,-.119,.055])*H,o+A([sg*.045,-.108,.065])*H,o+A([sg*.07,-.085,.085])*H],.006*H,.6,CO,CO,up=(0,-1,0))
        if k=='tusks': [s.lathe([(.0085*H,0),(.007*H,.012),(0,.034*H)],'c',K(HO),o+A([sg*.021,-.09,.034])*H,seg=6,R=roty(sg*.2)@rotx(.25)) for sg in (-1,1)]
        if k=='flame':
            r=np.random.default_rng(2)
            for i in range(16): a=i*2.4; b=s.scalp(.2+.9*((i*.37)%1),a if math.cos(a)<.5 else math.pi-a,.0); d=nrm(b-s.scalp(0,0,-.13)); s.lock([b,b+d*.05+A([0,.01,.03]),b+d*.07+A([0,.03,.1]),b+d*.04+A([0,.05,.19*r.uniform(.7,1.2)])],.03*H,.8,GL,GL,up=(0,1,0))
    # back pieces ------------------------------------------------------
    def wings(s,k):
        J=s.B.J
        for sg,sd in ((1,'L'),(-1,'R')):
            kk=k if k!='eclipse' else ('feather' if sg>0 else 'bat'); a,b,c=J['wing1.'+sd],J['wing2.'+sd],J['wing3.'+sd]; s.wf=s.chain('chest',['wing1.'+sd,'wing2.'+sd],[a,b,c+A([sg*.2,0,-.1])])
            if kk in('feather','light'):
                sl,tp=(FE,FE) if kk=='feather' else (GL,GL); s.tube([a,a+(b-a)*.5+A([0,0,.06]),b,c],[.03,.036,.03,.012],'c',K(sl),seg=8)
                for layer,(n,L,w,o) in enumerate(((11,.62,.05,0),(10,.4,.045,-.02),(9,.22,.04,-.035))):
                    for i in range(n): t=i/(n-1); p=(a+(b-a)*min(1,t*2)) if t<.5 else b+(c-b)*(t*2-1); d=nrm(A([sg*(.15+1.0*t*t),.12,-1+.75*t*t*t])); l=L*(.55+.6*math.sin(t*2.4+.4)); s.lock([p+A([0,o,0]),p+d*l*.35+A([0,o+.01,0]),p+d*l*.75+A([0,o+.02,0]),p+d*l+A([sg*.02,o+.02,0])],w,.16,sl,tp,up=(0,-1,0),seg=5,base=.5)
            else:
                sl=WM if kk!='crystal' else GL2; bone=SC if kk=='dragon' else (HO if kk=='bat' else GL); tipz=[]; F=[(1.35,.42),(1.5,-.05),(1.22,-.5),(.8,-.72),(.32,-.62)]
                s.tube([a,a+(b-a)*.5+A([0,.02,.07]),b],[.034,.03,.026],'c',K(bone),seg=7); s.lathe([(.016,0),(.01,.04),(0,.1)],'c',K(HO),b,seg=6); T=[a+A([sg*x-(a[0]),.24,z]) for x,z in F]
                for q in T: m=(b+q)/2+A([0,-.02,.07]); s.tube([b,m,q],[.02,.014,.003],'c',K(bone),seg=6)
                fan=[b]; edge=[]
                for i in range(5):
                    q=T[i]; edge.append(q)
                    if i<4: edge.append((T[i]+T[i+1])/2*.86+b*.14)
                edge.append(a+A([sg*.02,.03,-.28])); G=[]
                for t in np.linspace(0,1,5): G.append([b+(e-b)*t+A([0,(.05*math.sin(t*3.1)*(1 if i%2 else .2)),.07*math.sin(t*3.1)*(0 if i%2 else 1)]) for i,e in enumerate(edge)])
                s.grid(A(G),'c',A([[K(sl,.65+.4*t) for _ in edge] for t in np.linspace(0,1,5)]),two=True); s.grid(A([[a+(b-a)*t+A([0,.02,.05*math.sin(t*3.1)]) for t in np.linspace(0,1,5)],[a+A([sg*.02,.03,-.28])+(b-(a+A([sg*.02,.03,-.28])))*t for t in np.linspace(0,1,5)]]),'c',K(sl,.8),two=True)
    def tail(s,k,n=1):
        J=s.B.J; P0=[J[f'tail{i}'] for i in range(1,7)]; s.wf=s.chain('hips',[f'tail{i}' for i in range(1,6)],P0)
        if k=='fox':
            for i in range(n):
                a=0 if n==1 else (-1+2*i/(n-1))*.95; P=[P0[0]+A([0,-.05,0])]+[p+A([math.sin(a)*.13*j**1.25,.02*j-.0,.035*j*j*(.45+.55*math.cos(a))-.02*abs(a)*j]) for j,p in enumerate(P0)]; r=A([.022,.04,.07,.092,.096,.07,.006])*(1 if n<4 else .85); Q=A([[np.interp(x,range(7),[q[c] for q in P]) for c in range(3)] for x in np.linspace(0,6,14)]); Q[1:-1]=(Q[:-2]+2*Q[1:-1]+Q[2:])/4; R=np.interp(np.linspace(0,6,14),range(7),r)
                s.tube(Q[:11],R[:11],'c',K(FU),seg=10,caps=False); s.tube(Q[9:],R[9:]*1.04,'c',K(FT),seg=10)
                for j in range(9): t=3+j; b=Q[t]; d=nrm(Q[t+1]-Q[t]); a2=j*2.4; o=nrm(np.cross(d,(math.cos(a2),0,math.sin(a2)))); s.lock([b+o*R[t]*.6,b+o*R[t]*1.12+d*.04,b+o*R[t]*1.1+d*.11],.034,.6,FU if t<9 else FT,FT,up=o)
        if k in('dragon','demon'):
            r=[.075,.062,.05,.038,.025,.008] if k=='dragon' else [.026,.022,.018,.015,.012,.01]; P=[P0[0]+A([0,-.06,.0])]+P0[1:]; Q=A([[np.interp(x,range(6),[q[c] for q in P]) for c in range(3)] for x in np.linspace(0,5,14)]); R=np.interp(np.linspace(0,5,14),range(6),r)*(s.B.b['leg_r']**.5); s.tube(Q,R,'c',K(SC if k=='dragon' else SK),seg=10)
            if k=='dragon': [s.lathe([(.022*(1-i/15),0),(.012*(1-i/15),.03),(0,.075*(1-i/16))],'c',K(HO),Q[i]+A([0,0,R[i]*.85]),seg=5,R=rotx(-.4)) for i in range(1,13)]
            else: e=Q[-1]; s.grid(A([[e+A([0,-.02,0]),e+A([0,.0,.0]),e+A([0,-.02,0])],[e+A([-.05,.02,.0]),e+A([0,.03,.012]),e+A([.05,.02,0])],[e+A([0,.13,-.02])]*3]),'c',K(HO),two=True)
