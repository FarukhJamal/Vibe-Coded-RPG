"""Set pieces for the three concept environments: the maple court, the waterfall path and the terraced sanctuary."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from env_nature import *
ASH=hexc('8d8492'); MOON=hexc('9a94a8'); RUST=hexc('b32a30'); MAP=hexc('d8262a')
def stub(m,x,y,h,w=1.15,seed=0,lean=0.):
    """a broken stone post: base course, shaft, cracked crown and the pieces that fell off it"""
    q=np.random.default_rng(seed); R=rotz(q.uniform(-.2,.2))@rotx(lean); m.box((x,y,.22),(w*1.35,w*1.35,.5),'stone',ASH*.9,R=rotz(q.uniform(-.1,.1)),bev=.07); n=max(1,int(h/1.1)); z=.45
    for k in range(n): hh=(h-.45)/n; m.box(A((x,y,0))+R@A((q.uniform(-.03,.03),q.uniform(-.03,.03),z+hh/2)),(w*q.uniform(.95,1.02),w*q.uniform(.95,1.02),hh+.02),'stone',ASH*q.uniform(.88,1.08),R=R@rotz(q.uniform(-.05,.05)),bev=.08); z+=hh
    m.rock(A((x,y,0))+R@A((.1,0,h)),(w*.52,w*.5,.3),'rock',ASH,seed=seed+3,sub=3,cut=6)
def rubble(m,pts,seed=0):
    q=np.random.default_rng(seed)
    for i,(x,y,s) in enumerate(pts): m.box((x,y,s*.3),(s,s*.75,s*.62),'stone',ASH*q.uniform(.85,1.05),R=rotz(q.uniform(0,3))@rotx(q.uniform(-.3,.3)),bev=.09*s)
def voussoirs(m,c,r,a0,a1,n,sz,col,skip=(),seed=1,axis='y'):
    q=np.random.default_rng(seed)
    for k in range(n):
        if k in skip: continue
        a=a0+(a1-a0)*(k+.5)/n; w=abs(a1-a0)/n*r*1.04; m.box(A(c)+A([math.cos(a)*r,q.uniform(-.05,.05),math.sin(a)*r]),(sz[0]*q.uniform(.93,1.06),sz[1]*q.uniform(.94,1.05),w),'stone',col*q.uniform(.86,1.1),R=roty(-a),bev=.09,var=.06)
def arcade():
    """two bays of a colonnade that has lost its roof"""
    m=MB(301)
    for i,(x,h) in enumerate(((-4.6,6.2),(0,6.2),(4.6,7.6))):
        m.box((x,0,.35),(1.9,1.9,.8),'stone',ASH*.88,bev=.1); n=4
        for k in range(n): m.box((x,0,.75+(h-1.4)*(k+.5)/n),(1.25,1.25,(h-1.4)/n+.02),'stone',ASH*(.92+.05*(k%3)),R=rotz(.03*(k%3-1)),bev=.07)
        m.box((x,0,h-.42),(1.65,1.6,.5),'stone',ASH*1.05,bev=.09)
    for s,sk in ((-2.3,()),(2.3,(5,6))): voussoirs(m,(s,0,4.7),2.05,0,math.pi,9,(.85,1.15),ASH,sk,seed=int(s*10+40))
    for x,w in ((-4.2,2.4),(-1.6,2.6)): m.box((x,0,7.35),(w,1.35,.62),'stone',ASH*1.02,bev=.1)
    m.box((4.6,0,7.9),(1.9,1.8,.45),'stone',ASH*.95,R=rotz(.12)@roty(.1),bev=.1); rubble(m,((2.6,1.6,1.1),(1.4,-1.5,.8),(3.6,-1.7,.6),(-2.5,1.4,.7)),4); m.rock((-4.4,0,7.75),(1.2,.7,.3),'rock',ASH,seed=4,sub=3,cut=5); return m
def ring_gate():
    """the great broken ring behind the court"""
    m=MB(302); r=6.4; C=ASH*.96; voussoirs(m,(0,0,r+2.2),r,-math.pi*.5,math.pi*1.5,34,(1.55,1.7),C,(20,21),seed=7)
    for t in (-.94,.94): m.tube([(math.cos(a)*(r+t*.02),t,r+2.2+math.sin(a)*(r)) for a in np.linspace(-1.2,3.2,40)],.11,'stone',C*.7,seg=6)
    for k in range(12): a=k/12*math.tau; m.lathe([(0,0),(.3,0),(.3,.1),(.2,.14),(0,.1)],'stone',C*1.2,(math.cos(a)*r,-.86,r+2.2+math.sin(a)*r),seg=10,R=rotx(math.pi/2))
    for s in (-1,1): m.box((s*3.7,0,1.3),(3.1,3,3.2),'stone',C*.9,bev=.15); m.box((s*6.2,0,.8),(2.4,2.6,2),'stone',C*.82,bev=.15)
    m.box((0,0,.9),(5,2.6,2.0),'stone',C*.86,bev=.12); rubble(m,((-8,-1.4,1.5),(7.8,-1.8,1.2),(8.9,.4,.8),(-5.2,-2.5,.9)),9); return m
def brazier():
    m=MB(303); m.box((0,0,.2),(1.2,1.2,.42),'stone',ASH*.85,bev=.06); m.box((0,0,.95),(.78,.78,1.2),'stone',ASH,bev=.07,taper=.86); m.box((0,0,1.6),(1.05,1.05,.2),'stone',ASH*1.05,bev=.05)
    m.lathe([(0,1.7),(.24,1.7),(.34,1.82),(.62,2.02),(.7,2.16),(.62,2.18),(.5,2.06),(0,2.0)],'metal',BLACK*2.2,seg=16); [m.lathe([(0,0),(.12,.06),(.1,.12),(0,.16)],'wood',BLACK,(math.cos(a)*.25,math.sin(a)*.25,2.06),seg=6) for a in np.arange(6)]
    for k in range(5): a=k*2.4; s=.9 if k else 1.4; m.lathe([(0,0),(.17*s,.16*s),(.13*s,.42*s),(.04*s,.74*s),(0,.9*s)],'glow',A([1.0,.16,.02]) if k%2 else A([1.,.30,.04]),(math.cos(a)*.24*(k>0),math.sin(a)*.24*(k>0),2.04),seg=7,sharp=False,phase=k)
    return m
def crest(m,R0,z,col,n=5):
    for k in range(n):
        a=k/n*math.tau+math.pi/2; L=[]
        for t,w in ((.12,0),(.32,.13),(.62,.27),(.86,.22),(.95,.1),(.88,0)): L.append((t,w))
        P=[(t,w) for t,w in L]+[(t,-w) for t,w in L[1:-1]][::-1]; V=[((math.cos(a)*t-math.sin(a)*w)*R0,(math.sin(a)*t+math.cos(a)*w)*R0,z) for t,w in P]; m.add(V,[(0,0,1)]*len(V),col,[(v[0]*.3,v[1]*.3) for v in V],[tuple(range(len(V)))[::-1]],'stone')
def ringslabs(m,r0,r1,n,z,col,seed,gap=.05,h=.16,miss=.0):
    q=np.random.default_rng(seed)
    for k in range(n):
        if q.uniform()<miss: continue
        a0=k/n*math.tau+gap/r1; a1=(k+1)/n*math.tau-gap/r1; dz=q.uniform(-.015,.02); c=np.clip(col*q.uniform(.8,1.1),0,1); P=[]
        for r,zz in ((r0+gap*.5,-h),(r0+gap*.5,-.03),(r0+gap*.5+.05,0),(r1-gap*.5-.05,0),(r1-gap*.5,-.03),(r1-gap*.5,-h)): P.append([(math.cos(a)*r,math.sin(a)*r,z+zz+dz) for a in np.linspace(a0,a1,5)])
        m.grid(A(P),'marble',c,uv=.35)
def arena_floor(C=hexc('a89cab'),ring=.5,ink=RUST*.95,rim=RUST*.7,mark='maple',miss=0.,seed=304):
    """radius 13 circular court: laid slabs, dark inlay rings and the house's crest at the heart"""
    m=MB(seed); z=.07; m.lathe([(13.2,-.35),(13.2,.0),(0,.0)],'marble',C*.42,seg=72)
    for i,(a,b,n,k) in enumerate(((2.75,4.1,14,.95),(4.5,6.6,20,1.),(6.6,8.8,26,.93),(9.2,11.2,30,1.02),(11.2,13.1,36,.9))): ringslabs(m,a,b,n,z,C*k,i+3+seed%7,miss=miss*(.5+i*.3) if i<4 else max(.06,miss*1.8))
    for r in (4.3,9.0): m.lathe([(r+.17,-.02),(r+.17,.085),(r-.17,.085),(r-.17,-.02)],'marble',C*ring,seg=72)
    m.lathe([(2.65,-.02),(2.65,.08),(1.6,.08),(.7,.08),(.2,.08)],'marble',C*.78,seg=48); m.lathe([(.24,.08),(.22,.12),(.05,.13)],'gold',GOLD,seg=16); m.lathe([(2.55,.08),(2.5,.11),(2.3,.11),(2.25,.08)],'gold' if mark in('sun','moon') else 'marble',rim,seg=48)
    def flat(P,mat='stone'): m.add([(x,y,.125) for x,y in P],[(0,0,1)]*len(P),ink,[(x*.3,y*.3) for x,y in P],[tuple(range(len(P)))],mat)
    if mark=='maple': crest(m,2.2,.1,ink); m.lathe([(.26,.08),(.24,.13),(0,.13)],'gold',GOLD,seg=16)
    if mark=='moon':
        T=np.linspace(.62,math.tau-.62,30); O=[(1.7*math.cos(t),1.7*math.sin(t)) for t in T]; I=[(.62+1.32*math.cos(t),1.32*math.sin(t)) for t in np.linspace(.78,math.tau-.78,30)]
        for i in range(29): flat([O[i],O[i+1],I[i+1],I[i]])
        for k in range(8): a=k/8*math.tau; m.lathe([(.16,.08),(.14,.115),(0,.115)],'gold',GOLD,(math.cos(a)*3.45,math.sin(a)*3.45,0),seg=12)
    if mark=='sun':
        for k in range(16): a=k/16*math.tau; r=2.1 if k%2==0 else 1.5; w=.17; flat([(math.cos(a-w)*.8,math.sin(a-w)*.8),(math.cos(a)*r,math.sin(a)*r),(math.cos(a+w)*.8,math.sin(a+w)*.8)])
        m.lathe([(.72,.08),(.7,.12),(0,.12)],'gold',GOLD,seg=32)
    if mark=='gear':
        for k in range(10):
            a=k/10*math.tau; c,s=math.cos(a),math.sin(a); flat([(c*r-s*w,s*r+c*w) for r,w in ((1.4,-.3),(2.1,-.22),(2.1,.22),(1.4,.3))])
        for k in range(24): a=k/24*math.tau; b=(k+1)/24*math.tau; flat([(math.cos(a)*.8,math.sin(a)*.8),(math.cos(a)*1.5,math.sin(a)*1.5),(math.cos(b)*1.5,math.sin(b)*1.5),(math.cos(b)*.8,math.sin(b)*.8)])
        for k in range(30): a=k/30*math.tau; m.lathe([(.13,.08),(.1,.15),(0,.17)],'gold',GOLD*.7,(math.cos(a)*9.0,math.sin(a)*9.0,0),seg=8)
    return m
