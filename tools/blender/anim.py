"""Animation library: poses are hand/foot targets in body units, solved with two-bone IK for each build and baked at 30 fps.
Pose space: x = character's left, f = forward, u = up. Hands are in arm lengths from the mid-shoulder point and follow the chest."""
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from outfits import *
from mathutils import Quaternion,Matrix as MX
from bpy_extras import anim_utils
FPS=30; D=math.radians
def X(v): return A([v[0],-v[1],v[2]])
def RX(a): c,s=math.cos(a),math.sin(a); return A([[1,0,0],[0,c,-s],[0,s,c]])
def RY_(a): c,s=math.cos(a),math.sin(a); return A([[c,0,s],[0,1,0],[-s,0,c]])
def RZ(a): c,s=math.cos(a),math.sin(a); return A([[c,-s,0],[s,c,0],[0,0,1]])
def eul(p): return RZ(D(p[1]))@RX(D(p[0]))@RY_(D(p[2]))
def basis(d,u): d=nrm(d); u=A(u)-d*(A(u)@d); u=nrm(u); return np.stack([d,u,np.cross(d,u)],1)
def q2(R): return MX(R.tolist()).to_quaternion()
def aa(ax,an): return A(MX.Rotation(an,3,ax.tolist()))
BASE=dict(H=(0,0,0),HR=(0,0,0),C=(0,0,0),L=(0,0,0),RH=(-.52,.08,-.95),RB=(0,1,-.1),RE=(-.3,.05,-1),LH=(.52,.08,-.95),LB=(0,1,-.1),LE=(.3,.05,-1),LG=(0,),LO=(-.12,),RF=(-.13,0,0),RT=(-10,0,0),LF=(.13,0,0),LT=(10,0,0),RP=(-.6,-1,-.5),LP=(.6,-1,-.5),RY=(0,),SR=(0,0),SL=(0,0),KO=(.25,))
KEYS=list(BASE)
def flat(p): return np.concatenate([A(p[k],float) for k in KEYS])
def unflat(v):
    o={};i=0
    for k in KEYS: n=len(BASE[k]); o[k]=v[i:i+n]; i+=n
    return o
def pchip(T,V,t):
    T=A(T,float);n=len(T); h=np.diff(T); d=np.diff(V,axis=0)/h[:,None]; m=np.zeros_like(V)
    for i in range(1,n-1): a,b=d[i-1],d[i]; w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; ok=a*b>0; m[i]=np.where(ok,(w1+w2)/(w1/np.where(ok,a,1)+w2/np.where(ok,b,1)),0)
    i=min(n-2,max(0,int(np.searchsorted(T,t,'right'))-1)); s=min(1,max(0,(t-T[i])/h[i])); a,b=V[i],V[i+1]; return (2*s**3-3*s*s+1)*a+(s**3-2*s*s+s)*h[i]*m[i]+(-2*s**3+3*s*s)*b+(s**3-s*s)*h[i]*m[i+1]
class Solver:
    def __init__(s,B):
        s.B=B;J=s.J=B.J;b=B.b; s.a=b['arm']+b['fore']; s.l=b['leg']; q=B.hs(); s.mid=A([0,.008,B.zs]); s.bones=['root','hips','spine','chest','neck','head']+[f'{n}.{q_}' for q_ in 'LR' for n in ('shoulder','upperarm','forearm','hand','thigh','shin','foot','toe')]; s.fist={}
        for sd,sg in (('L',1),('R',-1)): d=ADIR*A([sg,1,1]); m=nrm(np.cross(d,(0,-1,0))); m=m if m[0]*sg<0 else -m; s.fist[sd]=(d*.074+m*.024)*q; s.__dict__['hd'+sd]=basis((0,-1,0),d)
    def two(s,a,t,p,L1,L2):
        d=t-a; D_=np.linalg.norm(d); D_=max(abs(L1-L2)+.01,min(D_,(L1+L2)*.997)); d=nrm(d); c=(L1*L1+D_*D_-L2*L2)/(2*L1*D_); h=math.sqrt(max(0,1-c*c)); u=A(p)-d*(A(p)@d); u=nrm(u); e=a+(d*c+u*h)*L1; return e,a+d*D_,u
    def solve(s,P):
        J=s.J;G={};R={}; R['root']=RZ(D(P['RY'][0])); hp=J['hips']+X(P['H'])*s.l; G['hips']=R['root']@hp; R['hips']=R['root']@eul(P['HR']); c=A(P['C']); Rs=eul(c*.45); R['spine']=R['hips']@Rs; R['chest']=R['spine']@eul(c*.55)
        G['spine']=G['hips']+R['hips']@(J['spine']-J['hips']); G['chest']=G['spine']+R['spine']@(J['chest']-J['spine'])
        look=R['root']@eul(P['L']); qc=q2(R['chest']); ql=q2(look); R['neck']=A(qc.slerp(ql,.4).to_matrix()); R['head']=A(qc.slerp(ql,.85).to_matrix()); M=G['chest']+R['chest']@(s.mid-J['chest'])
        def tgt(v): return M+R['chest']@(X(v)*s.a)
        hr=R['chest']@basis(X(P['RB']),X(P['RE']))@s.hdR.T; pr=tgt(P['RH']); hl=R['chest']@basis(X(P['LB']),X(P['LE']))@s.hdL.T; pl=tgt(P['LH']); g=P['LG'][0]
        if g>.001:
            f=hr@s.hdR[:,0]; gp=pr+f*P['LO'][0]*s.B.hs(); e=hr@s.hdR[:,1]; side=np.cross(f,e); hg=basis(f,nrm(e*.75+R['chest']@A([.0,0,0])))@s.hdL.T; pl=pl+(gp-pl)*g; hl=A(q2(hl).slerp(q2(hg),min(1,g)).to_matrix())
        for sd,sg,p,h in (('R',-1,pr,hr),('L',1,pl,hl)):
            wr=p-h@s.fist[sd]; sh0=J['upperarm.'+sd]; base=G['chest']+R['chest']@(J['shoulder.'+sd]-J['chest']); arm0=nrm(R['chest']@(ADIR*A([sg,1,1]))); S0=base+R['chest']@(sh0-J['shoulder.'+sd]); dr=nrm(wr-S0); rot=MX.Rotation(0,3,'X').to_quaternion().slerp(Vector(arm0.tolist()).rotation_difference(Vector(dr.tolist())),.2); ex=P['S'+sd]; Rsh=A(rot.to_matrix())@R['chest']@RY_(D(-sg*ex[0]))@RZ(D(sg*ex[1])); R['shoulder.'+sd]=Rsh
            S=base+Rsh@(sh0-J['shoulder.'+sd]); L1=np.linalg.norm(J['forearm.'+sd]-sh0); L2=np.linalg.norm(J['hand.'+sd]-J['forearm.'+sd]); pole=R['chest']@X(P['RP'] if sd=='R' else P['LP']); el,wr,u=s.two(S,wr,pole,L1,L2)
            d1=J['forearm.'+sd]-sh0;d2=J['hand.'+sd]-J['forearm.'+sd]; R['upperarm.'+sd]=basis(el-S,u)@basis(d1,(0,1,0)).T; Rf=basis(wr-el,u)@basis(d2,(0,1,0)).T
            f=h@A([0,-1.,0]); ff=Rf@A([0,-1.,0]); ax=nrm(wr-el); f=f-ax*(f@ax); 
            if np.linalg.norm(f)>.15: an=math.atan2(np.cross(ff,f)@ax,ff@f); Rf=aa(ax,max(-1.2,min(1.2,an*.55)))@Rf
            R['forearm.'+sd]=Rf; R['hand.'+sd]=h
        for sd,sg in (('R',-1),('L',1)):
            ft=P[sd+'F'];tr=P[sd+'T']; an=X(ft)*s.l; an=R['root']@(an+A([0,J['foot.'+sd][1],J['foot.'+sd][2]])); Rft=R['root']@RZ(D(tr[0]))@RX(D(tr[1]))@RY_(D(tr[2])); hj=G['hips']+R['hips']@(J['thigh.'+sd]-J['hips']); kp=R['root']@RZ(D(tr[0]*.8))@A([sg*P['KO'][0],-1,0.]); d1=J['shin.'+sd]-J['thigh.'+sd];d2=J['foot.'+sd]-J['shin.'+sd]; k,an,u=s.two(hj,an,kp,np.linalg.norm(d1),np.linalg.norm(d2)); R['thigh.'+sd]=basis(k-hj,u)@basis(d1,(0,-1,0)).T; R['shin.'+sd]=basis(an-k,u)@basis(d2,(0,-1,0)).T; R['foot.'+sd]=Rft; R['toe.'+sd]=Rft@RX(D(-max(0,min(50,tr[1]))*.75))
        out={}
        for b in s.bones: p=PARENT.get(b); out[b]=q2((R[p].T if p else np.eye(3))@R[b])
        return out,G['hips'],R['root']
