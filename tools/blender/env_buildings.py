"""Architecture kit: swooping tiled roofs, timber frames, raised decks, shrines, forts."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eb_mesh import *
WOOD=hexc('8a5636');DARK=hexc('4a2f2a');LIGHT=hexc('b98252');PLAS=hexc('efe3cb');STONE=hexc('a9b2ab');GOLD=hexc('f0b73c');RED=hexc('d8332f');ROOF=A([.86,.84,.9]);PAPER=hexc('ffdf9e');DK=hexc('1b1f3f');STRAW=hexc('c9a55c');BLACK=hexc('2a2630')

def crescent(m,c,r,mat='gold',col=GOLD,R=None,open_=.9,th=.2):
    a=np.linspace(-math.pi/2+open_-math.pi/2,math.pi/2-open_+math.pi*1.5-math.pi/2,17)-math.pi/2+math.pi/2; R=np.eye(3) if R is None else R
    a=np.linspace(math.pi/2+open_/1.2,math.pi*2.5-open_/1.2,17); P=A([[math.cos(t)*r,0,math.sin(t)*r] for t in a])@R.T+A(c); m.tube(P,r*th*np.sin(np.linspace(.12,math.pi-.12,17)),mat,col,seg=7,up=(0,1,0))
def finial(m,c,s=1.):
    m.lathe([(0,0),(.09*s,0),(.11*s,.05*s),(.06*s,.1*s),(.13*s,.2*s),(.1*s,.31*s),(.04*s,.37*s),(0,.42*s)],'gold',GOLD,c,seg=10,sharp=False); crescent(m,(c[0],c[1],c[2]+.58*s),.2*s)
def tassel(m,c,s=1.):
    c=A(c,float); m.tube([c,c-(0,0,.16*s)],.012*s,'cloth',GOLD,seg=5); m.lathe([(0,-.62*s),(.095*s,-.6*s),(.06*s,-.3*s),(.035*s,-.2*s),(0,-.16*s)],'cloth',RED,c,seg=8,sharp=False); m.lathe([(.05*s,-.24*s),(.05*s,-.2*s)],'gold',GOLD,c,seg=8)

def roof(m,w,d,ze,zr,ovx=.55,ovy=.75,rows=9,cols=None,p=1.65,flare=.4,lift=.22,rise=.28,thatch=False,broken=0.,finials=True,tassels=True,col=ROOF,trim=WOOD):
    """gabled roof along X with a concave sweep, upturned corners and individually laid tiles"""
    X0=w/2+ovx; Y=d/2+ovy; cols=cols or max(6,int(w*2.1))
    def S(u,t):
        x=u*(X0+flare*t*t); a=abs(u); return A([x,-Y*t,ze+(zr-ze)*max(0,1-t)**p+rise*a**3*max(0,1-t)**.7+lift*a**4*t*t])
    def NM(u,t):
        e=.01; t0=min(max(t,e),1-e);u0=min(max(u,-1+e),1-e); return nrm(np.cross(S(u0,t0+e)-S(u0,t0-e),S(u0+e,t0)-S(u0-e,t0)))
    h=MB(m.r.randint(0,9999))
    us=np.linspace(-1,1,13);ts=np.linspace(0,1,9)
    h.grid(A([[S(u,t)-NM(u,t)*.03 for u in us] for t in ts]),'wood',DARK*.8,two=True)
    if thatch:
        th=.3; off=lambda u,t:S(u,t)+NM(u,t)*th*(.75+.25*math.sin(u*23+t*9)*.3)
        us2=np.linspace(-1,1,25);ts2=np.linspace(0,1,13); P=[[off(u,t) for u in us2] for t in ts2]+[[S(u,1.)-A([0,.0,.02]) for u in us2]]
        C=A([[h.vary(STRAW,.12)*(1-.25*(i%3==0)) for u in us2] for i in range(14)]); h.grid(A(P),'thatch',C,uv=.6)
        for sg in (-1,1): h.grid(A([[S(sg,t)-NM(sg,t)*.02,off(sg,t)] for t in ts2]),'thatch',STRAW*.7,flip=sg<0)
    else:
        for r in range(rows):
            t0=r/rows;t1=min(1.02,(r+1.22)/rows)
            for c in range(cols):
                if h.r.random()<broken: continue
                u0=-1+2*(c+.02)/cols;u1=-1+2*(c+.98)/cols; j=h.r.uniform(-.012,.012); tt=.075; cc=h.vary(col,.13)
                if h.r.random()<.1: cc=cc*A([.72,.8,1.05])
                P=[];C=[]
                for k,(q,l) in enumerate(((0,.0),(.5,.03),(.97,.062),(1.,-.03))):
                    t=t0+(t1-t0)*min(q,1)+j; row=[];cr=[]
                    for s0 in (0,.14,.5,.86,1.):
                        u=u0+(u1-u0)*s0; b=(1-(2*s0-1)**4); tq=min(max(t,0),1.03); n=NM(u,tq); row.append(S(u,tq)+n*(.012+l+tt*b*(0.35 if k==3 else 1)*.62)); cr.append(cc*(1.22 if k==2 else .8 if k==3 else .92+.1*q))
                    P.append(row);C.append(cr)
                h.grid(A(P),'roof',A(C),uv=.7)
        for c in range(cols+1):  # rounded cover ribs between columns
            u=-1+2*c/cols; q=np.linspace(0,1.01,8); h.tube(A([S(u,min(t,1))+NM(u,min(t,1))*.055 for t in q]),.055,'roof',h.vary(col*.95,.08),seg=6,uv=.7)
        for c in range(cols+1):
            u=-1+2*c/cols; n=S(u,1.)+NM(u,1.)*.055; h.lathe([(0,-.02),(.075,-.02),(.075,.03),(.04,.045),(0,.045)],'gold' if c%2==0 else 'roof',GOLD if c%2==0 else col*1.1,n,seg=8,R=rotx(math.pi/2+.3))
    # eave fascia + rafter tails
    e=np.linspace(-1,1,17); h.grid(A([[S(u,1)-(0,-.03,.02+k*.13) for u in e] for k in (0,1)]),'wood',trim,two=True)
    for i in range(int(w*2.2)):
        u=-.94+1.88*i/max(1,int(w*2.2)-1); a=S(u,.55)-(0,0,.1);b=S(u,.97)-(0,0,.1); h.beam(a,b,.07,.09,'wood',DARK,bev=.01)
    # barge boards following the sweep
    for sg in (-1,1):
        q=np.linspace(0,1,10); T=A([S(sg,t) for t in q]); k=.26
        for off,wd,cc in ((.03,k,trim),(.075,k*.55,LIGHT)):
            top=T+A([sg*off,0,.07]); bot=T+A([sg*off,.0,-wd]); h.grid(A([top,bot]).transpose(1,0,2),'wood',cc,flip=sg>0,two=True);
        h.grid(A([T+A([sg*.075,0,.07]),T+A([-sg*.02,0,.07])]).transpose(1,0,2),'wood',LIGHT*1.1,flip=sg>0,two=True)
        if tassels: tassel(h,S(sg*.985,.985)-(0,-.1,.1),1.)
    m.merge(h);m.merge(h,R=rotz(math.pi))
    # ridge
    q=np.linspace(-1.02,1.02,15); L=A([S(u,0) for u in q]); hgt=.32 if thatch else 0
    if thatch:
        m.tube(L+(0,0,hgt),.2,'bark',WOOD,seg=8)
        for u in np.linspace(-.8,.8,5):
            for sg in (-1,1): m.beam(S(u,0)+A([0,0,.75]),S(u,0)+A([0,sg*.75,-.12]),.1,.1,'wood',WOOD)
    else:
        for z,ww,cc,mt in ((.08,.2,col*.95,'roof'),(.2,.15,col*1.05,'roof'),(.31,.1,col*.9,'roof')): m.tube(L+(0,0,z),ww,mt,cc,seg=8,flat=.55,uv=.7)
        for i in range(int(w*1.6)): u=-.9+1.8*i/max(1,int(w*1.6)-1); m.lathe([(0,.0),(.07,.0),(.07,.04),(0,.05)],'gold',GOLD,S(u,0)+(0,-.17,.12),seg=8,R=rotx(math.pi/2))
        if finials:
            for sg in (-1,1): finial(m,S(sg,0)+(0,0,.3),1.)
    # gable ends
    for sg in (-1,1):
        q=np.linspace(-1,1,17); x=sg*w/2; tri=[]
        for v in q:
            t=abs(v)*d/2/Y; tri.append([x,v*d/2,S(sg*.8,t)[2]-.08-rise*.3])
        tri=A(tri); base=tri.copy();base[:,2]=ze-.12; m.grid(A([base,tri]),'plaster',PLAS*.92,flip=sg<0,uv=.35)
        X=x+sg*.05; H=zr-ze; m.beam((X,-d/2,ze),(X,d/2,ze),.14,.2,'wood',WOOD); m.beam((X,0,ze),(X,0,zr-.1),.16,.12,'wood',WOOD); m.beam((X,-d*.24,ze+H*.36),(X,d*.24,ze+H*.36),.12,.15,'wood',WOOD)
        for s2 in (-1,1): m.beam((X,s2*d*.3,ze),(X,s2*.06,ze+H*.42),.1,.1,'wood',WOOD)
        g=S(sg,0)+A([sg*.12,0,-.45]); m.lathe([(0,-.32),(.05,-.3),(.17,-.1),(.13,.08),(.05,.2),(0,.22)],'gold',GOLD,g,seg=8,R=A([[.35,0,0],[0,1.,0],[0,0,1]]),sharp=False)

def wall(L,h,bays,pc=PLAS,wc=WOOD):
    """one wall in local space: x along, -y outwards. bay codes p w d x o"""
    m=MB(int(L*97+h*31+len(bays))); n=len(bays);bw=L/n
    m.box((0,.06,h/2),(L,.08,h),'wood',DK*.6,bev=.001)
    for i,b in enumerate(bays):
        x=-L/2+(i+.5)*bw; iw=bw-.14
        if b in 'px':
            m.box((x,-.01,h*.5),(iw,.06,h-.1),'plaster',pc,bev=.01,var=.05)
            m.beam((x-iw/2,-.05,h*.42),(x+iw/2,-.05,h*.42),.1,.07,'wood',wc)
            if b=='x': m.beam((x-iw/2,-.05,h*.46),(x+iw/2,-.05,h*.94),.08,.06,'wood',wc,up=(0,1,0)); m.beam((x+iw/2,-.045,h*.46),(x-iw/2,-.045,h*.94),.08,.06,'wood',wc,up=(0,1,0))
        elif b=='w':
            m.box((x,-.01,h*.2),(iw,.06,h*.4),'plaster',pc,bev=.01,var=.05); m.box((x,-.01,h*.92),(iw,.06,h*.16),'plaster',pc,bev=.01,var=.05); m.box((x,.0,h*.61),(iw,.02,h*.44),'window',hexc('3a59a0'),bev=.001)
            for k in range(5): xx=x-iw/2+iw*(k+.5)/5; m.beam((xx,-.045,h*.4),(xx,-.045,h*.84),.045,.05,'wood',DARK,bev=.006)
            for z in (.4,.62,.84): m.beam((x-iw/2,-.055,h*z),(x+iw/2,-.055,h*z),.07 if z!=.62 else .04,.06,'wood',wc,bev=.008)
        elif b=='d':
            m.box((x,.0,h*.44),(iw,.02,h*.86),'paper',PAPER,bev=.001,var=.02)
            for k in range(4): xx=x-iw/2+iw*k/3; m.beam((xx,-.03,.04),(xx,-.03,h*.86),.05,.05,'wood',LIGHT,bev=.006)
            for k in range(5): z=.05+h*.8*k/4; m.beam((x-iw/2,-.025,z),(x+iw/2,-.025,z),.035,.04,'wood',LIGHT,bev=.006)
            m.beam((x-iw/2,-.05,h*.88),(x+iw/2,-.05,h*.88),.12,.08,'wood',wc)
    for i in range(n+1): m.beam((-L/2+i*bw,-.03,0),(-L/2+i*bw,-.03,h),.17,.17,'wood',wc,up=(0,1,0))
    for z,t in ((.07,.16),(h-.06,.18)): m.beam((-L/2-.06,-.04,z),(L/2+.06,-.04,z),t,.15,'wood',wc)
    return m
def body(m,w,d,z0,h,f='pdp',s='pp',b='pwp',pc=PLAS,wc=WOOD):
    for L,bays,ang,off in ((w,f,0,(0,-d/2)),(d,s,math.pi/2,(w/2,0)),(w,b,math.pi,(0,d/2)),(d,s,-math.pi/2,(-w/2,0))): m.merge(wall(L,h,bays,pc,wc),(off[0],off[1],z0),rotz(ang))
def deck(m,w,d,z,gap=1.7,rail=True,side_gap=False,wc=WOOD):
    n=int(w/.34)
    for i in range(n): x=-w/2+(i+.5)*w/n; m.box((x,0,z-.05),(w/n-.02,d,.09),'wood',LIGHT*.92,bev=.012,var=.14,grain=1)
    for y in (-d/2+.05,d/2-.05): m.beam((-w/2,y,z-.19),(w/2,y,z-.19),.2,.14,'wood',wc)
    for x in (-w/2+.05,w/2-.05): m.beam((x,-d/2,z-.19),(x,d/2,z-.19),.2,.14,'wood',wc)
    for x in np.linspace(-w/2+.15,w/2-.15,max(2,int(w/1.5)+1)):
        for y in (-d/2+.12,d/2-.12): m.beam((x,y,-.3),(x,y,z-.1),.17,.17,'wood',wc,up=(0,1,0)); m.lathe([(0,-.1),(.2,-.1),(.18,.1),(0,.1)],'stone',STONE,(x,y,0),seg=8)
    if not rail: return
    def run(a,b):
        a=A(a,float);b=A(b,float);L=np.linalg.norm(b-a);k=max(1,int(L/1.15)); dz=A([0,0,1.])
        m.beam(a+dz*.62,b+dz*.62,.09,.08,'wood',LIGHT,ext=.12); m.beam(a+dz*.36,b+dz*.36,.06,.05,'wood',wc)
        for i in range(k+1): p=a+(b-a)*i/k; m.beam(p,p+dz*.7,.1,.1,'wood',wc,up=(0,1,0)); m.lathe([(.075,.7),(.085,.74),(.05,.8),(0,.83)],'gold' if i in (0,k) else 'wood',GOLD if i in (0,k) else LIGHT,p,seg=8)
    e=.1; run((-w/2+e,-d/2+e,z),(-gap/2,-d/2+e,z)); run((gap/2,-d/2+e,z),(w/2-e,-d/2+e,z)); run((-w/2+e,d/2-e,z),(w/2-e,d/2-e,z)); run((w/2-e,-d/2+e,z),(w/2-e,d/2-e,z)); run((-w/2+e,-d/2+e,z),(-w/2+e,d/2-e,z))
def stairs(m,y,z,w=1.5,n=None):
    n=n or max(2,int(round(z/.2))); run=.32
    for i in range(n): hh=z*(n-i)/(n)-.02; m.box((0,y-run*(i+.5),hh/2-.1),(w,run+.03,hh+.2),'stone',STONE,bev=.03,var=.1)
    for sg in (-1,1): m.beam((sg*(w/2+.12),y+.05,z+.02),(sg*(w/2+.12),y-run*n-.1,.02),.24,.3,'stone',STONE*1.05,bev=.04)

def house_small():
    m=MB(11); z=.75; deck(m,7.4,5.4,z); stairs(m,-2.7,z); body(m,5.2,3.4,z,2.05,'pdp','pw','pwp'); roof(m,5.2,3.4,z+2.1,z+4.5,rows=8)
    m.tube([(-1.1,-1.85,z+1.95),(-.5,-1.95,z+1.78),(0,-1.98,z+1.72),(.5,-1.95,z+1.78),(1.1,-1.85,z+1.95)],.06,'thatch',STRAW*1.3)
    for x in (-.75,-.25,.25,.75): tassel(m,(x,-1.96,z+1.8),.75)
    return m
def shrine_main():
    m=MB(12); z=1.25; deck(m,8.8,7.6,z); stairs(m,-3.8,z,1.6); body(m,6,4.8,z,2.6,'wpdpw','xp','pwwp');
    m.merge(wall(6,.9,'pppp'),(0,-2.4,z+2.6)); m.merge(wall(6,.9,'pppp'),(0,2.4,z+2.6),rotz(math.pi)); m.merge(wall(4.8,.9,'ppp'),(3,0,z+2.6),rotz(math.pi/2)); m.merge(wall(4.8,.9,'ppp'),(-3,0,z+2.6),rotz(-math.pi/2))
    roof(m,6,4.8,z+3.5,z+8.1,ovx=.7,ovy=1.15,rows=12,p=1.9,flare=.6,lift=.4,rise=.4)
    m.tube([(-1.3,-2.55,z+2.55),(-.6,-2.68,z+2.3),(0,-2.7,z+2.22),(.6,-2.68,z+2.3),(1.3,-2.55,z+2.55)],.09,'thatch',STRAW*1.3)
    for x in (-.9,-.3,.3,.9): tassel(m,(x,-2.7,z+2.35),1.)
    return m
def farmhouse():
    m=MB(13); z=.35; deck(m,8.6,5.8,z,rail=False); stairs(m,-2.9,z,1.7,2); body(m,7.4,4.4,z,2.1,'wpdpw','pw','pwpwp',PLAS*A([.95,.9,.8])); roof(m,7.4,4.4,z+2.1,z+5.2,ovx=.4,ovy=.8,thatch=True,tassels=False,p=1.25,flare=.1,lift=.08,rise=.1); return m
def storehouse():
    m=MB(14); m.box((0,0,.4),(4.6,3.8,.9),'stone',STONE,bev=.06); body(m,4.2,3.4,.8,2.9,'pdp','pp','pp'); roof(m,4.2,3.4,3.7,5.7,rows=7,tassels=False,rise=.2); return m
def pagoda():
    m=MB(15); m.box((0,0,.35),(8,8,.9),'stone',STONE,bev=.08); stairs(m,-4,.8,2.); z=.8;w=5.4
    for i in range(4):
        h=2.3-.25*i; body(m,w,w,z,h,'wdw' if i==0 else 'wpw','wpw','wpw')
        t=MB(20+i); o=1.25-.1*i; roof4(t,w,z+h,1.25-.05*i,o); m.merge(t)
        if i<3:
            z+=h+.95; w-=.95;
    z+=h+1.1; m.lathe([(.3,0),(.35,.15),(.12,.3),(.1,2.4),(0,2.5)],'gold',GOLD,(0,0,z),seg=10)
    for k in range(5): m.lathe([(.12,.5+k*.33),(.34-.04*k,.53+k*.33),(.34-.04*k,.6+k*.33),(.12,.62+k*.33)],'gold',GOLD,(0,0,z),seg=12)
    crescent(m,(0,0,z+2.8),.4); return m
def roof4(m,w,ze,h,ov,rows=5,col=ROOF,finial_=False,k_=1.):
    """hipped skirt/pyramid roof on a square body"""
    W=w/2+ov; I=w/2-.55
    for k in range(4):
        q=MB(m.r.randint(0,999)); cols=max(6,int(W*3.4))
        def S(u,t): r=I+(W-I)*t; return A([u*r,-r,ze+h*max(0,1-t)**1.6+.45*k_*abs(u)**5*t*t])
        def NM(u,t): e=.01;u=min(max(u,-1+e),1-e);t=min(max(t,e),1-e); return nrm(np.cross(S(u,t+e)-S(u,t-e),S(u+e,t)-S(u-e,t)))
        us=np.linspace(-1,1,13); q.grid(A([[S(u,t)-(0,0,.05) for u in us] for t in np.linspace(0,1,5)]),'wood',DARK,two=True)
        for r in range(rows):
            for c in range(cols):
                cc=q.vary(col,.13);t0=r/rows;t1=min(1.,(r+1.2)/rows);u0=-1+2*c/cols;u1=-1+2*(c+.96)/cols;P=[];C=[]
                for kk,(g,l) in enumerate(((0,0),(.5,.03),(.97,.06),(1,-.03))): t=t0+(t1-t0)*g; P.append([S(u0+(u1-u0)*s,t)+NM(u0+(u1-u0)*s,t)*(.02+l+.05*(1-(2*s-1)**4))*k_ for s in (0,.2,.5,.8,1)]); C.append([cc*(1.2 if kk==2 else .8 if kk==3 else .95)]*5)
                q.grid(A(P),'roof',A(C),uv=.7)
        q.grid(A([[S(u,1)-(0,-.02*k_,(.02+j*.14)*k_) for u in us] for j in (0,1)]),'wood',WOOD,two=True)
        P=A([S(1,t)+(0,0,.09*k_) for t in np.linspace(0,1.03,8)]); q.tube(P,.1*k_,'roof',col*1.05,seg=7); q.lathe([(0,-.02*k_),(.1*k_,0),(.12*k_,.1*k_),(0,.24*k_)],'gold',GOLD,P[-1],seg=8,sharp=False); tassel(q,S(.97,.97)-(0,0,.12*k_),.9*k_)
        m.merge(q,R=rotz(k*math.pi/2))
def torii():
    m=MB(16); C=hexc('d2382f')
    for sg in (-1,1): m.tube([(sg*2.55,0,-.3),(sg*2.45,0,2.5),(sg*2.3,0,5.2)],[.3,.27,.24],'lacquer',C,seg=14); m.lathe([(0,0),(.46,0),(.46,.18),(.38,.28),(.38,.55),(.3,.6)],'stone',BLACK*1.3,(sg*2.55,0,-.05),seg=14); m.lathe([(.27,4.9),(.33,4.95),(.33,5.1),(.27,5.15)],'gold',GOLD,(sg*2.31,0,0),seg=12)
    m.beam((-3,0,4.2),(3,0,4.2),.36,.26,'lacquer',C,bev=.03); x=np.linspace(-3.9,3.9,15); f=lambda x:5.35+.4*abs(x/3.9)**2.6
    for z,w,h,c,mt in ((0,.36,.34,C,'lacquer'),(.3,.52,.2,BLACK*1.2,'lacquer')):
        P=A([(a,0,f(a)+z) for a in x]); ring=[(-w/2,-h/2),(w/2,-h/2),(w/2+.04,h/2),(-w/2-.04,h/2)]
        for i in range(4): a,b=ring[i],ring[(i+1)%4]; m.grid(A([[p+(0,a[0],a[1]),p+(0,b[0],b[1])] for p in P]),mt,c,flip=False)
        for e,sg in ((P[0],-1),(P[-1],1)): q=A([e+(0,a[0],a[1]) for a in ring]); m.add(q,[(sg,0,0)]*4,GOLD,[(0,0),(1,0),(1,1),(0,1)],[(0,1,2,3) if sg>0 else (3,2,1,0)],'gold')
    m.box((0,-.02,4.75),(.75,.16,.95),'gold',GOLD,bev=.03); m.box((0,-.09,4.75),(.55,.08,.75),'wood',DK,bev=.02); crescent(m,(0,-.15,4.75),.2)
    m.tube([(-2.2,-.2,4.05),(-1,-.26,3.72),(0,-.28,3.6),(1,-.26,3.72),(2.2,-.2,4.05)],[.06,.1,.12,.1,.06],'thatch',STRAW*1.3);
    for x in (-1.5,-.5,.5,1.5): tassel(m,(x,-.27,3.75),.8)
    return m
def wallseg():
    m=MB(17); m.box((0,0,.3),(4,.6,.7),'stone',STONE,bev=.05); m.box((0,0,1.3),(4,.38,1.5),'plaster',PLAS,bev=.02)
    for x in (-1.9,0,1.9): m.beam((x,0,.5),(x,0,2.05),.16,.46,'wood',WOOD,up=(0,1,0))
    t=MB(5); roof(t,3.3,.4,2.05,2.55,ovx=.3,ovy=.32,rows=3,cols=9,flare=0,lift=0,rise=0,p=1.1,finials=False,tassels=False); m.merge(t); return m
def fence():
    m=MB(18)
    for x in (-1.5,0,1.5): m.beam((x,0,-.2),(x,0,1.05),.12,.12,'wood',WOOD,up=(0,1,0)); m.lathe([(.08,1.05),(.09,1.1),(0,1.18)],'wood',LIGHT,(x,0,0),seg=8)
    for z in (.4,.82): m.tube([(-1.7,-.02,z),(0,.02,z+.02),(1.7,-.02,z-.01)],.055,'wood',LIGHT,seg=7)
    return m
def gatehouse():
    m=MB(19)
    for sg in (-1,1): m.box((sg*4.4,0,1.5),(3.4,4,3.4),'stone',STONE*.85,bev=.12,taper=.9); m.merge(body_mb(3,3.2,2,'wxw'),(sg*4.4,0,3.2))
    m.box((0,0,4.7),(6,3,.4),'wood',DARK,bev=.04); m.merge(body_mb(11.6,3.2,2.1,'xwxwxwx'),(0,0,5.0))
    t=MB(3); roof(t,11.6,3.2,7.1,9.6,ovx=.9,ovy=1.2,rows=8,p=1.7,rise=.5,lift=.4); m.merge(t)
    for sg in (-1,1):
        for z in (.9,2.1,3.4): m.beam((sg*2.7,-.9,z),(sg*2.0,-2.6,z),.1,.24,'metal',BLACK*1.6)
        m.box((sg*2.35,-1.7,2.25),(.18,2.0,4.3),'wood',DARK,R=rotz(sg*-.38),bev=.02)
    return m
def body_mb(w,d,h,f,s='xx'): m=MB(4); body(m,w,d,0,h,f,s,f,PLAS*.9,DARK*1.2); return m
def tower():
    m=MB(21); m.box((0,0,2),(4.6,4.6,4.4),'stone',STONE*.8,bev=.15,taper=.82);
    for k in range(3): m.box((0,0,.9+k*1.3),(4.75-.36*k*1,4.75-.36*k,.16),'stone',STONE*.65,bev=.05)
    m.merge(body_mb(4.4,4.4,2.2,'wxw','wxw'),(0,0,4.2)); roof4(m,4.4,6.4,2.2,1.1); m.lathe([(.35,0),(.2,.5),(.07,.7),(.05,1.7),(0,1.8)],'gold',GOLD,(0,0,8.4),seg=8); return m
def manor():
    m=MB(22); z=1.1; DW=hexc('2f2030'); deck(m,15,9,z,2.4,wc=DW); stairs(m,-4.5,z,2.4); body(m,12,6.4,z,3.2,'wwpdpww','wpw','wpwwpw',hexc('cfc4cf'),DW)
    t=MB(6); roof(t,12,6.4,z+3.3,z+5.6,ovx=1.,ovy=1.4,rows=8,rise=.2,lift=.5,trim=DW); m.merge(t); m.merge(body_mb(6.4,4.2,2.6,'wdw'),(0,0,z+4.3)); t=MB(7); roof(t,6.4,4.2,z+6.9,z+11.6,ovx=.8,ovy=1.1,rows=11,p=2.1,flare=.6,lift=.5,rise=.6,trim=DW); m.merge(t)
    for sg in (-1,1): m.merge(body_mb(2.4,2.4,6.2,'w','w'),(sg*6.4,-1.8,z)); t=MB(8); roof4(t,2.4,z+6.2,4.6,.7,rows=9); m.merge(t,(sg*6.4,-1.8,0)); m.lathe([(.16,0),(.05,.3),(0,1.6)],'gold',GOLD,(sg*6.4,-1.8,z+10.6),seg=8)
    return m
def celestial_hall():
    m=MB(23); W=hexc('f5efe6'); m.lathe([(0,0),(6.4,0),(6.4,.35),(5.9,.35),(5.9,.7),(5.4,.7),(5.4,1.05),(0,1.05)],'marble',W,seg=32);
    for k in range(8):
        a=k/8*math.tau+math.pi/8; p=(math.cos(a)*4.3,math.sin(a)*4.3,1.05); column(m,p,4.4,.3,W)
    m.lathe([(0,0),(2.6,0),(2.6,3.9),(0,3.9)],'marble',W*.97,(0,0,1.05),seg=24); m.lathe([(2.65,1.2),(2.75,1.25),(2.75,1.45),(2.65,1.5)],'gold',GOLD,(0,0,1),seg=24)
    m.lathe([(4.2,5.4),(4.9,5.4),(4.9,5.8),(4.4,5.85)],'gold',GOLD,seg=32)
    P=[(5.7,5.75),(4.6,6.15),(3.3,7.0),(2.1,8.3),(1.2,10.1),(.35,11.6)]; m.lathe(P,'roof',ROOF,seg=32,sharp=False,uv=.8)
    for k in range(16): a=k/16*math.tau; m.tube([(math.cos(a)*r,math.sin(a)*r,z+.06) for r,z in P],[.13,.12,.11,.09,.07,.04],'gold',GOLD,seg=6)
    m.lathe([(0,0),(.4,0),(.5,.25),(.2,.5),(.3,.9),(0,1.2)],'gold',GOLD,(0,0,11.5),seg=12,sharp=False); m.tube([(math.cos(t)*1.3,0,13.6+math.sin(t)*1.3) for t in np.linspace(0,math.tau,33)],.09,'gold',GOLD,seg=8,caps=False); crescent(m,(0,0,13.6),.7)
    m.box((0,-2.62,2.4),(1.5,.12,2.7),'paper',PAPER,bev=.03); m.lathe([(.86,0),(.98,0),(.98,.16),(.86,.16)],'gold',GOLD,(0,-2.6,3.75),seg=20,R=rotx(math.pi/2));
    for i in range(3): m.box((0,-5.6-i*.35,.88-.35*i-.2),(2.6,.5,.42),'marble',W,bev=.03)
    return m
def column(m,p,h,r,c,top=True):
    p=A(p,float); n=24; m.lathe([(0,0),(r*1.6,0),(r*1.6,h*.05),(r*1.25,h*.07),(r*1.25,h*.1)],'marble',c,p,seg=16); P=[]
    for z in np.linspace(h*.1,h*.88,6): P.append([(p[0]+math.cos(a)*r*(1.08-.18*z/h)*(1-.07*(k%2)),p[1]+math.sin(a)*r*(1.08-.18*z/h)*(1-.07*(k%2)),p[2]+z) for k,a in enumerate(np.arange(n)/n*math.tau)])
    m.grid(A(P),'marble',c,cv=True,flip=True)
    if top: m.lathe([(r*.95,h*.87),(r*1.1,h*.9),(r*1.5,h*.96),(r*1.5,h),(0,h)],'gold',GOLD,p,seg=16)
def citadel():
    m=MB(24); K=hexc('3a3350'); G=hexc('b56bff')
    for i,(w,h,z) in enumerate(((30,5,0),(23,6,4.6),(16.5,7,10),(10.5,8,16.5))):
        m.box((0,0,z+h/2-.3),(w,w,h),'stone',K,bev=.3,taper=.88); t=MB(30+i); roof4(t,w*.86,z+h-.4,1.9,1.5,rows=4); m.merge(t)
        for k in range(4):
            q=MB(1)
            for x in np.linspace(-w*.33,w*.33,4-(i>1)): q.box((x,-w*.475+.02*h,z+h*.45),(.9,.5,h*.42),'glow',G,bev=.05,R=rotx(-.06)); q.box((x,-w*.478+.02*h,z+h*.45),(1.2,.4,h*.5),'stone',K*.7,bev=.08,R=rotx(-.06))
            m.merge(q,R=rotz(k*math.pi/2))
    for a in range(4): t=MB(9); t.lathe([(0,0),(2,0),(1.6,13),(0,13)],'stone',K*.9,seg=8); r4=MB(2); roof4(r4,2.6,12.6,5.5,.8,rows=8); t.merge(r4); m.merge(t,(math.cos(a*math.pi/2+math.pi/4)*20,math.sin(a*math.pi/2+math.pi/4)*20,0))
    z=33; m.lathe([(1.4,23.5),(.9,27),(.35,30),(0,31)],'gold',GOLD,seg=10)
    for rr,th in ((6.2,.34),(4.8,.16)): m.tube([(math.cos(t)*rr,0,z+math.sin(t)*rr) for t in np.linspace(0,math.tau,49)],th,'gold',GOLD,seg=8,caps=False)
    m.lathe([(0,-.12),(4.1,-.12),(4.1,.12),(0,.12)],'glow',G*.25,(0,0,z),seg=40,R=rotx(math.pi/2)); return m
def goblin_hut():
    m=MB(25); r=m.r; m.lathe([(0,-.2),(2.1,-.2),(2.3,.4),(2.2,1.7)],'wood',WOOD*.9,seg=13,uv=.6)
    for i in range(22): a=i/22*math.tau; m.beam((math.cos(a)*2.28,math.sin(a)*2.28,-.1),(math.cos(a)*2.2,math.sin(a)*2.2,1.75+r.uniform(-.1,.2)),.34,.1,'wood',WOOD,up=(math.cos(a),math.sin(a),0),var=.25)
    prof=[(3.3,1.45),(3.05,1.6),(2.5,2.25),(1.7,3.1),(.9,3.9),(.42,4.7),(.3,5.3)]; seg=22; P=[]
    for i,(rr,z) in enumerate(prof): P.append([(math.cos(a)*rr*(1+.05*math.sin(a*7+i))+.12*i*i*.12,math.sin(a)*rr*(1+.05*math.cos(a*5+i)),z+.1*math.sin(a*4+i)) for a in np.arange(seg)/seg*math.tau])
    C=A([[r.choice([hexc('7c9a4e'),hexc('a2643c'),hexc('8a8f52'),hexc('6d5a78')])*r.uniform(.85,1.15) for _ in range(seg)] for _ in prof]); m.grid(A(P),'cloth',C,cv=True,flip=True)
    m.box((0,-2.3,.85),(1.1,.2,1.75),'wood',DARK*.8,bev=.03); m.lathe([(0,0),(.4,0),(.4,.08),(0,.08)],'paper',hexc('c8ff7a'),(1.25,-1.98,1.15),seg=10,R=rotx(math.pi/2)@roty(.5))
    m.tube([(1.3,.9,2.9),(1.5,1.,4.),(1.9,1.1,4.6)],.16,'metal',hexc('8c6a4a'));
    for a in (2.2,3.6,5.3): m.rock((math.cos(a)*2.5,math.sin(a)*2.5,.15),(.5,.45,.4),'stone',STONE,seed=int(a*9),sub=2)
    for sg in (-1,1): m.beam((sg*.75,-2.45,0),(sg*.62,-2.5,2.3),.14,.14,'wood',LIGHT);
    m.lathe([(0,-.16),(.2,-.1),(.23,.06),(.12,.2),(0,.22)],'bone',hexc('efe6cf'),(0,-2.6,2.35),seg=10,sharp=False); return m
def elf_house():
    m=MB(26); trunk(m,1.7,7.5,seed=5); z=3.4
    m.lathe([(1.3,z-.6),(3.7,z-.12),(3.7,z+.05),(0,z+.05)],'wood',LIGHT,seg=24)
    for k in range(18): a=k/18*math.tau; m.beam((math.cos(a)*3.6,math.sin(a)*3.6,z),(math.cos(a)*3.6,math.sin(a)*3.6,z+.75),.08,.08,'wood',WOOD)
    m.tube([(math.cos(t)*3.6,math.sin(t)*3.6,z+.75) for t in np.linspace(0,math.tau,37)],.055,'wood',LIGHT,seg=6,caps=False)
    m.lathe([(2.35,z),(2.55,z+1.2),(2.4,z+2.3)],'plaster',hexc('e8e6c8'),seg=20)
    for k in range(10): a=k/10*math.tau; m.tube([(math.cos(a)*q,math.sin(a)*q,zz) for q,zz in ((2.4,z),(2.62,z+1.2),(2.45,z+2.3))],.08,'wood',WOOD,seg=6)
    for k in (1,3,6,8): a=(k+.5)/10*math.tau; m.lathe([(0,0),(.42,0),(.42,.1),(0,.1)],'paper',PAPER,(math.cos(a)*2.46,math.sin(a)*2.46,z+1.25),seg=14,R=rotz(a)@roty(math.pi/2)); m.tube([A([math.cos(a)*2.6,math.sin(a)*2.6,z+1.25])+rotz(a)@A([0,math.cos(t)*.45,math.sin(t)*.45]) for t in np.linspace(0,math.tau,17)],.05,'wood',LIGHT,seg=6,caps=False)
    P=[(3.6,z+2.05),(3.1,z+2.3),(2.4,z+3.0),(1.9,z+4.1)]; m.lathe(P,'roof',ROOF*A([.8,1,.8]),seg=26,sharp=False)
    for r,zz in P[:3]:
        for k in range(int(r*9)): a=k/int(r*9)*math.tau+zz; m.rock((math.cos(a)*r,math.sin(a)*r,zz+.02),(.2,.2,.07),'roof',ROOF*A([.75,1,.8]),seed=k,sub=1,cut=2,R=rotz(a)@roty(.6))
    for i in range(15): a=-1.9+i*.17; m.box((math.cos(a)*4.1,math.sin(a)*4.1,z*(1-i/15)-.1),(1.1,.42,.12),'wood',LIGHT,R=rotz(a),bev=.02)
    return m
def trunk(m,r,h,seed=1,mat='bark',col=None):
    col=hexc('7a5a48') if col is None else col; seg=20;P=[]; rr=np.random.default_rng(seed); ph=rr.uniform(0,6,4)
    for i,z in enumerate(np.linspace(-.4,h,12)):
        f=r*(1+1.1*math.exp(-max(z,0)*1.3)-.35*z/h); P.append([(math.cos(a)*f*(1+.16*math.sin(a*5+ph[0]+z*.3)*math.exp(-z*.25)+.05*math.sin(a*9+ph[1]))+.12*math.sin(z*.5+ph[2]),math.sin(a)*f*(1+.16*math.cos(a*4+ph[3]+z*.3)*math.exp(-z*.25))+.12*math.cos(z*.6),z) for a in np.arange(seg)/seg*math.tau])
    m.grid(A(P),mat,col,cv=True,flip=True,uv=.35)
def forge():
    m=MB(27); m.box((0,0,.25),(7.6,5.6,.6),'stone',STONE*.7,bev=.08)
    for x in (-3.2,0,3.2):
        for y in (-2.2,2.2): m.beam((x,y,.4),(x,y,3.6),.34,.34,'stone',STONE*.8,up=(0,1,0),bev=.05)
    roof(m,6.6,4.6,3.6,5.6,rows=7,finials=False,tassels=False,rise=.1); m.box((-1.6,1.5,1.5),(3,1.8,2.4),'stone',STONE*.55,bev=.12); m.box((-1.6,.62,1.2),(1.4,.12,.9),'glow',hexc('ff7a1f'),bev=.05); m.lathe([(.9,2.4),(.6,4),(.55,7.2),(.75,7.3),(.75,7.6),(0,7.6)],'stone',STONE*.5,(-1.6,1.6,0),seg=10)
    m.box((1.4,-.4,.85),(.5,.5,.7),'wood',DARK); m.box((1.4,-.4,1.3),(1.1,.4,.26),'metal',hexc('7d8494'),bev=.05); m.tube([(1.95,-.4,1.34),(2.35,-.4,1.38)],[.13,.02],'metal',hexc('7d8494')); return m
BUILDINGS=dict(house_small=house_small,shrine_main=shrine_main,farmhouse=farmhouse,storehouse=storehouse,pagoda=pagoda,torii=torii,wallseg=wallseg,fence=fence,gatehouse=gatehouse,tower=tower,manor=manor,celestial_hall=celestial_hall,citadel=citadel,goblin_hut=goblin_hut,elf_house=elf_house,forge=forge)
if __name__=='__main__':
    names=sys.argv[sys.argv.index('--')+1:] or list(BUILDINGS); reset(); obs=[]
    for i,n in enumerate(names):
        o=BUILDINGS[n]().bake(ao=.62,dist=1.3,rays=18).obj(n); export([o],'Env/'+n); o.location=((i%5)*22,(i//5)*24,0)
    if len(names)==len(BUILDINGS): save_blend('env_buildings')
