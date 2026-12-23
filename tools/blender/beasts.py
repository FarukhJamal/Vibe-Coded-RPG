"""Quadruped (wolf / fox spirit) with rig and clips, plus the floating wisp. bash tools/run.sh blender beasts.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from anim import *
from chars import FT  # the palette slot, not the stance
J=dict(root=(0,0,0),hips=(0,.36,.74),spine=(0,.05,.77),chest=(0,-.28,.76),neck=(0,-.46,.86),head=(0,-.66,1.02),jaw=(0,-.72,.97))
for sd,sg in (('L',1),('R',-1)): J.update({f'upperarm.{sd}':(sg*.12,-.34,.66),f'forearm.{sd}':(sg*.13,-.27,.38),f'hand.{sd}':(sg*.13,-.32,.08),f'thigh.{sd}':(sg*.11,.38,.68),f'shin.{sd}':(sg*.13,.30,.42),f'foot.{sd}':(sg*.13,.44,.09)})
for i in range(6): J[f'tail{i+1}']=(0,.5+.15*i,.76-.05*i)
J={k:A(v) for k,v in J.items()}
PAR={'hips':'root','spine':'hips','chest':'spine','neck':'chest','head':'neck','jaw':'head','tail1':'hips','tail2':'tail1','tail3':'tail2','tail4':'tail3','tail5':'tail4'}
for q in 'LR': PAR.update({f'upperarm.{q}':'chest',f'forearm.{q}':f'upperarm.{q}',f'hand.{q}':f'forearm.{q}',f'thigh.{q}':'hips',f'shin.{q}':f'thigh.{q}',f'foot.{q}':f'shin.{q}'})
class Q: pass
def near(V,names,p=6.):
    P=A([J[n] for n in names]); o=[]
    for v in V: d=np.linalg.norm(P-v,axis=1)+.02; w=d**-p; w/=w.sum(); o.append({n:float(x) for n,x in zip(names,w) if x>.03})
    return o
def limb(names):
    P=[J[n] for n in names]
    def f(V):
        o=[]
        for v in V:
            best=None
            for i in range(len(P)-1): d=P[i+1]-P[i]; t=min(1,max(0,float((v-P[i])@d/(d@d)))); e=np.linalg.norm(P[i]+d*t-v); best=(e,i,t) if best is None or e<best[0] else best
            e,i,t=best; w={names[i]:1.}; 
            if t>.85 and i+1<len(names): k=(t-.85)/.3; w={names[i]:1-k,names[i+1]:k}
            if t<.15 and i>0: k=(.15-t)/.3; w={names[i]:1-k,names[i-1]:k}
            o.append(w)
        return o
    return f
def model():
    c=G(Body('masc')); r=np.random.default_rng(3); body=['hips','spine','chest','neck']; c.wf=lambda V:near(V,body); prof=[(.56,.10,.12,.72),(.44,.15,.17,.72),(.28,.15,.17,.74),(.05,.145,.17,.73),(-.16,.18,.22,.72),(-.32,.19,.24,.73),(-.46,.14,.18,.82),(-.56,.105,.13,.92),(-.62,.09,.10,.98)]
    c.grid(A([[(math.sin(a)*w,y,z+math.cos(a)*h) for a in np.arange(18)/18*TAU] for y,w,h,z in prof]),'c',A([[K(FU if math.cos(a)>-.5 else FT) for a in np.arange(18)/18*TAU] for _ in prof]),cv=True,flip=False)
    c.wf=c.rig('head'); H=J['head']; P=[(.10,.075,.08,.0),(.02,.105,.105,.0),(-.06,.10,.09,-.01),(-.12,.065,.058,-.03),(-.20,.05,.042,-.04),(-.27,.038,.03,-.045),(-.29,.012,.012,-.045)]; c.grid(A([[(math.sin(a)*w,H[1]+y,H[2]+z+math.cos(a)*h) for a in np.arange(14)/14*TAU] for y,w,h,z in P]),'c',A([[K(FU if math.cos(a)>-.2 else FT) for a in np.arange(14)/14*TAU] for _ in P]),cv=True,flip=False)
    c.lathe([(0,-.014),(.018,0),(0,.014)],'c',K(DK),H+A([0,-.29,-.03]),seg=8); c.wf=c.rig('jaw'); c.tube([H+A([0,-.06,-.075]),H+A([0,-.16,-.092]),H+A([0,-.24,-.088])],[.045,.033,.015],'c',K(FT),seg=8); c.wf=c.rig('head')
    for sg in (-1,1):
        c.wf=c.rig('head'); c.lathe([(0,0),(.02,.004),(0,.012)],'c',K(GL),H+A([sg*.066,-.115,.03]),seg=8,R=rotz(sg*.6)@rotx(math.pi/2)); c.lock([H+A([sg*.055,.03,.07]),H+A([sg*.085,.035,.15]),H+A([sg*.1,.03,.24])],.05,.35,FU,DK,up=(0,-1,0)); [c.lathe([(.007,0),(0,-.035)],'c',K(HO),H+A([sg*.026,-.2-.04*i,-.07]),seg=5) for i in (0,1)]; c.lock([H+A([sg*.08,0,-.03]),H+A([sg*.13,.05,-.06]),H+A([sg*.14,.12,-.1])],.05,.5,FU,FT,up=(sg,0,0))
        sd='L' if sg>0 else 'R'
        for names,rad,foot in (([f'upperarm.{sd}',f'forearm.{sd}',f'hand.{sd}'],[.10,.085,.06,.048,.045],f'hand.{sd}'),([f'thigh.{sd}',f'shin.{sd}',f'foot.{sd}'],[.125,.105,.065,.05,.045],f'foot.{sd}')):
            c.wf=limb(names); a,b,d=[J[n] for n in names]; c.tube([a+A([0,0,.05]),(a+b)/2,b,(b+d)/2,d],rad,'c',A([[K(FU)]*11]*4+[[K(FT)]*11]) if False else K(FU),seg=10); c.wf=c.rig(foot); f=J[foot]; c.rock(f+A([0,-.045,-.035]),(.058,.085,.045),'c',K(FT),seed=1,sub=2,cut=1,rough=.02); [c.lathe([(.009,0),(0,.035)],'c',K(DK),f+A([x,-.115,-.055]),seg=5,R=rotx(1.9)) for x in (-.03,0,.03)]
    c.wf=lambda V:near(V,['chest','neck','spine'],5.)
    for i in range(46): a=r.uniform(-2.2,2.2); y=r.uniform(-.55,-.12); w=np.interp(-y,[.12,.32,.46,.56],[.17,.19,.14,.105]); z=np.interp(-y,[.12,.32,.46,.56],[.73,.73,.82,.92]); n=A([math.sin(a),-.1,math.cos(a)*1.2]); b=A([math.sin(a)*w*.92,y,z+math.cos(a)*w*1.18]); c.lock([b,b+nrm(n+A([0,.9,0]))*.09,b+nrm(n*.6+A([0,1.5,-.4]))*.2],.05,.4,FU,FT if i%4==0 else FU,up=n,seg=5)
    c.wf=c.chain('hips',[f'tail{i}' for i in range(1,6)],[J[f'tail{i}'] for i in range(1,7)]); pts=[J[f'tail{i}'] for i in range(1,7)]; c.tube([pts[0]+A([0,-.06,0])]+pts,[.04,.06,.085,.1,.1,.07,.01],'c',K(FU),seg=10)
    for i in range(20): t=1+i%5*.9; k=int(t); p=pts[k]*(1-t+k)+pts[min(5,k+1)]*(t-k); a=i*2.4; o=A([math.sin(a),0,math.cos(a)]); c.lock([p+o*.05,p+o*.11+A([0,.05,-.02]),p+o*.1+A([0,.16,-.06])],.04,.5,FU if i%5<3 else FT,FT,up=o,seg=5)
    c.bake(ao=.6,dist=.25,rays=14,ground=False); return c
def arm():
    a=bpy.data.armatures.new('Rig'); o=bpy.data.objects.new('Rig',a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; bpy.ops.object.mode_set(mode='EDIT'); e=a.edit_bones.new('root'); e.head=(0,0,0); e.tail=(0,.08,0)
    for b,p in PAR.items(): e=a.edit_bones.new(b); e.head=J[b]; e.tail=J[b]+A([0,.08,0]); e.parent=a.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return o
B0=dict(H=(0,0,0),HR=(0,0,0),C=(0,0,0),N=(0,0,0),JW=(0,),FL=(0,0,0),FR=(0,0,0),BL=(0,0,0),BR=(0,0,0),T=(0,0))
PK=list(B0); fl=lambda p:np.concatenate([A(p[k],float) for k in PK])
def unf(v):
    o={};i=0
    for k in PK: n=len(B0[k]); o[k]=v[i:i+n]; i+=n
    return o
def two(a,t,p,L1,L2):
    d=t-a; D_=max(abs(L1-L2)+.01,min(np.linalg.norm(d),(L1+L2)*.995)); d=nrm(d); c=(L1*L1+D_*D_-L2*L2)/(2*L1*D_); u=nrm(A(p)-d*(A(p)@d)); return a+(d*c+u*math.sqrt(max(0,1-c*c)))*L1,a+d*D_,u
def solve(P):
    R={'root':np.eye(3)};Gp={}; h=J['hips']+X(P['H']); Gp['hips']=h; R['hips']=eul(P['HR']); R['spine']=R['hips']@eul(A(P['C'])*.5); R['chest']=R['spine']@eul(A(P['C'])*.5); Gp['spine']=h+R['hips']@(J['spine']-J['hips']); Gp['chest']=Gp['spine']+R['spine']@(J['chest']-J['spine']); R['neck']=R['chest']@eul(A(P['N'])*.5); R['head']=R['neck']@eul(A(P['N'])*.5); R['jaw']=R['head']@RX(D(P['JW'][0]))
    for i in range(1,6): R[f'tail{i}']=R['hips' if i==1 else f'tail{i-1}']@eul((P['T'][0]*(1 if i<3 else .4),P['T'][1]*(1 if i<3 else .6),0))
    for sd in 'LR':
        for (a,b,c),key,par,pole in (((f'upperarm.{sd}',f'forearm.{sd}',f'hand.{sd}'),'F'+sd,'chest',(0,1,0)),((f'thigh.{sd}',f'shin.{sd}',f'foot.{sd}'),'B'+sd,'hips',(0,-1,0))):
            s=Gp[par]+R[par]@(J[a]-J[par]); t=J[c]+X(P[key]); k,w,u=two(s,t,pole,np.linalg.norm(J[b]-J[a]),np.linalg.norm(J[c]-J[b])); R[a]=basis(k-s,u)@basis(J[b]-J[a],pole).T; R[b]=basis(w-k,u)@basis(J[c]-J[b],pole).T; R[c]=RX(D(min(60,P[key][2]*170)))
    return {b:q2((R[PAR[b]].T if b in PAR else np.eye(3))@R[b]) for b in R},h
CLP={}; MET=[]
def clip(n,L,keys=None,fn=None,loop=False,hit=(0,0),move=0.,spd=0.):
    if keys:
        T_=[];V=[];cur=dict(B0)
        for t,ch in keys: cur=dict(B0) if ch=='end' else {**cur,**(ch or {})}; T_.append(t); V.append(fl(cur))
        f=lambda t:unf(pchip(T_,A(V),t))
    else: f=lambda t:{**B0,**fn(t/L)}
    CLP[n]=(L,f); MET.append(dict(name='b_'+n,len=L,loop=loop,h0=hit[0],h1=hit[1],move=move,spd=spd))
def leg(p,S,st,lift):
    p%=1
    if p<st: return (0,S*(.5-p/st),0)
    k=(p-st)/(1-st); e=k*k*(3-2*k); return (0,S*(-.5+e),lift*math.sin(k*math.pi))
clip('idle',2.6,fn=lambda p:dict(H=(0,0,-.006+.006*sn(p)),C=(1.5*sn(p),0,0),N=(2*sn(p-.1),6*sn(p*1),0),T=(-6+4*sn(p),14*sn(p*2)),JW=(4+4*sn(p*2),)),loop=True)
clip('walk',.95,fn=lambda p:dict(H=(0,0,-.02+.012*sn(p*2)),HR=(0,4*sn(p),0),C=(0,-7*sn(p),0),N=(4*sn(p*2),3*sn(p),0),FL=leg(p,.5,.62,.1),BR=leg(p+.12,.5,.62,.09),FR=leg(p+.5,.5,.62,.1),BL=leg(p+.62,.5,.62,.09),T=(-4,12*sn(p))),loop=True,spd=.85)
clip('run',.46,fn=lambda p:dict(H=(0,0,.02+.06*sn(p)),HR=(9*sn(p+.2),0,0),C=(-16*sn(p+.05),0,0),N=(8*sn(p+.3)-6,0,0),FL=leg(p,.86,.34,.24),FR=leg(p+.1,.86,.34,.24),BL=leg(p+.5,.86,.34,.2),BR=leg(p+.58,.86,.34,.2),T=(14+8*sn(p),0),JW=(12,)),loop=True,spd=6.2)
clip('bite',.7,[(0,'end'),(.22,dict(H=(0,-.16,-.1),HR=(-4,0,0),C=(6,0,0),N=(-14,0,0),JW=(26,))),(.34,dict(H=(0,.26,-.02),HR=(4,0,0),C=(-6,0,0),N=(14,0,0),JW=(34,),FL=(0,.3,.04),FR=(0,.26,0))),(.4,dict(JW=(0,),N=(20,8,10))),(.52,None),(.7,'end')],hit=(.29,.42),move=1.6)
clip('pounce',1.05,[(0,'end'),(.34,dict(H=(0,-.2,-.2),HR=(6,0,0),C=(8,0,0),N=(-16,0,0),JW=(14,),T=(20,0))),(.5,dict(H=(0,.2,.42),HR=(-18,0,0),C=(-10,0,0),FL=(0,.5,.62),FR=(0,.46,.58),BL=(0,-.3,.3),BR=(0,-.34,.26),N=(6,0,0),JW=(30,))),(.66,dict(H=(0,.3,.1),HR=(12,0,0),C=(8,0,0),FL=(0,.55,.06),FR=(0,.5,.04),BL=(0,-.1,.35),BR=(0,-.14,.32))),(.76,dict(H=(0,.2,-.16),FL=(0,.34,0),FR=(0,.3,0),BL=(0,.1,0),BR=(0,.06,0),JW=(0,))),(1.05,'end')],hit=(.52,.76),move=5.)
clip('howl',1.5,[(0,'end'),(.4,dict(H=(0,-.06,-.12),HR=(-14,0,0),C=(-10,0,0),N=(-62,0,0),JW=(30,),T=(20,0))),(1.1,None),(1.5,'end')],hit=(.45,.5))
clip('hit',.4,[(0,'end'),(.07,dict(H=(0,-.14,-.08),C=(0,16,0),N=(10,-30,12),FL=(0,-.1,.08))),(.4,'end')])
clip('death',1.2,[(0,'end'),(.15,dict(H=(0,-.1,.02),N=(-30,20,0),C=(-10,0,0))),(.55,dict(H=(.18,0,-.56),HR=(0,0,82),C=(6,0,0),N=(20,-10,0),FL=(.3,.2,.1),FR=(.55,.26,.02),BL=(.3,-.1,.1),BR=(.55,-.16,.02),T=(-20,0))),(1.2,None)])
if __name__=='__main__':
    reset(); c=model(); a=arm(); export([skinned(c,'wolf',a)],'Char/beast_wolf',a); save_blend('beast_wolf')
    reset(); a=arm(); a.animation_data_create(); bpy.context.scene.render.fps=FPS
    for pb in a.pose.bones: pb.rotation_mode='QUATERNION'
    for cn,(L,f) in CLP.items():
        n=round(L*FPS)+1; S=[solve(f(i/(n-1)*L)) for i in range(n)]; act=bpy.data.actions.new('b_'+cn); act.use_fake_user=True; slot=act.slots.new('OBJECT','Rig'); bag=anim_utils.action_ensure_channelbag_for_slot(act,slot); fr=np.arange(n,dtype=float)
        def cur(path,i,v): k=bag.fcurves.new(path,index=i); k.keyframe_points.add(n); k.keyframe_points.foreach_set('co',np.stack([fr,v],1).ravel()); k.keyframe_points.foreach_set('interpolation',[1]*n)
        for b in S[0][0]:
            q=A([list(s[0][b]) for s in S])
            for i in range(1,n):
                if q[i]@q[i-1]<0: q[i]*=-1
            [cur(f'pose.bones["{b}"].rotation_quaternion',k,q[:,k]) for k in range(4)]
        hp=A([s[1]-J['hips'] for s in S]); [cur('pose.bones["hips"].location',k,hp[:,k]) for k in range(3)]; act.frame_start=0; act.frame_end=n-1; act.use_frame_range=True
    a.animation_data.action=bpy.data.actions['b_idle']; a.animation_data.action_slot=bpy.data.actions['b_idle'].slots[0]; export([],'Anim/anim_wolf',a,True); save_blend('anim_wolf')
    json.dump(dict(clips=MET),open(os.path.join(ROOT,'EclipsedBloodlines/Assets/Resources/anim_beast.json'),'w'))
    # wisp: a drifting mask with paper ribbons and a flame, animated procedurally in-game
    reset(); w=G(Body('masc')); w.wf=lambda V:[{}]*len(V); P=[]
    for i in range(12): q=i/11; W=.17*math.sin(.35+q*2.45)**.8; P.append([(W*math.sin(t),-.12*math.cos(t)**.8+.0,(q-.5)*.46) for t in np.linspace(-1.45,1.45,15)])
    w.grid(A(P),'c',K(WH),two=True); [w.lathe([(0,0),(.034,.004),(.02,.012),(0,.014)],'c',K(DK,.4),(sg*.065,-.118,.05),seg=10,R=rotx(math.pi/2)@A([[1.3,0,0],[0,.6,0],[0,0,1]])) for sg in (-1,1)]; [w.lathe([(0,0),(.014,.003),(0,.012)],'c',K(GL),(sg*.065,-.13,.05),seg=8,R=rotx(math.pi/2)) for sg in (-1,1)]; w.lock([(0,-.128,.13),(0,-.135,.18),(0,-.11,.23)],.03,.4,CO,CO,up=(0,-1,0)); [w.lock([(sg*.12,-.06,-.02),(sg*.13,-.08,-.1),(sg*.08,-.1,-.17)],.012,.5,CO,CO,up=(0,-1,0)) for sg in (-1,1)]
    [w.lock([(x,.02,-.12-abs(x)),(x*1.3,.07,-.35),(x*1.1,.02,-.6),(x*1.6,.09,-.85-.12*math.cos(x*20))],.05,.12,CA if i%2 else CB_,CC,up=(0,-1,0)) for i,x in enumerate(np.linspace(-.14,.14,6))]; [w.lock([(math.sin(t)*.1,.05,.1+math.cos(t)*.1),(math.sin(t)*.2,.12,.18+math.cos(t)*.2),(math.sin(t)*.2,.16,.34+math.cos(t)*.28)],.055,.4,GL2,GL,up=(0,-1,0)) for t in np.linspace(-1.9,1.9,8)]; w.lathe([(0,-.1),(.12,-.04),(.14,.04),(.06,.16),(0,.2)],'c',K(GL2),(0,.06,.02),seg=12,sharp=False)
    w.bake(ao=.4,dist=.2,rays=12,ground=False); export([w.obj('wisp')],'Char/wisp'); save_blend('wisp')
