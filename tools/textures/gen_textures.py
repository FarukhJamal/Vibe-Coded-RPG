"""Generates every hand-painted texture in the game (tileable, neutral-toned so
vertex colour / region palettes can tint them). Run: bash tools/run.sh textures"""
import numpy as np, os, math
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../EclipsedBloodlines/Assets/Art/Textures'); os.makedirs(OUT,exist_ok=True)
N=512

def fbm(n,base=4,octs=5,gain=.55,stretch=(1,1),seed=0):
    """tileable value-noise fbm in 0..1"""
    r=np.random.default_rng(seed); out=np.zeros((n,n)); a=1; tot=0
    for o in range(octs):
        fx=max(1,int(base*stretch[0]*2**o)); fy=max(1,int(base*stretch[1]*2**o))
        if fx>n or fy>n: break
        g=r.random((fy,fx)); ys=np.arange(n)*fy/n; xs=np.arange(n)*fx/n
        y0=ys.astype(int); x0=xs.astype(int); ty=ys-y0; tx=xs-x0
        ty=ty*ty*(3-2*ty); tx=tx*tx*(3-2*tx)
        a00=g[y0%fy][:,x0%fx]; a01=g[y0%fy][:,(x0+1)%fx]; a10=g[(y0+1)%fy][:,x0%fx]; a11=g[(y0+1)%fy][:,(x0+1)%fx]
        out+=((a00*(1-tx)+a01*tx)*(1-ty)[:,None]+(a10*(1-tx)+a11*tx)*ty[:,None])*a; tot+=a; a*=gain
    out/=tot; return (out-out.min())/(out.max()-out.min())

