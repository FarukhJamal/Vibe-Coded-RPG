"""Garment functions, outfits, weapons, armature + export. Run: bash tools/run.sh blender outfits.py [build...]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from chars import *
TAU=math.tau
class G(CB):
    def Z(s,f): return s.B.b['leg']+s.B.b['tor']*f          # height on torso, 0 hips .. 1 neck base
    def zl(s,f): return s.B.b['leg']*f                       # height on leg, 1 hip .. 0 floor
    def top(s,slot,off=.012,z0=.02,z1=1.02,v=0.,vz=.5,trim=None,inner=SK,cross=True,r=.013,seg=30,n=16):
        Zs=np.linspace(s.Z(z0),s.Z(z1),n); zv=s.Z(vz); zn=s.Z(1.0); P=[];C=[]
        for z in Zs:
            f=(z-s.Z(z0))/(s.Z(z1)-s.Z(z0)); row=[];cr=[]
            for i in range(seg):
                a=i/seg*TAU; a=(a+math.pi)%TAU-math.pi; vv=v*max(0,(z-zv)/(zn-zv)) if v else 0; row.append(s.B.pt(a,z,off*(1 if f<.85 else .8))); cr.append(K((SK if abs(a)<vv*.66 else inner) if abs(a)<vv else slot,.92 if abs(a)<vv else 1))
            P.append(row);C.append(cr)
        s.wf=s.torso(); s.grid(A(P),'c',A(C),cv=True,flip=True,uv=3.)
        if trim is not None and v:
            for sg in (1,-1):
                q=[(math.pi,1.03),(2.3,1.04),(1.5,1.03),(v*1.02,.985),(v*.8,.9),(v*.45,.5*(vz+.9)),(0.02,vz),((-.32 if cross else .0),vz-.16),((-.5 if cross else .02),max(z0+.12,vz-.3))]; o=.004 if sg>0 else 0
                P=[s.B.pt(sg*a,s.Z(z),off+.007+o) for a,z in q]; t=np.linspace(0,1,len(P)); tt=np.linspace(0,1,22); s.tubew(A([[np.interp(x,t,[p[c] for p in P]) for c in range(3)] for x in tt]),r*(s.B.b['limb']**.4),trim,seg=6)
    def shoulder(s,sg,slot,r=1.25,flat=.9):
        B=s.B; c=B.arm(sg,.0); R=B.arm_r(0)*r; s.wf=s.armw(sg); s.lathe([(0,-R*.7),(R*.75,-R*.6),(R,0),(R*.8,R*.55),(0,R*.85)],'c',K(slot),c+A([0,0,0]),seg=12,sharp=False,R=frame(ADIR*A([-sg,1,1])))
    def sleeve(s,sg,slot,t1=1.9,off=.012,wide=0.,trim=None,hang=0.,inner=DK):
        B=s.B; T=np.linspace(0,t1,9); s.wf=s.armw(sg); s.shoulder(sg,slot,1.22); s.wf=s.armw(sg); P=[];d=ADIR*A([sg,1,1]); f=A([0,-1.,0]); m=np.cross(d,f)
        for t in T:
            c=B.arm(sg,t); k=(max(0,t-.35)/(t1-.35))**1.4; r=B.arm_r(t)+off+wide*k; row=[]
            for a in np.arange(14)/14*TAU: u=f*math.cos(a)*(r*.72 if wide else r)+m*math.sin(a)*r*sg; q=c+u; q[2]-=hang*k*max(0,-(u[2]/max(r,1e-4)))*1.0; row.append(q)
            P.append(row)
        P=A(P); s.grid(P,'c',K(slot),cv=True,flip=sg>0,uv=3.)
        if wide: s.grid(P*1.0+0,'c',K(inner,.6),cv=True,flip=sg<0)
        if trim is not None: s.tubew(np.vstack([P[-1],P[-1][:1]]),.009 if not wide else .008,trim,seg=5,caps=False)
        return P
    def obi(s,slot=CC,z=.32,h=.13,off=.022,cord=None,knot=False,tails=False):
        s.wf=s.torso(); zs=[z-h/2,z-h/2+.01,z,z+h/2-.01,z+h/2]; of=[off-.012,off,off+.004,off,off-.012]; s.grid(A([[s.B.pt(a,s.Z(q),o) for a in np.arange(26)/26*TAU] for q,o in zip(zs,of)]),'c',K(slot),cv=True,flip=True,uv=3.)
        if cord is not None: s.tubew([s.B.pt(a,s.Z(z),off+.008) for a in np.linspace(0,TAU,27)],.008,cord,seg=5,caps=False)
        if knot: b=s.B.pt(math.pi,s.Z(z+.02),off+.02); [s.lock([b,b+A([sg*.06,.03,.035]),b+A([sg*.13,.03,.01]),b+A([sg*.1,.025,-.03])],.045,.35,slot,slot,up=(0,1,0)) for sg in (-1,1)]; s.box(b+A([0,.02,.005]),(.05,.045,.06),'c',K(slot,.9),bev=.012)
        if tails: s.wf=s.skirtw(.5); b=s.B.pt(.35,s.Z(z-.03),off+.012); [s.lock([b,b+A([.012*i,-.02,-.12]),b+A([.03*i,-.015,-.27]),b+A([.05*i,.0,-.36])],.022,.25,slot if cord is None else cord,slot if cord is None else cord,up=(0,-1,0)) for i in (-1,1)]
    def hakama(s,slot,end=.2,w=.055,trim=None,top_=.28):
        B=s.B;q=B.b['leg_r']; s.wf=s.skirtw(.35); zt=s.Z(top_);zc=s.zl(.9); s.grid(A([[B.pt(a,z,o) for a in np.arange(28)/28*TAU] for z,o in ((zt,.012),((zt+zc)/2,.02),(zc,.03))]),'c',K(slot),cv=True,uv=3.)
        for sg in (-1,1):
            s.wf=s.legw(sg); P=[]; T=np.linspace(-.02,1,9)
            for t in T:
                z=zc+.02+(s.zl(end)-zc)*t; f=(1-z/s.zl(1.)); c=B.leg(sg,min(2,max(0,f*2.02))); r=(.098+w*max(0,t)**1.2)*q; row=[]
                for a in np.arange(32)/32*TAU: rr=r*(1+.075*math.cos(a*8)*min(1,t*2)); row.append((c[0]+math.cos(a)*rr*1.0+sg*.012*t,c[1]+math.sin(a)*rr*1.12,z))
                P.append(row)
            C=A([[K(slot,.82+.18*(math.cos(a*8)*.5+.5)) for a in np.arange(32)/32*TAU] for _ in T]); s.grid(A(P),'c',C,cv=True,flip=False,uv=3.); s.grid(A(P)[-2:],'c',K(DK,.5),cv=True,flip=True)
            if trim is not None: s.tubew(A(P[-1]+P[-1][:1]),.008,trim,seg=5,caps=False)
    def pants(s,slot,off=.016,t1=1.7,puff=.0):
        B=s.B; s.wf=s.torso(); s.grid(A([[B.pt(a,z,off) for a in np.arange(24)/24*TAU] for z in np.linspace(s.zl(.92),s.Z(.25),4)]),'c',K(slot),cv=True,flip=True,uv=3.)
        for sg in (-1,1): s.wf=s.legw(sg); T=np.linspace(-.12,t1,12); s.tubew([B.leg(sg,t) for t in T],[B.leg_r(t)+off+puff*math.sin(max(0,min(1,t/t1))*math.pi)**.7 for t in T],slot,seg=14)
    def skirt(s,slot,end=.12,flare=.12,z=.3,slit=None,trim=None,pleat=0,off=.018,a0=0.,a1=TAU,n=11,inner=DK,ragged=0.,stiff=.35):
        B=s.B; full=a1-a0>TAU-.01; m=40; An=np.arange(m)/m*TAU if full else np.linspace(a0,a1,m); zt=s.Z(z);ze=s.zl(end); P=[];C=[]; q=B.b['leg_r']**.6
        for i in range(n):
            t=i/(n-1); row=[];cr=[]; 
            for j,a in enumerate(An):
                zz=zt+(ze-zt)*t; 
                if ragged and i==n-1: zz+=ragged*(j%2)+ragged*.6*math.sin(j*2.3)
                rx,ry,yc=B.ring(max(zz,B.b['leg']+.03),off); fl=flare*q*max(0,(zt-zz)/(zt-ze))**1.1; pl=1+pleat*math.cos(a*12)*min(1,t*1.6); row.append((math.sin(a)*(rx+fl)*pl,yc-math.cos(a)*(ry+fl*1.05)*pl,zz)); cr.append(K(slot,1-.18*(pleat>0)*(.5-.5*math.cos(a*12)),t))
            P.append(row);C.append(cr)
        P=A(P); s.wf=s.skirtw(stiff); s.grid(P,'c',A(C),cv=full,flip=False,uvs=A([[(j/m*8,(1-i/(n-1))*2) for j in range(m+(1 if full else 0))] for i in range(n)])); s.grid(P,'c',K(inner,.55),cv=full,flip=True)
        if trim is not None: s.tubew(np.vstack([P[-1],P[-1][:1]]) if full else P[-1],.009,trim,seg=5,caps=False)
        if trim is not None and not full: [s.tubew(P[:,k],.008,trim,seg=5) for k in (0,-1)]
    def tassets(s,slot=LA,rows=4,n=5,z=.2,L=.3,cord=CO,arc=5.4):
        B=s.B; s.wf=s.skirtw(.45); q=B.b['leg']
        for k in range(n):
            a=-arc/2+arc*(k+.5)/n; w=arc/n*.86
            for i in range(rows):
                z0=s.Z(z)-L*q*i/rows; z1=z0-L*q*1.12/rows; o0=.03+.03*i; P=[]
                for zz,o in ((z0,o0),(z1,o0+.034),(z1-.004,o0+.026)): rx,ry,yc=B.ring(max(zz,s.zl(1.02)),o); P.append([(math.sin(b)*rx,yc-math.cos(b)*ry,zz) for b in np.linspace(a-w/2,a+w/2,6)])
                s.grid(A(P),'c',A([[K(slot,.75)]*6,[K(slot,1.12)]*6,[K(slot,.6)]*6]),two=True)
                for b in (a-w*.25,a+w*.25): rx,ry,yc=B.ring(max(z1,s.zl(1.02)),o0+.034); s.box((math.sin(b)*rx,yc-math.cos(b)*ry,z1+.018),(.018,.012,.022),'c',K(cord),R=rotz(b),bev=.003)
    def cuirass(s,slot=LA,rows=5,z0=.18,z1=.8,off=.026,cord=CO,trim=GO,emblem=True):
        B=s.B; s.wf=s.torso()
        for i in range(rows):
            a,b=z0+(z1-z0)*i/rows,z0+(z1-z0)*(i+1.12)/rows; s.grid(A([[B.pt(t,s.Z(q),o) for t in np.arange(30)/30*TAU] for q,o in ((a,off+.006),(a+.004,off+.014),(b,off))]),'c',A([[K(slot,.6)]*30,[K(slot,1.12)]*30,[K(slot,.8)]*30]),cv=True,flip=True)
            if i: [s.box(B.pt(t,s.Z(a+.02),off+.014),(.016,.01,.022),'c',K(cord),R=rotz(t),bev=.003) for t in np.linspace(-1.3,1.3,9)]
        s.tubew([B.pt(t,s.Z(z1+.02),off+.004) for t in np.linspace(0,TAU,31)],.011,trim,seg=6,caps=False)
        for sg in (-1,1): s.tubew([B.pt(sg*.62,s.Z(z1),off+.004),B.pt(sg*.8,s.Z(.93),off+.006),B.pt(sg*1.35,s.Z(1.0),off+.0),B.pt(sg*2.2,s.Z(.95),off+.006),B.pt(sg*2.5,s.Z(z1),off+.004)],.017,LE,seg=6)
        if emblem: p=B.pt(0,s.Z(.58),off+.012); s.lathe([(0,0),(.034,0),(.034,.008),(.026,.012),(0,.012)],'c',K(GO),p,seg=16,R=rotx(math.pi/2)); s.lathe([(0,.0),(.016,.004),(0,.012)],'c',K(GL),p+A([0,-.01,0]),seg=8,R=rotx(math.pi/2))
    def plate(s,slot=ME,off=.022,trim=GO):
        B=s.B; s.wf=s.torso(); P=[]; 
        for z in np.linspace(.3,.93,9): P.append([B.pt(t,s.Z(z),off+.02*math.exp(-(((t+math.pi)%TAU-math.pi)/.35)**2)*math.sin(min(1,(z-.3)/.5)*math.pi*.9)) for t in np.arange(30)/30*TAU])
        s.grid(A(P),'c',K(slot),cv=True,flip=True); [s.tubew([B.pt(t,s.Z(z),off+.006) for t in np.linspace(0,TAU,31)],.011,trim,seg=6,caps=False) for z in (.3,.93)]; p=B.pt(0,s.Z(.68),off+.026); s.lathe([(0,-.05),(.028,0),(0,.05)],'c',K(GL),p,seg=6); [s.tubew([p+A([sg*.03,0,0]),B.pt(sg*.5,s.Z(.76),off+.012),B.pt(sg*.95,s.Z(.88),off+.008)],.007,GO,seg=5) for sg in (-1,1)]
    def sode(s,sg,slot=LA,rows=5,sc=1.,cord=CO,trim=GO):
        B=s.B;q=(B.b['limb']**.6)*sc; sd='L' if sg>0 else 'R'; s.wf=lambda V:[{'upperarm.'+sd:.65,'shoulder.'+sd:.35}]*len(V); c=B.arm(sg,.05); d=ADIR*A([sg,1,1]); o=nrm(A([sg*.75,0,.66]))
        for i in range(rows):
            P=[]
            for t,h in ((i/rows,.0),((i+1.1)/rows,.017),((i+1.1)/rows-.02,.008)): b=c+o*(B.arm_r(.1)+.022+h*q)+d*(t*.215-.03)*q; P.append([b+A([0,-math.sin(a)*.125*q,0])-o*(1-math.cos(a))*.13*q for a in np.linspace(-.95,.95,7)])
            s.grid(A(P),'c',A([[K(slot,.72)]*7,[K(slot,1.12)]*7,[K(slot,.6)]*7]),two=True)
            for a in (-.5,0,.5): b=c+o*(B.arm_r(.1)+.036*q)+d*((i+1.)/rows*.215-.035)*q; s.box(b+A([0,-math.sin(a)*.125*q,0])-o*(1-math.cos(a))*.13*q,(.012,.02,.02),'c',K(cord),R=frame(d,o),bev=.003)
        b=c+o*(B.arm_r(.1)+.026)-d*.032*q; s.tubew([b+A([0,-math.sin(a)*.125*q,0])-o*(1-math.cos(a))*.13*q for a in np.linspace(-.95,.95,9)],.011,trim,seg=6)
    def pauldron(s,sg,slot=ME,trim=GO,spike=False,sc=1.):
        B=s.B; sd='L' if sg>0 else 'R'; s.wf=lambda V:[{'upperarm.'+sd:.6,'shoulder.'+sd:.4}]*len(V); d=ADIR*A([sg,1,1]); o=nrm(A([sg*.7,0,.75])); c=B.arm(sg,.02)
        for i in range(3):
            R=(B.arm_r(0)*1.55+.012-.006*i)*sc; b=c+d*(.045*i)*sc; fr=frame(o,(0,1,0)); s.lathe([(R,0-.01),(R*.97,R*.3),(R*.72,R*.68),(R*.35,R*.88),(0,R*.95)] if i==0 else [(R*1.02,-.012),(R*.98,R*.25),(R*.86,R*.45)],'c',K(slot,1-.08*i),b,seg=16,R=fr,sharp=False); s.tubew([b+fr@A([math.cos(a)*R*1.01,math.sin(a)*R*1.01,-.01]) for a in np.linspace(0,TAU,19)],.0075,trim,seg=5,caps=False)
        if spike: [s.lathe([(.02*sc,0),(.012*sc,.05*sc),(0,.11*sc)],'c',K(HO),c+frame(o,(0,1,0))@A([math.cos(a)*r,math.sin(a)*r,B.arm_r(0)*1.35*sc*(1-r*3)+.01]),seg=6,R=frame(nrm(o+A([0,math.sin(a)*.6*(r>0),0]))),sharp=False) for a,r in ((0,0),(1.57,.045),(-1.57,.045))]
    def bracer(s,sg,slot=LA,trim=GO,t0=1.2,t1=1.92,off=.014,wrap=False,claws=False):
        B=s.B; s.wf=s.armw(sg); T=np.linspace(t0,t1,7); 
        if wrap: s.tubew([B.arm(sg,t) for t in T for _ in (0,)],[B.arm_r(t)+.009 for t in T],slot,seg=10); [s.tubew([B.arm(sg,t)+frame(ADIR*A([sg,1,1]))@A([math.cos(a)*(B.arm_r(t)+.01),math.sin(a)*(B.arm_r(t)+.01),.012*math.sin(a)]) for a in np.linspace(0,TAU,11)],.0055,trim,seg=4,caps=False) for t in np.linspace(t0+.05,t1-.05,6)]; return
        s.tubew([B.arm(sg,t) for t in T],[B.arm_r(t)+off+.008*(i==0) for i,t in enumerate(T)],slot,seg=10); [s.tubew([B.arm(sg,t)+frame(ADIR*A([sg,1,1]))@A([math.cos(a)*(B.arm_r(t)+off+.004),math.sin(a)*(B.arm_r(t)+off+.004),0]) for a in np.linspace(0,TAU,13)],.007,trim,seg=5,caps=False) for t in (t0,t1)]
    def greave(s,sg,slot=LA,trim=GO,t0=1.08,t1=1.88,off=.014,knee=True):
        B=s.B; s.wf=s.legw(sg); T=np.linspace(t0,t1,7); s.tubew([B.leg(sg,t)+A([0,.006,0]) for t in T],[B.leg_r(t)+off for t in T],slot,seg=12); [s.tubew([B.leg(sg,t)+A([math.cos(a)*(B.leg_r(t)+off+.004),.006+math.sin(a)*(B.leg_r(t)+off+.004),0]) for a in np.linspace(0,TAU,13)],.008,trim,seg=5,caps=False) for t in (t0,t1)]
        if knee: k=B.leg(sg,1.0)+A([0,-B.leg_r(1)-.004,.0]); s.lathe([(.05*B.b['leg_r'],0),(.042*B.b['leg_r'],.022),(.0,.04)],'c',K(slot,1.08),k,seg=10,R=rotx(math.pi/2),sharp=False)
    def boot(s,sg,slot=LE,t0=1.35,cuff=None,sole=DK): B=s.B; s.wf=s.legw(sg); T=np.linspace(t0,1.98,6); s.tubew([B.leg(sg,t) for t in T],[B.leg_r(t)+.014+.012*(i==0) for i,t in enumerate(T)],slot,seg=12); s.foot(sg,slot,sole,1.06,.004); s.wf=s.legw(sg); (s.tubew([B.leg(sg,t0)+A([math.cos(a),math.sin(a),0])*(B.leg_r(t0)+.024) for a in np.linspace(0,TAU,13)],.014,cuff,seg=6,caps=False) if cuff is not None else 0)
    def sandal(s,sg,sock=WH): s.foot(sg,sock,WD,1.,.0); 
    def cape(s,slot=CA,inner=CB_,end=.12,w=1.25,ragged=0.,trim=None,collar=True):
        B=s.B; J=B.J; s.wf=s.chain('chest',['cape1','cape2','cape3'],[J[f'cape{i}'] for i in (1,2,3,4)]); zt=s.Z(.95);ze=s.zl(end); m=22;n=13; P=[]
        for i in range(n):
            t=i/(n-1); z=zt+(ze-zt)*t; row=[]
            for j in range(m):
                a=math.pi+(-1+2*j/(m-1))*w*(1-.12*t); rx,ry,yc=B.ring(max(z,s.Z(.35)),.035); fl=.17*t**1.2; zz=z+(ragged*((j*7)%3)*.5 if i==n-1 else 0); f=1+.045*t*math.cos(j*1.35); row.append((math.sin(a)*(rx+fl)*f,yc-math.cos(a)*(ry+fl*1.3)*f+.02*t,zz))
            P.append(row)
        P=A(P); s.grid(P,'c',A([[K(slot,.85+.15*math.cos(j*1.35),i/(n-1)) for j in range(m)] for i in range(n)]),flip=False,uvs=A([[(j/m*5,(1-i/(n-1))*2) for j in range(m)] for i in range(n)])); s.grid(P,'c',K(inner,.7),flip=True)
        if trim is not None: s.tubew(P[-1],.009,trim,seg=5); [s.tubew(P[:,k],.009,trim,seg=5) for k in (0,-1)]
        if collar: s.wf=s.torso(); s.tubew([B.pt(a,s.Z(.96+.03*abs(a)/math.pi),.035) for a in np.linspace(-math.pi,math.pi,25)],.024,slot,seg=8,caps=False); s.lathe([(0,0),(.022,0),(.018,.01),(0,.012)],'c',K(GO),B.pt(0,s.Z(.95),.06),seg=10,R=rotx(math.pi/2))
    def fur(s,slot=FU,z=.97,L=.1,n=26,off=.03,w=.034):
        s.wf=s.torso(); B=s.B
        for lay in range(3):
            for i in range(n): a=(i+.5*lay)/n*TAU; b=B.pt(a,s.Z(z+.015-.03*lay),off); d=nrm(A([math.sin(a),-math.cos(a),-.35-.5*lay])); s.lock([b-d*.02,b+d*L*.5+A([0,0,.012]),b+d*L+A([0,0,-.02])],w,.6,slot,FT,up=(0,0,1),seg=5)
    def scarf(s,slot=CO,tail=True):
        B=s.B; s.wf=s.torso(); [s.tubew([B.pt(a,s.Z(.985+.05*k)+.008*math.sin(a*3+k),.03-.008*k) for a in np.linspace(-math.pi,math.pi,25)],.03-.004*k,slot,seg=8,caps=False) for k in (0,1)]
        if tail: s.wf=s.chain('chest',['cape1','cape2','cape3'],[B.J[f'cape{i}'] for i in (1,2,3,4)]); b=B.pt(2.7,s.Z(.98),.04); [s.lock([b,b+A([sg*.03,.07,-.08]),b+A([sg*.05,.1,-.3]),b+A([sg*.07,.12,-.55+.1*sg])],.045,.18,slot,slot,up=(0,1,0)) for sg in (-1,1)]
    def mantle(s,slot=CA,L=.2,flare=.1,trim=None,z=1.0,ragged=0.,inner=DK):
        B=s.B; s.wf=lambda V:[{'chest':.7,('shoulder.L' if p[0]>0 else 'shoulder.R'):.3} if abs(p[0])>.09 else {'chest':1.} for p in V]; P=[]; sh=B.b['sh']+B.arm_r(0); n=7;m=32
        for i in range(n):
            t=i/(n-1); z0=s.Z(z)-L*t**1.3; row=[]
            for j in range(m): a=j/m*TAU; rx,ry,yc=B.ring(s.Z(z),.02); rx=rx+(sh+.03-rx)*math.sin(min(1,t*1.4)*math.pi/2)+flare*t*.6; ry=ry+(B.ring(s.Z(.8))[1]+.03-ry)*min(1,t*1.4)+flare*t*.5; row.append((math.sin(a)*rx,yc-math.cos(a)*ry,z0+(ragged*(j%2) if i==n-1 else 0)))
            P.append(row)
        P=A(P); s.grid(P,'c',A([[K(slot,.9+.1*math.cos(j*1.9),i/n) for j in range(m)] for i in range(n)]),cv=True,uvs=A([[(j/m*7,1-i/n) for j in range(m+1)] for i in range(n)])); s.grid(P,'c',K(inner,.6),cv=True,flip=True)
        if trim is not None: s.tubew(np.vstack([P[-1],P[-1][:1]]),.009,trim,seg=5,caps=False)
    def strap(s,a0,z0,a1,z1,slot=LE,off=.026,r=.016): s.wf=s.torso(); s.tubew([s.B.pt(a0+(a1-a0)*t,s.Z(z0+(z1-z0)*t),off) for t in np.linspace(0,1,9)],r,slot,seg=6); s.tubew([s.B.pt(TAU+a0+(a1-TAU-a0)*t,s.Z(z0+(z1-z0)*t),off) for t in np.linspace(0,1,12)],r,slot,seg=6)
    def pouch(s,a,z=.2,sc=1.): s.wf=s.torso(); p=s.B.pt(a,s.Z(z),.035); s.box(p,(.07*sc,.045*sc,.075*sc),'c',K(LE),R=rotz(a),bev=.012); s.box(p+rotz(a)@A([0,-.024*sc,.02*sc]),(.075*sc,.012,.035*sc),'c',K(LE,.8),R=rotz(a),bev=.005); s.box(p+rotz(a)@A([0,-.032*sc,.006*sc]),(.016,.008,.016),'c',K(GO),R=rotz(a),bev=.003)
    def bare(s,arms=(-.1,2),legs=None,torso=False,hands=True,hs=SK):
        for sg in (-1,1):
            if arms: s.skin_arm(sg,*arms)
            if hands: s.hand(sg,hs)
            if legs: s.skin_leg(sg,*legs)
        if torso: s.skin_torso(s.B.b['leg']-.02)

def o_samurai(s): s.top(CB_,.014,.0,1.,.5,.55,CC,WH); [s.sleeve(g,CB_,1.45,.014,.03) for g in (-1,1)]; s.bare((1.1,2)); s.hakama(CA,.16,.05,CC); s.cuirass(); s.obi(CC,.2,.12,.04,GO); s.tassets(LA,4,5,.17,.27); [s.sode(g) for g in (-1,1)]; [s.bracer(g) for g in (-1,1)]; [s.sandal(g) for g in (-1,1)]; [s.greave(g,LA,GO,1.35,1.9,.012,False) for g in (-1,1)]
def o_assassin(s): s.top(CA,.012,.0,1.02,.42,.62,CC,DK); [s.sleeve(g,CA,1.15,.012) for g in (-1,1)]; s.bare((1.,2),hs=LE); [s.bracer(g,LE,CC,1.05,1.95,wrap=True) for g in (-1,1)]; s.pants(CB_,.014,1.6,.02); [s.boot(g,LE,1.2,CC) for g in (-1,1)]; s.obi(LE,.24,.09,.022,ME); s.scarf(CC); s.strap(.7,.95,-.9,.25); [s.pouch(a,.17,.85) for a in (1.3,-1.3,2.3)]; s.skirt(CA,.62,.05,.24,a0=1.2,a1=TAU-1.2,trim=CC); s.pauldron(-1,LE,ME,sc=.85); [s.box(s.B.pt(-.35+.23*i,s.Z(.62-.06*i),.04),(.014,.012,.08),'c',K(BL),R=roty(.7),bev=.003) for i in range(3)]
def o_berserker(s): s.bare((-.1,2),None,True); s.pants(CB_,.016,1.7,.03); s.fur(FU,1.0,.12,24,.03,.042); s.strap(.6,.98,-1.1,.25,LE,.012,.022); s.strap(-.6,.98,1.1,.25,LE,.012,.022); s.wf=s.torso(); s.lathe([(0,0),(.05,0),(.042,.014),(0,.018)],'c',K(GO),s.B.pt(0,s.Z(.66),.022),seg=14,R=rotx(math.pi/2)); s.pauldron(1,ME,GO,True,1.2); s.obi(LE,.2,.14,.026,GO); s.skirt(CA,.5,.09,.2,ragged=.05,trim=None,pleat=.03); s.skirt(FU,.72,.08,.2,ragged=.06,off=.03); [s.bracer(g,ME,GO,1.1,1.95,.016) for g in (-1,1)]; [s.boot(g,FU,1.15,LE) for g in (-1,1)]
def o_paladin(s): s.top(WH,.012,.0,1.02); [s.sleeve(g,WH,1.3,.012) for g in (-1,1)]; s.bare((1.2,2),hs=ME); s.plate(ME); s.pants(DK,.014,1.6); [s.pauldron(g,ME,GO,False,1.18) for g in (-1,1)]; [s.bracer(g,ME,GO,1.0,1.95,.018) for g in (-1,1)]; [s.greave(g,ME,GO,1.05,1.9,.018) for g in (-1,1)]; [s.foot(g,ME,DK,1.08,.004) for g in (-1,1)]; s.obi(LE,.24,.1,.03,GO); s.skirt(CA,.3,.09,.22,a0=-.55,a1=.55,trim=GO); s.skirt(CA,.3,.1,.22,a0=math.pi-.7,a1=math.pi+.7,trim=GO); s.tassets(ME,3,6,.2,.2,GO,5.6); s.cape(CA,CB_,.14,1.15,trim=GO)
def o_ranger(s): s.top(CB_,.013,.0,1.02,.4,.62,CC,WH); [s.sleeve(g,CB_,1.2,.014) for g in (-1,1)]; s.bare((1.,2)); [s.bracer(g,LE,GO,1.05,1.9) for g in (-1,1)]; s.pants(LE,.013,1.6); [s.boot(g,LE,1.12,CC) for g in (-1,1)]; s.skirt(CA,.52,.08,.3,a0=.35,a1=TAU-.35,trim=CC); s.mantle(CA,.17,.05,CC); s.obi(LE,.27,.08,.026,GO); s.strap(.6,.95,-1.,.25); s.pouch(1.2); s.wf=s.rig('chest'); q=s.B.pt(math.pi-.35,s.Z(.62),.075); s.lathe([(0,-.24),(.05,-.23),(.058,.2),(.05,.21),(.045,.1),(0,.1)],'c',K(LE),q,seg=10,R=roty(.35)); [s.tubew([q+roty(.35)@A([.02*math.cos(i*2.4),.02*math.sin(i*2.4),.1]),q+roty(.35)@A([.024*math.cos(i*2.4),.024*math.sin(i*2.4),.34])],.004,WD,seg=4) for i in range(6)]; [s.box(q+roty(.35)@A([.024*math.cos(i*2.4),.024*math.sin(i*2.4),.31]),(.018,.004,.06),'c',K(CC),R=roty(.35)@rotz(i),bev=.001) for i in range(6)]
def o_mage(s): s.top(CA,.014,.0,1.02,.5,.45,GO,WH); [s.sleeve(g,CA,1.95,.016,.1,GO,.13,CB_) for g in (-1,1)]; s.bare((1.6,2)); s.skirt(CB_,.06,.13,.28,trim=GO,pleat=.025); s.skirt(CA,.1,.17,.3,a0=.45,a1=TAU-.45,trim=GO); s.obi(CC,.3,.2,.024,GO,True,True); s.mantle(CB_,.15,.07,GO); [s.sandal(g,DK) for g in (-1,1)]; s.wf=s.torso(); s.lathe([(0,-.03),(.022,0),(0,.035)],'c',K(GL),s.B.pt(0,s.Z(.86),.05),seg=6)
def o_necro(s): s.top(DK,.012,.0,1.02,.35,.6,CC,CB_); [s.sleeve(g,CA,1.95,.014,.085,CC,.16,DK) for g in (-1,1)]; s.bare((1.5,2)); s.skirt(DK,.08,.12,.28,pleat=.03,ragged=.04); s.skirt(CA,.06,.17,.3,a0=.5,a1=TAU-.5,trim=CC,ragged=.06); s.obi(LE,.27,.1,.024,HO); s.mantle(CA,.2,.1,None,1.02,.05); s.wf=s.torso(); [s.tubew([s.B.pt(sg*.05,s.Z(.78-.09*i),.03),s.B.pt(sg*.45,s.Z(.8-.09*i),.034),s.B.pt(sg*.95,s.Z(.76-.09*i),.026)],[.012,.013,.005],HO,seg=6) for i in range(4) for sg in (-1,1)]; s.tubew([s.B.pt(0,s.Z(.84-.4*t),.034) for t in np.linspace(0,1,6)],.012,HO,seg=6); [s.foot(g,LE) for g in (-1,1)]; [s.lathe([(0,-.03),(.024,-.02),(.032,.008),(.022,.034),(0,.04)],'c',K(HO),s.B.pt(a,s.Z(.16),.05),seg=8,sharp=False) for a in (.75,-.75)]
def o_monk(s): s.bare((-.1,2),None,True); s.top(CA,.014,.0,1.01,.75,.35,CC,SK); s.pants(CB_,.016,1.55,.045); s.obi(CC,.22,.13,.026,None,False,True); [s.bracer(g,WH,CC,1.05,1.95,wrap=True) for g in (-1,1)]; s.wf=s.torso(); [s.lathe([(0,-.021),(.019,-.01),(.021,.003),(.012,.018),(0,.021)],'c',K(WD),s.B.pt(a,s.Z(1.0-.26*math.cos(a/2)**4*1.),.034+.012*math.cos(a/2)),seg=7,sharp=False) for a in np.linspace(-math.pi,math.pi,25)[:-1]]
def monk_feet(s): [(setattr(s,'wf',s.legw(g)),s.tubew([s.B.leg(g,t) for t in np.linspace(1.4,1.98,5)],[s.B.leg_r(t)+.01 for t in np.linspace(1.4,1.98,5)],WH,seg=10),s.sandal(g,SK)) for g in (-1,1)]; s.sode(1,WD,3,.8,CC,CC)
def o_spellblade(s): s.top(CA,.014,.0,1.02,.36,.6,GO,WH,cross=False); s.sleeve(1,CA,1.95,.014,.07,GO,.08,CB_); s.sleeve(-1,CB_,1.25,.013); s.bare((1.1,2)); s.bracer(-1,ME,GO,1.05,1.95); s.pants(DK,.013,1.6); [s.boot(g,LE,1.05,GO) for g in (-1,1)]; s.skirt(CA,.24,.12,.28,a0=.75,a1=TAU-.35,trim=GO); s.obi(CC,.27,.13,.026,GO); s.pauldron(-1,ME,GO,False,1.05); s.strap(-.6,.95,1.,.25,LE,.024,.012); s.wf=s.torso(); s.lathe([(0,-.03),(.02,0),(0,.03)],'c',K(GL),s.B.pt(0,s.Z(.9),.03),seg=6)
def o_druid(s): s.top(CB_,.013,.0,1.02,.45,.5,CC,CA); [s.sleeve(g,CB_,1.35,.014,.04,CC) for g in (-1,1)]; s.bare((1.1,2)); [s.bracer(g,WD,CC,1.2,1.9,wrap=True) for g in (-1,1)]; s.skirt(CB_,.16,.12,.28,pleat=.03); s.wf=s.skirtw(.4); [s.lock([s.B.pt(a,s.Z(.26),.03+.004*k),s.B.pt(a,s.Z(.05),.06+.01*k)+A([math.sin(a),-math.cos(a),0])*.02,s.B.pt(a,s.zl(1.02),.09)+A([math.sin(a)*.05,-math.cos(a)*.05,-.12-.1*k])],.06,.14,CA if (j+k)%2 else CC,CC,up=(math.sin(a),-math.cos(a),0)) for k in (1,0) for j,a in enumerate((np.arange(13)+.5*k)/13*TAU)]; s.obi(LE,.26,.09,.04,WD); s.fur(CA,1.0,.13,20,.03,.05); [s.foot(g,LE) for g in (-1,1)]
def o_villager(s): s.top(CA,.014,.0,1.02,.42,.52,CC,WH); [s.sleeve(g,CA,1.6,.014,.05,None,.05) for g in (-1,1)]; s.bare((1.3,2)); s.obi(CB_,.25,.11,.024,None,True); s.pants(CB_,.016,1.5,.03); s.skirt(CA,.72,.03,.24); [s.sandal(g) for g in (-1,1)]
def o_kimono(s): s.top(CA,.014,.0,1.02,.4,.55,CC,WH); [s.sleeve(g,CA,1.85,.015,.075,CC,.17,CB_) for g in (-1,1)]; s.bare((1.5,2)); s.skirt(CA,.07,.05,.3,trim=CC); s.obi(CB_,.34,.24,.026,CC,True); [s.sandal(g) for g in (-1,1)]
def o_noble(s): o_kimono(s); s.skirt(CB_,.03,.2,.98 if False else .3,a0=.6,a1=TAU-.6,trim=GO); s.mantle(CB_,.22,.1,GO); s.wf=s.torso(); s.lathe([(0,-.03),(.024,0),(0,.03)],'c',K(GL),s.B.pt(0,s.Z(.9),.06),seg=6)
def o_guard(s): s.top(CB_,.013,.0,1.02,.4,.6,CC,WH); [s.sleeve(g,CB_,1.4,.014) for g in (-1,1)]; s.bare((1.2,2)); s.cuirass(LA,4,.2,.78,.024,CC,ME,False); s.obi(LE,.2,.08,.036); s.tassets(LA,2,5,.18,.2,CC); s.pants(CA,.015,1.6,.03); [s.greave(g,LA,CC,1.3,1.9,.012,False) for g in (-1,1)]; [s.sandal(g) for g in (-1,1)]; [s.bracer(g,LA,CC) for g in (-1,1)]
def o_smith(s): s.bare((-.1,2)); s.top(CB_,.012,.0,1.,.5,.5,LE,SK); s.pants(CA,.016,1.6,.02); [s.boot(g,LE,1.3,ME) for g in (-1,1)]; s.skirt(LE,.42,.05,.28,a0=-1.1,a1=1.1); s.wf=s.torso(); s.grid(A([[s.B.pt(a,s.Z(z),.024) for a in np.linspace(-.62,.62,8)] for z in np.linspace(.2,.82,6)]),'c',K(LE),flip=True); [s.tubew([s.B.pt(g*.55,s.Z(.82),.026),s.B.pt(g*.95,s.Z(1.),.022),s.B.pt(g*2.4,s.Z(.9),.02),s.B.pt(g*2.8,s.Z(.3),.02)],.011,LE,seg=6) for g in (-1,1)]; s.obi(LE,.24,.09,.032,ME); [s.bracer(g,LE,ME,1.1,1.95) for g in (-1,1)]; s.pouch(1.5); s.pouch(-1.5)
def o_hollow(s): s.top(DK,.014,.0,1.02,.4,.55,CC,DK); [s.sleeve(g,CA,1.7,.014,.07,None,.12,DK) for g in (-1,1)]; s.bare((1.3,2),(1.2,2)); s.cuirass(LA,3,.4,.8,.024,CC,ME,False); s.skirt(CA,.24,.12,.28,ragged=.1,pleat=.04); s.skirt(DK,.4,.09,.27,ragged=.08); s.obi(CC,.24,.08,.028,None,False,True); [s.foot(g,DK) for g in (-1,1)]; s.sode(-1,LA,3,.9,CC,ME); [s.bracer(g,DK,CC,wrap=True) for g in (-1,1)]
def o_beast(s): s.bare((-.1,2),(-.1,2),True); s.obi(LE,.12,.12,.024,HO); s.skirt(FU,.58,.07,.14,ragged=.07); s.fur(FU,1.0,.15,22,.03,.05); [s.bracer(g,LE,HO,1.15,1.9) for g in (-1,1)]; [s.boot(g,FU,1.4,LE) for g in (-1,1)]; s.strap(.6,.95,-1.,.2,LE,.012,.02); s.pauldron(-1,HO,LE,True,1.25)
def o_golem(s):
    B=s.B; r=np.random.default_rng(4)
    def rk(c,sz,wf,i,sl=LA): s.wf=wf; s.rock(c,sz,'c',K(sl),seed=i,sub=2,cut=9,rough=.05)
    T=s.torso(); rk(B.pt(0,s.Z(.72),-.12),(.36,.27,.26),s.rig('chest'),1); rk(B.J['spine'],(.24,.2,.18),s.rig('spine'),2); rk(B.J['hips']-A([0,0,.04]),(.27,.22,.16),s.rig('hips'),3)
    for g,sd in ((1,'L'),(-1,'R')):
        for b,t,q in (('upperarm.',.1,.19),('upperarm.',.7,.13),('forearm.',1.3,.15),('forearm.',1.75,.17)): rk(B.arm(g,t),(q,q,q*1.1),s.rig(b+sd),int(t*50)+g)
        rk(B.arm(g,2)+ADIR*A([g,1,1])*.09,(.16,.15,.17),s.rig('hand.'+sd),9+g)
        for b,t,q in (('thigh.',.2,.17),('thigh.',.75,.14),('shin.',1.3,.15),('shin.',1.75,.15)): rk(B.leg(g,t),(q,q,q*1.25),s.rig(b+sd),int(t*70)+g)
        rk(B.J['foot.'+sd]+A([0,-.06,-.03]),(.15,.22,.1),s.rig('foot.'+sd),20+g); s.wf=s.rig('chest'); s.lathe([(.07,-.1),(.08,.12),(0,.42)],'c',K(GL),B.pt(math.pi-g*.7,s.Z(.95),-.02),seg=6,R=rotx(-.5)@roty(g*.35))
    s.wf=s.rig('chest'); s.lathe([(0,-.09),(.07,0),(0,.09)],'c',K(GL),B.pt(0,s.Z(.75),.12),seg=6); rk(B.J['head']+A([0,0,.1]),(.17,.17,.16),s.rig('head'),31); s.wf=s.rig('head'); [s.lathe([(0,0),(.028,.008),(0,.02)],'c',K(GL),B.J['head']+A([g*.06,-.165,.12]),seg=6,R=rotx(math.pi/2)) for g in (-1,1)]
def o_sovereign(s): s.top(DK,.014,.0,1.02,.4,.6,GO,CB_); [s.sleeve(g,CA,1.9,.016,.11,GO,.2,CB_) for g in (-1,1)]; s.bare((1.4,2),hs=DK); s.plate(LA,.024,GO); s.skirt(CB_,.02,.2,.28,trim=GO,pleat=.03); s.skirt(CA,.0,.27,.3,a0=.55,a1=TAU-.55,trim=GO); s.obi(GO,.28,.12,.034,GL); s.tassets(LA,4,6,.22,.33,GL,5.6); [s.sode(g,LA,6,1.35,GL,GO) for g in (-1,1)]; [s.pauldron(g,LA,GO,True,1.25) for g in (-1,1)]; [s.bracer(g,LA,GO,1.05,1.95,.018) for g in (-1,1)]; s.cape(CA,GL2,.0,1.3,.05,GO); [s.boot(g,LA,1.05,GO) for g in (-1,1)]
def f_molten(s): [s.bracer(g,LA,GL,1.0,1.98,.03) for g in (-1,1)]; s.wf=s.torso(); [s.lathe([(.05*(1-i*.12),0),(.035*(1-i*.12),.08),(0,.24-.03*i)],'c',K(LA if i%2 else GL),s.B.pt(math.pi+g*.42,s.Z(.95-.17*i),.0),seg=6,R=rotx(-1.0)@roty(g*.4)) for i in range(4) for g in (-1,1)]; [s.pauldron(g,LA,GL,True,1.35) for g in (-1,1)]
def f_titan(s): [s.sode(g,LA,6,1.6,CO,GO) for g in (-1,1)]; s.fur(FU,1.0,.16,24,.04,.05); s.tassets(LA,4,5,.2,.36,CO); s.wf=s.rig('chest'); [s.tubew([s.B.pt(math.pi+g*.6,s.Z(.5),.05),s.B.pt(math.pi+g*.6,s.Z(1.1),.12)+A([g*.05,0,.45])],.014,WD,seg=6) for g in (-1,1)]; [s.grid(A([[s.B.pt(math.pi+g*.6,s.Z(1.1),.12)+A([g*.05+x*g,.0+.02*math.sin(z*9),.45-z]) for x in np.linspace(0,.26,4)] for z in np.linspace(0,.62,7)]),'c',K(CO),two=True) for g in (-1,1)]
def f_runes(s): s.mantle(GL2,.16,.12,GL,1.03,.05); s.wf=s.torso(); [s.box(s.B.pt(a,s.Z(z),.045),(.014,.006,.07),'c',K(GL),R=rotz(a)@roty(q),bev=.001) for a,z,q in ((.3,.7,.5),(-.3,.7,-.5),(0,.56,0),(.35,.45,-.5),(-.35,.45,.5))]
def f_blood(s): s.wf=s.torso(); [s.lock([s.B.pt(a,s.Z(.9),.02),s.B.pt(a,s.Z(.98),.09),s.B.pt(a,s.Z(1.05),.13)+A([0,0,.14+.06*math.cos(a)])],.04,.35,GL,GL,up=(math.sin(a),-math.cos(a),0)) for a in np.linspace(1.1,TAU-1.1,11)]; [s.bracer(g,LA,GL,1.05,1.95,.02) for g in (-1,1)]; s.skirt(GL2,.3,.16,.2,a0=1.,a1=TAU-1.,ragged=.12,off=.03)
OUT=dict(samurai=o_samurai,assassin=o_assassin,berserker=o_berserker,paladin=o_paladin,ranger=o_ranger,mage=o_mage,necromancer=o_necro,monk=lambda s:(o_monk(s),monk_feet(s)),spellblade=o_spellblade,druid=o_druid,villager=o_villager,kimono=o_kimono,noble=o_noble,guard=o_guard,smith=o_smith,hollow=o_hollow,beast=o_beast,golem=o_golem,sovereign=o_sovereign,f_molten=f_molten,f_titan=f_titan,f_runes=f_runes,f_blood=f_blood)
HAIR=['short','spiky','bob','hime','ponytail','twin','long','swept','topknot','buns','braids','wild','mohawk']
def heads():
    P={'head':lambda s:s.head()}
    for k in ('human','elf','short','goblin'): P['ears_'+k]=lambda s,k=k:s.ears(k)
    P['ears_fox']=lambda s:s.foxears()
    for k in HAIR: P['hair_'+k]=lambda s,k=k:s.hair(k)
    for k in ('full','braid','short'): P['beard_'+k]=lambda s,k=k:s.beard(k)
    for k in ('oni','big','demon','dragon','antler','single'): P['horns_'+k]=lambda s,k=k:s.horns(k)
    for k in ('halo','sunhalo','broken','kasa','kabuto','hood','crown','wreath','band','mask_oni','mask_hollow','mask_fox','tusks','flame'): P['hat_'+k]=lambda s,k=k:s.headgear(k)
    for k in ('feather','bat','dragon','light','crystal','eclipse'): P['wings_'+k]=lambda s,k=k:s.wings(k)
    for k,n in (('fox',1),('fox',3),('fox',5),('fox',9),('dragon',1),('demon',1)): P[f'tail_{k}{n}']=lambda s,k=k,n=n:s.tail(k,n)
    return P
PARENT={'hips':'root','spine':'hips','chest':'spine','neck':'chest','head':'neck','hair1':'head','hair2':'hair1','hair3':'hair2','tail1':'hips','tail2':'tail1','tail3':'tail2','tail4':'tail3','tail5':'tail4','cape1':'chest','cape2':'cape1','cape3':'cape2'}
for q in 'LR': PARENT.update({f'shoulder.{q}':'chest',f'upperarm.{q}':f'shoulder.{q}',f'forearm.{q}':f'upperarm.{q}',f'hand.{q}':f'forearm.{q}',f'thigh.{q}':'hips',f'shin.{q}':f'thigh.{q}',f'foot.{q}':f'shin.{q}',f'toe.{q}':f'foot.{q}',f'wing1.{q}':'chest',f'wing2.{q}':f'wing1.{q}'})
END={'head':A([0,0,.25]),'hand.L':None,'hand.R':None}
def armature(B,name='Rig'):
    a=bpy.data.armatures.new(name); o=bpy.data.objects.new(name,a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT'); J=B.J
    # every bone rests axis-aligned, so local rotations mean the same thing on all five builds
    e=a.edit_bones.new('root'); e.head=(0,0,0); e.tail=(0,.08,0)
    for b,p in PARENT.items(): e=a.edit_bones.new(b); e.head=J[b]; e.tail=J[b]+A([0,.08,0]); e.roll=0; e.parent=a.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def skinned(cb,name,arm):
    o=cb.obj(name); g={}
    for i,w in enumerate(cb.W):
        for b,v in w.items():
            if b not in g: g[b]=o.vertex_groups.new(name=b)
            g[b].add([i],v,'REPLACE')
    o.parent=arm; m=o.modifiers.new('Armature','ARMATURE'); m.object=arm; return o
# weapons: grip at origin, blade towards -Y, edge down ------------------------------------
def weapons():
    W={}; F=A([0,-1.,0])
    def new(): c=G(Body('masc')); c.wf=lambda V:[{}]*len(V); return c
    def blade(c,y0,L,w,th=.006,curve=0.,slot=BL,tip=.12,edge=GL2,base=1.,ne=16):
        P=[];C=[]
        for i in range(ne):
            t=i/(ne-1); y=-(y0+L*t); k=1 if t<1-tip else ((1-t)/tip)**.6; ww=w*(base+(1-base)*t)*max(k,.02); z=curve*t*t; back=ww*.35; P.append([(0,y,z+back+0),(th*.8,y,z+back*.6),(th,y,z-ww*.1),(0,y,z-ww*.65*(1 if k==1 else 1)),(-th,y,z-ww*.1),(-th*.8,y,z+back*.6)]); C.append([K(slot,.8),K(slot,.86),K(slot,1.),K(slot,1.25),K(slot,1.),K(slot,.86)])
        c.grid(A(P),'c',A(C),cv=True,flip=True)
    def grip(c,a,b,r=.014,slot=WD,wrap=CO):
        c.tube([(0,-a,0),(0,-b,0)],r,'c',K(slot),seg=8)
        if wrap is not None: n=int(abs(b-a)/.022); [c.tube([(math.cos(t)*(r+.002),-a-(b-a)*(i+.5+.4*math.sin(t+i%2*3.14))/n,math.sin(t)*(r+.002)) for t in np.linspace(0,TAU,9)],.0035,'c',K(wrap),seg=4,caps=False) for i in range(n)]
    def disc(c,y,r,slot=GO,th=.008): c.lathe([(0,-th),(r,-th),(r,th),(0,th)],'c',K(slot),(0,-y,0),seg=16,R=rotx(math.pi/2))
    c=new(); grip(c,-.14,.12); disc(c,.13,.042); blade(c,.14,.98,.031,.0048,.105,tip=.07,ne=22); c.tube([(0,-.150-.02*0,0),(0,-.165,0)],.0165,'c',K(GO),seg=8); c.lathe([(.018,-.01),(.018,.01),(0,.014)],'c',K(GO),(0,.14,0),seg=8,R=rotx(-math.pi/2)); W['katana']=c
    c=new(); grip(c,-.16,.13,.016); disc(c,.14,.055); blade(c,.15,1.25,.052,.007,.12,tip=.08); [c.lathe([(.05,-.006),(.058,0),(.05,.006)],'c',K(GO),(0,-.16-.02*i,0),seg=12,R=rotx(math.pi/2)) for i in range(2)]; W['odachi']=c
    c=new(); grip(c,-.055,.06,.012,LE,CC); disc(c,.065,.026,ME); blade(c,.07,.3,.032,.0045,-.03,tip=.35); c.tube([(0,.055+.02+math.cos(t)*.018,math.sin(t)*.018) for t in np.linspace(0,TAU,13)],.005,'c',K(ME),seg=5,caps=False); W['dagger']=c
    c=new(); grip(c,-.5,.62,.019,WD,None); grip(c,-.12,.12,.021,LE,CC); [c.lathe([(.03,-.02),(.036,0),(.03,.02)],'c',K(GO),(0,-y,0),seg=10,R=rotx(math.pi/2)) for y in (-.5,.45,.72)]
    for sg in (1,-1):
        P=[]; 
        for i in range(11): t=-1+i/5; r=.05+.24*(1-.25*abs(t)); a=t*.95; P.append([(0.022*(1),-.6+math.sin(t)*-.05,sg*-.03),(.02,-.6-math.sin(a)*r*.55,sg*-math.cos(a)*r*.55),(0,-.6-math.sin(a)*(r+.05*abs(t)),sg*-math.cos(a)*(r)),(-.02,-.6-math.sin(a)*r*.55,sg*-math.cos(a)*r*.55),(-.022,-.6,sg*-.03)])
        c.grid(A(P),'c',A([[K(ME,.7),K(ME,.95),K(BL,1.25),K(ME,.95),K(ME,.7)]]*11),two=True)
    c.lathe([(0,-.05),(.035,0),(0,.05)],'c',K(GL),(0,-.6,0),seg=6,R=rotx(math.pi/2)); c.lathe([(.02,0),(.014,.07),(0,.14)],'c',K(BL),(0,-.72,0),seg=6,R=rotx(math.pi/2)); W['greataxe']=c
    c=new(); grip(c,-.07,.07,.014,LE,GO); c.box((0,-.085,0),(.03,.028,.19),'c',K(GO),bev=.008); [c.lathe([(0,-.02),(.018,0),(0,.02)],'c',K(GO),(0,-.09,z),seg=8) for z in (-.1,.1)]; blade(c,.1,.74,.056,.008,0,tip=.18); c.box((0,-.36,.0),(.02,.42,.012),'c',K(GL),bev=.002); c.lathe([(0,-.018),(.022,0),(0,.018)],'c',K(GL),(0,.085,0),seg=8,R=rotx(math.pi/2)); W['sword']=c
    c=new(); P=[];C=[]  # shield: face towards +X (outer side of left arm), centre at grip
    for i in range(9): z=.34-.78*i/8; w=.25*(1-max(0,(i-3)/5)**2.2)+.004; P.append([(.055-.07*(y/ .25)**2*1.0,y*w/.25,z) for y in np.linspace(-.25,.25,9)]); C.append([K(ME if 0<j<8 else GO,.9+.15*(j%2)) for j in range(9)])
    c.grid(A(P),'c',A(C),two=True); E=[P[0][j] for j in range(9)]+[P[i][8] for i in range(9)]+[P[8][8-j] for j in range(9)]+[P[8-i][0] for i in range(9)]; c.tube(A(E),.014,'c',K(GO),seg=6,caps=False); c.lathe([(0,0),(.085,0),(.075,.02),(.04,.03),(0,.034)],'c',K(GO),(.05,0,.04),seg=16,R=roty(math.pi/2)); c.lathe([(0,0),(.035,.012),(0,.03)],'c',K(GL),(.08,0,.04),seg=8,R=roty(math.pi/2)); c.tube([(.03,-.02,.09),(-.02,0,.06),(-.02,0,-.06),(.03,.02,-.09)],.012,'c',K(LE),seg=6); W['shield']=c
    c=new(); T=np.linspace(-1,1,25); P=A([(0,-(.09-.2*abs(t)**2.1+.11*max(0,abs(t)-.82)/.18),t*.62) for t in T]); c.tube(P,[.017*(1-.6*abs(t)**2)+.002 for t in T],'c',A([[K(WD if abs(t)>.16 else LE,1)]*7 for t in T]),seg=7,up=(1,0,0)); [c.lathe([(.02,-.012),(.024,0),(.02,.012)],'c',K(GO),(0,-.09+.2*.18**2.1,z),seg=8) for z in (-.11,.11)]; c.tube([P[0]+A([0,.004,.01]),A([0,.1,0]),P[-1]+A([0,.004,-.01])][::2],.003,'c',K(GL),seg=4); [c.lock([P[k],P[k]+A([.0,-.05,g*.03]),P[k]+A([0,-.09,g*.1])],.014,.5,GO,GO,up=(1,0,0)) for k,g in ((0,-1),(-1,1))]; W['bow']=c
    c=new(); c.tube([(0,0,0),(0,-.72,0)],.006,'c',K(WD),seg=5); c.lathe([(.014,0),(.01,.03),(0,.09)],'c',K(GL),(0,-.72,0),seg=5,R=rotx(math.pi/2)); [c.box((0,-.05,0),(.05,.1,.003),'c',K(CC),R=roty(i*1.05),bev=.0008) for i in range(3)]; W['arrow']=c
    c=new(); grip(c,-.62,.72,.016,WD,None); grip(c,-.1,.12,.018,LE,GO); c.tube([(math.sin(t)*0,-.93-math.cos(t)*.15,math.sin(t)*.15) for t in np.linspace(.55,TAU-.55,21)],[.008+.012*math.sin(x) for x in np.linspace(.2,2.9,21)],'c',K(GO),seg=7); c.lathe([(0,-.09),(.05,-.02),(.05,.02),(0,.1)],'c',K(GL),(0,-.93,0),seg=6,R=rotx(math.pi/2)); [c.lathe([(.022,-.014),(.028,0),(.022,.014)],'c',K(GO),(0,-y,0),seg=10,R=rotx(math.pi/2)) for y in (-.6,.7,.76)]; W['staff']=c
    c=new(); c.tube([(0,.62,0),(0,.3,.015),(0,-.1,-.01),(0,-.5,.02),(0,-.78,0)],[.012,.017,.018,.02,.024],'c',K(WD),seg=8); [c.tube([(0,-.7,0),(sg*.06,-.86,.03),(sg*.08,-1.,-.01),(sg*.02,-1.12,.02)],[.018,.013,.01,.003],'c',K(WD),seg=6) for sg in (-1,1)]; c.lathe([(0,-.06),(.042,0),(0,.08)],'c',K(GL),(0,-.92,.0),seg=7,R=rotx(math.pi/2),sharp=False); [c.lock([(sg*.05,-.84,.02),(sg*.12,-.9,.05),(sg*.17,-.86,.02)],.032,.25,CA,CC,up=(0,0,1)) for sg in (-1,1)]; W['druidstaff']=c
    c=new(); grip(c,-.68,.78,.017,WD,None); grip(c,-.1,.14,.019,LE,CC); P=[];C=[]
    for i in range(15): t=i/14; a=t*1.9; w=.085*(1-t)**.7+.002; q=A([0,-.8+.0-.13*math.sin(t*2.6)-.02,-.66*t-.02]); P.append([q+A([0,-w*.4,0]),q+A([.008*(1-t),0,0]),q+A([0,w,0]),q+A([-.008*(1-t),0,0])]); C.append([K(ME,.75),K(ME,.95),K(BL,1.25),K(ME,.95)])
    c.grid(A(P),'c',A(C),cv=True,two=True); c.rock((0,-.8,.01),(.045,.05,.05),'c',K(HO),seed=2,sub=2); c.lathe([(0,0),(.012,.004),(0,.01)],'c',K(GL),(.042,-.81,.02),seg=6,R=roty(math.pi/2)); W['scythe']=c
    c=new(); grip(c,-.07,.06,.011,DK,GO); c.tube([(0,-.07-.02*math.cos(t*2),0)+A([math.cos(t)*.05,0,math.sin(t)*.05]) for t in np.linspace(0,TAU,19)],.007,'c',K(GO),seg=5,caps=False); c.tube([(0,-.07,-.05),(0,.0,-.065),(0,.065,-.03)],.006,'c',K(GO),seg=5); blade(c,.075,.86,.027,.006,0,tip=.25); c.box((0,-.42,0),(.0145,.6,.007),'c',K(GL),bev=.001); W['rapier']=c
    c=new(); grip(c,-.95,.95,.016,WD,None); blade(c,.98,.34,.05,.01,0,tip=.6); disc(c,.96,.03); [c.lock([(sg*.0,-.93,0),(sg*.05,-.88,-.03),(sg*.06,-.8,-.08)],.02,.6,CO,CO,up=(0,0,1)) for sg in (-1,1)]; W['spear']=c
    c=new(); c.tube([(0,.2,0),(0,-.25,0),(0,-.6,0),(0,-1.05,0)],[.022,.028,.075,.1],'c',K(WD),seg=8); [c.lathe([(.022,0),(.012,.03),(0,.06)],'c',K(ME),A([math.cos(a)*(.05+.045*(y-.45)/.5),-y,math.sin(a)*(.05+.045*(y-.45)/.5)]),seg=5,R=frame((math.cos(a),0,math.sin(a)))) for y in (.55,.75,.95) for a in np.arange(6)/6*TAU+y*3]; [c.lathe([(.07+.03*(y-.5)/.5,-.02),(.085+.03*(y-.5)/.5,0),(.07+.03*(y-.5)/.5,.02)],'c',K(ME),(0,-y,0),seg=10,R=rotx(math.pi/2)) for y in (.5,1.0)]; W['club']=c
    c=new(); c.lathe([(.05,-.09),(.062,-.07),(.062,.03),(.05,.05)],'c',K(LA),(0,.02,0),seg=10,R=rotx(math.pi/2)); [c.lathe([(.012,0),(.008,.05),(0,.1)],'c',K(BL),(x,-.04,-.0),seg=5,R=rotx(math.pi/2)) for x in (-.035,-.012,.012,.035)]; c.lathe([(0,0),(.02,.006),(0,.014)],'c',K(GL),(.06,.02,0),seg=6,R=roty(math.pi/2)); W['fists']=c
    c=new(); c.box((0,-.07,0),(.13,.03,.18),'c',K(LE),bev=.01); c.box((0,-.07,0),(.115,.032,.165),'c',K(WH),bev=.004); c.lathe([(0,0),(.03,.004),(0,.012)],'c',K(GL),(.0,-.087,0),seg=8,R=rotx(math.pi/2)); W['tome']=c
    c=new(); grip(c,-.35,.3,.018,WD,None); c.box((0,-.38,0),(.13,.14,.24),'c',K(ME),bev=.025); [c.box((0,-.38,z),(.14,.15,.03),'c',K(GO),bev=.008) for z in (-.1,.1)]; W['hammer']=c
    return W
if __name__=='__main__':
    names=sys.argv[sys.argv.index('--')+1:] or list(BUILDS)+['weapons']
    for b in names:
        reset()
        if b=='weapons': obs=[c.bake(ao=.5,dist=.2,rays=14,ground=False).obj('w_'+k) for k,c in weapons().items()]; export(obs,'Char/weapons'); save_blend('char_weapons'); continue
        B=Body(b); arm=armature(B); obs=[]
        for k,f in list(heads().items())+[('out_'+k,f) for k,f in OUT.items()]: c=G(B,len(k)); f(c); c.bake(ao=.6,dist=.22,rays=14,ground=False); obs.append(skinned(c,k,arm))
        export(obs,'Char/char_'+b,arm); save_blend('char_'+b)
