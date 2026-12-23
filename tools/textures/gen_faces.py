"""Painted face atlas (R ink, G iris brightness, B sclera/highlight, A blush<.5 / mouth>.5) and race marking atlas."""
import math,os,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../EclipsedBloodlines/Assets/Art/Textures'); S=3; N=512*S
def bez(p,n=40):
    p=np.array(p,float); t=np.linspace(0,1,n)[:,None]; m=len(p)-1; return sum(math.comb(m,i)*(1-t)**(m-i)*t**i*p[i] for i in range(m+1))
def stroke(d,pts,w,fill=255):
    """variable width brush stroke; w = list of widths"""
    pts=np.asarray(pts); n=len(pts); W=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(w)),w); 
    q=max(6*n,240)
    for k in range(q): i=k/q*(n-1); a=int(i); f=i-a; p=pts[a]*(1-f)+pts[min(n-1,a+1)]*f; r=(W[a]*(1-f)+W[min(n-1,a+1)]*f)/2; d.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=fill)
ST=[ # w,h,tilt,cut(top lid),iris,lash,brow w,brow tilt,brow y,mouth,lower lash
 dict(w=96,h=74,tilt=-3,cut=.0,ir=31,la=11,bw=8,bt=-2,by=-64,m='smile',ll=1),   #0 gentle
 dict(w=98,h=56,tilt=9,cut=.10,ir=27,la=11,bw=10,bt=9,by=-52,m='line',ll=.6),    #1 keen
 dict(w=94,h=88,tilt=0,cut=.0,ir=36,la=11,bw=7,bt=-5,by=-72,m='open',ll=1),      #2 bright
 dict(w=98,h=50,tilt=13,cut=.16,ir=22,la=13,bw=14,bt=17,by=-44,m='frown',ll=.5), #3 fierce
 dict(w=98,h=62,tilt=-4,cut=.30,ir=30,la=12,bw=7,bt=-6,by=-62,m='line',ll=1),    #4 drowsy
 dict(w=106,h=66,tilt=11,cut=.04,ir=29,la=14,bw=6,bt=7,by=-62,m='smirk',ll=1.6), #5 elegant
 dict(w=84,h=40,tilt=4,cut=.12,ir=19,la=9,bw=15,bt=6,by=-42,m='stern',ll=.3),    #6 weathered
 dict(w=100,h=66,tilt=15,cut=.02,ir=20,la=12,bw=12,bt=15,by=-54,m='fang',ll=.7)] #7 wild