def strokes(img,count,lw,angle,jit=.4,alpha=.55,cj=.05,seed=0,length=None):
    """repaint an image with tapered brush strokes that sample its own colour"""
    n=img.shape[0]; r=np.random.default_rng(seed); S=2
    base=Image.fromarray((np.clip(img,0,1)*255).astype('uint8')).resize((n*S,n*S),Image.BICUBIC).convert('RGBA')
    for c in range(6):
        lay=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
        for i in range(max(1,count//6)):
            x,y=r.random(2)*n; col=img[int(y)%n,int(x)%n]+r.normal(0,cj)+r.normal(0,cj*.35,3)
            a=angle+r.normal(0,jit); L=(length or lw[1]*3)*r.uniform(.5,1.3); w=r.uniform(*lw)
            dx,dy=math.cos(a),math.sin(a); px,py=-dy,dx
            pts=[(-.5,0),(-.3,.42),(.1,.5),(.4,.3),(.5,0),(.35,-.35),(0,-.5),(-.35,-.36)]
            poly=[((x+dx*u*L+px*v*w),(y+dy*u*L+py*v*w)) for u,v in pts]
            f=tuple(int(max(0,min(1,q))*255) for q in col)+(int(alpha*255),)
            for ox in ((0,) if L<x<n-L else (0,n,-n)):
                for oy in ((0,) if L<y<n-L else (0,n,-n)):
                    d.polygon([((p+ox)*S,(q+oy)*S) for p,q in poly],fill=f)
        base=Image.alpha_composite(base,lay)
    return np.asarray(base.convert('RGB').resize((n,n),Image.LANCZOS)).astype(float)/255

def g3(g,lo,hi):
    lo=np.array(lo);hi=np.array(hi); return lo+(hi-lo)*g[...,None]
def norm(img,mean=.8):
    img=np.clip(img,0,1); return np.clip(img*(mean/img.mean()),0,1)
def save(name,img): Image.fromarray((np.clip(img,0,1)*255).astype('uint8')).save(f'{OUT}/{name}.png'); print('EB tex',name)
def worley(n,cells,seed=0,jit=.8):
    r=np.random.default_rng(seed); gy,gx=np.mgrid[0:cells,0:cells]
    P=np.stack([((gx+.5+(r.random((cells,cells))-.5)*jit)/cells).ravel(),((gy+.5+(r.random((cells,cells))-.5)*jit)/cells).ravel()],1); Y,X=np.mgrid[0:n,0:n]/n
    d1=np.full((n,n),9.);d2=d1.copy();idx=np.zeros((n,n),int)
    for i,(x,y) in enumerate(P):
        dx=np.abs(X-x);dx=np.minimum(dx,1-dx);dy=np.abs(Y-y);dy=np.minimum(dy,1-dy)
        d=np.hypot(dx,dy)*cells; m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); idx=np.where(m,i,idx); d1=np.where(m,d,d1)
    return d1,d2,idx

def wood():
    im=g3(fbm(N,3,6,.6,(5,.5),1)*.75+fbm(N,2,4,.5,(1,1),2)*.25,(.42,.36,.32),(1,.95,.88)); im=strokes(im,2600,(2,7),math.pi/2,.05,.5,.05,3,length=70)
    lines=np.abs(np.sin((fbm(N,2,4,.5,(3,.4),5)*9+np.arange(N)[None]/N*8)*math.pi)); im*=(1-.28*np.exp(-(lines/.09)**2))[...,None]; save('wood',norm(im,.78))
def plaster():
    im=g3(fbm(N,3,5,.5,(1,1),11),(.78,.74,.68),(1,.99,.96)); im=strokes(im,1500,(8,26),.6,1.2,.35,.03,4,length=60)
    st=np.clip(fbm(N,4,5,.6,(1,1),12)-.62,0,1)*1.6; im*=1-st[...,None]*np.array([.35,.42,.5]); save('plaster',norm(im,.88))
def stone():
    im=g3(fbm(N,4,6,.6,(1,1),21),(.5,.52,.56),(1,1,.97)); im=strokes(im,2600,(6,18),.5,.9,.45,.05,5,length=30)
    c=worley(N,5,22,1.); e=np.exp(-((c[1]-c[0])/.035)**2)*np.clip(fbm(N,3,3,.5,(1,1),9)*2-.7,0,1); im*=1-.4*e[...,None]; save('stone',norm(im,.76))
def tile():
    im=g3(fbm(N,4,5,.6,(1,1),31),(.62,.6,.68),(1,.98,1)); save('tile',norm(strokes(im,2200,(4,14),math.pi/2,.25,.4,.055,6,length=50),.82))
def bark():
    im=g3(fbm(N,3,6,.6,(6,.8),41),(.32,.3,.34),(1,.93,.86)); save('bark',norm(strokes(im,2400,(4,12),math.pi/2,.18,.5,.06,7,length=60),.72))
def thatch():
    im=g3(fbm(N,3,6,.65,(12,.7),51),(.4,.34,.26),(1,.95,.8)); save('thatch',norm(strokes(im,5200,(1.5,4),math.pi/2,.1,.6,.09,8,length=60),.74))
def rock():
    c=worley(N,6,61,1.); v=np.random.default_rng(6).random(36)[c[2]]*.5+fbm(N,4,5,.6,(1,1),62)*.5
    im=strokes(g3(v,(.45,.48,.55),(1,1,.95)),2400,(8,24),.9,.35,.5,.05,9,length=48); im*=1-.25*np.exp(-((c[1]-c[0])/.05)**2)[...,None]; save('rock',norm(im,.76))
def ground_grass():
    im=g3(fbm(N,4,5,.55,(1,1),71),(.6,.68,.6),(1,1,.86)); save('g_grass',norm(strokes(im,6000,(3,9),-math.pi/2,.7,.5,.06,10,length=22),.82))
def ground_dirt():
    im=strokes(g3(fbm(N,4,6,.6,(1,1),81),(.62,.56,.52),(1,.97,.92)),3600,(4,14),0,1.5,.45,.05,11,length=24)
    c=worley(N,22,82,1.); peb=(c[0]<.28)&(np.random.default_rng(3).random(484)[c[2]]>.72); save('g_dirt',norm(np.where(peb[...,None],im*1.12,im),.8))
def ground_cobble():
    c=worley(N,6,91,.75); edge=np.clip((c[1]-c[0]-.05)/.16,0,1); v=np.random.default_rng(5).random(36)[c[2]]
    im=g3(np.clip(v*.6+fbm(N,5,5,.6,(1,1),92)*.4,0,1),(.68,.7,.74),(1,1,.97)); im=strokes(im,2600,(6,20),.4,1.2,.4,.04,12,length=30)
    top=np.roll(edge,(-5,-3),(0,1)); im=im*(.42+.58*edge[...,None])+np.clip(edge-top,0,1)[...,None]*.25; save('g_cobble',np.concatenate([norm(im,.74),edge[...,None]],2))
def noise(): save('noise',np.stack([fbm(256,4,5,.55,(1,1),101),fbm(256,8,4,.5,(1,1),102),fbm(256,3,6,.6,(1,1),103)],2))
def clouds():
    n=1024; a=fbm(n,3,7,.55,(2,1),111); b=fbm(n,5,6,.5,(2,1),112); im=strokes(np.stack([a,b,a*b],2),2600,(10,40),0,.5,.35,.03,13,length=90); save('clouds',gaussian_filter(im,(1.2,1.2,0),mode='wrap'))

def leaf_card(name,shape,cols,count,size,seed,vein=True,spread=.42,n=512):
    """cluster of individually painted leaves with alpha; near-white so shaders tint it"""
    r=np.random.default_rng(seed); S=2; im=Image.new('RGBA',(n*S,n*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    order=sorted(((spread*math.sqrt(r.random()),r.random()*math.tau) for _ in range(count)),key=lambda t:-t[0])
    for k,(rad,a) in enumerate(order):
        ang=a+r.normal(0,.55); L=size*r.uniform(.75,1.2)
        x=.5+math.cos(a)*rad-math.cos(ang)*L*.55; y=.5+math.sin(a)*rad-math.sin(ang)*L*.55
        sh=min(1,max(.4,.55+.45*(k/count)+r.normal(0,.05))); c=np.array(cols[r.integers(len(cols))])*sh
        def P(u,v):
            dx,dy=math.cos(ang),math.sin(ang); return ((x+(dx*u-dy*v)*L)*n*S,(y+(dy*u+dx*v)*L)*n*S)
        q=lambda c:tuple(int(min(1,max(0,t))*255) for t in c)+(255,)
        up=[P(u,v) for u,v in shape]; lo=[P(u,-v) for u,v in reversed(shape)]
        d.polygon(up+lo,fill=q(c)); d.polygon(up+[P(shape[-1][0],0),P(shape[0][0],0)],fill=q(c*1.13+.03))
        if vein: d.line([P(shape[0][0],0),P(shape[-1][0]*.92,0)],fill=q(c*.78),width=2)
    a=np.asarray(im.resize((n,n),Image.LANCZOS)).astype(float)/255; al=a[...,3:]; col=a[...,:3]*al; bl=col.copy(); w=al.copy()
    for s in (2,6,18,50):  # bleed colour under transparent texels to stop dark halos on mips
        b=gaussian_filter(col,(s,s,0)); bw=gaussian_filter(al,(s,s,0)); bl=np.where(w<.02,b/np.maximum(bw,1e-4),bl); w=np.maximum(w,(bw>1e-3)*1.)
    rgb=np.where(al>.5,a[...,:3],np.clip(np.where(al>.02,col/np.maximum(al,1e-3),bl),0,1)); save(name,np.concatenate([rgb,al],2))
broad=[(0,0),(.2,.2),(.5,.28),(.8,.16),(1,0)]; slim=[(0,0),(.2,.07),(.5,.09),(.8,.05),(1.05,0)]
petal=[(0,0),(.25,.2),(.6,.36),(.9,.26),(.84,0)]; needle=[(0,.012),(.5,.022),(1,0)]
maple=[(0,0),(.1,.1),(.22,.42),(.36,.17),(.62,.5),(.6,.15),(1,0)]
def leaves():
    leaf_card('leaf_broad',broad,[(.95,1,.86),(.86,.98,.84),(1,1,.78),(.8,.94,.88)],260,.12,1)
    leaf_card('leaf_petal',petal,[(1,.93,.96),(1,.86,.92),(1,.98,.98),(.98,.8,.88)],300,.095,2,vein=False)
    leaf_card('leaf_bamboo',slim,[(.95,1,.8),(.85,1,.8),(1,1,.86)],95,.26,3,spread=.34)
    leaf_card('leaf_needle',needle,[(.85,1,.9),(.75,.95,.9),(.95,1,.86)],700,.2,4,vein=False,spread=.38)
    leaf_card('leaf_maple',maple,[(1,.95,.86),(1,.88,.8),(.96,1,.85)],150,.15,5)
def grass():
    n=512;S=2;r=np.random.default_rng(9); im=Image.new('RGBA',(n*S,n*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i in range(46):
        x0=r.uniform(.1,.9); h=r.uniform(.45,.98)*(1-abs(x0-.5)*.5); b=r.normal(0,.13); w=r.uniform(.012,.024); sh=.72+.28*i/46; L=[];R=[]
        for k in range(11):
            t=k/10; x=x0+b*t*t; y=1-h*t; ww=w*(1-t)**.75; L.append(((x-ww)*n*S,y*n*S)); R.append(((x+ww)*n*S,y*n*S))
        c=np.array([.93,1,.86])*sh*r.uniform(.92,1.05); q=lambda c:tuple(int(min(1,t)*255) for t in c)+(255,)
        d.polygon(L+R[::-1],fill=q(c)); d.line(L,fill=q(c*1.1),width=3)
    a=np.asarray(im.resize((n,n),Image.LANCZOS)).copy(); a[a[...,3]<8,:3]=(200,215,185); Image.fromarray(a).save(f'{OUT}/grass.png'); print('EB tex grass')
if __name__=='__main__':
    for f in (wood,plaster,stone,tile,bark,thatch,rock,ground_grass,ground_dirt,ground_cobble,noise,clouds,leaves,grass): f()