def arena_moon(): return arena_floor(hexc('a09cc0'),.45,hexc('4a2a96'),GOLD,'moon',seed=341)
def arena_sun(): return arena_floor(hexc('d8d4e0'),.62,hexc('f0c860'),GOLD,'sun',seed=342)
def arena_iron(): return arena_floor(hexc('78808e'),.45,hexc('d88a3a'),hexc('4a4e5a'),'gear',seed=343)
def arena_ruin(): return arena_floor(hexc('8c9490'),.5,mark='none',rim=hexc('5a6460'),miss=.26,seed=344)
def court_floor():
    """irregular flagstones for the ground outside the ring, 8 x 8 m"""
    m=MB(305);q=np.random.default_rng(12); C=hexc('9c92a2')
    y=-4.
    while y<3.9:
        d=q.uniform(1.0,1.6); x=-4+q.uniform(-.3,.2)
        while x<3.8:
            w=q.uniform(1.1,2.2)
            if q.uniform()>.1: m.box((x+w/2,y+d/2,-.02+q.uniform(-.03,.025)),(w-.07,d-.07,.16),'marble',C*q.uniform(.76,1.08),R=rotz(q.uniform(-.03,.03))@rotx(q.uniform(-.015,.015)),bev=.035)
            x+=w
        y+=d
    return m
