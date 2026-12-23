"""Banner cloth (crescent, twelve marks) and the application icon. Run from the repository root."""
from PIL import Image, ImageDraw
import numpy as np
A='EclipsedBloodlines/Assets/Art/'
def banner():
    W,H=512,1024; y,x=np.mgrid[0:H,0:W].astype(float); b=np.full((H,W),.56)+.02*np.sin(x*1.4)+.02*np.sin(y*1.4)
    im=Image.new('L',(W*2,H*2),0); d=ImageDraw.Draw(im); R=lambda *a: d.rectangle([v*2 for v in a],fill=255)
    R(36,0,46,H); R(466,0,476,H); R(36,64,476,74); cx,cy,r=256,330,128
    d.ellipse([2*(cx-r),2*(cy-r),2*(cx+r),2*(cy+r)],fill=255); d.ellipse([2*(cx-r*.62),2*(cy-r*1.08),2*(cx+r*1.18),2*(cy+r*.72)],fill=0)
    for k in range(12):
        a=k/12*6.283; X=cx+np.cos(a)*176; Y=cy+np.sin(a)*176; d.ellipse([2*(X-9),2*(Y-9),2*(X+9),2*(Y+9)],fill=255)
    for k in range(3):
        q=620+k*74; d.polygon([(512,2*q),(580,2*(q+30)),(512,2*(q+60)),(444,2*(q+30))],fill=255)
    e=np.asarray(im.resize((W,H),Image.LANCZOS))/255.; b=b*(1-e)+.99*e; al=(y<H-26-14*np.sin(x/38)-10*np.sin(x/13+1))*1.
    Image.fromarray((np.clip(np.dstack([b,b*(1-.02*e),b*(1-.10*e),al]),0,1)*255).astype('uint8')).save(A+'Textures/banner.png')
def icon():
    n=512; y,x=np.mgrid[0:n,0:n]; dx=(x-n/2)/(n/2); dy=(y-n/2)/(n/2); r=np.hypot(dx,dy); a=np.arctan2(dy,dx)
    rays=.5+.5*np.sin(a*14+np.sin(a*5)*1.3); g=np.clip(1-(r-.5)/(.42+.1*rays),0,1)**1.7*(r>.5); c=np.zeros((n,n,4)); k=np.clip(g,0,1)[...,None]
    c[...,:3]=np.array([1,.80,.42])*(1-k)+np.array([1,.96,.82])*k; c[...,3]=g; disc=np.clip((.52-r)*60,0,1)
    cres=np.clip((.36-r)*60,0,1)*np.clip((np.hypot(dx-.13,dy+.10)-.30)*60,0,1); col=np.array([.13,.09,.26])*(1-cres[...,None])+np.array([.80,.72,1.])*cres[...,None]
    c[...,:3]=c[...,:3]*(1-disc[...,None])+col*disc[...,None]; c[...,3]=np.maximum(c[...,3],disc)
    Image.fromarray((np.clip(c,0,1)*255).astype('uint8')).resize((256,256),Image.LANCZOS).save(A+'icon.png')
banner(); icon(); print('EB banner and icon written')
