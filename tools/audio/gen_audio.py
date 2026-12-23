"""Original score and sound effects, synthesised from scratch (no samples). python tools/audio/gen_audio.py [sfx|music]"""
import numpy as np,sys,os,wave,subprocess,math
SR=44100; OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../EclipsedBloodlines/Assets/Resources/Audio'); R=np.random.default_rng(7)
def save(name,x,st=False,peak=.9):
    x=np.asarray(x,float); m=np.abs(x).max(); x=x/max(m,1e-9)*peak; y=(np.clip(x,-1,1)*32767).astype('<i2'); p=os.path.join(OUT,name+'.wav'); w=wave.open(p,'wb'); w.setnchannels(2 if st else 1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes()); w.close()
def T(d): return np.arange(int(d*SR))/SR
def nz(n): return R.standard_normal(n)
def filt(x,lo=None,hi=None,order=2):
    f=np.fft.rfftfreq(len(x),1/SR); X=np.fft.rfft(x); 
    if hi: X/=np.sqrt(1+(f/hi)**(2*order))
    if lo: X*=np.sqrt((f/lo)**(2*order)/(1+(f/lo)**(2*order)))
    return np.fft.irfft(X,len(x))
def env(n,a,d,p=1.): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-np.maximum(0,t-a)/d)**p
def sweep(f0,f1,d,curve=1.): t=T(d); k=(t/d)**curve; return np.sin(2*np.pi*np.cumsum(f0*(f1/f0)**k)/SR)
def bandsweep(d,f0,f1,q=.35,blocks=48):
    """noise whose band glides f0->f1"""
    n=int(d*SR); o=np.zeros(n); h=n//blocks; w=np.hanning(2*h+2)[:2*h]
    for i in range(blocks):
        c=f0*(f1/f0)**(i/blocks); s=filt(nz(2*h),c*(1-q),c*(1+q)); a=i*h; m=min(2*h,n-a); o[a:a+m]+=(s*w)[:m]
    return o