def star(m,p,s,a,c,tilt):
    """one five-lobed maple leaf lying on the ground"""
    R=rotz(a)@rotx(tilt[0])@roty(tilt[1]); V=[];n=5
    for k in range(n*2): t=k/(n*2)*math.tau; r=s*((1. if k%2==0 else .42)*(1.12 if k==0 else 1)); V.append(A(p)+R@A([math.sin(t)*r,math.cos(t)*r,0]))
    V.append(A(p)+R@A([0,-s*.2,.012])); m.add(V,[R@A([0,0,1.])]*len(V),c,[(0,0)]*len(V),[(k,10,(k+1)%10)[::-1] if False else (10,(k+1)%10,k) for k in range(10)],'cloth')
def leaf_litter(n=150,R=3.,seed=5,cols=('d8262a','b01a24','f0502a','e88030')):
    m=MB(306);q=np.random.default_rng(seed); K=[hexc(c) for c in cols]
    for i in range(n): r=R*math.sqrt(q.uniform())*(.6+.4*q.uniform()); a=q.uniform(0,6.28); star(m,(math.cos(a)*r,math.sin(a)*r,.12+q.uniform(0,.05)),q.uniform(.1,.2),q.uniform(0,6.28),K[int(q.integers(len(K)))]*q.uniform(.75,1.1),q.uniform(-.25,.25,2))
    return m
