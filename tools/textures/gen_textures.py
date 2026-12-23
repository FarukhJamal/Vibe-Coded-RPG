"""Generates every hand-painted texture in the game (tileable, neutral-toned so
vertex colour / region palettes can tint them). Run: python3 gen_textures.py"""
import numpy as np, os, math
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
OUT=os.path.join(os.path.dirname(__file__),'../../EclipsedBloodlines/Assets/Art/Textures'); os.makedirs(OUT,exist_ok=True)
R=np.random.default_rng(7)

def fbm(n,base=4,octs=5,gain=.55,stretch=(1,1),seed=0):
    """tileable value-noise fbm in 0..1"""
    r=np.random.default_rng(seed); out=np.zeros((n,n)); a=1; tot=0
    for o in range(octs):
        fx=max(1,int(base*stretch[0]*2**o)); fy=max(1,int(base*stretch[1]*2**o))
        if fx>n or fy>n: break
        g=r.random((fy,fx))
        ys=np.arange(n)*fy/n; xs=np.arange(n)*fx/n
        y0=ys.astype(int); x0=xs.astype(int); ty=ys-y0; tx=xs-x0
        ty=ty*ty*(3-2*ty); tx=tx*tx*(3-2*tx)
        a00=g[y0%fy][:,x0%fx]; a01=g[y0%fy][:,(x0+1)%fx]; a10=g[(y0+1)%fy][:,x0%fx]; a11=g[(y0+1)%fy][:,(x0+1)%fx]
        v=(a00*(1-tx)+a01*tx)*(1-ty)[:,None]+(a10*(1-tx)+a11*tx)*ty[:,None]
        out+=v*a; tot+=a; a*=gain
    out/=tot; return (out-out.min())/(out.max()-out.min())