def add(*xs): n=max(map(len,xs)); o=np.zeros(n); [o.__setitem__(slice(0,len(x)),o[:len(x)]+x) for x in xs]; return o
def at(x,d): return np.concatenate([np.zeros(int(d*SR)),x])
def bell(f,d,parts=((1,1),(2.01,.6),(2.76,.45),(4.07,.3),(5.4,.2),(8.2,.1)),dec=1.): t=T(d); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*dec*(1+r*.6)) for r,a in parts)
def rev(x,d=1.4,mix=.3,lo=250,hi=5200): n=int(d*SR); ir=filt(nz(n)*np.exp(-T(d)*5.5/d)[:n],lo,hi); ir/=np.sqrt((ir**2).sum()); m=len(x)+n; y=np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(ir,m),m); y[:len(x)]+=0; o=np.zeros(m); o[:len(x)]=x; return o*(1-mix*.4)+y*mix
def sfx():
    S=lambda n,x,p=.85: save('sfx/'+n,x,peak=p)
    for i in range(3):
        d=.2+.02*i; x=bandsweep(d,500+90*i,2600+350*i)*np.sin(np.linspace(0,np.pi,int(d*SR)))**1.6; S(f'swing{i}',x,.55)
        d=.36; x=add(bandsweep(d,180+30*i,1300)*np.sin(np.linspace(0,np.pi,int(d*SR)))**1.4,.3*sweep(90,50,d)*np.sin(np.linspace(0,np.pi,int(d*SR)))); S(f'heavy{i}',x,.7)
        n=int(.2*SR); x=add(filt(nz(n),200,2600+500*i)*env(n,.001,.022),1.5*sweep(190-20*i,52,.2)*env(n,.001,.05),.35*filt(nz(n),2500,8000)*env(n,.001,.011)); S(f'hit{i}',x,.8)
        n=int(.1*SR); x=filt(nz(n),300,2300+300*i)*env(n,.004,.02)+.3*sweep(120,70,.1)*env(n,.002,.02); S(f'step_grass{i}',x,.28); x=filt(nz(n),700,5200)*env(n,.001,.009)+.5*sweep(320+40*i,150,.1)*env(n,.001,.013); S(f'step_stone{i}',x,.3); x=sweep(210+25*i,120,.1)*env(n,.001,.026)+.35*filt(nz(n),300,1700)*env(n,.001,.012); S(f'step_wood{i}',x,.32)
    n=int(.5*SR); S('hit_heavy',add(1.8*sweep(150,34,.5)*env(n,.001,.12),filt(nz(n),100,3000)*env(n,.001,.05)),.95); S('crit',add(1.4*sweep(220,45,.4)*env(int(.4*SR),.001,.08),.6*bell(1900,.4,dec=9),filt(nz(int(.2*SR)),2000,9000)*env(int(.2*SR),.001,.02)),.9)
    S('block',add(.8*bell(520,.35,((1,1),(1.48,.7),(2.3,.6),(3.7,.4)),dec=13),filt(nz(int(.1*SR)),400,5000)*env(int(.1*SR),.001,.014),sweep(160,70,.15)*env(int(.15*SR),.001,.04)),.75); S('parry',rev(add(bell(1240,1.1,((1,1),(1.51,.8),(2.63,.6),(4.2,.5),(6.1,.3)),dec=4),.7*filt(nz(int(.08*SR)),3000,12000)*env(int(.08*SR),.0005,.01)),1.1,.35),.85)
    S('dodge',bandsweep(.3,1500,420,.5)*np.sin(np.linspace(0,np.pi,int(.3*SR)))**1.3,.5); S('perfect',rev(add(bell(880,.9,dec=3)*.6,at(bell(1320,.8,dec=3)*.6,.05),bandsweep(.5,3000,700,.4)*.7*np.linspace(1,0,int(.5*SR))),1.2,.4),.65); S('jump',bandsweep(.2,500,1300,.5)*np.sin(np.linspace(0,np.pi,int(.2*SR))),.35); S('land',add(sweep(120,45,.2)*env(int(.2*SR),.001,.05),filt(nz(int(.2*SR)),150,1500)*env(int(.2*SR),.002,.03)),.5)
    S('bow',add(at(.8*sweep(260,140,.25)*env(int(.25*SR),.001,.05),0),filt(nz(int(.2*SR)),1500,7000)*env(int(.2*SR),.002,.04)*.6),.55); S('arrow_hit',add(sweep(420,120,.15)*env(int(.15*SR),.001,.03),filt(nz(int(.1*SR)),800,6000)*env(int(.1*SR),.001,.01)),.6)
    t=T(.8); S('cast',rev(add(sum(np.sin(2*np.pi*f*t*(1+.02*t)+3*np.sin(2*np.pi*f*.5*t)*np.exp(-t*4))*np.exp(-t*(3+i)) for i,f in enumerate((440,660,990))),bandsweep(.6,700,4000,.3)*np.sin(np.linspace(0,np.pi,int(.6*SR)))*.7),1.,.35),.6)
    S('bolt',rev(add(sweep(900,240,.4)*env(int(.4*SR),.003,.1),bandsweep(.4,3500,600,.4)*env(int(.4*SR),.003,.12)),.7,.3),.5); S('burst',rev(add(1.4*sweep(180,38,.6)*env(int(.6*SR),.001,.13),filt(nz(int(.6*SR)),150,4200)*env(int(.6*SR),.001,.09)),.9,.25),.85)
    x=filt(nz(int(1.1*SR)),90,1700)*(.55+.45*filt(nz(int(1.1*SR)),None,18)*30).clip(0,2)*np.sin(np.linspace(0,np.pi,int(1.1*SR)))**.6; S('fire',x,.7); S('ice',rev(sum(at(bell(R.uniform(1800,4200),.4,dec=9)*R.uniform(.3,1),R.uniform(0,.35)) if False else add(np.zeros(int(.9*SR)),at(bell(R.uniform(1800,4200),.4,dec=9)*R.uniform(.3,1),R.uniform(0,.35)))[:int(.9*SR)] for _ in range(12)),1.,.35),.55)
    S('heal',rev(sum(add(np.zeros(int(1.4*SR)),at(bell(f,.9,((1,1),(2,.3),(3,.1)),dec=3.5),i*.09))[:int(1.4*SR)] for i,f in enumerate((523,659,784,1046,1318))),1.4,.4),.6); S('buff',rev(add(sweep(110,330,.7,2)*np.sin(np.linspace(0,np.pi,int(.7*SR))),at(bell(660,.8,dec=4)*.5,.35),bandsweep(.7,300,2500,.4)*np.linspace(0,1,int(.7*SR))**2*.6),1.,.3),.65)
    n=int(1.2*SR); S('thunder',rev(add(filt(nz(n),60,5000)*env(n,.001,.06)*1.5,filt(nz(n),40,400)*env(n,.02,.4)*1.6),1.6,.3),.85); S('summon',rev(add(sweep(70,180,1.,1.5)*np.sin(np.linspace(0,np.pi,SR)),bandsweep(1.,200,1500,.3)*np.sin(np.linspace(0,np.pi,SR))*.8,sweep(74,186,1.,1.5)*np.sin(np.linspace(0,np.pi,SR))),1.4,.4),.65)
    S('hurt',add(sweep(260,90,.25)*env(int(.25*SR),.002,.06),filt(nz(int(.2*SR)),200,1800)*env(int(.2*SR),.001,.03)),.75); S('die',rev(add(bandsweep(1.1,1800,160,.45)*np.linspace(1,0,int(1.1*SR)),sweep(300,60,1.)*env(SR,.02,.3)*.7),1.5,.4),.65); S('gore',rev(bandsweep(.7,300,3200,.5)*np.linspace(1,0,int(.7*SR))**1.5,.8,.3),.5)
    S('ui_move',bell(1050,.12,((1,1),(2.7,.3)),dec=32),.22); S('ui_ok',add(bell(740,.3,dec=11),at(bell(1108,.35,dec=10),.05)),.4); S('ui_back',add(bell(620,.25,dec=13),at(bell(466,.3,dec=12),.05)),.35); S('ui_open',add(filt(nz(int(.25*SR)),600,4000)*np.sin(np.linspace(0,np.pi,int(.25*SR)))**2*.5,at(bell(523,.4,dec=9)*.5,.06)),.35); S('talk',add(sweep(520,470,.05)*env(int(.05*SR),.003,.015)),.12); S('deny',add(bell(233,.3,dec=12),at(bell(220,.3,dec=12),.09)),.4)
    S('quest',rev(sum(add(np.zeros(int(1.8*SR)),at(koto(f,1.3),i*.11))[:int(1.8*SR)] for i,f in enumerate((440,587,659,880))),1.4,.35),.6); S('quest_done',rev(sum(add(np.zeros(int(2.6*SR)),at(add(koto(f,1.8),.4*bell(f*2,1.2,dec=3)),i*.13))[:int(2.6*SR)] for i,f in enumerate((440,587,659,880,987,1174))),1.8,.4),.7); S('level',rev(add(sum(add(np.zeros(int(2.4*SR)),at(bell(f,1.6,((1,1),(2,.4),(3,.2)),dec=2),i*.1))[:int(2.4*SR)] for i,f in enumerate((392,494,587,784,988,1174))),taiko(90,1.)*.8),1.8,.4),.75)
    S('coin',add(bell(1660,.3,dec=11),at(bell(2217,.4,dec=9),.055)),.35); S('item',rev(add(koto(587,1.),at(koto(880,1.),.08)),.8,.3),.5); S('shrine',rev(add(bell(196,4.,((1,1),(2.02,.7),(2.74,.5),(3.9,.3),(5.2,.2)),dec=.7),bell(392,3.,dec=1.2)*.3),2.4,.4),.75); S('door',rev(add(filt(nz(int(1.3*SR)),60,500)*np.sin(np.linspace(0,np.pi,int(1.3*SR)))**.5,at(taiko(70,.7),1.0)),1.,.25),.65)
    S('fusion',rev(add(sweep(55,440,2.6,2.2)*np.linspace(0,1,int(2.6*SR))**2,sweep(82,660,2.6,2.2)*np.linspace(0,1,int(2.6*SR))**2*.7,bandsweep(2.6,200,6000,.4,120)*np.linspace(0,1,int(2.6*SR))**2.5*1.3,at(add(taiko(52,1.6)*2.2,bell(330,2.6,dec=1.)*.8,bell(495,2.6,dec=1.)*.7,bell(660,2.4,dec=1.2)*.5),2.6)),2.6,.45),.95)
    S('boss',rev(add(taiko(58,1.4)*1.6,at(taiko(58,1.4)*1.3,.42),at(taiko(52,1.8)*2,.84),at(bell(110,3.,dec=1.)*.7,.84)),2.,.4),.95); S('telegraph',rev(add(sweep(300,900,.35,1.5)*np.linspace(0,1,int(.35*SR))**1.5,sweep(303,912,.35,1.5)*np.linspace(0,1,int(.35*SR))**1.5),.5,.25),.35); S('roar',rev(np.tanh(3*add(sum(sweep(f*1.3,f*.7,1.3)*np.sin(np.linspace(0,np.pi,int(1.3*SR)))**.6/(i+1) for i,f in enumerate((72,109,143,221))),filt(nz(int(1.3*SR)),150,1400)*np.sin(np.linspace(0,np.pi,int(1.3*SR)))**.7*.7)),1.4,.35),.8); S('bark',np.tanh(3*add(sweep(420,170,.22)*env(int(.22*SR),.01,.06),filt(nz(int(.2*SR)),400,2500)*env(int(.2*SR),.01,.04)*.6)),.5)
    # looping ambience
    def loop(x,k=1.5): m=int(k*SR); f=np.linspace(0,1,m); y=x[:-m].copy(); y[:m]=x[:m]*np.sqrt(f)+x[-m:]*np.sqrt(1-f); return y
    n=int(13.5*SR); slow=lambda s: np.interp(np.arange(n),np.linspace(0,n,s),R.uniform(.3,1,s)); wind=filt(nz(n),90,650)*slow(9)+.25*filt(nz(n),900,2600)*slow(14); S('amb_wind',loop(wind),.4); b=wind*.35
    for _ in range(17):
        s=R.uniform(0,12); f=R.uniform(2300,4300); c=np.zeros(0)
        for k in range(R.integers(2,6)): c=np.concatenate([c,sweep(f*R.uniform(.9,1.1),f*R.uniform(.95,1.3),.07)*np.sin(np.linspace(0,np.pi,int(.07*SR)))**2,np.zeros(int(R.uniform(.03,.08)*SR))])
        a=int(s*SR); c=c[:n-a]; b[a:a+len(c)]+=c*R.uniform(.04,.16)*np.abs(wind).max()
    S('amb_forest',loop(b),.4); S('amb_water',loop(filt(nz(n),350,3200)*slow(40)+.6*filt(nz(n),80,500)),.4); c=filt(nz(n),40,240)*slow(7)
    for _ in range(9): s=int(R.uniform(0,11)*SR); d=rev(sweep(R.uniform(900,1500),R.uniform(1500,2100),.06)*env(int(.06*SR),.002,.02),1.6,.6)[:n-s]; c[s:s+len(d)]+=d*np.abs(c).max()*.45
    S('amb_cave',loop(c),.42); x=filt(nz(n),40,380)*slow(8)+.5*filt(nz(n),300,1500)*(slow(120)>.8); S('amb_fire',loop(x),.45); t=T(13.5); S('amb_void',loop(sum(np.sin(2*np.pi*f*t+3*np.sin(2*np.pi*.07*(i+1)*t))*slow(8) for i,f in enumerate((55,82.6,110.4,164)))+.6*filt(nz(n),100,500)*slow(6)),.4)