def great(seed,mat,h=9.5,cr=6.2,n=15,col=BARK):
    """an old tree whose boughs reach over the ground beneath: the framing tree of the concept sheets"""
    m=MB(seed);q=np.random.default_rng(seed); T=curve((0,0,-.4),(.9,-.5,h*.55),(-.9,.5,0),9); limb(m,T,.85,.42,col=col,seg=13)
    for k in range(8): a=k/8*math.tau+q.uniform(-.3,.3); L=q.uniform(1.6,2.6); limb(m,curve((math.cos(a)*L,math.sin(a)*L,-.35),(math.cos(a)*.3,math.sin(a)*.3,1.5),(0,0,-.35),5),.12,.42,col=col,seg=7)
    for k in range(n):
        a=k*2.39996+.4; f=.35+.65*math.sqrt((k+.5)/n); e=A([T[-1][0]+math.cos(a)*cr*f,T[-1][1]+math.sin(a)*cr*f,h*(.93-.27*f*f)+q.uniform(-.4,.4)]); s=T[5+k%4]; L=curve(s,e,(q.uniform(-.4,.4),q.uniform(-.4,.4),.9),7); limb(m,L,.26*(1.1-f*.45),.05,col=col,seg=7); br=cr*q.uniform(.23,.31); blob(m,e+(0,0,.1),br,mat,46,1.12,seed*17+k,.46,low=-.2); blob(m,L[4]+(0,0,.55),br*.72,mat,24,1.05,seed*19+k,.5,low=-.15)
    blob(m,T[-1]+(0,0,h*.36),cr*.33,mat,46,1.15,seed*23,.5); return m
