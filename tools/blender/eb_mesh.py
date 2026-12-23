"""Eclipsed Bloodlines modelling library: every asset is built from these painterly
primitives, gets baked vertex AO + colour, and is exported as FBX for Unity.
Blender space: Z up, models face -Y, metres."""
import bpy, math, os, random
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
MODELS=os.path.join(ROOT,'EclipsedBloodlines/Assets/Art/Models'); SOURCES=os.path.join(ROOT,'BlenderSource')
A=np.array
def hexc(h):
    """sRGB hex -> linear rgb"""
    h=h.lstrip('#'); c=A([int(h[i:i+2],16)/255 for i in (0,2,4)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def nrm(v): v=np.asarray(v,float); return v/max(1e-9,np.linalg.norm(v))
def rotz(a): c,s=math.cos(a),math.sin(a); return A([[c,-s,0],[s,c,0],[0,0,1.]])
def rotx(a): c,s=math.cos(a),math.sin(a); return A([[1.,0,0],[0,c,-s],[0,s,c]])
def roty(a): c,s=math.cos(a),math.sin(a); return A([[c,0,s],[0,1.,0],[-s,0,c]])
def frame(d,up=(0,0,1)):
    """columns: side, up', dir"""
    d=nrm(d); s=np.cross(up,d)
    if np.linalg.norm(s)<1e-4: s=np.cross((0,1,0),d)
    s=nrm(s); return np.stack([s,np.cross(d,s),d],1)

class MB:
    def __init__(s,seed=1): s.V=[];s.N=[];s.C=[];s.U=[];s.F=[];s.M=[];s.n=0;s.mats=[];s.r=random.Random(seed)
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def vary(s,c,a=.08):
        c=A(c,float); return np.clip(c*(1+s.r.uniform(-a,a))*(1+A([s.r.uniform(-a,a)*.35 for _ in range(3)])),0,1)
    def add(s,V,N,C,U,F,mat):
        V=np.asarray(V,float).reshape(-1,3); k=len(V); C=np.asarray(C,float)
        if C.ndim==1: C=np.tile(C,(k,1))
        if C.shape[1]==3: C=np.hstack([C,np.ones((k,1))])
        s.V.append(V);s.N.append(np.asarray(N,float).reshape(-1,3));s.C.append(C);s.U.append(np.asarray(U,float).reshape(-1,2))
        m=s.mi(mat); s.F+=[tuple(i+s.n for i in f) for f in F]; s.M+=[m]*len(F); s.n+=k
    def hi(s,c): return np.clip(c*1.32+.012,0,1)
    def aomul(s,C,i,f): C[i,:3]*=f**A([1.08,1.0,.9])
    def merge(s,o,p=(0,0,0),R=None,sc=1.,tint=None):
        """append another builder's geometry, transformed"""
        if o.n==0: return s
        R=np.eye(3) if R is None else R; V=np.vstack(o.V)*sc@R.T+A(p); N=np.vstack(o.N)@R.T; C=np.vstack(o.C).copy()
        if tint is not None: C[:,:3]*=A(tint)
        idx=[s.mi(m) for m in o.mats]; s.F+=[tuple(i+s.n for i in f) for f in o.F]; s.M+=[idx[m] for m in o.M]
        s.V.append(V);s.N.append(N);s.C.append(C);s.U.append(np.vstack(o.U)); s.n+=len(V); return s

    def box(s,c,sz,mat,col,R=None,bev=.02,var=.08,taper=1.,grain=None):
        """chamfered box with brighter worn edges. grain = axis index the texture V runs along"""
        c=A(c,float);h=A(sz,float)/2; b=min(bev,h.min()*.6); R=np.eye(3) if R is None else R; col=s.vary(col,var); g=int(np.argmax(h)) if grain is None else grain
        ov=A([s.r.random(),s.r.random()]); P=[];Nn=[];U=[];key={}
        for ax in range(3):
            o1,o2=(ax+1)%3,(ax+2)%3
            for sg in (-1,1):
                for a,b2 in ((-1,-1),(1,-1),(1,1),(-1,1)):
                    p=np.zeros(3);p[ax]=sg*h[ax];p[o1]=a*(h[o1]-b);p[o2]=b2*(h[o2]-b)
                    if taper!=1: p[:2]*=1+(taper-1)*(p[2]/h[2]*.5+.5)
                    n=np.zeros(3);n[ax]=sg; key[(ax,sg,a,b2)]=len(P);P.append(p);Nn.append(n)
                    v=p[g] if g!=ax else p[o2]; u=p[o1] if o1!=g else p[o2]
                    U.append((u*.5+ov[0],v*.5+ov[1]))
        F=[]
        for ax in range(3):
            for sg in (-1,1):
                q=[key[(ax,sg,a,b2)] for a,b2 in ((-1,-1),(1,-1),(1,1),(-1,1))]; F.append(q if sg>0 else q[::-1])
        P=A(P);Nn=A(Nn);U=A(U); W=P@R.T+c; NW=Nn@R.T; s.add(W,NW,col,U,F,mat)
        if b<=.0005: return
        E=[]
        def k(ax,sg,o):  # vertex of face(ax,sg) at octant o
            return key[(ax,sg,o[(ax+1)%3],o[(ax+2)%3])]
        def orient(f):
            n=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]); return f if n@P[f].mean(0)>0 else f[::-1]
        for ax in range(3):
            o1,o2=(ax+1)%3,(ax+2)%3
            for a in (-1,1):
                for b2 in (-1,1):
                    lo=[0]*3;hi=[0]*3;lo[ax]=-1;hi[ax]=1;lo[o1]=hi[o1]=a;lo[o2]=hi[o2]=b2
                    E.append(orient([k(o1,a,lo),k(o1,a,hi),k(o2,b2,hi),k(o2,b2,lo)]))
        for a in (-1,1):
            for b2 in (-1,1):
                for d in (-1,1): o=(a,b2,d); E.append(orient([k(0,a,o),k(1,b2,o),k(2,d,o)]))
        s.add(W,NW,s.hi(col),U,E,mat)
    def beam(s,a,b,w,h,mat,col,up=(0,0,1),bev=.015,ext=0,**k):
        a=A(a,float);b=A(b,float);d=b-a;L=np.linalg.norm(d); s.box((a+b)/2,(w,h,L+ext*2),mat,col,frame(d,up),bev,grain=2,**k)

    def grid(s,P,mat,col,cu=False,cv=False,flip=False,uv=.5,uvs=None,two=False):
        """smooth surface from P[n,m,3]; cu/cv close that direction; col may be per-point"""
        P=np.asarray(P,float);n,m=P.shape[:2]
        Q=np.concatenate([P,P[:1]],0) if cu else P; Q=np.concatenate([Q,Q[:,:1]],1) if cv else Q; a,b=Q.shape[:2]
        du=np.zeros_like(Q);dv=np.zeros_like(Q)
        du[1:-1]=Q[2:]-Q[:-2];du[0]=Q[1]-(Q[-2] if cu else Q[0]);du[-1]=(Q[1] if cu else Q[-1])-Q[-2]
        dv[:,1:-1]=Q[:,2:]-Q[:,:-2];dv[:,0]=Q[:,1]-(Q[:,-2] if cv else Q[:,0]);dv[:,-1]=(Q[:,1] if cv else Q[:,-1])-Q[:,-2]
        N=np.cross(du,dv);L=np.linalg.norm(N,axis=2,keepdims=True)
        bad=L[...,0]<1e-9; N=N/np.maximum(L,1e-9)
        if bad.any():
            for i,j in zip(*np.where(bad)):
                ii=min(max(i,1),a-2) if a>2 else i; N[i,j]=N[ii].mean(0) if np.linalg.norm(N[ii].mean(0))>1e-5 else (0,0,1)
                N[i,j]=nrm(N[i,j])
        if flip: N=-N
        if uvs is None:
            l1=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q.mean(1),axis=0),axis=1))]) if a>1 else A([0.]); w=np.linalg.norm(np.diff(Q,axis=1),axis=2).max(0); l2=np.concatenate([[0],np.cumsum(w)])
            uu,vv=np.meshgrid(l2*uv,l1*uv); uvs=np.stack([uu+s.r.random(),vv+s.r.random()],2)
        col=np.asarray(col,float)
        if col.ndim==3:
            col=np.concatenate([col,col[:1]],0) if cu else col; col=np.concatenate([col,col[:,:1]],1) if cv else col; col=col.reshape(-1,col.shape[2])
        F=[]
        for i in range(a-1):
            for j in range(b-1):
                q=(i*b+j,(i+1)*b+j,(i+1)*b+j+1,i*b+j+1); F.append(q[::-1] if flip else q)
        s.add(Q,N,col,uvs,F,mat)
        if two: s.add(Q,-N,col,uvs,[f[::-1] for f in F],mat)
    def tube(s,path,rad,mat,col,seg=8,caps=True,uv=.5,flat=1.,up=(0,0,1),phase=0.):
        """swept (elliptic) tube along a path; rad scalar or per-point"""
        path=np.asarray(path,float);n=len(path);rad=np.broadcast_to(np.asarray(rad,float),(n,)); R=[];T=np.gradient(path,axis=0)
        side=frame(T[0],up)[:,0]
        for i in range(n):
            t=nrm(T[i]); side=nrm(side-t*(side@t)); u=np.cross(t,side); ang=phase+np.arange(seg)/seg*math.tau
            R.append(path[i]+rad[i]*(np.cos(ang)[:,None]*side+np.sin(ang)[:,None]*u*flat))
        R=A(R); c=np.asarray(col,float); s.grid(R,mat,c,cv=True,flip=True,uv=uv)
        if caps:
            for i,sg in ((0,-1),(n-1,1)):
                if rad[i]<1e-3: continue
                t=nrm(T[i])*sg; ring=R[i]; cc=c if c.ndim==1 else c[i,0]
                s.add(np.vstack([ring,path[i][None]]),np.tile(t,(seg+1,1)),cc,np.vstack([(ring-path[i])[:,:2]*uv,[[0,0]]]),[((j,(j+1)%seg,seg) if sg>0 else ((j+1)%seg,j,seg)) for j in range(seg)],mat)
    def lathe(s,prof,mat,col,c=(0,0,0),seg=16,R=None,uv=.5,sharp=True,phase=0.,sq=None):
        """revolve [(r,z)...]; sharp splits every profile corner"""
        ang=phase+np.arange(seg)/seg*math.tau; R=np.eye(3) if R is None else R; c=A(c,float); x,y=np.cos(ang),np.sin(ang)
        if sq: k=(np.abs(x)**sq+np.abs(y)**sq)**(-1/sq); x=x*k;y=y*k
        parts=[prof[i:i+2] for i in range(len(prof)-1)] if sharp else [prof]
        for p in parts:
            P=A([[(r*x[j],r*y[j],z) for j in range(seg)] for r,z in p])@R.T+c; s.grid(P,mat,col,cv=True,flip=True,uv=uv)
    def rock(s,c,size,mat,col,seed=0,sub=3,cut=7,rough=.12,R=None):
        """chiselled boulder: icosphere cut by planes then roughened, flat-ish facets"""
        import bmesh
        r=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); V=A([v.co[:] for v in bm.verts]);F=[[v.index for v in f.verts] for f in bm.faces]; bm.free()
        for i in range(cut):
            n=nrm(r.normal(size=3)); d=r.uniform(.55,.85); k=V@n-d; V=V-np.where(k>0,k,0)[:,None]*n*.92
        V*=1+rough*(np.sin(V[:,:1]*5+seed)*np.cos(V[:,1:2]*4+seed*2)*np.sin(V[:,2:]*6))*.8
        V=V*A(size)@(np.eye(3) if R is None else R).T+A(c); F=A(F); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); vn=np.zeros_like(V)
        for i in range(3): np.add.at(vn,F[:,i],fn)
        fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-9); vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-9)
        P=V[F].reshape(-1,3); NN=(vn[F]*.55+fn[:,None]*.45).reshape(-1,3); NN/=np.linalg.norm(NN,axis=1,keepdims=True); ax=np.argmax(np.abs(np.repeat(fn,3,0)),1)
        U=np.stack([np.where(ax==0,P[:,1],P[:,0]),np.where(ax==2,P[:,1],P[:,2])],1)*.4; s.add(P,NN,s.vary(col,.08),U,[(i,i+1,i+2) for i in range(0,len(P),3)],mat)
    def card(s,c,size,n,mat,col,nn=None,spin=0.,wind=1.,uvr=(0,0,1,1),two=True):
        """leaf/flower quad facing n, lit with normal nn"""
        fr=frame(n); a=fr[:,0]*math.cos(spin)+fr[:,1]*math.sin(spin); b=np.cross(fr[:,2],a); c=A(c,float); h=size/2; nn=fr[:,2] if nn is None else nrm(nn)
        P=[c-a*h-b*h,c+a*h-b*h,c+a*h+b*h,c-a*h+b*h]; u0,v0,u1,v1=uvr; s.add(P,[nn]*4,np.append(A(col)[:3],wind),[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],[(0,1,2,3)],mat)
    def mirror_x(s,fn):
        for sg in (1,-1): fn(sg)

    def bake(s,ao=.75,dist=1.3,rays=22,ground=True,skip=()):
        """vertex ambient occlusion + soft bounce tint, multiplied into colour"""
        V=np.vstack(s.V);N=np.vstack(s.N);C=np.vstack(s.C); sk={s.mats.index(m) for m in skip if m in s.mats}
        F=[f for f,m in zip(s.F,s.M) if m not in sk]; VV=[Vector(v) for v in V]
        if ground: k=len(VV); VV+=[Vector(p) for p in ((-99,-99,-.01),(99,-99,-.01),(99,99,-.01),(-99,99,-.01))]; F=F+[(k,k+1,k+2,k+3)]
        t=BVHTree.FromPolygons(VV,F); r=np.random.default_rng(3); D=r.normal(size=(rays,3)); D/=np.linalg.norm(D,axis=1,keepdims=True)
        skv=np.zeros(len(V),bool)
        for f,m in zip(s.F,s.M):
            if m in sk: skv[list(f)]=True
        for i in range(len(V)):
            if skv[i]: continue
            n=N[i]; d=D+n*1.05; d/=np.linalg.norm(d,axis=1,keepdims=True); o=Vector(V[i]+n*.012); hit=0.
            for q in d:
                h=t.ray_cast(o,Vector(q),dist)
                if h[0] is not None: hit+=1-.6*h[3]/dist
            s.aomul(C,i,1-ao*min(1,hit/rays*1.25))
        s.C=[C]; s.V=[V]; s.N=[N]; s.U=[np.vstack(s.U)]; return s
    def obj(s,name):
        me=bpy.data.meshes.new(name); V=np.vstack(s.V);N=np.vstack(s.N);C=np.vstack(s.C);U=np.vstack(s.U)
        N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
        if not (np.isfinite(V).all() and np.isfinite(U).all() and np.isfinite(N).all()): raise RuntimeError(f'NaN in {name}: V{(~np.isfinite(V)).sum()} U{(~np.isfinite(U)).sum()} N{(~np.isfinite(N)).sum()}')
        me.from_pydata(V.tolist(),[],[list(f) for f in s.F]); me.polygons.foreach_set('material_index',s.M); me.polygons.foreach_set('use_smooth',[True]*len(s.F))
        for m in s.mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); me.uv_layers.new(name='UVMap').data.foreach_set('uv',U[li].ravel())
        ca=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); ca.data.foreach_set('color',np.clip(C[li],0,1).ravel()); me.normals_split_custom_set_from_vertices(N.tolist())
        o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); s.tris=sum(len(f)-2 for f in s.F); print(f'EB model {name}: {s.n} verts {s.tris} tris'); return o

def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def export(objs,path,arm=None,anim=False,blend=True):
    os.makedirs(os.path.dirname(os.path.join(MODELS,path)),exist_ok=True); bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    if arm: arm.select_set(True)
    bpy.context.view_layer.objects.active=arm or objs[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(MODELS,path+'.fbx'),use_selection=True,object_types={'ARMATURE','MESH','EMPTY'},apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',
        bake_space_transform=not arm,mesh_smooth_type='OFF',colors_type='LINEAR',prioritize_active_color=False,add_leaf_bones=False,use_armature_deform_only=False,bake_anim=anim,
        bake_anim_use_all_actions=anim,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_simplify_factor=0.0,path_mode='STRIP')
def save_blend(name): os.makedirs(SOURCES,exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(SOURCES,name+'.blend'),compress=True)
