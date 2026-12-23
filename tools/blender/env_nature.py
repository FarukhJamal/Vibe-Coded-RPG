"""Nature + props kit: canopies with spherised normals, bamboo, rocks, lanterns, statues, clutter."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from eb_mesh import *
from env_buildings import WOOD,DARK,LIGHT,PLAS,STONE,GOLD,RED,PAPER,DK,STRAW,BLACK,crescent,tassel,trunk,column,roof4,roof
BARK=hexc('6e5147');W1=A([1.,1,1])
def limb(m,p,r0,r1,mat='bark',col=BARK,seg=8):
    p=A(p,float); n=len(p); m.tube(p,np.linspace(r0,r1,n),mat,m.vary(col,.06),seg=seg,uv=.4)
def curve(a,b,bend,n=6):
    a=A(a,float);b=A(b,float);t=np.linspace(0,1,n)[:,None]; return a+(b-a)*t+A(bend)*(4*t*(1-t))
def blob(m,c,r,mat,n,size,seed,flat=.8,tint=(1,1,1),low=-.35):
    """fluffy foliage clump: cards on an ellipsoid, normals pointing from its heart so it shades as one soft mass"""
    q=np.random.default_rng(seed); c=A(c,float)
    for i in range(n):
        z=1-2*(i+.5)/n; z=max(z,low+q.uniform(-.1,.1)); a=i*2.39996+q.uniform(-.3,.3); s=math.sqrt(max(0,1-z*z)); d=A([s*math.cos(a),s*math.sin(a),z]); rr=r*q.uniform(.72,1.)
        p=c+d*rr*A([1,1,flat]); f=nrm(d*.75+q.normal(size=3)*.55); sh=.5+.5*(d[2]*.5+.5)**.8; sh*=q.uniform(.9,1.08); m.card(p,size*q.uniform(.8,1.2),f,mat,A(tint)*sh,nn=d+A([0,0,.35]),spin=q.uniform(0,6.28),wind=.5+.5*(d[2]*.5+.5))
def tree(kind,seed,h=7.,cr=2.9,mat='leaf_broad',blobs=8,cards=70,size=1.25,r=.34,flat=.78,tint=(1,1,1)):
    m=MB(seed);q=np.random.default_rng(seed); top=A([q.uniform(-.7,.7),q.uniform(-.7,.7),h*.62]); trunk_=curve((0,0,-.3),top,(q.uniform(-.5,.5),q.uniform(-.5,.5),0),9); limb(m,trunk_,r*1.35,r*.55,seg=11)
    for k in range(6): a=k/6*math.tau+q.uniform(-.3,.3); limb(m,[(math.cos(a)*r*2.6,math.sin(a)*r*2.6,-.22),(math.cos(a)*r*1.3,math.sin(a)*r*1.3,.12),(math.cos(a)*r*.4,math.sin(a)*r*.4,.8)],r*.2,r*.55,seg=6)
    for k in range(blobs):
        a=k*2.4+q.uniform(-.4,.4); rad=cr*(.62 if k else 0)*q.uniform(.75,1.15); z=h*.74+(h*.2 if k==0 else q.uniform(-.13,.13)*h); c=A([top[0]*1.1+math.cos(a)*rad,top[1]*1.1+math.sin(a)*rad,z]); br=cr*q.uniform(.46,.62)
        s=trunk_[5+k%3]; limb(m,curve(s,c-(0,0,br*.3),(0,0,-.25)),r*.36,r*.1,seg=6); blob(m,c,br,mat,cards,size,seed*31+k,flat,tint)
    return m
def tree_a(): return tree('a',3)
def tree_b(): return tree('b',8,h=9.5,cr=3.1,blobs=10,cards=70,size=1.35,r=.4)
def tree_c(): return tree('c',14,h=5.2,cr=2.4,blobs=6,cards=64,size=1.05,r=.26)
def tree_far(): return tree('far',21,h=9,cr=3.6,blobs=6,cards=26,size=2.3,r=.4)
def cherry_a(): return tree('ca',33,h=6.4,cr=3.3,mat='leaf_petal',blobs=9,cards=72,size=1.2,r=.36,flat=.62)
def cherry_b(): return tree('cb',38,h=5.2,cr=2.8,mat='leaf_petal',blobs=7,cards=66,size=1.1,r=.3,flat=.6)
def maple(): return tree('mp',45,h=6.2,cr=2.9,mat='leaf_maple',blobs=8,cards=60,size=1.15,r=.3,flat=.6)
def pine():
    m=MB(51);q=np.random.default_rng(5); T=curve((0,0,-.3),(.9,.2,8.6),(-.9,.3,0),10); limb(m,T,.42,.1,seg=11)
    for k in range(9):
        i=3+k*.72; p=T[int(min(i,9))]+(T[min(int(i)+1,9)]-T[int(min(i,9))])*(i%1); a=k*2.3; L=(2.9-.26*k)*q.uniform(.85,1.1); e=p+A([math.cos(a)*L,math.sin(a)*L,.35]); limb(m,curve(p,e,(0,0,-.2)),.15,.04,seg=6)
        for t in (.5,.95): blob(m,p+(e-p)*t+(0,0,.12),.95-.05*k,'leaf_needle',30,1.05,k*7+int(t*9),.34,low=-.15)
    blob(m,T[-1],.9,'leaf_needle',34,1.,77,.6); return m
def giant_tree():
    m=MB(61); trunk(m,2.3,13,seed=9); q=np.random.default_rng(6)
    for k in range(9):
        a=k*2.4; z=8+k*.75; c=A([math.cos(a)*(6.2-.35*k),math.sin(a)*(6.2-.35*k),z+4]); limb(m,curve((0,0,z),c,(0,0,-1.)),.75,.2,seg=8); blob(m,c,3.1,'leaf_broad',110,2.1,k+90,.62)
    blob(m,(0,0,17),3.6,'leaf_broad',120,2.2,120,.7); P=[(math.cos(t)*2.75,math.sin(t)*2.75,3.2+.15*math.sin(t*3)) for t in np.linspace(0,math.tau,33)]; m.tube(P,.24,'thatch',STRAW*1.35,seg=8,caps=False)
    for k in range(9):
        a=k/9*math.tau; p=A([math.cos(a)*3,math.sin(a)*3,3.05]); R=rotz(a+math.pi/2)
        for j in range(3): m.box(p+(R@A([(j%2)*.14-.07,0,-.2-j*.26])),(.24,.02,.28),'cloth',A([.95,.93,.9]),R=R,bev=.002)
    return m
def dead_tree():
    m=MB(71);q=np.random.default_rng(12); T=curve((0,0,-.3),(1.,.3,5.6),(-1.,.4,0),9); limb(m,T,.45,.1,col=hexc('4a4048'),seg=10)
    for k in range(9): p=T[2+k%7]; a=k*2.2; e=p+A([math.cos(a)*q.uniform(1,2.2),math.sin(a)*q.uniform(1,2.2),q.uniform(.6,1.9)]); C=curve(p,e,(q.uniform(-.4,.4),q.uniform(-.4,.4),-.3)); limb(m,C,.15,.03,col=hexc('4a4048'),seg=6); limb(m,curve(C[3],C[3]+q.uniform(-.8,.8,3)+(0,0,.5),(0,0,-.1),4),.06,.015,col=hexc('4a4048'),seg=5)
    return m
def bamboo():
    m=MB(81);q=np.random.default_rng(8)
    for k in range(9):
        a=k*2.4;rad=.25+.16*k; b=A([math.cos(a)*rad,math.sin(a)*rad,-.2]); h=q.uniform(7,10); lean=A([q.uniform(-1,1),q.uniform(-1,1),0]); n=14; t=np.linspace(0,1,n)[:,None]; P=b+A([0,0,h])*t+lean*t**2.2; c=m.vary(hexc('7fae4a'),.14); C=A([[c*(.72+.4*i/n)*(.75 if i%2 else 1.1)]*7 for i in range(n)]); m.tube(P,np.linspace(.075,.03,n),'bamboo',C,seg=7,caps=False)
        for i in range(1,n-1): m.lathe([(.05,-.02),(.088-.045*i/n,0),(.05,.02)],'bamboo',c*1.25,P[i],seg=7)
        for i in range(7,n):
            for j in range(3): d=A([math.cos(j*2.1+i),math.sin(j*2.1+i),.1]); p=P[i]+d*.45; m.card(p,1.15,nrm(q.normal(size=3)*.6+(0,0,.6)),'leaf_bamboo',W1*q.uniform(.75,1.05),nn=d+(0,0,.8),spin=q.uniform(0,6),wind=.6+.4*i/n)
    return m
def bush(): m=MB(91); [blob(m,p,r,'leaf_broad',42,.72,i+5,.75,low=-.1) for i,(p,r) in enumerate((((0,0,.45),.7),((.65,.2,.32),.5),((-.55,.3,.34),.52),((.1,-.55,.28),.46)))]; return m
def bush_flower():
    m=bush(); q=np.random.default_rng(4)
    for i in range(34): a=i*2.4; z=q.uniform(.1,1); d=A([math.cos(a)*math.sqrt(1-z*z*.8),math.sin(a)*math.sqrt(1-z*z*.8),z]); flower(m,d*A([.95,.8,.98])+(0,0,.12),d,.13,W1)
    return m
def flower(m,p,d,s,c,pet=5,cc=hexc('ffd34d'),mat='bloom'):
    fr=frame(d); p=A(p,float)
    for k in range(pet):
        a=k/pet*math.tau; u=fr[:,0]*math.cos(a)+fr[:,1]*math.sin(a); v=np.cross(fr[:,2],u); n=nrm(fr[:,2]); V=[p,p+u*s*.55+v*s*.36+n*s*.16,p+u*s+n*s*.24,p+u*s*.55-v*s*.36+n*s*.16]; m.add(V,[n]*4,[np.append(c*.75,.6),np.append(c,.6),np.append(c*1.05,.6),np.append(c,.6)],[(0,0)]*4,[(0,2,1),(0,3,2)],mat)
    m.lathe([(s*.2,0),(s*.17,s*.12),(0,s*.17)],'petal',cc,p+fr[:,2]*s*.05,seg=6,R=fr)
def flowers():
    """patch of red spider-lily style and small meadow blooms on stems"""
    m=MB(101);q=np.random.default_rng(3)
    for i in range(13):
        a=i*2.4;r=.16*math.sqrt(i)*1.4; h=q.uniform(.3,.62); p=A([math.cos(a)*r,math.sin(a)*r,0]); e=p+A([q.uniform(-.1,.1),q.uniform(-.1,.1),h]); m.tube([p,(p+e)/2+(.02,0,0),e],.011,'petal',np.append(hexc('4f8a3c'),.4),seg=4,caps=False); flower(m,e,(q.uniform(-.5,.5),q.uniform(-.8,.2),1),.1 if i%3 else .14,W1)
        for s in (-1,1): m.card(p+(s*.05,0,h*.3),.16,(s,.3,.7),'leaf_bamboo',hexc('6aa84f')*1.4,spin=i,wind=.3)
    return m
def fern():
    m=MB(111)
    for k in range(9):
        a=k/9*math.tau+.2*(k%2); L=.62-.14*(k%2); d=A([math.cos(a),math.sin(a),0]); P=A([d*L*t+(0,0,.62*math.sin(t*2.3)*L) for t in np.linspace(.04,1,8)]); s=np.cross((0,0,1),d); w=.085*np.sin(np.linspace(.35,3.05,8)); L3=A([[P[i]-s*w[i]-(0,0,.05),P[i]+(0,0,.02),P[i]+s*w[i]-(0,0,.05)] for i in range(8)]); C=A([[np.append(hexc('4f9a52')*(1.+.6*i/8)*f,.3+.6*i/8) for f in (1.05,.72,1.05)] for i in range(8)]); m.grid(L3,'petal',C)
    return m
def lilypads():
    m=MB(121);q=np.random.default_rng(2)
    for i in range(7): a=i*2.4;r=.42*math.sqrt(i); R=q.uniform(.26,.42); th=np.linspace(.25,math.tau-.05,14)+q.uniform(0,6); c=A([math.cos(a)*r,math.sin(a)*r,.02]); m.add(np.vstack([c,[c+A([math.cos(t)*R,math.sin(t)*R,.03]) for t in th]]),[(0,0,1)]*15,np.append(m.vary(hexc('5aa56a'),.15),.0),[(0,0)]*15,[(0,j,j+1) for j in range(1,14)],'petal')
    for p in ((.1,.1,.06),(-.6,.3,.06)):
        for l,(n,s,z) in enumerate(((8,.24,0),(7,.18,.06),(5,.11,.1))): flower(m,A(p)+(0,0,z),(0,0,1),s,hexc('ffc3dd')*(1.-.0*l),pet=n,mat='petal')
    return m
def mushrooms(sc=1.,n=6,glow=True,seed=5):
    m=MB(131);q=np.random.default_rng(seed)
    for i in range(n):
        a=i*2.4;r=.3*math.sqrt(i)*sc; h=q.uniform(.35,.9)*sc*(1.3 if i==0 else .8); R=h*.42; p=A([math.cos(a)*r,math.sin(a)*r,-.03]); t=p+A([q.uniform(-.1,.1)*sc,q.uniform(-.1,.1)*sc,h]); m.tube(curve(p,t,(.05*sc,0,0)),np.linspace(.09,.055,6)*sc*(1.2 if i==0 else .8),'plaster',hexc('d9e6d8'),seg=8); m.lathe([(R*.2,0),(R*.9,-.02*sc),(R,.02*sc)],'glow' if glow else 'plaster',hexc('58ffe0'),t,seg=14); m.lathe([(R,.02*sc),(R*.93,R*.28),(R*.6,R*.62),(0,R*.76)],'petal',np.append(m.vary(hexc('4b6fd0'),.2),0),t,seg=14,sharp=False)
        for k in range(5): b=k*1.3+i; m.lathe([(0,0),(R*.13,0),(R*.1,R*.05),(0,R*.07)],'glow',hexc('b8fff0')*.8,t+A([math.cos(b)*R*.62,math.sin(b)*R*.62,R*.56]),seg=7)
    return m
def rocks(i):
    m=MB(140+i); S=[(1.1,.9,.75),(1.9,1.3,1.35),(.7,1.1,1.7)][i]; m.rock((0,0,S[2]*.45),S,'rock',STONE,seed=i*7+3,sub=4,cut=11)
    if i!=2: m.rock((S[0]*1.05,-.3,.15),A(S)*.42,'rock',STONE,seed=i+40,sub=3)
    return m
def cliff(i):
    m=MB(150+i);q=np.random.default_rng(i+3)
    for k in range(7 if i==0 else 5): m.rock((q.uniform(-3.4,3.4) if i==0 else q.uniform(-1.4,1.4),q.uniform(-.6,1.4),1.2+k*(.95 if i==0 else 2.0)),(q.uniform(2.2,3.4),q.uniform(1.6,2.4),q.uniform(1.6,2.6) if i==0 else q.uniform(2,3)),'rock',STONE*q.uniform(.85,1.05),seed=k*3+i,sub=4,cut=12,rough=.08)
    return m
def slabs():
    m=MB(160);q=np.random.default_rng(7)
    for k in range(6): m.rock((q.uniform(-.25,.25)+(k%2-.5)*.75,k*.62-1.6,-.02),(q.uniform(.38,.5),q.uniform(.27,.36),.13),'stone',STONE*1.05,seed=k+9,sub=3,cut=4,rough=.03)
    return m
def stone_lantern():
    m=MB(170);
    m.lathe([(0,0),(.42,0),(.42,.12),(.3,.2),(.2,.26),(.16,.34),(.15,1.),(.2,1.06),(.34,1.16),(.36,1.24),(0,1.24)],'stone',STONE,seg=6); m.lathe([(0,1.24),(.2,1.24),(.2,1.56),(0,1.56)],'paper',PAPER,seg=6)
    for k in range(6): a=k/6*math.tau; m.beam((math.cos(a)*.22,math.sin(a)*.22,1.22),(math.cos(a)*.22,math.sin(a)*.22,1.58),.07,.07,'stone',STONE,up=(math.cos(a),math.sin(a),0))
    P=[];
    for r,z in ((.6,1.52),(.62,1.6),(.36,1.76),(.14,1.9)): P.append([(math.cos(a)*r,math.sin(a)*r,z+(.09 if k%2==0 and r>.5 else 0)) for k,a in enumerate(np.arange(12)/12*math.tau)])
    m.grid(A([[(math.cos(a)*.2,math.sin(a)*.2,1.54) for a in np.arange(12)/12*math.tau]]+P),'stone',STONE*.95,cv=True,flip=True); m.lathe([(.1,1.88),(.15,1.98),(.1,2.1),(0,2.2)],'stone',STONE,seg=10,sharp=False); return m
def lantern_body(m,p,s=1.):
    prof=[(.12,-.3),(.22,-.24),(.29,-.08),(.29,.08),(.22,.24),(.12,.3)]; m.lathe([(r*s,z*s) for r,z in prof],'paper',PAPER,p,seg=14,sharp=False)
    for z,r in ((-.31,.14),(.31,.14)): m.lathe([(0,z*s-.03*s),(r*s,z*s-.03*s),(r*s,z*s+.03*s),(0,z*s+.03*s)],'wood',BLACK,p,seg=12)
    for z,r in ((-.16,.262),(0,.302),(.16,.262)): m.lathe([(r*s,(z-.012)*s),((r+.012)*s,z*s),(r*s,(z+.012)*s)],'wood',RED*.8,p,seg=14)
    tassel(m,A(p)-(0,0,.3*s),.6*s)
def lantern_post():
    m=MB(180); m.beam((0,0,-.3),(0,0,2.9),.14,.14,'wood',WOOD,up=(0,1,0)); m.lathe([(0,0),(.25,0),(.2,.2),(0,.2)],'stone',STONE,seg=8); m.beam((-.1,0,2.65),(.75,0,2.65),.1,.09,'wood',WOOD); m.beam((0,0,2.2),(.4,0,2.62),.07,.07,'wood',WOOD); m.lathe([(.1,2.88),(.11,2.95),(0,3.05)],'gold',GOLD,seg=8); m.tube([(.62,0,2.62),(.62,0,2.4)],.012,'metal',BLACK,seg=5); lantern_body(m,(.62,0,2.08)); return m
def lantern_hang(): m=MB(181); m.tube([(0,0,.0),(0,0,-.35)],.012,'metal',BLACK,seg=5); lantern_body(m,(0,0,-.65),1.); return m
def owl():
    """original guardian motif: the round-bellied moon owl"""
    m=MB(190); G=STONE*1.02; m.lathe([(0,0),(.52,0),(.52,.12),(.45,.18),(0,.18)],'stone',G*.85,seg=10); m.lathe([(0,.14),(.36,.18),(.47,.42),(.44,.72),(.36,.96),(.33,1.08),(.36,1.22),(.33,1.4),(.2,1.52),(0,1.56)],'stone',G,seg=18,sharp=False)
    for s in (-1,1):
        m.tube([(s*.18,-.05,1.42),(s*.28,-.04,1.62),(s*.33,0,1.82)],[.12,.075,.01],'stone',G,seg=8); m.lathe([(0,0),(.135,0),(.12,.05),(.07,.055),(.06,.02),(0,.02)],'stone',G*1.12,(s*.14,-.3,1.22),seg=14,R=rotx(math.pi/2-.1)); m.lathe([(0,0),(.05,.0),(0,.04)],'glow',hexc('8ff7ff')*.8,(s*.14,-.325,1.225),seg=8,R=rotx(math.pi/2)); m.rock((s*.43,.02,.6),(.11,.26,.36),'stone',G*.93,seed=2,sub=3,cut=2)
    m.lathe([(.06,0),(.03,.08),(0,.12)],'gold',GOLD,(0,-.33,1.1),seg=6,R=rotx(math.pi/2+.5)); crescent(m,(0,-.44,.6),.16); return m
def fox_statue():
    m=MB(191);G=STONE*1.05; m.box((0,0,.3),(.8,1.1,.6),'stone',G*.8,bev=.05); L=[(0,.35,.6),(0,.33,.95),(0,.05,1.25),(0,-.15,1.5)]; m.tube(L,[.3,.29,.22,.15],'stone',G,seg=12)
    for s in (-1,1): m.tube([(s*.13,-.18,1.3),(s*.13,-.25,.95),(s*.13,-.28,.62)],[.1,.075,.08],'stone',G,seg=8); m.lathe([(.075,0),(.05,.16),(0,.3)],'stone',G,(s*.1,-.17,1.72),seg=4,R=roty(s*.18)); m.tube([(s*.22,.2,.95),(s*.26,.05,.72),(s*.24,-.15,.62)],[.15,.15,.08],'stone',G,seg=8)
    m.lathe([(0,-.17),(.16,-.1),(.19,.04),(.13,.17),(0,.22)],'stone',G,(0,-.2,1.6),seg=12,sharp=False); m.tube([(0,-.28,1.57),(0,-.44,1.53),(0,-.54,1.51)],[.12,.07,.025],'stone',G,seg=8)
    for k in range(5): a=(k-2)*.42; P=[(0,.42,.7),(math.sin(a)*.35,.72,1.1),(math.sin(a)*.8,.78,1.55+.25*math.cos(a)),(math.sin(a)*1.05,.62,1.95+.35*math.cos(a))]; m.tube(P,[.08,.17,.16,.01],'stone',G*(.95+.05*(k%2)),seg=8)
    m.tube([(math.cos(t)*.2,-.16+math.sin(t)*.17,1.36) for t in np.linspace(0,math.tau,17)],.045,'cloth',RED,seg=6,caps=False); return m
def stele():
    m=MB(192); m.box((0,0,.12),(1.1,.7,.3),'stone',STONE*.8,bev=.04); m.box((0,0,1.1),(.8,.26,1.8),'stone',STONE*.95,bev=.09); crescent(m,(0,-.15,1.62),.17,'glow',hexc('7fe9ff')*.7)
    for k in range(4):
        for j in range(3):
            if (k*5+j*3)%4: m.box((-.2+j*.2,-.135,1.28-k*.2),(.13,.02,.035),'glow',hexc('7fe9ff')*.55,R=roty((k*j)*.5),bev=.002)
    return m
def checkpoint():
    """moon-shrine waystone"""
    m=MB(193); m.lathe([(0,0),(1.15,0),(1.15,.16),(1,.22),(.85,.22),(.85,.36),(0,.36)],'stone',STONE*.95,seg=12); m.lathe([(.28,.3),(.2,.5),(.16,1.1),(.3,1.3),(.34,1.38),(0,1.38)],'stone',STONE,seg=8);
    m.tube([(math.cos(t)*.56,0,2.05+math.sin(t)*.56) for t in np.linspace(-math.pi/2-.0,math.pi*1.5,33)],.065,'gold',GOLD,seg=8,caps=False); crescent(m,(0,0,2.05),.4); m.lathe([(0,-.17),(.12,0),(0,.17)],'glow',hexc('8feaff'),(0,0,2.05),seg=6)
    for k in range(6): a=k/6*math.tau; m.lathe([(0,.36),(.07,.36),(.06,.5),(0,.52)],'wax',PLAS,(math.cos(a)*.62,math.sin(a)*.62,0),seg=8); m.lathe([(.0,.5),(.022,.55),(0,.62)],'glow',hexc('ffb84d'),(math.cos(a)*.62,math.sin(a)*.62,0),seg=5)
    return m
def fusion_shrine():
    m=MB(194); S=STONE*1.05; m.lathe([(0,0),(8,0),(8,.3),(7.5,.3),(7.5,.6),(7,.6),(7,.9),(3.6,.9),(3.6,.72),(3.3,.72),(3.3,.45),(0,.45)],'stone',S,seg=48); m.lathe([(0,.62),(3.3,.62)][::-1] and [(3.3,.62),(0,.62)],'moonwater',hexc('7ad8ff'),seg=48)
    m.tube([(math.cos(t)*3.5,math.sin(t)*3.5,.95) for t in np.linspace(0,math.tau,49)],.12,'gold',GOLD,seg=8,caps=False); m.tube([(math.cos(t)*5.3,math.sin(t)*5.3,.9) for t in np.linspace(0,math.tau,49)],.05,'glow',hexc('8feaff'),seg=6,caps=False)
    for k in range(12):
        a=k/12*math.tau+math.pi/12; R=rotz(a+math.pi/2); p=A([math.cos(a)*6.2,math.sin(a)*6.2,.9]); m.box(p+(0,0,.12),(1.1,.8,.26),'stone',S*.85,R=R,bev=.04); m.box(p+(0,0,1.45),(.78,.36,2.5),'stone',S,R=R,bev=.1,taper=.8); m.lathe([(0,0),(.17,0),(.17,.05),(0,.05)],'glow',hexc(['ffd9a0','8dff9c','ffb35c','c5ff4d','ff8a5c','ff6b5c','ff3d5e','c44dff','fff1b0','ff9ad5','4de1ff','9db4ff'][k]),p+R@A([0,.2,1.9]),seg=16,R=R@rotx(-math.pi/2)); m.tube([p+R@A([math.cos(t)*.24,.2,1.9+math.sin(t)*.24]) for t in np.linspace(0,math.tau,17)],.035,'gold',GOLD,seg=6,caps=False)
    for k in range(3): m.box((0,-8.0-k*.36,.6-k*.25),(3,.5,.5),'stone',S,bev=.03)
    return m
def bridge():
    m=MB(195);C=hexc('c93b32'); n=22; L=9.; f=lambda t:1.35*math.sin(math.pi*t)+.12; T=[(-1+2*i/n)*L/2 for i in range(n+1)]
    for i in range(n): t=(i+.5)/n; y=-L/2+t*L; sl=math.atan2(f((i+1)/n)-f(i/n),L/n); m.box((0,y,f(t)),(2.3,L/n+.02,.12),'wood',LIGHT,R=rotx(sl),bev=.015,var=.14,grain=0)
    for s in (-1,1):
        P=A([(s*1.12,-L/2+t*L,f(t)) for t in np.linspace(0,1,15)]); m.tube(P-(0,0,.16),.15,'lacquer',C,seg=8); m.tube(P+(0,0,.86),.07,'lacquer',C,seg=8); m.tube(P+(0,0,.48),.045,'lacquer',C,seg=6)
        for i in range(0,15,2): m.beam(P[i]-(0,0,.1),P[i]+(0,0,.95),.13,.13,'lacquer',C,up=(0,1,0)); m.lathe([(.08,.92),(.12,1.0),(.09,1.1),(.03,1.18),(0,1.25)],'gold',GOLD,P[i],seg=8,sharp=False)
    return m
def well():
    m=MB(196); m.lathe([(.62,.02),(.62,.75),(.85,.78),(.9,.7),(.9,0)][::-1],'stone',STONE,seg=14);
    for s in (-1,1): m.beam((s*.85,0,0),(s*.85,0,2.1),.13,.13,'wood',WOOD,up=(0,1,0))
    m.tube([(-.95,0,1.75),(.95,0,1.75)],.07,'wood',LIGHT); m.lathe([(0,-.18),(.17,-.18),(.2,.16),(.16,.16),(.15,-.1),(0,-.1)],'wood',WOOD,(0,0,1.2),seg=10); m.tube([(0,0,1.75),(0,0,1.35)],.02,'thatch',STRAW); t=MB(3); roof(t,1.7,1.0,2.05,2.75,ovx=.2,ovy=.3,rows=4,cols=8,flare=.1,lift=.08,rise=.08,tassels=False,finials=False); m.merge(t); return m
def crate(): m=MB(200); m.box((0,0,.4),(.72,.72,.72),'wood',LIGHT*.9,bev=.01); [m.box((x,y,.4),(.12,.12,.82),'wood',WOOD,bev=.015) for x in (-.36,.36) for y in (-.36,.36)]; [m.box((0,y,z),(.72,.1,.1),'wood',WOOD,bev=.012) for y in (-.37,.37) for z in (.06,.74)]; [m.box((x,0,z),(.1,.72,.1),'wood',WOOD,bev=.012) for x in (-.37,.37) for z in (.06,.74)]; return m
def barrel(): m=MB(201); m.lathe([(0,0),(.34,0),(.42,.25),(.44,.45),(.42,.65),(.35,.9),(.3,.9),(.3,.84),(0,.84)],'wood',LIGHT*.9,seg=14,uv=.8); [m.lathe([(r,z-.04),(r+.025,z-.04),(r+.025,z+.04),(r,z+.04)],'metal',BLACK*2,seg=14) for r,z in ((.385,.14),(.43,.45),(.385,.76))]; return m
def sake():
    m=MB(202)
    for i,(x,z) in enumerate(((-.45,.36),(.45,.36),(0,1.02))): m.lathe([(0,-.35),(.36,-.35),(.42,-.15),(.42,.15),(.36,.35),(0,.35)],'thatch',STRAW*1.5,(x,0,z),seg=14,R=rotx(math.pi/2),sharp=False); m.lathe([(0,0),(.2,0),(.2,.02),(0,.02)],'cloth',RED,(x,-.36,z),seg=14,R=rotx(math.pi/2)); m.tube([(x+math.cos(t)*.43,-.1,z+math.sin(t)*.43) for t in np.linspace(0,math.tau,17)],.025,'thatch',STRAW,seg=5,caps=False)
    return m
def stall():
    m=MB(203);
    for x in (-1.4,1.4):
        for y,h in ((-.8,2.2),(.8,2.6)): m.beam((x,y,-.1),(x,y,h),.12,.12,'wood',WOOD,up=(0,1,0))
    m.box((0,-.6,.95),(2.9,.9,.1),'wood',LIGHT,bev=.02); m.box((0,-.98,.55),(2.8,.06,.75),'wood',WOOD,bev=.02); P=A([[(x,-1.35+j*.6,2.15+j*.16-.1*math.sin((j/4)*math.pi)-(.18 if j==0 else 0)) for x in np.linspace(-1.65,1.65,12)] for j in range(5)]); C=A([[A([1,1,1.]) if (i//2)%2 else A([.62,.35,.95]) for i in range(12)] for j in range(5)]); m.grid(P,'cloth',C,two=True)
    q=m.r
    for i in range(16): c=q.choice([hexc('e8553c'),hexc('f2a93b'),hexc('8bc34a'),hexc('b46be0')]); m.lathe([(0,-.09),(.08,-.05),(.09,.02),(.05,.08),(0,.09)],'petal',np.append(c,0),(-1.2+.16*i,-.62+.14*(i%3),1.09),seg=8,sharp=False)
    lantern_body(m,(-1.3,-1.1,1.75),.7); lantern_body(m,(1.3,-1.1,1.75),.7); return m
def banner():
    m=MB(204); m.tube([(0,0,-.2),(0,0,4.3)],.05,'bamboo',hexc('8a6a44'),seg=8); m.tube([(-.05,0,4.1),(.95,0,4.1)],.035,'wood',WOOD,seg=6); P=A([[(.06+.85*u,.04*math.sin(z*3+u*3),4.05-z*2.9) for u in np.linspace(0,1,6)] for z in np.linspace(0,1,14)]); C=A([[np.append(W1,min(1,z*1.1)*(.2+.8*u)) for u in np.linspace(0,1,6)] for z in np.linspace(0,1,14)]); m.grid(P,'banner',C,two=True,uvs=A([[(u,1-z) for u in np.linspace(0,1,6)] for z in np.linspace(0,1,14)])); m.lathe([(0,4.3),(.09,4.36),(0,4.5)],'gold',GOLD,seg=8); return m
def dummy():
    m=MB(205); m.beam((0,0,-.2),(0,0,1.5),.13,.13,'wood',WOOD,up=(0,1,0)); m.lathe([(0,.75),(.24,.78),(.28,1.1),(.25,1.4),(.1,1.5),(0,1.5)],'thatch',STRAW*1.3,seg=12,sharp=False); m.beam((-.75,0,1.28),(.75,0,1.28),.1,.1,'wood',WOOD); [m.tube([(s*.35,0,1.28),(s*.72,0,1.28)],.11,'thatch',STRAW*1.3) for s in (-1,1)]; m.lathe([(0,1.52),(.17,1.6),(.18,1.78),(.1,1.9),(0,1.92)],'thatch',STRAW*1.35,seg=12,sharp=False); m.lathe([(.4,1.78),(.2,1.95),(0,2.05)],'thatch',STRAW*.9,seg=14); [m.lathe([(.262,z),(.29,z+.03),(.262,z+.06)],'cloth',RED,seg=12) for z in (.92,1.25)]; return m
def weapon_rack():
    m=MB(206); [m.beam((x,0,-.1),(x,0,1.4),.1,.1,'wood',WOOD,up=(0,1,0)) for x in (-.9,.9)]; [m.beam((-1,0,z),(1,0,z),.08,.12,'wood',LIGHT) for z in (.45,1.2)]
    for i in range(5): x=-.68+i*.34; m.tube([(x,-.12,.05),(x,-.02,1.9)],.022,'wood',DARK,seg=6); m.lathe([(0,0),(.06,.05),(.035,.3),(0,.42)],'metal',hexc('cfd8e6'),(x,-.02,1.88),seg=6)
    return m
def chest():
    m=MB(207); L=hexc('5a2f6a'); m.box((0,0,.28),(1,.62,.5),'lacquer',L,bev=.03); a=np.linspace(0,math.pi,9); P=A([[(x,-math.cos(t)*.32,.53+math.sin(t)*.26) for t in a] for x in np.linspace(-.5,.5,4)]); m.grid(P,'lacquer',L*1.2,flip=False);
    for sg in (-1,1): e=[(sg*.5,-math.cos(t)*.32,.53+math.sin(t)*.26) for t in a]; m.add(e,[(sg,0,0)]*9,L,[(0,0)]*9,[tuple(range(9)) if sg<0 else tuple(range(8,-1,-1))],'lacquer')
    for x in (-.4,0,.4): m.tube([(x,-math.cos(t)*.335,.53+math.sin(t)*.275) for t in a],.035,'gold',GOLD,seg=6); m.box((x,-.32,.28),(.08,.03,.48),'gold',GOLD,bev=.008)
    m.box((0,-.36,.5),(.2,.06,.2),'gold',GOLD,bev=.02); crescent(m,(0,-.4,.5),.06,'glow',hexc('fff0a0')); return m
def crystals():
    m=MB(208);q=np.random.default_rng(1)
    for i in range(9): a=i*2.4;r=.22*math.sqrt(i); d=nrm(A([math.cos(a)*r*1.4,math.sin(a)*r*1.4,1.2])); h=q.uniform(.6,1.9)*(1.3 if i==0 else .8); w=h*.15; m.lathe([(w*.8,-.2),(w,h*.62),(0,h)],'crystal',W1*q.uniform(.75,1.1),A([math.cos(a)*r,math.sin(a)*r,0]),seg=6,R=frame(d))
    m.rock((0,0,-.05),(.9,.8,.25),'rock',STONE*.8,seed=3,sub=3); return m
def pillar(): m=MB(209); column(m,(0,0,0),6,.55,hexc('f3ede2')); return m
def pillar_broken():
    m=MB(210); column(m,(0,0,0),3.1,.55,hexc('ece5d8'),top=False); m.rock((0,0,2.75),(.56,.56,.35),'marble',hexc('ece5d8'),seed=4,sub=3,cut=6); t=MB(1); column(t,(0,0,0),2.4,.5,hexc('ece5d8'),top=False); m.merge(t,(1.2,-.6,.42),rotz(.6)@roty(math.pi/2)); return m
def ruin_arch():
    m=MB(211); C=hexc('6a5560'); [m.box((s*2.2,0,1.7),(1.1,1.1,3.8),'stone',C,bev=.12) for s in (-1,1)]
    for k in range(9): a=k/8*math.pi; m.box((math.cos(a)*2.2,0,3.5+math.sin(a)*2.2),(.95,1.1,.95),'stone',C*.9,R=roty(-a),bev=.1,var=.2) if k not in (6,) else None
    [m.rock((x,y,.1),(.5,.4,.35),'stone',C,seed=i,sub=3) for i,(x,y) in enumerate(((1.1,1.3),(-.9,-1.2),(3.3,.5)))]; return m
def spikes(): m=MB(212); [m.lathe([(.32*s,-.3),(.24*s,s*.8),(0,s*2.3)],'rock',hexc('4c3b4c'),(x,y,0),seg=7,R=rotx(-y*.35)@roty(x*.35)) for x,y,s in ((0,0,1.2),(.7,.3,.8),(-.6,.4,.9),(.2,-.7,.7),(-.4,-.6,.5))]; return m
def dragon_skull():
    m=MB(213); B=hexc('eae0c6'); m.tube([(0,2.6,1.1),(0,1.4,1.35),(0,0,1.15),(0,-1.6,.75),(0,-2.7,.5)],[.7,1.05,.95,.6,.32],'bone',B,seg=14,flat=.7); m.tube([(0,1.2,.25),(0,-.6,.12),(0,-2.4,.1)],[.7,.55,.22],'bone',B*.9,seg=12,flat=.35)
    for s in (-1,1):
        m.tube([(s*.7,1.9,1.7),(s*1.5,3,2.5),(s*2.,4.3,2.5),(s*1.9,5.2,3.2)],[.34,.26,.16,.02],'bone',B*.85,seg=9); m.lathe([(0,0),(.3,0),(.26,.06),(0,.06)],'window',BLACK*.4,(s*.86,.35,1.4),seg=12,R=roty(s*math.pi/2));
        for k in range(8): m.lathe([(.09,0),(.05,-.2),(0,-.4)][::-1],'bone',B*1.05,(s*(.55-.045*k),-.1-k*.33,.62-.03*k),seg=6)
    return m
def ribs():
    m=MB(214);B=hexc('e0d6bd'); m.tube([(0,-4,.6),(0,-1,1.),(0,2,.8),(0,5,.2)],[.3,.38,.32,.12],'bone',B,seg=9)
    for i in range(6): y=-3.2+i*1.3; h=3.4-.35*abs(i-2); [m.tube([(0,y,.9),(s*1.5,y+.1,1.6*h/3),(s*2.2,y+.2,h*.8),(s*1.6,y+.3,h*1.15)],[.2,.18,.14,.03],'bone',B,seg=8) for s in (-1,1)]
    return m
def minecart():
    m=MB(215); m.box((0,0,.75),(1.1,1.6,.75),'wood',WOOD,bev=.03,taper=1.15); [m.box((0,y,.75),(1.2,.1,.85),'metal',BLACK*1.8,bev=.02,taper=1.14) for y in (-.7,.7)]; [m.lathe([(0,-.05),(.26,-.05),(.26,.05),(0,.05)],'metal',BLACK*1.8,(x,y,.26),seg=12,R=roty(math.pi/2)) for x in (-.55,.55) for y in (-.5,.5)]
    for i in range(7): m.lathe([(.12,-.1),(.14,.1),(0,.34)],'crystal',W1,((i%3-1)*.3,(i//3-1)*.4,1.1),seg=6,R=rotx(i*.3-.7))
    return m
def hay(): m=MB(216); m.lathe([(0,0),(.9,0),(.95,.5),(.75,1.2),(.2,1.7),(0,1.72)],'thatch',STRAW*1.3,seg=14,sharp=False); return m
def rice():
    m=MB(217); q=np.random.default_rng(2)
    for i in range(16): m.card((-.9+.6*(i%4)+q.uniform(-.1,.1),-.9+.6*(i//4)+q.uniform(-.1,.1),.34),.72,(math.cos(i),math.sin(i),0),'grass',hexc('d8d25a')*1.2,nn=(0,0,1),wind=.5); m.card((-.9+.6*(i%4),-.9+.6*(i//4),.34),.72,(math.cos(i+1.5),math.sin(i+1.5),0),'grass',hexc('c9d25a')*1.2,nn=(0,0,1),wind=.5)
    return m
def portal_ring(): m=MB(218); m.tube([(math.cos(t)*2,0,2.2+math.sin(t)*2) for t in np.linspace(0,math.tau,41)],.16,'gold',GOLD,seg=8,caps=False); return m
def throne(): m=MB(219); K=hexc('3a3350'); m.box((0,0,.5),(3,2.4,1),'stone',K,bev=.1); m.box((0,.8,2.6),(2,.4,3.6),'stone',K*1.2,bev=.1,taper=.7); [m.box((s*1.05,0,1.4),(.3,1.6,.9),'gold',GOLD,bev=.05) for s in (-1,1)]; crescent(m,(0,.5,4.7),.7); m.box((0,-.1,1.1),(1.7,1.6,.25),'cloth',hexc('7a1fa8'),bev=.08); return m
PROPS=dict(tree_a=tree_a,tree_b=tree_b,tree_c=tree_c,tree_far=tree_far,cherry_a=cherry_a,cherry_b=cherry_b,maple=maple,pine=pine,giant_tree=giant_tree,dead_tree=dead_tree,bamboo=bamboo,bush=bush,bush_flower=bush_flower,flowers=flowers,fern=fern,lilypads=lilypads,mushrooms=mushrooms,mushroom_big=lambda:mushrooms(4.5,4,True,8),rock_a=lambda:rocks(0),rock_b=lambda:rocks(1),rock_c=lambda:rocks(2),cliff_a=lambda:cliff(0),cliff_b=lambda:cliff(1),slabs=slabs,stone_lantern=stone_lantern,lantern_post=lantern_post,lantern_hang=lantern_hang,owl=owl,fox_statue=fox_statue,stele=stele,checkpoint=checkpoint,fusion_shrine=fusion_shrine,bridge=bridge,well=well,crate=crate,barrel=barrel,sake=sake,stall=stall,banner=banner,dummy=dummy,weapon_rack=weapon_rack,chest=chest,crystals=crystals,pillar=pillar,pillar_broken=pillar_broken,ruin_arch=ruin_arch,spikes=spikes,dragon_skull=dragon_skull,ribs=ribs,minecart=minecart,hay=hay,rice=rice,throne=throne)
LEAF=('leaf_broad','leaf_petal','leaf_maple','leaf_needle','leaf_bamboo','petal','grass','bloom','banner')
if __name__=='__main__':
    names=sys.argv[sys.argv.index('--')+1:] or list(PROPS); reset(); obs=[]
    for i,n in enumerate(names):
        m=PROPS[n](); o=m.bake(dist=1.,rays=18,skip=LEAF,ground=n!='lantern_hang').obj(n); export([o],'Env/'+n); o.location=((i%10)*10,(i//10)*14,0)
    if len(names)==len(PROPS): save_blend('env_nature')