def maple_great(): return great(311,'leaf_maple')
def cherry_great(): return great(312,'leaf_petal',h=9.,cr=6.)
def oak_great(): return great(313,'leaf_broad',h=11.,cr=6.6,n=17)
def flag(m,x0,x1,z0,z1,y,col,mat='cloth',emblem=GOLD,tail=.55,tear=0.,seed=1):
    q=np.random.default_rng(seed); nu,nv=7,15; P=[];C=[]
    for z in np.linspace(0,1,nv): P.append([(x0+(x1-x0)*u,y+.1*math.sin(z*4+u*2.4)*z,z1-(z1-z0)*z-(tail*(.5-abs(u-.5))*-2+tail if z==1 else 0)*(1 if z==1 else 0)-tear*q.uniform(0,1)*(z>.95)) for u in np.linspace(0,1,nu)]); C.append([np.append(col*(1.05-.35*z),z*.35) for u in range(nu)])
    m.grid(A(P),mat,A(C),two=True); w=abs(x1-x0)
    if emblem is not None:
        c=A([(x0+x1)/2,y-.05,z1-(z1-z0)*.34]);
        for k in range(5): a=k/5*math.tau+math.pi/2; m.lathe([(0,0),(w*.11,0),(w*.11,.012),(0,.012)],mat,np.append(emblem,.12),c+A([math.cos(a)*w*.17,0,math.sin(a)*w*.17]),seg=9,R=rotx(math.pi/2))
        m.lathe([(w*.36,0),(w*.33,.012),(w*.33,0)],mat,np.append(emblem,.12),c,seg=24,R=rotx(math.pi/2))
def banner_tall(col=RUST):
    m=MB(320); m.lathe([(0,0),(.45,0),(.45,.35),(.3,.45),(0,.45)],'stone',ASH*.8,seg=8); m.tube([(0,0,0),(0,0,7.4)],.1,'wood',DARK*1.1,seg=8); m.tube([(-.35,0,6.9),(1.95,0,6.9)],.07,'wood',DARK*1.1,seg=7); [m.lathe([(0,-.1),(.12,0),(0,.16)],'gold',GOLD,p,seg=8) for p in ((0,0,7.5),(1.98,0,6.9),(-.38,0,6.9))]; flag(m,.15,1.8,2.1,6.8,0,col,emblem=hexc('e8c8b0'),tail=.7,tear=.25); return m
def banner_moon(): 
    m=MB(321); m.tube([(0,0,-.1),(0,0,4.6)],.07,'wood',WOOD,seg=8); m.tube([(-.25,0,4.3),(1.15,0,4.3)],.05,'wood',WOOD,seg=7); [m.lathe([(0,-.08),(.09,0),(0,.14)],'gold',GOLD,p,seg=8) for p in ((0,0,4.68),(1.18,0,4.3),(-.28,0,4.3))]; flag(m,.1,1.05,1.3,4.22,0,hexc('4a2a96'),emblem=None,tail=.4); crescent(m,(.575,-.08,3.3),.26); return m
def grandstair():
    """seven metres of stone stair rising 3.2 m, with cheek walls and lamps' ledges"""
    m=MB(322);q=np.random.default_rng(4); n=16; run=7.; rise=3.2; W=4.6
    for k in range(n): y=-run/2+(k+.5)*run/n; z=(k+1)*rise/n; m.box((q.uniform(-.02,.02),y+.04,z-.35),(W,run/n+.1,.7),'stone',MOON*q.uniform(.9,1.06),bev=.035); 
    for s in (-1,1):
        for k in range(5): y=-run/2+(k+.5)*run/5; z=(k+.6)*rise/5; m.box((s*(W/2+.38),y,z-.35),(.72,run/5+.04,1.9),'stone',MOON*q.uniform(.78,.95),bev=.06); m.box((s*(W/2+.38),y,z+.68),(.88,run/5+.05,.2),'stone',MOON*1.05,bev=.04)
        for y,z in ((-run/2-.35,.5),(run/2+.3,rise+.5)): m.box((s*(W/2+.42),y,z),(1.05,1.05,1.6),'stone',MOON*.9,bev=.08); m.box((s*(W/2+.42),y,z+.88),(1.25,1.25,.2),'stone',MOON*1.05,bev=.05)
    return m