def cell(st,closed):
    ch=[Image.new('L',(N,N),0) for _ in range(4)]; D=[ImageDraw.Draw(c) for c in ch]; k=S
    e=1.24; st={**st,'ir':st['ir']*e,'by':st['by']*1.14-2,'bw':st['bw']*1.1}
    for sg in (1,-1):
        cx,cy=(256+sg*97)*k,234*k; w,h=st['w']*k*1.16,st['h']*k*e; T=lambda p:np.stack([cx+sg*np.asarray(p)[:,0],cy+np.asarray(p)[:,1]],1); ty=-st['tilt']*k
        inn,out=(-w*.47,h*.12),(w*.5,ty*1.1+h*.02); top=bez([inn,(-w*.36,-h*.72),(w*.22,-h*.78+ty*.4),out]); 
        if st['cut']: top[:,1]=np.maximum(top[:,1],-h*(.52-st['cut'])+ (top[:,0]/w)*ty*.8)
        bot=bez([inn,(-w*.3,h*.52),(w*.3,h*.56+ty*.3),out])
        if closed:
            low=bez([(-w*.46,h*.16),(-w*.2,h*.46),(w*.25,h*.44+ty*.3),(w*.52,h*.06+ty)]); stroke(D[0],T(low),[st['la']*k*.4,st['la']*k*.95,st['la']*k,st['la']*k*.3]); [stroke(D[0],T([(w*(.3+.1*i),h*.33+ty*.5),(w*(.36+.12*i),h*(.5-.06*i)+ty*.6)]),[4*k,1*k]) for i in range(2)]
        else:
            E=Image.new('L',(N,N),0); ImageDraw.Draw(E).polygon([tuple(p) for p in np.vstack([T(top),T(bot)[::-1]])],fill=255); wh=Image.new('L',(N,N),235); ImageDraw.Draw(wh).rectangle([0,0,N,int(cy-h*.2)],fill=170); wh=wh.filter(ImageFilter.GaussianBlur(h*.09)); ch[2].paste(ImageChops.multiply(wh,E),(0,0),E)
            ir=st['ir']*k; ix,iy=cx-sg*w*.02,cy-h*.06; ell=[ix-ir*.86,iy-ir*1.12,ix+ir*.86,iy+ir*1.12]; M=Image.new('L',(N,N),0); ImageDraw.Draw(M).ellipse(ell,fill=255); M=ImageChops.multiply(M,E); g=np.zeros((N,N),np.float32); yy=(np.arange(N)-iy)/(ir*1.12); g[:]=np.clip(105+75*(yy[:,None]*.9+.35),70,215); xx=(np.arange(N)-ix)/(ir*.86); rad=np.sqrt(xx[None]**2+yy[:,None]**2); g+=42*np.exp(-((rad-.72)/.13)**2)*(yy[:,None]>-.1); G=Image.fromarray(np.clip(g,0,235).astype(np.uint8)); ch[1].paste(G,(0,0),M); ch[2].paste(0,(0,0),M)
            I=Image.new('L',(N,N),0); d=ImageDraw.Draw(I); d.ellipse(ell,outline=190,width=int(3.2*k)); d.ellipse([ix-ir*.36,iy-ir*.5,ix+ir*.36,iy+ir*.42],fill=225); d.pieslice([ix-ir*.9,iy-ir*1.2,ix+ir*.9,iy+ir*.5],200,340,fill=120); I=ImageChops.multiply(I.filter(ImageFilter.GaussianBlur(1.6*k)),E); ch[0].paste(ImageChops.lighter(ch[0],I))
            for (dx,dy,r) in ((-.36,-.5,.30),(.38,.48,.15)): b=[ix+dx*ir-r*ir,iy+dy*ir-r*ir*1.1,ix+dx*ir+r*ir,iy+dy*ir+r*ir*1.1]; m=Image.new('L',(N,N),0); ImageDraw.Draw(m).ellipse(b,fill=255); m=ImageChops.multiply(m,E); ch[1].paste(255,(0,0),m); ch[2].paste(255,(0,0),m); ch[0].paste(0,(0,0),m)
            la=st['la']*k; stroke(D[0],T(top),[la*.35,la*.85,la*1.05,la*1.05,la*.8]); stroke(D[0],T(bez([out,(w*.58,ty*1.2-h*.02),(w*.66,ty*1.5-h*.14)])),[la*.8,la*.45,la*.1])
            for i in range(int(2*st['ll']+.4)): q=out; stroke(D[0],T(bez([(w*(.40+.07*i),ty-h*(.18-.1*i)),(w*(.54+.05*i),ty*1.2-h*(.28-.12*i)),(w*(.62+.05*i),ty*1.3-h*(.46-.16*i))])),[la*.5,la*.3,la*.08])
            stroke(D[0],T(bot[22:]),[.5*k,2.4*k,3.6*k]); cr=top[6:-3].copy(); cr[:,1]-=h*.17; stroke(D[0],T(cr),[.5*k,2.2*k,2.2*k,.6*k],150)
        by=st['by']*k; bt=st['bt']*k; bw=st['bw']*k; stroke(D[0],T(bez([(-w*.46,by+bt*1.0+3*k),(-w*.1,by-bt*.3-7*k),(w*.3,by-bt*.9-6*k),(w*.62,by-bt*.7+9*k)])),[bw*.75,bw,bw*.85,bw*.18],235)
        bl=Image.new('L',(N,N),0); ImageDraw.Draw(bl).ellipse([cx+sg*14*k-42*k,cy+50*k-17*k,cx+sg*14*k+42*k,cy+50*k+17*k],fill=112); bl=bl.filter(ImageFilter.GaussianBlur(13*k)); ch[3].paste(ImageChops.lighter(ch[3],bl))
    mx,my=256*k,388*k; m=st['m']; w=30*k; d0=ImageDraw.Draw(ch[0]); d3=ImageDraw.Draw(ch[3])
    if m=='smile': stroke(d0,bez([(mx-w,my-5*k),(mx-w*.4,my+7*k),(mx+w*.4,my+7*k),(mx+w,my-5*k)]),[1.5*k,3.6*k,3.6*k,1.5*k],210)
    if m=='line': stroke(d0,bez([(mx-w*.8,my),(mx,my+2*k),(mx+w*.8,my)]),[1.5*k,3.8*k,1.5*k],210)
    if m=='open': P=np.vstack([bez([(mx-w*.8,my-6*k),(mx,my-1*k),(mx+w*.8,my-6*k)]),bez([(mx+w*.8,my-6*k),(mx+w*.5,my+20*k),(mx-w*.5,my+20*k),(mx-w*.8,my-6*k)])]); d3.polygon([tuple(p) for p in P],fill=255); stroke(d0,P[:40],[2*k,3.6*k,2*k],220); stroke(d0,P[40:],[1*k,2.4*k,1*k],200)
    if m=='frown': stroke(d0,bez([(mx-w,my+6*k),(mx-w*.3,my-6*k),(mx+w*.3,my-6*k),(mx+w,my+6*k)]),[2*k,4.6*k,4.6*k,2*k],225)
    if m=='smirk': stroke(d0,bez([(mx-w*.8,my+3*k),(mx,my+6*k),(mx+w,my-9*k)]),[1.5*k,4*k,1.8*k],215); d3.ellipse([mx-w*.5,my+3*k,mx+w*.6,my+15*k],fill=150)
    if m=='stern': stroke(d0,bez([(mx-w*1.1,my+5*k),(mx,my-3*k),(mx+w*1.1,my+5*k)]),[2.5*k,4.4*k,2.5*k],220); [stroke(d0,bez([((256+s*40)*k,330*k),((256+s*60)*k,356*k),((256+s*62)*k,386*k)]),[1*k,3*k,1*k],95) for s in (1,-1)]
    if m=='fang': P=np.vstack([bez([(mx-w*1.1,my-9*k),(mx,my+4*k),(mx+w*1.1,my-9*k)]),bez([(mx+w*1.1,my-9*k),(mx+w*.5,my+17*k),(mx-w*.5,my+17*k),(mx-w*1.1,my-9*k)])]); d3.polygon([tuple(p) for p in P],fill=255); stroke(d0,P[:40],[2*k,4*k,2*k],230); [(ImageDraw.Draw(ch[2]).polygon([(mx+s*w*.62-5*k,my-3*k),(mx+s*w*.62+5*k,my-3*k),(mx+s*w*.6,my+9*k)],fill=255),d3.polygon([(mx+s*w*.62-5*k,my-3*k),(mx+s*w*.62+5*k,my-3*k),(mx+s*w*.6,my+9*k)],fill=0)) for s in (1,-1)]
    return Image.merge('RGBA',[c.resize((512,512),Image.LANCZOS) for c in ch])