# ---- instruments -------------------------------------------------------------------------
_k={}
def koto(f,d=2.2,br=.5):
    """Karplus-Strong pluck, done in the harmonic domain so it vectorises"""
    key=(round(f,1),d,br)
    if key in _k: return _k[key]
    t=T(d); o=np.zeros_like(t); H=int(min(26,9000/f))
    for h in range(1,H+1): fh=f*h*(1+.00007*h*h); a=abs(math.sin(math.pi*h*.13))/h**(1.15-.3*br); o+=a*np.sin(2*np.pi*fh*t+R.uniform(0,6))*np.exp(-t*(1.3+.33*h*(1+f/900)))
    n=int(.012*SR); o[:n]+=filt(nz(n),900,6000)*np.linspace(1,0,n)*.35; o*=np.minimum(1,t/.0015); o[-800:]*=np.linspace(1,0,800); _k[key]=o; return o
def flute(f,d,v=1.):
    t=T(d); vib=1+.0065*np.sin(2*np.pi*4.8*t)*np.clip((t-.25)*2.5,0,1); bend=1-.035*np.exp(-t*16); ph=2*np.pi*np.cumsum(f*vib*bend)/SR; e=np.minimum(1,t/.09)*np.minimum(1,(d-t)/.16)**1; o=(np.sin(ph)+.32*np.sin(2*ph+.4)+.16*np.sin(3*ph)+.05*np.sin(4*ph)); n=filt(nz(len(t)),f*.8,f*3.2)*.16; return (o*(.85+.15*np.sin(2*np.pi*4.8*t+1))+n*(1+2*np.exp(-t*9)))*e*v