def retaining():
    """six metres of dressed terrace wall, 3 m high"""
    m=MB(323);q=np.random.default_rng(6)
    for j in range(5):
        x=-3.-(j%2)*.5
        while x<3: w=q.uniform(.7,1.3); a=max(x,-3); b=min(x+w,3); (b-a>.2) and m.box(((a+b)/2,.14*j+q.uniform(-.04,.04),.3+j*.6),(b-a-.03,.8,.58),'stone',MOON*q.uniform(.7,.98),bev=.06); x+=w
    m.box((0,.62,3.1),(6.05,1.1,.22),'stone',MOON*1.02,bev=.05); return m
def gate_roofed():
    """forest gate: two timber posts, tie beams, tiled roof and the straw rope"""
    m=MB(324)
    for s in (-1,1): m.beam((s*1.75,0,-.3),(s*1.75,0,3.7),.38,.38,'wood',WOOD*1.05,up=(0,1,0),bev=.03); m.box((s*1.75,0,.1),(.75,.75,.45),'stone',MOON*.85,bev=.07); m.beam((s*1.75,-.8,-.2),(s*1.75,-.12,2.2),.16,.16,'wood',WOOD); m.beam((s*1.75,.8,-.2),(s*1.75,.12,2.2),.16,.16,'wood',WOOD); m.beam((s*1.75,-.85,3.4),(s*1.75,.85,3.4),.2,.24,'wood',DARK*1.3)
    m.beam((-2.5,0,3.35),(2.5,0,3.35),.3,.34,'wood',WOOD); m.beam((-2.2,0,2.75),(2.2,0,2.75),.2,.22,'wood',WOOD); t=MB(4); roof(t,4.6,1.5,3.75,5.1,ovx=.5,ovy=.7,rows=6,cols=18,flare=.32,lift=.22,rise=.2); m.merge(t)
    m.tube([(-1.65,-.25,2.95),(-.8,-.32,2.58),(0,-.34,2.46),(.8,-.32,2.58),(1.65,-.25,2.95)],[.06,.11,.14,.11,.06],'thatch',STRAW*1.4)
    for x in (-1.05,-.35,.35,1.05):
        for i in range(3): m.box((x+.05*(i%2*2-1),-.33,2.3-i*.19-.1*abs(x)*-.6),(.15,.012,.2),'cloth',hexc('f4f0ff'),R=roty(.25*(i%2*2-1)),bev=.002)
    return m
def pavilion():
    """the purple-roofed gate at the head of the court, on its broad stair"""
    m=MB(325); W=7.2
    for k in range(9): m.box((0,-6.6+k*.42,.14+k*.28-.35),(5.4,.5,.7),'stone',ASH*(.92+.04*(k%3)),bev=.04)
    for s in (-1,1): m.box((s*3.15,-4.9,.75),(.8,4.2,2.2),'stone',ASH*.85,R=rotx(.0),bev=.08); m.box((s*3.15,-6.9,.9),(1.2,1.2,2.2),'stone',ASH*.92,bev=.1); m.box((s*3.15,-6.9,2.1),(1.4,1.4,.24),'stone',ASH*1.05,bev=.06)
    m.box((0,0,1.15),(W+2.4,6.,2.5),'stone',ASH*.88,bev=.1); m.box((0,0,2.46),(W+2.8,6.4,.24),'stone',ASH*1.04,bev=.06)
    for x in (-3.2,-1.25,1.25,3.2):
        for y in (-1.6,1.6): m.lathe([(0,2.5),(.42,2.5),(.42,2.7),(.26,2.8),(.25,6.),(.34,6.1),(0,6.1)],'lacquer',hexc('8a2430'),(x,y,0),seg=12)
    for y in (-1.6,1.6): m.beam((-3.9,y,5.9),(3.9,y,5.9),.3,.4,'wood',DARK*1.4); m.beam((-3.6,y,5.2),(3.6,y,5.2),.18,.22,'lacquer',hexc('8a2430'))
    for x in (-3.2,3.2): m.beam((x,-2.4,5.9),(x,2.4,5.9),.26,.34,'wood',DARK*1.4)
    t=MB(5); roof(t,7.6,4.2,6.25,8.9,ovx=.9,ovy=1.2,rows=10,p=1.8,flare=.6,lift=.4,rise=.4); m.merge(t); flag(m,-.75,.75,3.7,5.7,-1.75,RUST,emblem=hexc('e8c8b0'),tail=.4,tear=.2)
    for x in (-2.2,2.2): lantern_body(m,(x,-1.75,4.75),1.2)
    return m