def strokes(img,count,lw,angle,jit=.4,alpha=.55,cj=.05,seed=0,flow=None,length=None):
    """repaint an image with tapered brush strokes that sample its own colour"""
    n=img.shape[0]; r=np.random.default_rng(seed); S=2
    base=Image.fromarray((np.clip(img,0,1)*255).astype('uint8')).resize((n*S,n*S),Image.BICUBIC).convert('RGBA')
    chunk=max(1,count//6)
    for c in range(6):
        lay=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(lay)
        for i in range(chunk):
            x,y=r.random(2)*n; col=img[int(y)%n,int(x)%n]+r.normal(0,cj)+r.normal(0,cj*.35,3)
            a=angle+(flow[int(y)%n,int(x)%n] if flow is not None else 0)+r.normal(0,jit)
            L=(length or lw[1]*3)*r.uniform(.5,1.3); w=r.uniform(*lw)
            dx,dy=math.cos(a),math.sin(a); px,py=-dy,dx
            pts=[(-.5,0),(-.3,.42),(.1,.5),(.4,.3),(.5,0),(.35,-.35),(0,-.5),(-.35,-.36)]
            poly=[((x+dx*u*L+px*v*w),(y+dy*u*L+py*v*w)) for u,v in pts]
            f=tuple(int(max(0,min(1,q))*255) for q in col)+(int(alpha*255),)
            m=L
            for ox in ((0,) if m<x<n-m else (0,n,-n)):
                for oy in ((0,) if m<y<n-m else (0,n,-n)):
                    d.polygon([((p+ox)*S,(q+oy)*S) for p,q in poly],fill=f)
        base=Image.alpha_composite(base,lay)
    return np.asarray(base.convert('RGB').resize((n,n),Image.LANCZOS)).astype(float)/255

def g3(g,lo,hi):
    lo=np.array(lo);hi=np.array(hi); return lo+(hi-lo)*g[...,None]
def norm(img,mean=.8):
    img=np.clip(img,0,1); return np.clip(img*(mean/img.mean()),0,1)
def save(name,img,q=88):
    a=(np.clip(img,0,1)*255).astype('uint8'); Image.fromarray(a).save(f'{OUT}/{name}.png'); print(name,a.shape)
def worley(n,cells,seed=0,jit=.8,rows=None):
    r=np.random.default_rng(seed); rows=rows or cells
    gy,gx=np.mgrid[0:rows,0:cells]; px=(gx+.5+(r.random((rows,cells))-.5)*jit)/cells; py=(gy+.5+(r.random((rows,cells))-.5)*jit)/rows
    P=np.stack([px.ravel(),py.ravel()],1); Y,X=np.mgrid[0:n,0:n]/n
    d1=np.full((n,n),9.);d2=d1.copy();idx=np.zeros((n,n),int)
    for i,(x,y) in enumerate(P):
        dx=np.abs(X-x);dx=np.minimum(dx,1-dx);dy=np.abs(Y-y);dy=np.minimum(dy,1-dy)
        d=np.sqrt((dx*cells)**2+(dy*rows)**2); m=d<d1; d2=np.where(m,d1,np.minimum(d2,d)); idx=np.where(m,i,idx); d1=np.where(m,d,d1)
    return d1,d2,idx

N=512
def wood():
    g=fbm(N,3,6,.6,(5,.5),1); g2=fbm(N,2,4,.5,(1,1),2)
    im=g3(g*.75+g2*.25,(.42,.36,.32),(1,.95,.88)); im=strokes(im,2600,(2,7),math.pi/2,.05,.5,.05,3,length=70)
    # painted dark grain lines + light edges
    lines=np.abs(np.sin((fbm(N,2,4,.5,(3,.4),5)*9+np.arange(N)[None]/N*8)*math.pi)); im*= (1-.28*np.exp(-(lines/.09)**2))[...,None]
    save('wood',norm(im,.78))
def plaster():
    g=fbm(N,3,5,.5,(1,1),11); im=g3(g,(.78,.74,.68),(1,.99,.96)); im=strokes(im,1500,(8,26),.6,1.2,.35,.03,4,length=60)
    st=np.clip(fbm(N,4,5,.6,(1,1),12)-.62,0,1)*1.6; im*=1-st[...,None]*np.array([.35,.42,.5]); save('plaster',norm(im,.88))
def stone(name='stone',seed=21,m=.76):
    g=fbm(N,4,6,.6,(1,1),seed); im=g3(g,(.5,.52,.56),(1,1,.97)); im=strokes(im,2600,(6,18),.5,.9,.45,.05,5,length=30)
    c=worley(N,5,seed+1,1.); e=np.exp(-((c[1]-c[0])/.035)**2)*np.clip(fbm(N,3,3,.5,(1,1),9)*2-.7,0,1); im*=1-.4*e[...,None]; save(name,norm(im,m))
def tile():
    g=fbm(N,4,5,.6,(1,1),31); im=g3(g,(.62,.6,.68),(1,.98,1)); im=strokes(im,2200,(4,14),math.pi/2,.25,.4,.055,6,length=50); save('tile',norm(im,.82))
def bark():
    g=fbm(N,3,6,.6,(6,.8),41); im=g3(g,(.32,.3,.34),(1,.93,.86)); im=strokes(im,2400,(4,12),math.pi/2,.18,.5,.06,7,length=60); save('bark',norm(im,.72))
def thatch():
    g=fbm(N,3,6,.65,(12,.7),51); im=g3(g,(.4,.34,.26),(1,.95,.8)); im=strokes(im,5200,(1.5,4),math.pi/2,.1,.6,.09,8,length=60); save('thatch',norm(im,.74))
def rock():
    # broad planes painted like gouache cliffs
    c=worley(N,6,61,1.); r=np.random.default_rng(6); v=r.random(36)[c[2]]*.5+fbm(N,4,5,.6,(1,1),62)*.5
    im=g3(v,(.45,.48,.55),(1,1,.95)); im=strokes(im,2400,(8,24),.9,.35,.5,.05,9,length=48); im*=1-.25*np.exp(-((c[1]-c[0])/.05)**2)[...,None]; save('rock',norm(im,.76))
def ground_grass():
    g=fbm(N,4,5,.55,(1,1),71); im=g3(g,(.6,.68,.6),(1,1,.86)); im=strokes(im,6000,(3,9),-math.pi/2,.7,.5,.06,10,length=22); save('g_grass',norm(im,.82))
def ground_dirt():
    g=fbm(N,4,6,.6,(1,1),81); im=g3(g,(.62,.56,.52),(1,.97,.92)); im=strokes(im,3600,(4,14),0,1.5,.45,.05,11,length=24)
    c=worley(N,22,82,1.); peb=(c[0]<.28)&(np.random.default_rng(3).random(484)[c[2]]>.72); im=np.where(peb[...,None],im*1.25,im); save('g_dirt',norm(im,.8))
def ground_cobble():
    c=worley(N,6,91,.75); e=c[1]-c[0]; edge=np.clip((e-.05)/.16,0,1); r=np.random.default_rng(5); v=r.random(36)[c[2]]
    im=g3(np.clip(v*.6+fbm(N,5,5,.6,(1,1),92)*.4,0,1),(.68,.7,.74),(1,1,.97)); im=strokes(im,2600,(6,20),.4,1.2,.4,.04,12,length=30)
    top=np.roll(edge,(-5,-3),(0,1)); im=im*(.42+.58*edge[...,None])+np.clip(edge-top,0,1)[...,None]*.25
    a=np.concatenate([norm(im,.74),edge[...,None]],2); save('g_cobble',a)
def noise():
    a=np.stack([fbm(256,4,5,.55,(1,1),101),fbm(256,8,4,.5,(1,1),102),fbm(256,3,6,.6,(1,1),103)],2); save('noise',a,95)
def clouds():
    n=1024; a=fbm(n,3,7,.55,(2,1),111); b=fbm(n,5,6,.5,(2,1),112); im=np.stack([a,b,a*b],2); im=strokes(im,2600,(10,40),0,.5,.35,.03,13,length=90); im=gaussian_filter(im,(1.2,1.2,0),mode='wrap'); save('clouds',im,85)

def leaf_card(name,shape,cols,count,size,seed,vein=True,spread=.42,n=512):
    """cluster of individually painted leaves with alpha; colour stays near-white so shaders tint it"""
    r=np.random.default_rng(seed); S=2; im=Image.new('RGBA',(n*S,n*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    order=[]
    for i in range(count):
        a=r.random()*math.tau; rad=spread*math.sqrt(r.random()); order.append((rad,a))
    order.sort(key=lambda t:-t[0])
    for k,(rad,a) in enumerate(order):
        x=.5+math.cos(a)*rad; y=.5+math.sin(a)*rad; ang=a+r.normal(0,.55); L=size*r.uniform(.75,1.2)
        sh=.55+.45*(k/count)+r.normal(0,.05); sh=min(1,max(.4,sh)); c=np.array(cols[r.integers(len(cols))])*sh
        def P(u,v):
            dx,dy=math.cos(ang),math.sin(ang); return ((x+(dx*u-dy*v)*L)*n*S,(y+(dy*u+dx*v)*L)*n*S)
        up=[P(u,v) for u,v in shape]; lo=[P(u,-v) for u,v in reversed(shape)]
        d.polygon(up+lo,fill=tuple(int(min(1,max(0,q))*255) for q in c)+(255,))
        d.polygon(up+[P(shape[-1][0],0),P(shape[0][0],0)],fill=tuple(int(min(1,max(0,q*1.13+.03))*255) for q in c)+(255,))
        if vein: d.line([P(shape[0][0],0),P(shape[-1][0]*.92,0)],fill=tuple(int(max(0,q*.78)*255) for q in c)+(255,),width=2)
    im=im.resize((n,n),Image.LANCZOS); a=np.asarray(im).astype(float)/255
    # bleed colour under transparent texels to stop dark halos on mips
    al=a[...,3:]; col=a[...,:3]*al; bl=col.copy(); w=al.copy()
    for s in (2,6,18,50):
        b=gaussian_filter(col,(s,s,0)); bw=gaussian_filter(al,(s,s,0)); bl=np.where(w<.02,b/np.maximum(bw,1e-4),bl); w=np.maximum(w,(bw>1e-3)*1.)
    rgb=np.where(al>.5,a[...,:3],np.clip(np.where(al>.02,col/np.maximum(al,1e-3),bl),0,1))
    out=np.concatenate([rgb,al],2); Image.fromarray((np.clip(out,0,1)*255).astype('uint8')).save(f'{OUT}/{name}.png'); print(name)
broad=[(0,0),(.2,.2),(.5,.28),(.8,.16),(1,0)]; slim=[(0,0),(.2,.07),(.5,.09),(.8,.05),(1.05,0)]
petal=[(0,0),(.25,.2),(.6,.36),(.9,.26),(.84,0)]; needle=[(0,.012),(.5,.022),(1,0)]
maple=[(0,0),(.1,.1),(.22,.42),(.36,.17),(.62,.5),(.6,.15),(1,0)]
def leaves():
    leaf_card('leaf_broad',broad,[(.95,1,.86),(.86,.98,.84),(1,1,.78),(.8,.94,.88)],210,.115,1)
    leaf_card('leaf_petal',petal,[(1,.93,.96),(1,.86,.92),(1,.98,.98),(.98,.8,.88)],230,.09,2,vein=False)
    leaf_card('leaf_bamboo',slim,[(.95,1,.8),(.85,1,.8),(1,1,.86)],85,.26,3,spread=.3)
    leaf_card('leaf_needle',needle,[(.85,1,.9),(.75,.95,.9),(.95,1,.86)],620,.2,4,vein=False,spread=.36)
    leaf_card('leaf_maple',maple,[(1,.95,.86),(1,.88,.8),(.96,1,.85)],110,.15,5)
def grass_cards():
    n=512;S=2;r=np.random.default_rng(9)
    im=Image.new('RGBA',(n*S,n*S),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i in range(46):
        x0=r.uniform(.1,.9); h=r.uniform(.45,.98)*(1-abs(x0-.5)*.5); b=r.normal(0,.13); w=r.uniform(.012,.024); sh=.72+.28*i/46
        L=[];Rr=[]
        for k in range(11):
            t=k/10; x=x0+b*t*t; y=1-h*t; ww=w*(1-t)**.75; L.append(((x-ww)*n*S,y*n*S)); Rr.append(((x+ww)*n*S,y*n*S))
        c=np.array([.93,1,.86])*sh*r.uniform(.92,1.05)
        d.polygon(L+Rr[::-1],fill=tuple(int(min(1,q)*255) for q in c)+(255,))
        d.line(L,fill=tuple(int(min(1,q*1.1)*255) for q in c)+(255,),width=3)
    a=np.asarray(im.resize((n,n),Image.LANCZOS)).copy(); m=a[...,3]<8; a[m,:3]=(200,215,185); Image.fromarray(a).save(f'{OUT}/grass.png')
if __name__=='__main__':
    for f in (wood,plaster,stone,tile,bark,thatch,rock,ground_grass,ground_dirt,ground_cobble,noise,clouds,leaves,grass_cards): f()