CL={}; META={}
def clip(name,L,keys=None,fn=None,base=None,loop=False,hit=None,move=0.,spd=0.,end=None):
    """keys: [(t, changes)], each key inherits the previous one"""
    b=dict(BASE); b.update(base or {})
    if keys:
        T=[];V=[];cur=dict(b)
        for t,ch in keys:
            if ch is END_: cur=dict(b)
            elif ch: cur={**cur,**ch}
            T.append(t);V.append(flat(cur))
        if T[0]>0: T=[0]+T;V=[flat(b)]+V
        if T[-1]<L: T.append(L); V.append(V[-1])
        f=lambda t: unflat(pchip(T,A(V),t))
    else: f=lambda t: {k:A(v,float) for k,v in {**b,**fn(t/L)}.items()}
    CL[name]=(L,f); META[name]=dict(name=name,len=round(L,3),loop=loop,h0=hit[0] if hit else 0,h1=hit[1] if hit else 0,move=move,spd=spd)
END_='end'; TA=math.tau; sn=lambda x:math.sin(x*TA); cs=lambda x:math.cos(x*TA)
def mix(a,b): return {**a,**b}
# ---- stances ---------------------------------------------------------------------
FT=dict(H=(0,0,-.05),RF=(-.15,.17,0),RT=(-8,0,0),LF=(.16,-.2,0),LT=(32,0,0))
FTL=dict(H=(0,0,-.05),LF=(.15,.17,0),LT=(8,0,0),RF=(-.17,-.2,0),RT=(-32,0,0))
ST=dict(
 kat=mix(FT,dict(HR=(4,8,0),C=(4,-6,0),RH=(-.1,.6,-.55),RB=(.08,.84,.55),RE=(.05,.5,-.85),LG=(1,),LO=(-.125,),LP=(.8,-.4,-.7),RP=(-.8,-.4,-.7))),
 dual=mix(FTL,dict(H=(0,0,-.1),HR=(10,-14,0),C=(8,-6,0),RH=(-.42,.42,-.5),RB=(.35,.8,.45),RE=(-.2,.5,-.8),LH=(.3,.7,-.35),LB=(-.45,.75,.5),LE=(.2,.6,-.75))),
 great=mix(FTL,dict(H=(0,0,-.08),HR=(8,-20,0),C=(5,-10,0),RH=(-.34,.32,-.62),RB=(.55,.62,.5),RE=(.2,.6,-.75),LG=(1,),LO=(.33,),LP=(.9,-.2,-.6),RP=(-.8,-.8,-.3))),
 shield=mix(FTL,dict(HR=(4,-18,0),C=(4,-4,0),RH=(-.55,.32,-.5),RB=(.2,.75,.6),RE=(-.1,.6,-.75),LH=(.18,.62,-.3),LB=(-.1,.15,1),LE=(-.75,.62,-.1),LP=(1,-.2,-.8))),
 bow=mix(FTL,dict(HR=(2,-28,0),C=(2,-10,0),LH=(.42,.55,-.55),LB=(-.1,.25,1),LE=(.1,1,-.3),RH=(-.42,.3,-.62),RB=(.2,1,-.2),RE=(0,-.2,-1))),
 staff=mix(FTL,dict(HR=(2,-16,0),C=(2,-4,0),RH=(-.52,.42,-.42),RB=(.12,.28,1),RE=(-.2,1,-.2),LH=(.34,.42,-.62),LB=(-.7,.7,.2),LE=(.0,.7,.7))),
 fist=mix(FTL,dict(H=(0,0,-.09),HR=(6,-22,0),C=(6,-6,0),RH=(-.28,.45,-.25),RB=(.75,.3,.55),RE=(-.2,.8,.6),LH=(.24,.66,-.2),LB=(-.7,.3,.6),LE=(.1,.85,.5),LP=(.7,-.3,-1),RP=(-.7,-.3,-1))),
 rap=mix(FT,dict(HR=(3,26,0),C=(2,10,0),RH=(-.3,.72,-.35),RB=(-.5,.83,.26),RE=(-.3,.35,-.9),LH=(.46,-.18,-.35),LB=(-.3,.6,.6),LE=(.5,-.5,.6),LP=(1,-.6,.2))),
 spear=mix(FTL,dict(H=(0,0,-.08),HR=(6,-34,0),C=(4,-14,0),RH=(-.42,.12,-.5),RB=(.42,.9,.02),RE=(0,.1,-1),LG=(1,),LO=(.42,),LP=(.8,-.2,-.8),RP=(-.8,-.9,.2))),
)
def stance(k):
    b=ST[k]; g=A(b.get('LH',BASE['LH']))
    def f(p): s=sn(p); s2=sn(p-.12); return mix(b,dict(H=tuple(A(b['H'])+A([0,0,-.008+.008*s])),C=tuple(A(b['C'])+A([1.6*s,0,0])),RH=tuple(A(b['RH'])+A([0,0,.018*s2])),LH=tuple(g+A([0,0,.018*s2]))))
    return f
POSE=dict(H=(-.035,0,-.012),HR=(0,-12,-4),C=(-3,14,5),L=(0,20,0),RF=(-.13,-.03,0),RT=(-14,0,0),LF=(.17,.13,0),LT=(26,0,0),RP=(-.55,-1,-.2),LP=(.55,-1,-.2))
clip('pose_blade',2.6,fn=lambda p:mix(POSE,dict(RH=(-.50,.26,-.86),RB=(.52,.50,-.70),RE=(-.10,.45,-.9),LH=(.42,.02,-.97),C=(-3+1.2*sn(p),14,5))),loop=True)
clip('pose_calm',2.6,fn=lambda p:mix(POSE,dict(RH=(-.44,.12,-.97),RB=(-.1,.35,-.95),RE=(.1,.6,-.8),LH=(.42,.10,-.96),C=(-3+1.2*sn(p),14,5))),loop=True)
for k in ST: clip('idle_'+k,2.6,fn=stance(k),loop=True)
clip('idle',3.2,fn=lambda p:dict(H=(.012*sn(p),0,-.006+.005*sn(p*2)),HR=(0,0,-1.2*sn(p)),C=(1.3*sn(p*2),0,1.0*sn(p)),RH=(-.5,.09,-.96+.014*sn(p*2-.1)),LH=(.5,.09,-.96+.014*sn(p*2-.1)),L=(0,3*sn(p),0)),loop=True)
# ---- locomotion --------------------------------------------------------------------
def gait(S,stance_,lift,bob,lean,arm,crouch=0.,side=None,back=False,tw=9,ax=.115,weap=False,elbow=.35):
    def foot(p,sg):
        p%=1
        if p<stance_: k=p/stance_; y=S*(.5-k); u=0; pit=-16*max(0,1-k*5)+48*max(0,(k-.62)/.38)**1.5; u=.1*max(0,(k-.62)/.38)**1.5
        else: k=(p-stance_)/(1-stance_); e=k*k*(3-2*k); y=S*(-.5+e); u=.1*(1-k)**2+lift*math.sin(k*math.pi)**.9; pit=48*(1-k)**1.3-16*k**2
        if back: y=-y; pit*=.35
        v=A([y*side,0.]) if side else A([0.,y]); return (sg*ax+v[0]*.75,v[1]-.04,u),(sg*4,pit if not side else pit*.3,0)
    def f(p):
        l,lt=foot(p,1); r,rt=foot(p+.5,-1); a=cs(p-stance_*.12); z=-crouch-bob*(.5+.5*cs(2*(p-stance_*.45)))
        rh=(-.5+.06*a,.12+arm*a*(1 if not weap else .45)-(.1 if weap else 0),-.92+elbow*(.6+.4*a)*.9); lh=(.5+.06*a,.12-arm*a,-.92+elbow*(.6-.4*a)*.9)
        return dict(H=(.02*sn(p+.05),0,z),HR=(lean*.5,-tw*.6*a,2*sn(p)),C=(lean*.5,tw*1.5*a,-2*sn(p)),RH=rh,LH=lh,RF=r,RT=rt,LF=l,LT=lt,RB=(.15,1,.12+.5*elbow) if not weap else (-.25,-.75,-.35),RE=(-.2,.3 if elbow>.2 else 0,-1) if not weap else (-.5,.4,-1),LB=(-.15,1,.12+.5*elbow),LE=(.2,.3 if elbow>.2 else 0,-1),L=(0,0,0))
    return f