def step_slab():
    m=MB(326);q=np.random.default_rng(3); m.rock((0,0,.02),(1.55,.62,.2),'stone',MOON*.98,seed=5,sub=4,cut=8,rough=.03); m.rock((1.75,.12,-.05),(.42,.38,.2),'rock',MOON*.8,seed=8,sub=3); m.rock((-1.7,-.1,-.06),(.36,.42,.2),'rock',MOON*.8,seed=9,sub=3); return m
def rope_rail():
    m=MB(327); C=LIGHT*.95
    for x in (-1.5,1.5): m.lathe([(0,-.3),(.13,-.3),(.125,.98),(.1,1.05),(0,1.06)],'wood',C,(x,0,0),seg=10,uv=.8); [m.tube([(x+math.cos(t)*.135,math.sin(t)*.135,.62+.045*i+t*.006) for t in np.linspace(0,math.tau,13)],.024,'thatch',STRAW*1.3,seg=5,caps=False) for i in range(4)]
    for z,b in ((.7,.03),(.34,-.03)): m.tube([(-1.62,-.03,z),(-.5,-.05,z+b),(.5,-.05,z-b),(1.62,-.03,z)],.07,'wood',C*.92,seg=8)
    return m
def boulder_moss():
    m=MB(328); m.rock((0,0,.75),(1.7,1.4,1.15),'rock',MOON*.8,seed=21,sub=4,cut=12); m.rock((1.45,.5,.3),(.8,.7,.6),'rock',MOON*.78,seed=22,sub=4,cut=8); m.rock((-1.2,-.7,.25),(.7,.55,.5),'rock',MOON*.75,seed=23,sub=3,cut=7); q=np.random.default_rng(2)
    for i in range(9): a=i*2.4; r=1.75+q.uniform(0,.5); m.card((math.cos(a)*r,math.sin(a)*r*.9,.22),.8,(math.cos(a),math.sin(a),.6),'leaf_broad',A([.8,.95,.85]),nn=(math.cos(a)*.4,math.sin(a)*.4,1),spin=q.uniform(-.4,.4),wind=.5)
    return m
def box_lantern():
    """squat timber lantern on a mossy plinth"""
    m=MB(329); m.box((0,0,.2),(.85,.85,.5),'stone',MOON*.85,bev=.09); m.box((0,0,.52),(.66,.66,.12),'wood',DARK*1.3,bev=.02); m.box((0,0,.9),(.46,.46,.66),'paper',PAPER,bev=.01); [m.beam((x,y,.55),(x,y,1.28),.07,.07,'wood',WOOD,up=(0,1,0)) for x in (-.26,.26) for y in (-.26,.26)]
    for z in (.75,1.05): [m.beam((-.26,s*.255,z),(.26,s*.255,z),.03,.03,'wood',WOOD) for s in (-1,1)]; [m.beam((s*.255,-.26,z),(s*.255,.26,z),.03,.03,'wood',WOOD) for s in (-1,1)]
    t=MB(6); roof4(t,.72,1.26,.36,.2,rows=3,k_=.32); m.merge(t); m.lathe([(0,1.6),(.09,1.62),(.05,1.74),(0,1.8)],'wood',DARK,seg=8); return m
def lotus():
    m=lilypads(); q=np.random.default_rng(4)
    for x,y,s in ((.2,.1,.34),(-.8,.5,.26),(.9,-.6,.3)):
        for k,(n,t,l) in enumerate(((8,.35,1.),(8,.75,.85),(5,1.15,.6))):
            for i in range(n): a=(i+.5*k)/n*math.tau; d=A([math.cos(a)*math.cos(t),math.sin(a)*math.cos(t),math.sin(t)]); u=A([-math.sin(a),math.cos(a),0]); p=A([x,y,.1]); L=s*l; nn=nrm(np.cross(u,d)); V=[p,p+d*L*.55+u*L*.24,p+d*L,p+d*L*.55-u*L*.24]; c=hexc('ff9ad0'); m.add(V,[nn]*4,[np.append(hexc('fff0f8'),.1),np.append(c,.1),np.append(hexc('f050a8'),.1),np.append(c,.1)],[(0,0)]*4,[(0,1,2),(0,2,3)],'petal')
        m.lathe([(0,0),(s*.16,.02),(s*.14,s*.25),(0,s*.27)],'petal',hexc('ffd860'),(x,y,.12),seg=8)
    return m