def taiko(f=62,d=1.2): t=T(d); return np.sin(2*np.pi*np.cumsum(f*(1+1.3*np.exp(-t*32)))/SR)*np.exp(-t*5.2)+.35*filt(nz(len(t)),80,1100)*np.exp(-t*38)
def click(): n=int(.09*SR); return filt(nz(n),1300,5200)*env(n,.001,.012)+.4*sweep(900,700,.09)*env(n,.001,.012)
def pad(fs,d,br=900,trem=.1):
    t=T(d); o=np.zeros(len(t))
    for f in fs:
        for k,det in enumerate((-.0032,0,.0036)): 
            for h in range(1,7): o+=np.sin(2*np.pi*f*h*(1+det)*t+R.uniform(0,6))/h**1.35/(1+(f*h/br)**2)
    return o*np.minimum(1,t/1.1)*np.minimum(1,(d-t)/1.2).clip(0)*(1-trem+trem*np.sin(2*np.pi*.35*t))/len(fs)
def cello(f,d): t=T(d); vib=1+.005*np.sin(2*np.pi*5.2*t)*np.clip((t-.2)*3,0,1); ph=2*np.pi*np.cumsum(f*vib)/SR; o=sum(np.sin(h*ph+h)/h**1.05/(1+(f*h/1700)**3) for h in range(1,13)); return o*np.minimum(1,t/.13)*np.minimum(1,(d-t)/.2)
def choir(f,d): t=T(d); o=0; 
def choir(f,d):
    t=T(d); o=np.zeros(len(t))
    for v in range(4): ph=2*np.pi*np.cumsum(f*(1+R.uniform(-.004,.004)+.006*np.sin(2*np.pi*R.uniform(4,5.6)*t+v)))/SR; o+=sum(np.sin(h*ph)*(.9*np.exp(-((f*h-620)/210)**2)+.55*np.exp(-((f*h-1080)/260)**2)+.12/h) for h in range(1,12))
    return o*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6).clip(0)