clip('walk',1.02,fn=gait(1.02,.6,.09,.028,3,.24,.015,elbow=.12,tw=5),loop=True,spd=1.55)
clip('run',.64,fn=gait(1.22,.36,.26,.055,13,.5,.05,elbow=.62),loop=True,spd=4.9)
clip('sprint',.52,fn=gait(1.34,.3,.36,.06,24,.62,.09,elbow=.7,tw=12),loop=True,spd=7.4)
clip('run_w',.64,fn=gait(1.22,.36,.26,.055,14,.5,.05,elbow=.5,weap=True),loop=True,spd=4.9)
clip('sprint_w',.52,fn=gait(1.34,.3,.36,.06,26,.62,.09,elbow=.6,tw=12,weap=True),loop=True,spd=7.4)
clip('walk_b',.86,fn=gait(.8,.58,.1,.03,-2,.15,.05,back=True,elbow=.4,tw=4),loop=True,spd=1.5)
clip('strafe_l',.7,fn=gait(.8,.5,.12,.035,5,.12,.06,side=1,elbow=.5,tw=3,ax=.16),loop=True,spd=2.1)
clip('strafe_r',.7,fn=gait(.8,.5,.12,.035,5,.12,.06,side=-1,elbow=.5,tw=3,ax=.16),loop=True,spd=2.1)
AIR=dict(H=(0,0,.04),HR=(8,0,0),C=(4,0,0),RH=(-.75,.2,-.45),LH=(.75,.2,-.4),RB=(-.2,.8,.5),RE=(-.8,0,-.6),LB=(.2,.8,.5),LE=(.8,0,-.6))
clip('jump',.45,[(0,dict(H=(0,0,-.16),HR=(20,0,0),RH=(-.55,-.25,-.8),LH=(.55,-.25,-.8))),(.12,dict(H=(0,0,.03),HR=(-4,0,0),RH=(-.5,.55,.1),LH=(.5,.55,.1),RF=(-.12,-.1,.03),RT=(-6,50,0),LF=(.12,.2,.3),LT=(6,15,0))),(.45,mix(AIR,dict(RF=(-.12,-.25,.2),RT=(-6,45,0),LF=(.12,.22,.34),LT=(6,20,0))))])
clip('fall',.7,fn=lambda p:mix(AIR,dict(RH=(-.8,.15,-.12+.05*sn(p)),LH=(.8,.15,-.08-.05*sn(p)),RF=(-.14,-.2+.03*sn(p),.12),RT=(-6,35,0),LF=(.14,.16,.24+.03*sn(p)),LT=(6,20,0))),loop=True)
clip('land',.32,[(0,mix(AIR,dict(H=(0,0,0)))),(.07,dict(H=(0,0,-.2),HR=(18,0,0),RH=(-.6,.3,-.75),LH=(.6,.3,-.75),RF=(-.16,-.06,0),LF=(.16,.1,0))),(.32,END_)])
clip('dodge',.5,[(0,dict(H=(0,.04,-.1),HR=(18,0,0))),(.1,dict(H=(0,.16,-.3),HR=(38,-14,0),C=(16,-10,0),RH=(-.5,-.35,-.55),LH=(.45,.25,-.6),RB=(-.3,-.8,-.2),RF=(-.15,-.62,.03),RT=(-12,52,0),LF=(.15,.32,0),LT=(6,0,0),L=(8,0,0))),(.3,dict(H=(0,.1,-.27),RF=(-.15,-.3,.1),LF=(.15,.12,0))),(.5,END_)],move=1)
clip('dodge_b',.46,[(0,dict(H=(0,-.04,-.1),HR=(-4,0,0))),(.1,dict(H=(0,-.12,-.2),HR=(14,0,0),C=(12,0,0),RH=(-.6,.45,-.5),LH=(.6,.45,-.45),RF=(-.16,-.34,.02),LF=(.17,.3,.05),LT=(6,-12,0))),(.28,dict(H=(0,-.06,-.18),LF=(.17,.12,0),LT=(6,0,0))),(.46,END_)],move=-1)
# ---- reactions -----------------------------------------------------------------------
clip('hit',.42,[(0,None),(.06,dict(H=(0,-.07,-.06),HR=(-10,14,-4),C=(-16,16,-6),L=(-16,18,8),RH=(-.62,.3,-.35),LH=(.6,.35,-.3),LG=(0,),LF=(.16,-.24,0))),(.18,dict(H=(0,-.06,-.07),HR=(-4,8,0),C=(-4,8,0))),(.42,END_)],base=ST['fist'])
clip('hit_b',.42,[(0,None),(.06,dict(H=(0,-.05,-.08),HR=(8,-16,5),C=(16,-18,8),L=(16,-22,-8),RH=(-.5,.45,-.6),LH=(.62,.2,-.5))),(.18,dict(C=(8,-8,2))),(.42,END_)],base=ST['fist'])
clip('stagger',.95,[(0,None),(.09,dict(H=(0,-.18,-.12),HR=(-22,0,0),C=(-24,6,0),L=(-24,0,0),RH=(-.9,.35,.1),LH=(.9,.35,.15),RB=(-.6,.5,.6),RF=(-.17,-.42,0),LF=(.17,.0,.03),LT=(8,-14,0))),(.3,dict(H=(0,-.28,-.22),HR=(6,0,0),C=(14,0,0),L=(20,0,0),LF=(.18,-.12,0),LT=(8,0,0),RF=(-.18,-.58,0),RT=(-25,20,0),RH=(-.6,.4,-.65),LH=(.6,.4,-.65))),(.55,dict(C=(20,0,0))),(.95,END_)],base=ST['fist'])
DOWN=dict(H=(0,-.35,-.93),HR=(-84,0,0),C=(-4,6,0),L=(-70,25,0),RH=(-.95,.1,-.3),LH=(.9,-.0,-.55),RB=(-.5,0,.5),RE=(-.5,0,-1),RF=(-.2,.6,.0),RT=(-30,-55,0),LF=(.18,.42,.0),LT=(20,-8,0),KO=(.5,),LG=(0,))
clip('knock',1.55,[(0,None),(.1,dict(H=(0,-.15,.05),HR=(-35,0,0),RF=(-.15,.4,.2),LF=(.15,.5,.25),RH=(-.8,.5,.2),LH=(.8,.5,.2),LG=(0,))),(.32,DOWN),(.75,None),(1.1,dict(H=(0,-.2,-.55),HR=(20,0,0),C=(24,0,0),L=(10,0,0),RF=(-.2,-.28,.06),RT=(-15,55,0),LF=(.18,.12,0),LT=(10,0,0),RH=(-.6,.5,-.75),LH=(.5,.5,-.7))),(1.55,END_)],base=ST['fist'])
clip('death',1.5,[(0,None),(.12,dict(H=(0,-.06,-.1),HR=(-12,10,0),C=(-18,10,0),L=(-25,10,0),RH=(-.7,.4,-.1),LH=(.6,.4,-.1),LG=(0,))),(.5,dict(H=(0,.0,-.52),HR=(12,20,0),C=(20,10,6),L=(30,10,10),RF=(-.16,-.2,.05),RT=(-10,60,0),LF=(.18,.12,0),RH=(-.6,.3,-.9),LH=(.5,.4,-.8))),(.68,dict(H=(0,.0,-.55))),(1.12,dict(H=(.12,-.12,-.94),HR=(20,30,78),C=(6,8,10),L=(10,60,75),RF=(-.2,-.45,.03),RT=(-20,40,60),LF=(-.05,-.3,.0),LT=(0,40,70),RH=(-.1,.8,-.5),LH=(.5,.7,-.3))),(1.5,None)],base=ST['fist'])
clip('dead',1,fn=lambda p:mix(DOWN,dict(C=(-4+.0*sn(p),6,0))),loop=True)
G1=dict(H=(0,-.02,-.13),HR=(8,-12,0),C=(8,-6,0))
BLK=dict(kat=dict(RH=(-.22,.56,-.06),RB=(.85,.3,.35),RE=(.2,.7,.6)),great=dict(RH=(-.42,.5,-.25),RB=(.9,.25,.25),RE=(.2,.9,0)),shield=dict(LH=(.08,.78,-.08),LB=(-.05,.0,1),LE=(-.9,.45,-.1),RH=(-.6,.1,-.6)),dual=dict(RH=(-.0,.6,-.08),RB=(.75,.1,.65),LH=(.06,.66,-.1),LB=(-.75,.1,.65),RE=(0,1,0),LE=(0,1,0)),fist=dict(RH=(-.16,.5,.02),LH=(.14,.55,.04),RB=(.3,-.1,1),LB=(-.3,-.1,1),RE=(-.2,.9,.0),LE=(.2,.9,0)),staff=dict(RH=(-.3,.6,-.1),RB=(.85,.1,.5),RE=(0,1,0),LG=(1,),LO=(.42,)),rap=dict(RH=(-.12,.55,-.12),RB=(.55,.35,.8),RE=(.3,.9,0)),spear=dict(RH=(-.45,.5,-.35),RB=(.85,.2,.45),RE=(0,1,0)),bow=dict(LH=(.1,.65,-.1),LB=(-.7,.1,.6)))
for k,v in BLK.items(): b=mix(ST[k],mix(G1,v)); clip('block_'+k,1.6,fn=lambda p,b=b:mix(b,dict(C=tuple(A(b['C'])+A([1.2*sn(p),0,0])))),loop=True); clip('bhit_'+k,.32,[(0,None),(.05,dict(H=(0,-.12,-.17),C=(-4,-6,0),HR=(0,-12,0))),(.32,END_)],base=b)
clip('parry',.45,[(0,dict(H=(0,0,-.1),C=(4,-30,0),LH=(.2,.4,-.4),RH=(.1,.5,-.3),RB=(.8,.3,.5))),(.1,dict(C=(0,26,0),RH=(-.6,.75,.12),RB=(-.35,.6,.75),RE=(-.9,.2,0),LG=(0,),LH=(.6,.35,-.1))),(.24,None),(.45,END_)],base=ST['rap'])
# ---- katana -------------------------------------------------------------------------
UP=dict(LG=(1,)); L0,F0='LF','RF'
S1=dict(RF=(-.14,.44,0),LF=(.17,-.3,0),LT=(30,18,0),H=(0,.14,-.13)); S2=dict(LF=(.15,.44,0),LT=(6,0,0),RF=(-.16,-.28,0),RT=(-30,20,0),H=(0,.14,-.13))
def swing(name,L,hit,wind,mid,follow,step,base,yaws,move=.5,lean=10,extra=None,tw=.36,tail=.55,hold=.0):
    h0,h1=hit; w=h0*tw/.36
    k=[(0,None),(max(.05,h0-.09),mix(dict(C=(0,yaws[0],0),HR=(2,yaws[0]*.35,0),H=(0,-.03,-.1)),wind)),((h0+h1)/2,mix(mix(step,dict(C=(lean,yaws[1],0),HR=(lean*.5,yaws[1]*.35,0))),mid)),(h1+.03,mix(dict(C=(lean*1.2,yaws[2],0),HR=(lean*.6,yaws[2]*.4,0)),follow)),(h1+.03+(L-h1)*.35+hold,None),(L,END_)]
    if extra: k=[(t,mix(c,extra.get(i,{})) if isinstance(c,dict) else c) for i,(t,c) in enumerate(k)]
    clip(name,L,k,base=ST[base],hit=hit,move=move)