at=Image.new('RGBA',(4096,1024))
for i,st in enumerate(ST):
    for j in (0,1): at.paste(cell(st,j==1),(i*512,j*512))
at.save(os.path.join(OUT,'faces.png'))
def mark(k_):
    im=Image.new('L',(N,N),0); d=ImageDraw.Draw(im); k=S
    for s in (1,-1):
        X=lambda P:np.stack([(256+s*np.array(P,float)[:,0])*k,np.array(P,float)[:,1]*k],1)
        if k_==0: [stroke(d,X(bez([(120,300+i*24),(160,298+i*27),(205,288+i*32)])),[9*k,7*k,1*k]) for i in range(3)]; stroke(d,X(bez([(60,168),(100,140),(150,150)])),[2*k,9*k,2*k])
        if k_==1: [d.polygon([tuple(p) for p in X(P)],fill=255) for P in ([(60,280),(112,280),(96,350)],[(126,278),(168,268),(166,328)])]; stroke(d,X(bez([(0,120),(26,150),(30,190)])),[14*k,12*k,2*k])
        if k_==2: stroke(d,X(bez([(96,272),(104,330),(84,400)])),[11*k,7*k,1*k]); stroke(d,X(bez([(130,268),(150,310),(142,360)])),[8*k,5*k,1*k]); stroke(d,X(bez([(20,170),(12,120),(40,80)])),[2*k,8*k,2*k])
        if k_==3:
            for i in range(5):
                for j in range(4-abs(i-2)): c=X([(150+j*22+(i%2)*11,250+i*24)])[0]; d.polygon([(c[0],c[1]-13*k),(c[0]+10*k,c[1]),(c[0],c[1]+13*k),(c[0]-10*k,c[1])],fill=235-30*j)
            for j in range(3): c=X([(60+j*30,140-j*8)])[0]; d.polygon([(c[0],c[1]-12*k),(c[0]+10*k,c[1]),(c[0],c[1]+12*k),(c[0]-10*k,c[1])],fill=220)
        if k_==4: d.polygon([(256*k,92*k),(268*k,124*k),(256*k,156*k),(244*k,124*k)],fill=255); stroke(d,X(bez([(26,128),(70,112),(120,130)])),[7*k,5*k,1*k]); c=X([(100,296)])[0]; d.ellipse([c[0]-6*k,c[1]-6*k,c[0]+6*k,c[1]+6*k],fill=255)
        if k_==5 and s==1: [stroke(d,X(P),[1*k,7*k,5*k,1*k]) for P in ([(60,110),(90,150),(70,190),(120,215)],[(90,150),(130,140),(160,160)],[(120,275),(100,320),(140,350),(120,400)],[(100,320),(60,335)])]; stroke(d,X([(-150,280),(-110,300),(-120,340),(-80,370)]),[1*k,6*k,4*k,1*k])
        if k_==6: stroke(d,X(bez([(20,262),(100,290),(190,262)])),[22*k,24*k,10*k]); [stroke(d,X([(70+i*38,300),(66+i*40,336)]),[9*k,2*k]) for i in range(3)]
        if k_==7: stroke(d,X(bez([(90,280),(150,320),(170,390)])),[2*k,6*k,1*k]); [d.ellipse([*(X([(112+i*20-9,292+i*24-5)])[0]-[4*k,0]),*(X([(112+i*20+9,292+i*24+5)])[0]+[4*k,0])] if s>0 else [*(X([(112+i*20+9,292+i*24-5)])[0]-[4*k,0]),*(X([(112+i*20-9,292+i*24+5)])[0]+[4*k,0])],fill=230) for i in range(3)]; stroke(d,X(bez([(10,150),(40,120),(90,118)])),[2*k,7*k,1*k])
    return im.resize((512,512),Image.LANCZOS)
m=Image.new('L',(2048,1024))
for i in range(8): m.paste(mark(i),((i%4)*512,(i//4)*512))
m.convert('RGB').save(os.path.join(OUT,'marks.png'))
# preview
a=np.array(at,float)/255; sk=np.array([.98,.82,.72]); c=np.ones((1024,4096,3))*sk; b=np.clip(a[...,3:4]*2,0,1)*(a[...,3:4]<.5); c=c*(1-b*.35)+np.array([.95,.45,.45])*b*.35; mm=np.clip((a[...,3:4]-.5)*4,0,1); c=c*(1-mm)+np.array([.6,.15,.2])*mm; B=a[...,2:3]; c=c*(1-B)+B*.98; g=a[...,1:2]; mk=np.clip(g*6,0,1)*(1-B*(g>.9)); c=c*(1-mk)+np.array([.55,.25,.95])*g*1.5*mk; I=a[...,0:1]; c=c*(1-I)+np.array([.13,.08,.14])*I
Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).resize((2048,512)).save('Shots/faces_preview.png'); m.resize((1024,512)).save('Shots/marks_preview.png'); print('faces ok')