N=lambda m: 440*2**((m-69)/12)
SC=dict(insen=[0,1,5,7,10],hira=[0,2,3,7,8],yo=[0,2,5,7,9],ritsu=[0,2,5,7,10],minor=[0,2,3,5,7,8,10],iwato=[0,1,5,6,10],lyd=[0,2,4,6,7,9,11])
def song(name,bpm,root,scale,bars,seed,prog,koto_=.8,fl=.7,pads=.5,drum=0.,celli=0.,ch=0.,bells=0.,dens=.6,arp=.5,shape=None,swing=0.,low=0.):
    """a composed form: motif stated, answered, developed, rested; everything derives from one motif"""
    r=np.random.default_rng(seed); beat=60/bpm; bar=4*beat; L=int(bars*bar*SR); tail=int(3*SR); bus=[np.zeros(L+tail) for _ in range(2)]; wet=[np.zeros(L+tail) for _ in range(2)]; sc=SC[scale]; deg=lambda k: root+12*(k//len(sc))+sc[k%len(sc)]
    def put(x,t,g,pan=0.,w=.35):
        a=int(t*SR)%L; x=x[:L+tail-a]; l,q=math.cos((pan+1)*math.pi/4),math.sin((pan+1)*math.pi/4)
        for c,k in ((0,l),(1,q)): bus[c][a:a+len(x)]+=x*g*k; wet[c][a:a+len(x)]+=x*g*k*w
    rhythm=[[0,1,1.5,2,3],[0,.5,1,2,2.5,3.5],[0,1.5,2,3,3.5],[0,2,2.5,3]][r.integers(4)]; mot=[int(x) for x in np.cumsum(r.choice([-2,-1,-1,1,1,2,0],len(rhythm)))]; mot=[m-mot[0]+4 for m in mot]
    form=shape or ['i','a','a','b','a','c','b','r']; sec=bars//len(form)
    for b in range(bars):
        s=form[min(len(form)-1,b//sec)]; c=prog[b%len(prog)]; t0=b*bar; ch_=[deg(c),deg(c+2),deg(c+4)]
        if pads and b%2==0: put(pad([N(m-12) for m in ch_]+[N(ch_[0]-24)],2*bar+1.),t0,pads*.55,r.uniform(-.3,.3),.6)
        if low and b%2==0: put(pad([N(ch_[0]-24),N(ch_[0]-17)],2*bar+.6,320,.25),t0,low,0,.3)
        if ch and s!='i' and b%2==0: [put(choir(N(m),2*bar),t0,ch*.13,p,.8) for m,p in zip(ch_,(-.5,.1,.5))]
        if celli and s in 'abc':
            for k in (0,2): put(cello(N(ch_[0 if k==0 else 1]-12),2*beat*.96),t0+k*beat,celli*.34,-.25,.45)
        if arp and koto_ and s!='r':
            pat=[0,2,4,2,5,4,2,1] if s!='c' else [0,4,2,5,4,7,5,2]
            for k in range(8):
                if r.random()<arp: put(koto(N(deg(c+pat[k])-12),1.9,.3),t0+k*beat/2+(swing*beat/2 if k%2 else 0)+r.normal(0,.005),koto_*r.uniform(.18,.3),-.35+.1*(k%3),.35)
        if s in 'abc' and (b%2==0 or r.random()<dens):
            v={'a':0,'b':2,'c':4}[s]; an=(b%4>=2)
            for k,(q,m) in enumerate(zip(rhythm,mot)):
                n=m+v+c+(-1 if an and k==len(mot)-1 else 0)+(1 if s=='c' and k%2 else 0); d=((rhythm+[4])[k+1]-q)*beat; lead=fl and (s!='a' or b%4<2 or not koto_)
                if lead: put(flute(N(deg(n)),max(.22,d*1.02),r.uniform(.8,1)),t0+q*beat+r.normal(0,.008),fl*.27,.25,.75)
                if koto_ and (not lead or s=='c'): put(koto(N(deg(n)),2.4,.6),t0+q*beat,koto_*.45,-.1,.45); 
                if koto_ and r.random()<.16: put(koto(N(deg(n)+12),1.4,.4),t0+q*beat+.07,koto_*.16,-.2,.5)
        if bells and r.random()<.55: k=r.integers(0,8); put(bell(N(deg(c+int(r.integers(5,11)))),3.,((1,1),(2.0,.35),(3.01,.15)),dec=1.6),t0+k*beat/2,bells*.2,r.uniform(-.7,.7),.9)
        if drum and s!='i':
            P=[0,1.5,2,3] if s in 'a' else [0,.75,1.5,2,2.75,3.5] if s in 'bc' else [0,2]
            for q in P: put(taiko(58 if q in(0,2) else 74,1.1),t0+q*beat,drum*(.95 if q in (0,2) else .6),.0,.25)
            for k in range(8):
                if s in 'bc' and (k%2 or r.random()<.3): put(click(),t0+k*beat/2,drum*.16,.45,.3)
            if b%4==3 and s in 'bc': [put(taiko(92+6*k,.5),t0+(3+k*.25)*beat,drum*.5,-.4+.25*k,.3) for k in range(4)]
    n=int(2.6*SR); o=[]
    for c in range(2):
        ir=filt(nz(n)*np.exp(-T(2.6)*2.3),180,4600); ir/=np.sqrt((ir**2).sum()); m=len(wet[c])+n; y=np.fft.irfft(np.fft.rfft(wet[c],m)*np.fft.rfft(ir,m),m); x=np.zeros(m); x[:len(bus[c])]=bus[c]; x+=y*.75; z=x[:L].copy(); q=x[L:]; 
        while len(q): z[:min(L,len(q))]+=q[:L]; q=q[L:]
        o.append(z)
    x=np.stack(o,1); x=x/np.abs(x).max(); x=np.tanh(x*1.5)/np.tanh(1.5); save('music/'+name,x,True,.85); print('EB track',name,round(L/SR,1),'s')
def music():
    song('title',66,62,'hira',24,3,[0,3,5,4],.8,.8,.7,.0,.5,.5,.5,.6,.45)
    song('moonveil',72,64,'yo',32,11,[0,3,1,4],.9,.65,.55,0,.2,0,.5,.55,.55)
    song('blossomwind',92,67,'yo',32,21,[0,1,3,4],1.,.7,.35,.18,0,0,.25,.7,.7,None,.12)
    song('emerald',70,62,'ritsu',32,31,[0,2,4,1],.7,.85,.7,0,.2,.25,.4,.5,.45)
    song('hollowroot',60,57,'iwato',24,41,[0,1,0,3],.45,.4,.7,.0,.3,.3,.8,.35,.25,None,0,.35)
    song('scarlet',96,62,'insen',32,51,[0,0,3,1],.8,.75,.4,.6,.5,0,0,.7,.6)
    song('ironheart',76,59,'minor',32,61,[0,5,3,4],.5,.6,.7,.4,.7,.3,.2,.55,.35)
    song('crimson',80,60,'hira',32,71,[0,4,2,3],.7,.45,.6,.0,.8,.35,.6,.6,.6)
    song('ashen',64,55,'iwato',24,81,[0,1,3,1],.4,.4,.7,.5,.7,.5,.1,.4,.25,None,0,.5)
    song('heights',74,67,'lyd',32,91,[0,1,4,3],.7,.6,.8,0,.2,.7,.9,.55,.6)
    song('citadel',70,57,'hira',28,101,[0,3,1,4],.5,.5,.8,.35,.7,.8,.4,.45,.3,None,0,.45)
    song('battle',138,62,'insen',32,111,[0,0,3,1],.7,.6,.3,1.,.7,0,0,.85,.8,['a','b','a','c'],0,.35)
    song('boss',146,57,'hira',40,121,[0,0,4,3],.6,.6,.45,1.1,.9,.6,0,.9,.7,['i','a','b','c','r','b','c','b'],0,.45)
    song('final',132,55,'minor',48,131,[0,5,3,4],.65,.75,.6,1.1,1.,1.,.4,.9,.7,['i','a','b','r','a','c','b','c'],0,.5)
    song('ending',68,62,'yo',28,141,[0,3,1,4],.95,.85,.8,.0,.6,.6,.6,.7,.6)
if __name__=='__main__':
    a=sys.argv[1:] or ['sfx','music']; 
    if 'sfx' in a: sfx(); print('EB sfx',len(os.listdir(os.path.join(OUT,'sfx'))))
    if 'music' in a: music()