swing('kat_1',.62,(.17,.29),dict(RH=(-.4,.08,.34),RB=(-.35,-.5,.8),RE=(-.2,.7,.6)),dict(RH=(-.06,.95,-.02),RB=(.12,.98,.12),RE=(.45,.1,-.9)),dict(RH=(.4,.5,-.62),RB=(.6,.4,-.65),RE=(.5,-.3,-.8)),S1,'kat',(-38,4,40))
swing('kat_2',.6,(.16,.28),dict(RH=(.34,.3,-.18),RB=(.75,-.55,.1),RE=(.6,.7,0)),dict(RH=(-.08,.95,-.1),RB=(.05,1,.05),RE=(-1,.1,-.1)),dict(RH=(-.75,.45,-.05),RB=(-.85,.3,.1),RE=(-.5,-.8,0)),S2,'kat',(44,-4,-42))
swing('kat_3',.8,(.26,.38),dict(RH=(-.1,.12,.62),RB=(.02,-.6,.75),RE=(0,.8,.6),H=(0,-.02,.0)),dict(RH=(-.08,1.0,.0),RB=(.02,1,.0),RE=(0,.05,-1)),dict(RH=(-.06,.6,-.78),RB=(.02,.75,-.62),RE=(0,-.6,-.8)),mix(S1,dict(H=(0,.2,-.24),RF=(-.14,.55,0))),'kat',(-10,0,6),.9,18)
swing('kat_h',1.05,(.5,.64),dict(RH=(-.62,-.1,-.3),RB=(-.35,-.9,.1),RE=(-.5,.2,-.8),H=(0,-.06,-.22)),dict(RH=(-.1,1.02,-.12),RB=(.1,1,.02),RE=(1,.1,0)),dict(RH=(.62,.35,.12),RB=(.8,-.35,.4),RE=(.4,.9,.2)),mix(S1,dict(H=(0,.24,-.24),RF=(-.14,.62,0),LF=(.18,-.4,0))),'kat',(-58,4,58),1.5,16)
clip('iai',.95,[(0,None),(.22,dict(H=(0,-.02,-.26),HR=(26,-30,0),C=(12,-24,0),RH=(.18,.28,-.72),RB=(.55,-.75,-.25),RE=(.2,.3,-1),LG=(0,),LH=(.3,.12,-.75),RF=(-.15,.3,0),LF=(.18,-.42,0))),(.42,None),(.5,dict(H=(0,.28,-.24),HR=(18,14,0),C=(10,34,0),RH=(-.72,.72,.05),RB=(-.72,.65,.2),RE=(-.8,-.5,0),LH=(.5,-.3,-.5),RF=(-.15,.68,0),LF=(.18,-.5,0),LT=(30,40,0))),(.75,None),(.95,END_)],base=ST['kat'],hit=(.42,.6),move=5)
# ---- dual blades --------------------------------------------------------------------
clip('dual_1',.42,[(0,None),(.08,dict(C=(4,-34,0),RH=(-.6,.05,.05),RB=(-.5,.2,.8))),(.17,mix(S2,dict(C=(12,14,0),RH=(.05,1.0,-.08),RB=(.7,.7,.1),RE=(.6,-.1,-.8)))),(.22,dict(C=(12,30,0),RH=(.4,.7,-.4),RB=(.9,.1,-.3))),(.3,None),(.42,END_)],base=ST['dual'],hit=(.1,.2),move=.45)
clip('dual_2',.4,[(0,None),(.08,dict(C=(4,34,0),LH=(.6,.05,.05),LB=(.5,.2,.8))),(.16,mix(S1,dict(C=(12,-14,0),LH=(-.05,1.0,-.08),LB=(-.7,.7,.1),LE=(-.6,-.1,-.8)))),(.21,dict(C=(12,-30,0),LH=(-.4,.7,-.4),LB=(-.9,.1,-.3))),(.28,None),(.4,END_)],base=ST['dual'],hit=(.1,.2),move=.45)
clip('dual_3',.6,[(0,dict(RY=(0,))),(.1,dict(C=(6,-30,0),H=(0,.02,-.16),RH=(-.7,.3,-.1),LH=(.6,.3,-.1),RB=(-.8,.5,.1),LB=(.8,.5,.1))),(.24,dict(RY=(190,),RH=(-.95,.3,-.05),LH=(.95,.3,-.05),RB=(-1,.2,0),LB=(1,.2,0),RE=(-.2,1,0),LE=(.2,-1,0),H=(0,.0,-.14))),(.38,dict(RY=(360,),C=(8,20,0))),(.6,dict(RY=(360,),**{k:v for k,v in ST['dual'].items()}))],base=ST['dual'],hit=(.12,.38),move=.6)
clip('dual_4',.66,[(0,None),(.16,dict(H=(0,-.05,-.02),C=(-14,0,0),RH=(-.55,.1,.6),LH=(.55,.1,.6),RB=(-.4,-.4,.8),LB=(.4,-.4,.8),RE=(0,.7,.6),LE=(0,.7,.6))),(.3,mix(S2,dict(H=(0,.2,-.22),C=(26,0,0),HR=(16,0,0),RH=(.08,.85,-.35),LH=(-.08,.85,-.3),RB=(.55,.75,-.3),LB=(-.55,.75,-.3),RE=(.5,0,-.9),LE=(-.5,0,-.9)))),(.36,dict(RH=(.4,.45,-.7),LH=(-.4,.45,-.65),RB=(.9,.2,-.5),LB=(-.9,.2,-.5))),(.48,None),(.66,END_)],base=ST['dual'],hit=(.2,.36),move=.9)
clip('dual_h',.85,[(0,None),(.28,dict(H=(0,-.04,-.24),HR=(22,-16,0),C=(14,-30,0),RH=(-.55,-.15,-.35),LH=(.3,.4,-.2),RB=(.1,.9,.1))),(.4,None),(.48,mix(S1,dict(H=(0,.3,-.26),HR=(20,10,0),C=(10,24,0),RH=(-.05,1.12,.02),RB=(.05,1,.05),LH=(.5,-.3,-.3)))),(.62,None),(.85,END_)],base=ST['dual'],hit=(.4,.56),move=2.6)
# ---- great weapons ------------------------------------------------------------------
swing('great_1',.95,(.36,.52),dict(RH=(-.7,-.02,.02),RB=(-.6,-.6,.45),RE=(-.5,.8,0)),dict(RH=(-.1,.75,-.2),RB=(.15,1,-.05),RE=(1,.1,-.1)),dict(RH=(.5,.3,-.35),RB=(.95,-.2,.1),RE=(.2,-1,0)),mix(S1,dict(H=(0,.12,-.17))),'great',(-55,0,55),.8,14)
swing('great_2',.95,(.34,.5),dict(RH=(.4,.2,-.1),RB=(.7,-.6,.4),RE=(.6,.7,0)),dict(RH=(-.2,.75,-.25),RB=(-.05,1,-.05),RE=(-1,.1,-.1)),dict(RH=(-.8,.2,-.25),RB=(-.9,-.1,.2),RE=(-.2,-1,0)),mix(S2,dict(H=(0,.12,-.17))),'great',(52,0,-55),.8,14)
swing('great_3',1.15,(.48,.62),dict(RH=(-.25,.0,.6),RB=(0,-.65,.65),RE=(0,.7,.7),H=(0,-.06,.02)),dict(RH=(-.12,.85,.0),RB=(0,.95,.25),RE=(0,.25,-1)),dict(RH=(-.1,.5,-.75),RB=(0,.8,-.55),RE=(0,-.55,-.8)),mix(S1,dict(H=(0,.2,-.3),RF=(-.16,.55,0))),'great',(-16,0,8),1.1,24,hold=.08)
clip('great_h',1.35,[(0,None),(.3,dict(H=(0,-.04,-.2),C=(8,-60,0),HR=(4,-20,0),RH=(-.75,.1,-.3),RB=(-.8,-.5,-.1),RE=(-.5,.8,0),RY=(0,))),(.6,dict(RY=(200,),C=(10,-10,0),RH=(-.3,.7,-.25),RB=(.2,1,-.02),RE=(1,.1,0),RF=(-.2,.1,.02),LF=(.2,-.1,0))),(.86,dict(RY=(380,),C=(14,40,0),RH=(.2,.65,-.3),RB=(.75,.65,0))),(1.0,dict(RY=(372,))),(1.35,mix(ST['great'],dict(RY=(360,))))],base=ST['great'],hit=(.4,.86),move=1.0)
clip('leap',1.2,[(0,None),(.18,dict(H=(0,-.05,-.3),HR=(24,0,0),C=(10,0,0),RH=(-.4,-.1,-.5))),(.4,dict(H=(0,.05,.5),HR=(-14,0,0),C=(-16,0,0),RH=(-.2,.05,.65),RB=(0,-.7,.65),RE=(0,.7,.7),RF=(-.15,-.35,.75),RT=(-8,40,0),LF=(.15,.25,.9),LT=(8,20,0))),(.6,dict(H=(0,.1,.3),RF=(-.15,-.1,.5),LF=(.15,.3,.5))),(.72,dict(H=(0,.12,-.36),HR=(28,0,0),C=(24,0,0),RH=(-.1,.62,-.75),RB=(0,.85,-.5),RE=(0,-.5,-.85),RF=(-.2,-.35,.02),RT=(-20,45,0),LF=(.2,.35,0),LT=(12,0,0))),(.95,None),(1.2,END_)],base=ST['great'],hit=(.66,.82),move=4.5)
clip('slam',1.3,[(0,None),(.45,dict(H=(0,-.05,.02),C=(-26,0,0),HR=(-8,0,0),RH=(-.35,.05,.95),LG=(0,),LH=(.35,.05,.95),RB=(.6,.1,.8),LB=(-.6,.1,.8),RE=(0,.3,1),LE=(0,.3,1),L=(-10,0,0))),(.62,None),(.74,dict(H=(0,.16,-.4),C=(38,0,0),HR=(28,0,0),RH=(-.2,.75,-.72),LH=(.2,.75,-.72),RE=(0,.3,-1),LE=(0,.3,-1),RF=(-.24,.05,0),LF=(.24,.15,0))),(1.0,None),(1.3,END_)],base=ST['fist'],hit=(.68,.86),move=.8)
# ---- sword and shield -----------------------------------------------------------------
swing('shield_1',.62,(.18,.3),dict(RH=(-.62,-.05,.25),RB=(-.5,-.3,.8),RE=(-.3,.8,.4)),dict(RH=(-.05,.95,-.05),RB=(.2,.95,.1),RE=(.6,.1,-.8)),dict(RH=(.38,.55,-.55),RB=(.8,.3,-.5),RE=(.4,-.5,-.8)),S2,'shield',(-40,6,34))
swing('shield_2',.62,(.17,.29),dict(RH=(.3,.4,-.1),RB=(.85,-.3,.3),RE=(.4,.9,0)),dict(RH=(-.25,.98,-.05),RB=(0,1,.05),RE=(-1,.1,0)),dict(RH=(-.95,.35,.02),RB=(-.9,.2,.15),RE=(-.3,-.9,0)),S1,'shield',(34,-8,-40))
clip('shield_3',.7,[(0,None),(.16,dict(C=(4,30,0),HR=(8,10,0),H=(0,-.05,-.14),LH=(.3,.25,-.25))),(.28,mix(S2,dict(H=(0,.24,-.17),C=(14,-26,0),LH=(-.02,1.02,-.05),LB=(0,.05,1),LE=(-1,.25,0),RH=(-.65,-.2,-.35)))),(.42,None),(.7,END_)],base=ST['shield'],hit=(.2,.36),move=1.1)
swing('shield_h',1.05,(.46,.6),dict(RH=(-.35,-.05,.72),RB=(0,-.4,.9),RE=(0,.9,.3),H=(0,-.04,.03)),dict(RH=(-.2,1.02,.05),RB=(0,.95,.2),RE=(0,.2,-1)),dict(RH=(-.15,.7,-.75),RB=(0,.7,-.7),RE=(0,-.7,-.7)),mix(S1,dict(H=(0,.22,-.25))),'shield',(-24,4,14),1.2,20)
# ---- rapier / spellblade ----------------------------------------------------------------
clip('rap_1',.5,[(0,None),(.1,dict(C=(0,-12,0),RH=(-.5,.15,-.2),H=(0,-.05,-.08))),(.19,mix(S1,dict(H=(0,.26,-.2),RF=(-.14,.6,0),C=(8,22,0),RH=(-.22,1.12,.02),RB=(.03,1,.03)))),(.28,None),(.5,END_)],base=ST['rap'],hit=(.12,.25),move=.8)
swing('rap_2',.5,(.13,.24),dict(RH=(.25,.4,.05),RB=(.8,-.2,.5),RE=(.4,.9,0)),dict(RH=(-.25,1.02,0),RB=(0,1,.05),RE=(-1,.1,-.2)),dict(RH=(-.85,.5,-.2),RB=(-.8,.5,-.1),RE=(-.4,-.8,-.2)),S1,'rap',(30,0,-26),.5)
clip('rap_3',.72,[(0,dict(RY=(0,))),(.12,dict(C=(4,-34,0),RH=(-.5,.1,.1),RB=(-.6,-.3,.6),H=(0,0,-.12))),(.28,dict(RY=(190,),RH=(-.55,.85,-.05),RB=(-.2,1,0),RE=(.9,.1,0),RF=(-.13,.05,.05),LF=(.15,-.05,0))),(.42,dict(RY=(360,),C=(8,28,0),RH=(.1,1.0,-.15),RB=(.6,.8,-.1))),(.54,None),(.72,mix(ST['rap'],dict(RY=(360,))))],base=ST['rap'],hit=(.18,.44),move=.8)
swing('rap_h',.95,(.42,.56),dict(RH=(-.6,-.1,.35),RB=(-.2,-.6,.75),RE=(0,.8,.5),LH=(.25,.75,.05),LB=(-.7,.5,.5),LE=(.2,.9,.3)),dict(RH=(-.15,1.05,.05),RB=(.1,1,.1),RE=(.6,.1,-.8),LH=(.6,-.2,-.2)),dict(RH=(.35,.65,-.6),RB=(.7,.5,-.5),RE=(.4,-.5,-.8)),mix(S1,dict(H=(0,.26,-.22),RF=(-.14,.6,0))),'rap',(-44,6,38),1.6,14)
# ---- spear -----------------------------------------------------------------------------
clip('spear_1',.7,[(0,None),(.18,dict(C=(4,-30,0),RH=(-.6,-.22,-.35),H=(0,-.06,-.1))),(.3,mix(S2,dict(H=(0,.22,-.16),C=(10,-2,0),HR=(8,-10,0),RH=(-.25,.62,-.22),RB=(.15,1,.02),LO=(.3,)))),(.42,None),(.7,END_)],base=ST['spear'],hit=(.22,.38),move=.9)
swing('spear_2',.85,(.3,.46),dict(RH=(-.7,.0,-.05),RB=(-.6,-.5,.3),RE=(-.5,.8,0)),dict(RH=(-.1,.7,-.25),RB=(.15,1,-.02),RE=(1,.1,0)),dict(RH=(.42,.3,-.35),RB=(.95,-.1,.05),RE=(.2,-1,0)),S1,'spear',(-46,0,48),.7,12)
# ---- fists -----------------------------------------------------------------------------
PU=dict(RB=(.95,.1,.2),RE=(0,1,.05)); PL=dict(LB=(-.95,.1,.2),LE=(0,1,.05))
clip('fist_1',.36,[(0,None),(.05,dict(C=(4,14,0))),(.12,mix(PL,dict(C=(8,-18,0),H=(0,.12,-.1),LH=(.2,1.12,.02),LF=(.15,.34,0),RH=(-.28,.3,-.2)))),(.18,None),(.36,END_)],base=ST['fist'],hit=(.07,.18),move=.4)
clip('fist_2',.4,[(0,None),(.06,dict(C=(4,-24,0),RH=(-.4,.15,-.25))),(.15,mix(PU,dict(C=(10,30,0),HR=(8,14,0),H=(0,.16,-.12),RH=(-.12,1.14,.02),RT=(-20,34,0)))),(.22,None),(.4,END_)],base=ST['fist'],hit=(.09,.21),move=.45)
clip('fist_3',.62,[(0,dict(RY=(0,))),(.12,dict(C=(4,30,0),H=(0,0,-.08),RF=(-.1,-.1,.25),RT=(0,30,0))),(.26,dict(HR=(-14,34,22),C=(-8,10,8),H=(0,.04,-.02),RF=(-.02,.95,.92),RT=(10,-20,0),RH=(-.6,.1,-.3),LH=(.35,.45,-.1),LT=(60,0,0),KO=(.1,))),(.34,dict(RF=(.25,.8,.75))),(.62,END_)],base=ST['fist'],hit=(.18,.36),move=.5)
clip('fist_4',.66,[(0,None),(.16,dict(H=(0,-.02,-.26),C=(16,-34,0),HR=(14,-10,0),RH=(-.45,.1,-.75))),(.28,dict(H=(0,.14,.05),C=(-12,24,0),HR=(-8,14,0),RH=(-.1,.72,.55),RB=(.9,-.2,.2),RE=(0,.4,1),RF=(-.15,-.1,.05),RT=(-10,45,0),LF=(.15,.3,0))),(.42,None),(.66,END_)],base=ST['fist'],hit=(.2,.36),move=.6)
clip('fist_h',.95,[(0,None),(.3,dict(H=(0,-.06,-.22),C=(6,-46,0),HR=(6,-16,0),RH=(-.55,-.2,-.35),LH=(.1,.7,-.15))),(.42,None),(.5,mix(PU,dict(H=(0,.3,-.24),C=(10,34,0),HR=(10,16,0),RH=(-.1,1.18,-.05),LH=(.5,-.1,-.4),LF=(.16,.52,0),RF=(-.18,-.4,0),RT=(-25,30,0)))),(.68,None),(.95,END_)],base=ST['fist'],hit=(.43,.6),move=1.6)
clip('flurry',1.1,[(0,None)]+[(.12+.12*i,mix(PU if i%2 else PL,dict(C=(10,30 if i%2 else -30,0),H=(0,.12,-.12),RH=(-.1,1.12,.05-.1*(i%3)) if i%2 else (-.3,.25,-.2),LH=(.28,.25,-.2) if i%2 else (.1,1.12,.05-.1*(i%3))))) for i in range(7)]+[(1.1,END_)],base=ST['fist'],hit=(.1,.92),move=1.0)
# ---- bow and casting ----------------------------------------------------------------------
AIM=dict(HR=(0,-62,0),C=(0,-22,0),L=(0,0,0),LH=(.95,.62,.03),LB=(.1,.0,1),LE=(.84,.5,0),LP=(.2,-1,-.6),RP=(-1,-.2,.35))
clip('bow_1',.72,[(0,None),(.12,mix(AIM,dict(RH=(.55,.6,.02),RB=(.0,.1,1),RE=(.8,.5,0)))),(.36,dict(RH=(-.22,.18,.05),C=(-2,-26,0))),(.42,None),(.46,dict(RH=(-.62,-.05,.08))),(.58,None),(.72,END_)],base=ST['bow'],hit=(.43,.46))
clip('bow_h',1.25,[(0,None),(.16,mix(AIM,dict(RH=(.55,.6,.02),RB=(.0,.1,1),RE=(.8,.5,0),H=(0,-.02,-.14)))),(.6,dict(RH=(-.26,.15,.06),C=(-3,-28,0))),(.92,None),(.96,dict(RH=(-.7,-.1,.1),H=(0,-.07,-.12))),(1.1,None),(1.25,END_)],base=ST['bow'],hit=(.93,.96))
clip('staff_1',.6,[(0,None),(.15,dict(C=(0,-24,0),RH=(-.6,.1,.0),RB=(-.1,-.2,1),H=(0,-.03,-.07))),(.27,mix(S1,dict(C=(8,20,0),RH=(-.22,.98,.02),RB=(.05,.85,.5),RE=(0,.5,-.8)))),(.38,None),(.6,END_)],base=ST['staff'],hit=(.26,.3),move=.25)
clip('staff_2',.62,[(0,None),(.15,dict(C=(0,28,0),RH=(.1,.45,.05),RB=(.7,.1,.7),RE=(.4,.9,0))),(.28,mix(S2,dict(C=(6,-24,0),RH=(-.7,.75,.0),RB=(-.35,.75,.55),RE=(-.9,.2,-.3),LH=(.25,.85,-.02)))),(.4,None),(.62,END_)],base=ST['staff'],hit=(.27,.31),move=.2)
clip('staff_h',1.15,[(0,None),(.45,dict(H=(0,-.02,.0),C=(-14,0,0),RH=(-.35,.35,.62),RB=(.0,-.1,1),LH=(.4,.35,.6),LB=(-.2,0,1),LE=(0,.3,1),L=(-14,0,0))),(.62,None),(.74,mix(S1,dict(H=(0,.16,-.18),C=(20,0,0),RH=(-.2,.95,-.15),RB=(0,.85,.5),LH=(.2,.95,-.15),LE=(0,1,0),L=(0,0,0)))),(.92,None),(1.15,END_)],base=ST['staff'],hit=(.72,.78),move=.3)
clip('cast_fwd',.7,[(0,None),(.18,dict(C=(0,26,0),LH=(.4,.15,-.1),H=(0,-.03,-.08),LG=(0,))),(.3,mix(S2,dict(C=(8,-22,0),LH=(.12,1.08,.06),LB=(-1,.05,.1),LE=(0,.35,1)))),(.48,None),(.7,END_)],base=ST['rap'],hit=(.3,.34))
clip('cast_up',1.0,[(0,None),(.25,dict(H=(0,0,-.14),C=(16,0,0),RH=(-.35,.45,-.7),LH=(.35,.45,-.7),LG=(0,))),(.48,dict(H=(0,0,.02),C=(-16,0,0),RH=(-.42,.3,.85),LH=(.42,.3,.85),RB=(.1,-.2,1),LB=(-.1,-.2,1),LE=(0,.4,1),L=(-22,0,0))),(.72,None),(1.0,END_)],base=ST['staff'],hit=(.46,.5))
clip('cast_ground',1.0,[(0,None),(.25,dict(H=(0,0,.01),C=(-10,0,0),RH=(-.3,.3,.7),RB=(0,-.05,1),LG=(0,),LH=(.45,.35,.5),LE=(0,.3,1))),(.4,dict(H=(0,.1,-.42),C=(24,0,0),HR=(16,0,0),RH=(-.25,.6,-.45),RB=(0,.1,1),LH=(.25,.7,-.75),LE=(0,.5,-1),LB=(-1,.2,0),RF=(-.17,-.32,.05),RT=(-15,55,0),LF=(.16,.26,0))),(.7,None),(1.0,END_)],base=ST['staff'],hit=(.38,.44))
clip('buff',1.05,[(0,None),(.22,dict(H=(0,0,-.16),C=(20,0,0),RH=(-.2,.5,-.4),LH=(.2,.5,-.4),LG=(0,),L=(14,0,0))),(.42,dict(H=(0,0,-.06),C=(-20,0,0),HR=(-4,0,0),RH=(-.98,.1,-.4),LH=(.98,.1,-.4),RB=(-.2,.9,.2),LB=(.2,.9,.2),RE=(-.7,0,-.6),LE=(.7,0,-.6),L=(-20,0,0),RF=(-.24,0,0),LF=(.24,.05,0))),(.78,None),(1.05,END_)],base=ST['fist'],hit=(.4,.46))
clip('spin',1.0,[(0,dict(RY=(0,)))]+[(.15+.35*i,dict(RY=(20+360*i,),H=(0,0,-.16),C=(12,-10,0),RH=(-.45,.72,-.2),RB=(-.3,1,-.05),RE=(1,.2,0),LH=(.9,.1,-.1),LB=(.3,1,0),LE=(1,0,0),RF=(-.2,.05,.03),LF=(.2,-.05,.0))) for i in range(3)]+[(1.0,mix(ST['great'],dict(RY=(720,))))],base=ST['great'],hit=(.15,.85),move=1.2)
clip('throw',.6,[(0,None),(.15,dict(C=(0,-36,0),RH=(-.6,-.1,.3),RB=(0,-.2,1))),(.27,mix(S2,dict(C=(12,26,0),RH=(-.05,1.05,.05),RE=(0,1,-.2)))),(.38,None),(.6,END_)],base=ST['dual'],hit=(.24,.28),move=.2)
clip('drink',1.0,[(0,None),(.28,dict(LH=(.05,.34,.12),LB=(-.6,.2,.9),LE=(-.7,.2,.3),C=(-6,0,0),L=(-14,0,0),LP=(1,-.1,-.3))),(.72,None),(1.0,END_)],base=ST['rap'],hit=(.45,.5))
clip('interact',.8,[(0,None),(.25,dict(H=(0,.05,-.12),C=(18,0,0),HR=(12,0,0),LH=(.2,.85,-.45),LE=(0,1,-.4),LB=(-1,0,.2),L=(14,0,0))),(.5,None),(.8,END_)],hit=(.35,.4))
clip('rest',1.6,[(0,None),(.6,dict(H=(0,-.02,-.55),HR=(12,0,0),C=(8,0,0),L=(18,0,0),RF=(-.15,-.3,.06),RT=(-10,60,0),LF=(.17,.18,0),LT=(8,0,0),RH=(-.42,.42,-.92),LH=(.25,.45,-.62),LE=(-.6,.6,-.3),LB=(-.4,.6,.6))),(1.6,None)])
clip('transform',4.2,[(0,None),(.6,dict(H=(0,0,-.3),C=(34,0,0),HR=(12,0,0),RH=(-.1,.42,-.42),LH=(.1,.42,-.42),RE=(.8,.2,0),LE=(-.8,.2,0),RB=(.2,.4,.9),LB=(-.2,.4,.9),L=(30,0,0))),(1.5,dict(H=(0,0,-.05),C=(20,0,0),RF=(-.11,-.05,.2),RT=(-5,45,0),LF=(.11,.02,.24),LT=(5,40,0))),(2.4,dict(H=(0,0,.24),RF=(-.09,-.12,.42),RT=(-5,60,0),LF=(.08,-.02,.5),LT=(5,55,0))),(2.7,dict(C=(-28,0,0),HR=(-10,0,0),RH=(-1.05,-.05,.12),LH=(1.05,-.05,.12),RB=(-.1,.8,.5),LB=(.1,.8,.5),RE=(-1,0,.1),LE=(1,0,.1),L=(-34,0,0),H=(0,0,.3))),(3.5,dict(H=(0,0,.26))),(4.2,END_)],hit=(2.6,2.7))
clip('hover',2.8,fn=lambda p:dict(H=(0,0,.12+.03*sn(p)),HR=(6,0,0),C=(3+1.5*sn(p),0,0),RF=(-.1,-.14,.26+.02*sn(p)),RT=(-6,55,0),LF=(.1,.02,.34+.02*sn(p)),LT=(6,48,0),RH=(-.66,.22,-.6+.02*sn(p-.1)),LH=(.66,.22,-.58+.02*sn(p-.1)),RB=(-.1,1,.0),LB=(.1,1,.1),RE=(-.6,.1,-.8),LE=(.6,.3,-.3)),loop=True)
clip('hover_f',1.6,fn=lambda p:dict(H=(0,.05,.1+.03*sn(p)),HR=(34,0,0),C=(6+1.5*sn(p),0,0),RF=(-.1,-.55,.3),RT=(-6,65,0),LF=(.1,-.45,.36),LT=(6,62,0),RH=(-.7,-.25,-.62),LH=(.7,-.25,-.6),RB=(-.1,.9,-.3),LB=(.1,.9,-.3),RE=(-.6,-.2,-.8),LE=(.6,-.2,-.8)),loop=True,spd=5.2)
# ---- townsfolk ---------------------------------------------------------------------------
clip('npc_calm',4,fn=lambda p:dict(H=(.016*sn(p),0,-.004),C=(2+1.0*sn(2*p),0,.8*sn(p)),RH=(-.05,.34,-.66+.01*sn(2*p)),LH=(.09,.36,-.68+.01*sn(2*p)),RB=(.75,.3,.5),LB=(-.75,.3,.5),RE=(.55,.3,-.6),LE=(-.55,.35,-.6),L=(2,7*sn(p),0),RF=(-.1,0,0),LF=(.1,0,0)),loop=True)
clip('npc_cross',4,fn=lambda p:dict(H=(-.02,0,-.01),HR=(0,-4,2),C=(-3+1.0*sn(2*p),0,-2),RH=(.2,.36,-.32+.01*sn(2*p)),LH=(-.16,.4,-.38+.01*sn(2*p)),RB=(.3,.3,.9),LB=(-.3,.3,.9),RE=(.95,.1,-.1),LE=(-.95,.1,-.1),L=(-3,9*sn(p+.2),0),LF=(.2,.08,0),LT=(22,0,0)),loop=True)
clip('npc_hip',4,fn=lambda p:dict(H=(.03,0,-.01),HR=(0,6,-3),C=(-2+1.2*sn(2*p),-4,4),RH=(-.42,.12,-.8),RB=(.2,.9,.3),RE=(.8,.0,-.5),RP=(-1,-.4,.1),LH=(.5,.1,-.95),L=(0,8*sn(p),2),LF=(.2,.1,0),LT=(24,0,0)),loop=True)
clip('npc_talk',3.6,fn=lambda p:dict(H=(.014*sn(p),0,-.004),C=(3+2*sn(2*p),4*sn(p),0),RH=(-.42,.55+.08*sn(2*p),-.42+.12*sn(2*p+.1)),RB=(.6,.5,.3+.3*sn(p)),RE=(.1,.8,.4),LH=(.4,.42-.06*sn(3*p),-.6+.1*sn(3*p)),LB=(-.6,.5,.4),LE=(-.1,.8,.3),L=(3*sn(2*p),8*sn(p+.1),3*sn(p))),loop=True)
clip('npc_bow',1.8,[(0,None),(.5,dict(HR=(28,0,0),C=(16,0,0),L=(46,0,0),H=(0,-.09,-.01),RH=(-.32,.34,-.95),LH=(.32,.34,-.95))),(1.0,None),(1.8,END_)])
clip('npc_wave',1.8,[(0,None),(.35,dict(RH=(-.72,.3,.42),RB=(.3,.4,.8),RE=(-.2,.2,1),RP=(-1,-.2,-.6),C=(0,-4,3)))]+[(.55+.2*i,dict(RH=(-.72+(.16 if i%2 else -.1),.3,.45),RE=((.35 if i%2 else -.5),.2,1))) for i in range(4)]+[(1.8,END_)])
clip('npc_sit',4,fn=lambda p:dict(H=(0,-.05,-.52),HR=(-4,0,0),C=(6+1.2*sn(2*p),0,0),RF=(-.15,.44,0),LF=(.15,.44,0),RH=(-.3,.6,-.82),LH=(.3,.6,-.82),RE=(0,1,-.4),LE=(0,1,-.4),RB=(1,0,0),LB=(-1,0,0),L=(4,8*sn(p),0)),loop=True)
clip('npc_kneel',4,fn=lambda p:dict(H=(0,-.1,-.76),HR=(2,0,0),C=(8+1.2*sn(2*p),0,0),RF=(-.12,-.28,-.05),RT=(0,82,0),LF=(.12,-.28,-.05),LT=(0,82,0),RH=(-.05,.4,-.28),LH=(.06,.4,-.28),RB=(.1,-.3,1),LB=(-.1,-.3,1),RE=(.05,.6,.8),LE=(-.05,.6,.8),L=(18,0,0)),loop=True)
clip('npc_hammer',1.3,[(0,None),(.45,dict(C=(-8,-24,0),RH=(-.6,.1,.5),RB=(-.1,-.3,1),RE=(0,.8,.4))),(.62,dict(C=(20,6,0),HR=(10,0,0),RH=(-.12,.78,-.45),RB=(.05,1,-.15),RE=(0,-.1,-1),H=(0,.02,-.08))),(.72,dict(RH=(-.14,.74,-.38),RB=(.05,1,.05))),(1.3,END_)],base=mix(FTL,dict(HR=(8,-10,0),C=(14,0,0),RH=(-.25,.7,-.35),RB=(0,.9,.3),RE=(0,.2,-1),LH=(.25,.7,-.6),LE=(-.2,.8,-.5),L=(20,0,0))),loop=True,hit=(.6,.64))
clip('npc_sweep',2.2,fn=lambda p:mix(FTL,dict(HR=(8,10*sn(p),0),C=(14,16*sn(p),0),RH=(-.2,.42,-.38),RB=(.35*sn(p),.55,-1),RE=(0,.8,.4),LG=(1,),LO=(.3,),L=(24,10*sn(p),0))),loop=True)
import moves; moves.install(globals())
def bake(B,name):
    reset(); arm=armature(B); arm.animation_data_create(); s=Solver(B); bpy.context.scene.render.fps=FPS
    for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'
    for cn,(L,f) in CL.items():
        n=max(2,round(L*FPS)+1); Q={b:np.zeros((n,4)) for b in s.bones}; Hp=np.zeros((n,3))
        for i in range(n):
            o,h,Rr=s.solve(f(min(L,i/(n-1)*L)))
            for b in s.bones: Q[b][i]=o[b]
            Hp[i]=Rr.T@h-B.J['hips']
        act=bpy.data.actions.new(cn); act.use_fake_user=True; slot=act.slots.new('OBJECT','Rig'); bag=anim_utils.action_ensure_channelbag_for_slot(act,slot); fr=np.arange(n,dtype=float)
        def curve(path,idx,v): c=bag.fcurves.new(path,index=idx); c.keyframe_points.add(n); c.keyframe_points.foreach_set('co',np.stack([fr,v],1).ravel()); c.keyframe_points.foreach_set('interpolation',[1]*n)
        for b in s.bones:
            q=Q[b]
            for i in range(1,n):
                if q[i]@q[i-1]<0: q[i]*=-1
            for k in range(4): curve(f'pose.bones["{b}"].rotation_quaternion',k,q[:,k])
        for k in range(3): curve('pose.bones["hips"].location',k,Hp[:,k])
        act.frame_start=0; act.frame_end=n-1; act.use_frame_range=True
    arm.animation_data.action=bpy.data.actions['idle']; arm.animation_data.action_slot=bpy.data.actions['idle'].slots[0]
    bpy.context.scene.frame_start=0; bpy.context.scene.frame_end=30; export([],'Anim/anim_'+name,arm,True); save_blend('anim_'+name); print('EB anim',name,len(CL),'clips')
if __name__=='__main__':
    names=sys.argv[sys.argv.index('--')+1:] or list(BUILDS)
    for b in names: bake(Body(b),b)
    p=os.path.join(ROOT,'EclipsedBloodlines/Assets/Resources/anim.json') if 'ROOT' in globals() else os.path.abspath('EclipsedBloodlines/Assets/Resources/anim.json'); json.dump(dict(clips=list(META.values())),open(p,'w'))
