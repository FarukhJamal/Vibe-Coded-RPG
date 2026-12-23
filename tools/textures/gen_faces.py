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
# eyes: w,h,tilt; ir iris; la lash; bw brow weight; bt brow tilt; by gap from eye to brow; m mouth; lip tint; ns nose shadow; fl lash flick; bag under-eye line; ck cheek plane
def F(w,h,tilt,ir,la,bw,bt,by,m,lip=.0,ns=1.,fl=1.,bag=.4,ck=.6,mw=30): return dict(w=w,h=h,tilt=tilt,ir=ir,la=la,bw=bw,bt=bt,by=by,m=m,lip=lip,ns=ns,fl=fl,bag=bag,ck=ck,mw=mw)
ST=[F(92,52,3,25,9,10,-2,36,'smile',.12),          #0 gentle
 F(92,41,7,21,9,14,9,26,'line',.0,1.2,.6,.6,.9),    #1 keen (Ren)
 F(92,60,2,28,9,8,-5,42,'smile',.1,.8),             #2 bright
 F(92,37,11,18,10,17,17,19,'frown',.0,1.3,.4,.8,1), #3 fierce
 F(94,44,-3,24,10,9,-4,38,'line',.12,.9,1.,1.),     #4 drowsy
 F(100,48,9,23,12,8,7,34,'smirk',.6,.8,1.6,.3,.4),  #5 elegant
 F(82,30,4,16,8,17,6,20,'stern',.0,1.4,.2,1.,1.2,34), #6 weathered
 F(96,46,13,18,10,13,14,26,'fang',.0,1.1,.7,.6,.8), #7 wild
 F(98,53,6,25,11,8,2,36,'line',.45,.75,1.5,.2,.3,25),    #8 Sylvara
 F(100,47,10,23,13,8,8,33,'smirk',1.,.75,1.8,.3,.3,26),  #9 Seraphine
 F(98,55,6,26,11,8,1,37,'line',.6,.7,1.5,.2,.25,24),     #10 Aurelia
 F(100,48,12,23,12,8,8,34,'smile',.8,.7,1.9,.2,.25,25),  #11 Yuki
 F(94,37,10,18,11,16,14,21,'smirk',.1,1.3,.6,.7,1.,30),  #12 Akuma
 F(80,31,5,16,8,21,12,18,'stern',.0,1.5,.2,.9,1.2,30),   #13 Bram
 F(80,29,2,15,9,22,9,19,'frown',.0,1.4,.2,1.,1.2,40),    #14 Gorath
 F(90,38,4,20,9,11,3,30,'line',.05,1.1,.6,1.,1.,28)]     #15 Kael