def court_stubs():
    m=MB(330); stub(m,-1.8,0,2.6,1.2,1); stub(m,1.5,.5,1.5,1.25,2,.05); rubble(m,((0,.8,.8),(.2,-.7,.6),(2.9,-.3,.7)),3); return m
def court_column():
    m=MB(331); stub(m,0,0,5.6,1.35,5); m.box((0,0,5.35),(1.9,1.8,.42),'stone',ASH*1.05,R=rotz(.1),bev=.09); rubble(m,((1.6,.6,.8),(-1.3,-1.1,.6)),8); return m
def noren_shop():
    """open-fronted tea house: counter, purple curtains, hanging lamps under a tiled eave"""
    m=MB(332); m.merge(_shell()); return m
def _shell():
    from env_buildings import body,deck
    m=MB(7); deck(m,6.8,5.,.45,rail=False); body(m,5.8,3.8,.45,2.7,'xxx','pp','pwp'); roof(m,5.8,3.8,3.15,5.7,ovx=.7,ovy=1.3,rows=9,p=1.7,flare=.4,lift=.28,rise=.28)
    m.box((0,-2.2,1.05),(5.4,.7,.14),'wood',LIGHT,bev=.02); m.box((0,-2.48,.72),(5.3,.08,.62),'wood',WOOD,bev=.02); m.box((0,-1.6,2.95),(5.8,.2,.3),'wood',WOOD,bev=.02)
    for i in range(5): flag(m,-2.6+i*1.06,-1.62+i*1.06,2.05,2.85,-2.02,hexc('4a2a96'),emblem=hexc('e8d8ff') if i%2 else None,tail=.0)
    for x in (-3.1,-1.,1.,3.1): lantern_body(m,(x,-2.75,2.7),.95)
    q=np.random.default_rng(1)
    for i in range(9): m.lathe([(0,0),(.09,.0),(.11,.12),(.07,.2),(0,.2)],'lacquer',hexc(('8a2430','3a2a6a','d8a040')[i%3]),(-2.3+i*.56,-2.2,1.12),seg=8)
    m.box((0,.2,1.7),(5.2,.12,2.),'paper',PAPER*.8,bev=.01); return m
SETS=dict(arena_moon=arena_moon,arena_sun=arena_sun,arena_iron=arena_iron,arena_ruin=arena_ruin,arcade=arcade,ring_gate=ring_gate,brazier=brazier,arena_floor=arena_floor,court_floor=court_floor,leaf_litter=leaf_litter,petal_litter=lambda:leaf_litter(120,3.,9,('ffb3dc','e88ac8','ffd0ea')),maple_great=maple_great,cherry_great=cherry_great,oak_great=oak_great,banner_tall=banner_tall,banner_moon=banner_moon,grandstair=grandstair,retaining=retaining,gate_roofed=gate_roofed,pavilion=pavilion,step_slab=step_slab,rope_rail=rope_rail,boulder_moss=boulder_moss,box_lantern=box_lantern,lotus=lotus,court_stubs=court_stubs,court_column=court_column,noren_shop=noren_shop)
if __name__=='__main__':
    names=sys.argv[sys.argv.index('--')+1:] or list(SETS); reset()
    for i,n in enumerate(names): m=SETS[n](); o=m.bake(dist=1.,rays=18,skip=LEAF).obj(n); export([o],'Env/'+n); print('EB',n,len(o.data.polygons)); o.location=((i%8)*18,(i//8)*22,0)
    if len(names)==len(SETS): save_blend('env_sets')