SH=lambda v:int(v*100)   # ink up to .4 is a warm skin shadow in the shader, above that it is line work
def cell(st,closed):
    ch=[Image.new('L',(N,N),0) for _ in range(4)]; D=[ImageDraw.Draw(c) for c in ch]; k=S
    sd=Image.new('L',(N,N),0); d=ImageDraw.Draw(sd); X=lambda sg,P:[((256+sg*x)*k,y*k) for x,y in P]
    # painted planes: under the brow, beside and below the nose, below the lower lip, cheek hollow
    for sg in (1,-1):
        d.polygon(X(sg,[(18,176),(42,166),(96,164),(134,176),(120,190),(60,186),(30,204)]),fill=SH(.42)); d.polygon(X(sg,[(18,186),(27,196),(18,240),(24,270),(13,250)]),fill=SH(.34*st['ns'])); d.polygon(X(sg,[(180,262),(190,300),(146,352),(110,394),(128,340),(150,300)]),fill=SH(.34*st['ck']))
    sd=sd.filter(ImageFilter.GaussianBlur(8*k)); hd=Image.new('L',(N,N),0); d=ImageDraw.Draw(hd); d.polygon([(x*k,y*k) for x,y in [(231,300),(240,295),(256,302),(272,295),(281,300),(270,309),(256,315),(242,309)]],fill=SH(.85*st['ns'] if st['ns']<1.15 else 1.)); d.polygon([(x*k,y*k) for x,y in [(256-st['mw']*.62,397),(256,392),(256+st['mw']*.62,397),(256+st['mw']*.3,406),(256-st['mw']*.3,406)]],fill=SH(.6)); hd=hd.filter(ImageFilter.GaussianBlur(3*k)); ch[0].paste(ImageChops.lighter(sd,hd)); D[0]=ImageDraw.Draw(ch[0])
    [stroke(D[0],X(sg,[(11,303),(19,298),(24,302)]),[1*k,3*k,1*k],150) for sg in (1,-1)]
    for sg in (1,-1):
        cx,cy=(256+sg*91)*k,212*k; w,h=st['w']*k*1.06,st['h']*k*1.12; T=lambda p:np.stack([cx+sg*np.asarray(p)[:,0],cy+np.asarray(p)[:,1]],1); ty=-st['tilt']*k*1.1
        inn,out=(-w*.5,h*.20-ty*.25),(w*.5,ty+h*.04); top=bez([inn,(-w*.40,-h*.46),(-w*.12,-h*.80),(w*.24,-h*.72+ty*.6),out]); bot=bez([inn,(-w*.24,h*.52),(w*.26,h*.62+ty*.3),out])
        if closed:
            low=bez([(-w*.48,h*.18),(-w*.2,h*.50),(w*.25,h*.48+ty*.3),(w*.54,h*.02+ty)]); stroke(D[0],T(low),[st['la']*k*.4,st['la']*k*.95,st['la']*k,st['la']*k*.3])
        else:
            E=Image.new('L',(N,N),0); ImageDraw.Draw(E).polygon([tuple(p) for p in np.vstack([T(top),T(bot)[::-1]])],fill=255); wh=Image.new('L',(N,N),225); ImageDraw.Draw(wh).rectangle([0,0,N,int(cy-h*.22)],fill=135); wh=wh.filter(ImageFilter.GaussianBlur(h*.10)); ch[0].paste(0,(0,0),E); ch[2].paste(ImageChops.multiply(wh,E),(0,0),E)
            ir=st['ir']*k; ix,iy=cx+sg*w*.01,cy-h*.12+ty*.15; ell=[ix-ir*.92,iy-ir*1.06,ix+ir*.92,iy+ir*1.06]; M=Image.new('L',(N,N),0); ImageDraw.Draw(M).ellipse(ell,fill=255); M=ImageChops.multiply(M,E); yy=(np.arange(N)-iy)/(ir*1.06); xx=(np.arange(N)-ix)/(ir*.92); rad=np.sqrt(xx[None]**2+yy[:,None]**2); an=np.arctan2(yy[:,None],xx[None]); g=np.clip(118+70*(yy[:,None]*.95+.25),62,205)+10*np.sin(an*17)*(rad>.45); g+=34*np.exp(-((rad-.70)/.15)**2)*(yy[:,None]>-.1); G=Image.fromarray(np.clip(g,0,232).astype(np.uint8)); ch[1].paste(G,(0,0),M); ch[2].paste(0,(0,0),M)
            I=Image.new('L',(N,N),0); d=ImageDraw.Draw(I); d.ellipse(ell,outline=215,width=int(3.4*k)); d.ellipse([ix-ir*.40,iy-ir*.46,ix+ir*.40,iy+ir*.42],fill=245); d.pieslice([ix-ir*.95,iy-ir*1.3,ix+ir*.95,iy+ir*.35],195,345,fill=165); I=ImageChops.multiply(I.filter(ImageFilter.GaussianBlur(1.3*k)),E); ch[0].paste(ImageChops.lighter(ch[0],I))
            for (dx,dy,r) in ((-.34,-.34,.25),(.36,.42,.11)): b=[ix+dx*ir-r*ir,iy+dy*ir-r*ir*1.1,ix+dx*ir+r*ir,iy+dy*ir+r*ir*1.1]; m=Image.new('L',(N,N),0); ImageDraw.Draw(m).ellipse(b,fill=255); m=ImageChops.multiply(m,E); ch[1].paste(255,(0,0),m); ch[2].paste(255,(0,0),m); ch[0].paste(0,(0,0),m)
            D[0]=ImageDraw.Draw(ch[0]); la=st['la']*k; stroke(D[0],T(top),[la*.4,la*.85,la*1.15,la*1.2,la*.95]); stroke(D[0],T(bez([out,(w*.56,ty*1.1+h*.0),(w*(.60+.05*st['fl']),ty*1.3-h*(.05+.10*st['fl']))])),[la*.95,la*.6,la*.1])
            if st['fl']>1.2: [stroke(D[0],T(bez([(w*(.34+.09*i),ty*.9-h*(.24-.12*i)),(w*(.50+.07*i),ty*1.2-h*(.36-.14*i)),(w*(.58+.07*i),ty*1.4-h*(.54-.18*i))])),[la*.6,la*.34,la*.06]) for i in range(2)]
            stroke(D[0],T(bot[18:]),[.4*k,2.2*k,3.8*k],225); stroke(D[0],T(bot[:9]),[2.4*k,.4*k],200)
            cr=top[5:-2].copy(); cr[:,1]-=h*.20; stroke(D[0],T(cr),[.5*k,2.2*k,2.6*k,.6*k],168); bg=bot[8:30].copy(); bg[:,1]+=h*.24; stroke(D[0],T(bg),[.5*k,3*k,.5*k],int(70+40*st['bag']))
        by=-(st['h']*.62+st['by'])*k; bt=st['bt']*k; bw=st['bw']*k; bp=bez([(-w*.54,by+bt*1.05+4*k),(-w*.16,by-bt*.1-5*k),(w*.26,by-bt*.75-7*k),(w*.66,by-bt*.55+9*k)]); stroke(D[0],T(bp),[bw*.62,bw,bw*.86,bw*.14],240)
        for i in range(3,34,3): p=bp[i]; stroke(D[0],T([p+A2(0,bw*.2),p+A2(6*k,-bw*.50)]),[bw*.34,bw*.10],240)
        bl=Image.new('L',(N,N),0); ImageDraw.Draw(bl).ellipse([cx+sg*18*k-40*k,cy+58*k-18*k,cx+sg*18*k+40*k,cy+58*k+18*k],fill=int(58+46*min(1,st['lip']))); bl=bl.filter(ImageFilter.GaussianBlur(15*k)); ch[3].paste(ImageChops.lighter(ch[3],bl))
    mx,my=256*k,377*k; m=st['m']; w=st['mw']*k; d0=D[0]=ImageDraw.Draw(ch[0]); L=st['lip']
    up=dict(smile=-6,line=1,smirk=-3,frown=7,stern=5,fang=-8)[m]*k; ends=[(mx-w,my+up),(mx+w,my+up-(5*k if m=='smirk' else 0))]; ln=bez([ends[0],(mx-w*.42,my-1*k),(mx,my+5*k if up<0 else my+1*k),(mx+w*.42,my-1*k),ends[1]])
    if L>.05:   # tinted lips
        lp=Image.new('L',(N,N),0); d=ImageDraw.Draw(lp); u=bez([ends[0],(mx-w*.5,my-10*k),(mx-w*.12,my-13*k),(mx,my-6*k)],20); u2=u[::-1].copy(); u2[:,0]=2*mx-u2[:,0]; lo=bez([ends[1],(mx+w*.5,my+17*k),(mx-w*.5,my+17*k),ends[0]],30); d.polygon([tuple(p) for p in np.vstack([u,u2,lo])],fill=int(118*min(1,.25+L*.75))); lp=lp.filter(ImageFilter.GaussianBlur(1.6*k)); ch[3].paste(ImageChops.lighter(ch[3],lp))
    stroke(d0,ln,[1.6*k,3.6*k,3.0*k,3.6*k,1.6*k],225); [stroke(d0,[e+A2(0,-1*k),e+A2((-3 if i==0 else 3)*k,2*k)],[2.5*k,3.5*k],140) for i,e in enumerate(np.array(ends))]
    if m=='stern': [stroke(d0,bez([((256+s*36)*k,308*k),((256+s*52)*k,336*k),((256+s*54)*k,366*k)]),[1*k,3.4*k,1*k],120) for s in (1,-1)]; [stroke(d0,bez([((256+s*9)*k,160*k),((256+s*6)*k,146*k),((256+s*10)*k,132*k)]),[1*k,3.4*k,1*k],125) for s in (1,-1)]
    if m in ('frown',): [stroke(d0,bez([((256+s*10)*k,164*k),((256+s*7)*k,150*k),((256+s*12)*k,138*k)]),[1*k,3.4*k,1*k],125) for s in (1,-1)]
    if m=='fang': [(ImageDraw.Draw(ch[2]).polygon([(mx+s*w*.62-5*k,my-2*k),(mx+s*w*.62+5*k,my-2*k),(mx+s*w*.6,my+11*k)],fill=255),d0.polygon([(mx+s*w*.62-5*k,my-1*k),(mx+s*w*.62+5*k,my-1*k),(mx+s*w*.6,my+11*k)],fill=0)) for s in (1,-1)]
    return Image.merge('RGBA',[c.resize((512,512),Image.LANCZOS) for c in ch])
A2=lambda a,b: np.array([a,b],float)
at=Image.new('RGBA',(4096,2048))
for i,st in enumerate(ST):
    for j in (0,1): at.paste(cell(st,j==1),(i%8*512,(i//8*2+j)*512))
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
a=np.array(at,float)/255; c=np.ones((2048,4096,3))*np.array([.90,.72,.58]); R,G,B,Al=[a[...,j:j+1] for j in range(4)]; c=c*(1-np.clip(Al*2,0,1)*np.array([.0,.32,.32])*.85); sh=np.clip(R/.4,0,1); c=c*(1-sh*np.array([.22,.36,.36])); c=c*(1-B*(G<.1))+B*(G<.1)*.95; mk=np.clip(G*6,0,1)*(1-(G>.95)); c=c*(1-mk)+np.array([.54,.35,.2])*(G*G*2.7+.1)*mk; hl=(G>.95); c=c*(1-hl)+hl; I=np.clip((R-.4)/.6,0,1)*1.; c=c*(1-I)+np.array([.13,.08,.10])*I
Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).resize((2048,1024)).save('Shots/faces_preview.png'); print('faces ok')
