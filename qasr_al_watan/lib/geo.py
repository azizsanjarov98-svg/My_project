"""Геометрическое ядро: сборщик мешей, «рамки» (плоские/цилиндрические), арки, карнизы, колонны, купола."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
PI=math.pi
LITE=False   # облегчённая геометрия для браузера

class B:
    """накапливает квады по материалам; UV в метрах, если не заданы явно"""
    def __init__(s): s.q={}; s.sm={}
    def add(s,mat,P,UV=None,smooth=False):
        P=np.asarray(P,float).reshape(-1,4,3)
        if UV is None: UV=boxuv(P)
        s.q.setdefault((mat,smooth),[]).append((P,np.asarray(UV,float).reshape(-1,4,2)))
    def grid(s,mat,P,UV=None,smooth=True):
        P=np.asarray(P,float); n,m,_=P.shape
        f=lambda A:np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,1:]],2).reshape(-1,4,A.shape[-1])
        s.add(mat,f(P),None if UV is None else f(np.asarray(UV,float)),smooth)
    def box(s,mat,a,b,M=None):
        (x0,y0,z0),(x1,y1,z1)=a,b; v=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],float)
        F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]; P=v[np.array(F)]; uv=boxuv(P)
        if M is not None: P=xf(P,M)
        s.add(mat,P,uv)
    def lathe(s,mat,prof,n=32,c=(0,0,0),uv=None,a0=0,a1=2*PI,smooth=True):
        if LITE and n<=64: n=max(6,int(n*.55))
        prof=np.array(prof,float); a=np.linspace(a0,a1,n+1); r=prof[:,0][:,None]; z=prof[:,1][:,None]
        P=np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a),c[2]+np.repeat(z,n+1,1)],-1)
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]
        if uv is None: R=max(prof[:,0].max(),.01); U=np.stack([np.repeat((a*R)[None],len(prof),0),np.repeat(L[:,None],n+1,1)],-1)
        else: U=np.stack([np.repeat(((a-a0)/(2*PI)*uv[0])[None],len(prof),0),np.repeat((L/L[-1]*uv[1])[:,None],n+1,1)],-1)
        s.grid(mat,P,U,smooth)
    def tube(s,mat,path,r,n=10,closed=False):
        p=np.array(path,float); 
        if closed: p=np.vstack([p,p[:1]])
        t=np.gradient(p,axis=0); 
        if closed: t[0]=t[-1]=p[1]-p[-2]
        t/=np.linalg.norm(t,axis=1)[:,None]+1e-12; up=np.array([0,0,1.]); x=np.cross(t,up); bad=np.linalg.norm(x,axis=1)<1e-3; x[bad]=[1,0,0]
        x/=np.linalg.norm(x,axis=1)[:,None]; y=np.cross(x,t); a=np.linspace(0,2*PI,n+1); r=np.broadcast_to(r,(len(p),))[:,None,None]
        s.grid(mat,p[:,None]+r*(np.cos(a)[None,:,None]*x[:,None]+np.sin(a)[None,:,None]*y[:,None]),None,True)
    def merge(s,o,M=None):
        for k,L in o.q.items():
            for P,U in L: s.q.setdefault(k,[]).append((P if M is None else xf(P,M),U))
    def obj(s,name,mats,coll=None,M=None):
        V,U,mi,sm=[],[],[],[]; names=[]
        for (mat,smooth),L in s.q.items():
            if mat not in names: names.append(mat)
            for P,uv in L: V.append(P.reshape(-1,3)); U.append(uv.reshape(-1,2)); mi.append(np.full(len(P),names.index(mat))); sm.append(np.full(len(P),smooth))
        V=np.vstack(V).astype('f4'); U=np.vstack(U).astype('f4'); mi=np.concatenate(mi).astype('i4'); sm=np.concatenate(sm); n=len(V)//4
        # сварка вершин (для гладких нормалей)
        key=np.round(V*2000).astype('i8'); _,ix,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.reshape(-1)
        Q=inv.reshape(-1,4); srt=np.sort(Q,1); ok=(np.diff(srt,axis=1)==0).sum(1)
        me=bpy.data.meshes.new(name); faces=[]; 
        good=ok==0; tri=ok==1; lo=[]; lt=[]; lidx=[]
        for i in np.nonzero(tri)[0]:
            a=Q[i]; keep=[j for j in range(4) if a[j]!=a[(j+1)%4]]; lo.append(a[keep[:3]]); lidx.append(i*4+np.array(keep[:3]))
        g=np.nonzero(good)[0]; loops=np.concatenate([Q[g].ravel()]+([np.concatenate(lo)] if lo else [])); li=np.concatenate([(g[:,None]*4+np.arange(4)).ravel()]+([np.concatenate(lidx)] if lidx else []))
        tot=np.r_[np.full(len(g),4),np.full(len(lo),3)].astype('i4'); st=np.r_[0,np.cumsum(tot)[:-1]].astype('i4'); fi=np.r_[g,np.nonzero(tri)[0]]
        me.vertices.add(len(ix)); me.vertices.foreach_set('co',V[ix].ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index',loops.astype('i4'))
        me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start',st); me.polygons.foreach_set('material_index',mi[fi]); me.polygons.foreach_set('use_smooth',sm[fi])
        ul=me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv',U[li].ravel()); me.update(calc_edges=True); me.validate()
        for m in names: me.materials.append(mats[m])
        o=bpy.data.objects.new(name,me); (coll or bpy.context.scene.collection).objects.link(o)
        if M is not None: o.matrix_world=M
        return o
def xf(P,M): A=np.array(M); return P@A[:3,:3].T+A[:3,3]
def boxuv(P):
    n=np.abs(np.cross(P[:,2]-P[:,0],P[:,3]-P[:,1])); k=n.argmax(1); u=np.where((k==0)[:,None],P[:,:,1],P[:,:,0]); v=np.where((k==2)[:,None],P[:,:,1],P[:,:,2]); return np.stack([u,v],-1)
def T(x=0,y=0,z=0,r=0,s=1): return Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Z')@Matrix.Diagonal((*((s,)*3 if np.isscalar(s) else s),1))

# ---------- профили арок: (x,z) от левой пяты к правой, z от пяты ----------
def four_centred(w,h,r1=.55,phi=50,n=14):
    """персидская (четырёхцентровая) арка"""
    a=w/2; r=r1*a; c1=np.array([-a+r,0.]); ph=math.radians(phi); d=np.array([-math.cos(ph),math.sin(ph)]); j=c1+r*d
    f=lambda R:(lambda c:c[1]+math.sqrt(max(R*R-c[0]**2,0)))(j-d*R)
    lo,hi=a,a*400
    for _ in range(70):
        m=(lo+hi)/2; lo,hi=(m,hi) if f(m)<h else (lo,m)
    R=(lo+hi)/2; c=j-d*R; t=np.linspace(PI,PI-ph,n); A=np.stack([c1[0]+r*np.cos(t),c1[1]+r*np.sin(t)],1)
    x=np.linspace(j[0],0,n)[1:]; Bp=np.stack([x,c[1]+np.sqrt(np.maximum(R*R-(x-c[0])**2,0))],1); L=np.vstack([A,Bp]); return np.vstack([L,(L[:-1]*[-1,1])[::-1]])
def pointed(w,h,n=14):
    a=w/2; c=max((h*h-a*a)/(2*a),0); R=a+c; x=-a*np.cos(np.linspace(0,PI/2,n)); z=np.sqrt(np.maximum(R*R-(x-c)**2,0)); z=z*h/z[-1]; L=np.stack([x,z],1); return np.vstack([L,(L[:-1]*[-1,1])[::-1]])
def rnd(w,n=20): t=np.linspace(PI,0,n+1); return np.stack([w/2*np.cos(t),w/2*np.sin(t)],1)
def foil(w,h,k=5,amp=.09,n=10):
    """фестончатая (многолопастная) арка"""
    b=pointed(w,h,60); L=np.r_[0,np.cumsum(np.hypot(*np.diff(b,axis=0).T))]; s=np.linspace(0,1,k*n+1); p=np.stack([np.interp(s*L[-1],L,b[:,i]) for i in(0,1)],1)
    g=np.gradient(p,axis=0); g/=np.linalg.norm(g,axis=1)[:,None]; nn=np.stack([g[:,1],-g[:,0]],1); q=p+nn*(w*amp*(1-np.abs(np.sin(PI*s*k))**.7))[:,None]
    q[0]=p[0]; q[-1]=p[-1]; q[:,0]=np.maximum.accumulate(q[:,0]); q[:,0]=np.minimum(q[:,0],w/2); q[:,1]=np.maximum(q[:,1],0); return q
ARCH={'four':four_centred,'pointed':pointed,'foil':foil}

class Op:
    """проём: центр u, ширина w, низ z0, пята zs, стрела h, тип"""
    def __init__(s,u,w,z0,zs,h=0,kind='rect',depth=.5,back='glass',rev=None,**k):
        s.u,s.w,s.z0,s.zs,s.h,s.kind,s.depth,s.back,s.rev,s.k=u,w,z0,zs,h,kind,depth,back,rev,k
        if kind=='rect' or h==0: p=np.array([[-w/2,0],[w/2,0]])
        elif kind=='round': p=rnd(w)
        else: p=ARCH[kind](w,h,**k)
        s.p=p*[1,1]+[u,zs]
    def off(s,d):
        """профиль, раздвинутый наружу на d"""
        g=np.gradient(s.p,axis=0) if len(s.p)>2 else np.tile(s.p[1]-s.p[0],(2,1)); g/=np.linalg.norm(g,axis=1)[:,None]+1e-9; n=np.stack([-g[:,1],g[:,0]],1)
        if s.kind=='rect' or s.h==0: q=s.p+[[-d,d],[d,d]]
        else:
            q=s.p+n*d; q[0]=s.p[0]+[-d,0]; q[-1]=s.p[-1]+[d,0]; m=len(q)//2
            if s.kind!='round': q[m,0]=s.p[m,0]; q[m,1]=s.p[m,1]+d*1.12
            if s.kind=='foil':
                b=pointed(s.w+2*d,s.h+d*1.1,60); L=np.r_[0,np.cumsum(np.hypot(*np.diff(b,axis=0).T))]; t=np.linspace(0,1,len(q)); q=np.stack([np.interp(t*L[-1],L,b[:,i]) for i in(0,1)],1)+[s.u,s.zs]
        return q
    def outline(s): return np.vstack([[s.p[0,0],s.z0],s.p,[s.p[-1,0],s.z0]])

class Fr:
    """рамка: u вдоль стены, z вверх, d вглубь стены. R=None – плоская; R – изнутри цилиндра радиуса R (центр o)"""
    def __init__(s,b,o,ang=0,R=None,z=0,step=.6): s.b,s.o,s.a,s.R,s.z,s.step=b,np.array(o,float),ang,R,z,step
    def m(s,u,z,d):
        u,z,d=np.broadcast_arrays(*[np.asarray(k,float) for k in(u,z,d)])
        if s.R is None:
            c,q=math.cos(s.a),math.sin(s.a); return np.stack([s.o[0]+u*c-d*q,s.o[1]+u*q+d*c,z+s.z],-1)   # вглубь = +Y при ang=0
        a=s.a-u/s.R; r=s.R+d; return np.stack([s.o[0]+r*np.cos(a),s.o[1]+r*np.sin(a),z+s.z],-1)
    def _cuts(s,u0,u1,ex=()):
        x=[u0,u1]+[e for e in ex if u0<e<u1]
        if s.R is not None: x+=list(np.linspace(u0,u1,max(2,int(abs(u1-u0)/s.step)+1)))
        x=np.unique(np.round(x,5)); return x
    def rect(s,mat,u0,u1,z0,z1,d=0,uv=None,rep=None):
        """rep=(nu,nv) – растянуть раппорт; иначе UV в метрах"""
        x=s._cuts(u0,u1); P=np.stack([s.m(x,z0,d),s.m(x,z1,d)],0); U=np.stack([np.stack([x,0*x+z0],-1),np.stack([x,0*x+z1],-1)],0)
        if rep: U=(U-[u0,z0])/[u1-u0,z1-z0]*rep
        s.b.grid(mat,P,U,False)
    def wall(s,mat,u0,u1,z0,z1,ops=(),d=0,uvoff=0):
        x=s._cuts(u0,u1,[v for o in ops for v in o.p[:,0]])
        Q=[];U=[]
        for a,b in zip(x[:-1],x[1:]):
            mid=(a+b)/2; segs=[]; 
            for o in ops:
                if o.p[0,0]<mid<o.p[-1,0]: 
                    px,pz=o.p[:,0]+np.arange(len(o.p))*1e-9,o.p[:,1]; segs.append((o.z0,o.z0,np.interp(a+1e-6,px,pz),np.interp(b-1e-6,px,pz)))
            segs.sort(); la=lb=z0
            for za,zb,ta,tb in segs:
                if za>la+1e-6: Q.append([(a,la),(b,lb),(b,zb),(a,za)])
                la,lb=ta,tb
            if z1>min(la,lb)+1e-6: Q.append([(a,la),(b,lb),(b,z1),(a,z1)])
        if Q: Q=np.array(Q); s.b.add(mat,s.m(Q[...,0],Q[...,1],d),Q+[uvoff,0])
        for o in ops: s.reveal(o,mat,d)
    def reveal(s,o,mat,d=0):
        q=o.outline(); rm=o.rev or mat; dd=o.depth
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; P=np.stack([s.m(q[:,0],q[:,1],d),s.m(q[:,0],q[:,1],d+dd)],0); U=np.stack([np.stack([0*L,L],-1),np.stack([0*L+dd,L],-1)],0); s.b.grid(rm,P,U,False)
        if o.z0>s.zfloor: s.b.add(rm,[s.m([q[0,0],q[-1,0],q[-1,0],q[0,0]],o.z0,[d,d,d+dd,d+dd])])
        if o.back: getattr(s,'bk_'+o.back,lambda *a:s.face(o.back,o,d+dd))(o,d+dd)
    zfloor=.05
    def face(s,mat,o,d,rep=None):
        """заполнение проёма материалом"""
        x=np.unique(np.r_[o.p[:,0],s._cuts(o.p[0,0],o.p[-1,0])]); z=np.interp(x,o.p[:,0]+np.arange(len(o.p))*1e-9,o.p[:,1]); P=np.stack([s.m(x,o.z0,d),s.m(x,z,d)],0); U=np.stack([np.stack([x,0*x+o.z0],-1),np.stack([x,z],-1)],0)
        if rep: U=(U-[o.p[0,0],o.z0])/[o.w,o.p[:,1].max()-o.z0]*rep
        s.b.grid(mat,P,U,False)
    def bk_glass(s,o,d):
        s.face('glass_dark',o,d); t=.05; f='frame'; w=o.w; z1=o.zs+(o.h if o.kind!='rect' else 0)
        for u in np.linspace(-w/2,w/2,max(3,int(round(w/.85))+1)): zt=np.interp(o.u+u,o.p[:,0]+np.arange(len(o.p))*1e-9,o.p[:,1]); s.box(f,o.u+u-t,o.u+u+t,o.z0,zt,d-.1,d)
        for z in np.r_[o.z0+t,np.linspace(o.z0,o.zs,max(2,int((o.zs-o.z0)/1.3)+1))[1:]]: s.box(f,o.u-w/2,o.u+w/2,z-t,z+t,d-.085,d)
        if o.h: 
            for k in(.5,): pr=(o.p-[o.u,o.zs])*k+[o.u,o.zs]; s.band(f,pr,pr*1+0,d-.1,d,w=.07)
    def bk_glassblue(s,o,d): s.face('glass_blue',o,d); s.band('gold',o.p,None,d-.08,d,w=-.07)
    def box(s,mat,u0,u1,z0,z1,d0,d1):
        x=s._cuts(u0,u1); n=len(x)
        ring=[(z0,d1),(z0,d0),(z1,d0),(z1,d1)]; P=np.stack([s.m(x,z,d) for z,d in ring],0); L=np.r_[0,d1-d0,d1-d0+z1-z0,2*(d1-d0)+z1-z0]; U=np.stack([np.stack([x,0*x+z0+l-(d1-d0)],-1) for l in L],0); s.b.grid(mat,P,U,False)
        for u in(u0,u1): s.b.add(mat,[s.m(u,[z0,z0,z1,z1],[d0,d1,d1,d0])],[[(d0,z0),(d1,z0),(d1,z1),(d0,z1)]])
    def band(s,mat,p,q=None,d0=-.1,d1=0,w=.3,legs=None,uvrep=None,op=None):
        """архивольт: лента между профилями p и q (или шириной w); legs – опустить до z"""
        if op is not None: p=op.off(.04) if mat=='zigzag' else op.p; q=op.off(w)   # зигзаг не должен совпадать с гранью канта
        elif q is None or q is p or np.allclose(p,q):
            g=np.gradient(p,axis=0); g/=np.linalg.norm(g,axis=1)[:,None]+1e-9; q=p+np.stack([-g[:,1],g[:,0]],1)*w
        if legs is not None: p=np.vstack([[p[0,0],legs],p,[p[-1,0],legs]]); q=np.vstack([[q[0,0],legs],q,[q[-1,0],legs]])
        L=np.r_[0,np.cumsum(np.hypot(*np.diff((p+q)/2,axis=0).T))]; ww=abs(np.hypot(*(q-p)[len(p)//2])); W=np.array([0,0,1,1.])
        k=(uvrep or 1)/(ww); k=1/ww; U=np.stack([np.stack([L*k,0*L+v],-1) for v in(0,0,1,1)],0)
        P=np.stack([s.m(p[:,0],p[:,1],d1),s.m(p[:,0],p[:,1],d0),s.m(q[:,0],q[:,1],d0),s.m(q[:,0],q[:,1],d1)],0); s.b.grid(mat,P,U,False)
    def frame(s,mat,u0,u1,z0,z1,w=.15,pr=.08,d=0,bottom=True):
        s.box(mat,u0,u0+w,z0,z1,d-pr,d); s.box(mat,u1-w,u1,z0,z1,d-pr,d); s.box(mat,u0+w,u1-w,z1-w,z1,d-pr,d)
        if bottom: s.box(mat,u0+w,u1-w,z0,z0+w,d-pr,d)
    def panel(s,mat,fm,u0,u1,z0,z1,w=.12,pr=.07,d=0,scale=None):
        """орнаментальное панно в раме; scale – размер раппорта, м (целое число раппортов)"""
        rep=None
        if scale: sc=scale if not np.isscalar(scale) else (scale,scale); rep=(max(1,round((u1-u0)/sc[0])),max(1,round((z1-z0)/sc[1])))
        s.rect(mat,u0+w*.5,u1-w*.5,z0+w*.5,z1-w*.5,d-.012,rep=rep); s.frame(fm,u0,u1,z0,z1,w,pr,d); s.frame(fm,u0+w*1.7,u1-w*1.7,z0+w*1.7,z1-w*1.7,w*.28,pr*.5,d)
    def cornice(s,mat,u0,u1,z,prof,d=0,ends=True):
        """prof: [(высота, вынос)...] снизу вверх"""
        for h,e in prof: k=e if ends else 0; s.box(mat,u0-k,u1+k,z,z+h,d-e,d+.02); z+=h
        return z
    def at(s,u,z,d): return s.m(u,z,d)

# ---------- тела вращения ----------
def column_prof(h,r,cap=True):
    b=[(r*1.55,0),(r*1.55,r*.5),(r*1.35,r*.55),(r*1.42,r*.75),(r*1.35,r*.95),(r*1.1,r*1.05),(r*1.18,r*1.2),(r*1.05,r*1.35),(r,r*1.5)]
    t=[(r*.93,h-r*2.9),(r*1.08,h-r*2.85),(r*1.08,h-r*2.65),(r*.95,h-r*2.6),(r*1.0,h-r*1.9),(r*1.25,h-r*1.2),(r*1.6,h-r*.7),(r*1.62,h-r*.45)]; return b,t
def column(b,x,y,z,h,r,shaft='marble_white',cap='gold',base=None,n=28,plinth=True):
    B0,Tp=column_prof(h,r); base=base or cap; c=(x,y,z)
    b.lathe(base,[(0,0)]+B0,n,c); b.lathe(shaft,[B0[-1],(r,h*.35),Tp[0]],n,c); b.lathe(cap,Tp,n,c)
    for k in range(0 if LITE else 8):  # листья капители
        a=k*PI/4; b.lathe(cap,[(0,0),(r*.28,r*.25),(r*.2,r*.9),(0,r*1.25)],6,(x+math.cos(a)*r*1.05,y+math.sin(a)*r*1.05,z+h-r*2.3))
    e=r*1.75; b.box(cap,(x-e,y-e,z+h-r*.45),(x+e,y+e,z+h))
    if plinth: e=r*1.8; b.box(base,(x-e,y-e,z),(x+e,y+e,z+r*.45))
def dome_prof(R,H,n=40,bulge=.03,lip=True):
    """слегка луковичный профиль"""
    t=np.linspace(0,PI/2,n); r=R*(np.cos(t)*(1+bulge*4*np.sin(t)*np.cos(t))); z=H*(np.sin(t)*.94+.06*np.sin(t)**6); return np.stack([np.maximum(r,0),z],1)
def finial(b,x,y,z,s,mat='gold'):
    p=[(0.001,0),(.5,0),(.55,.12),(.25,.3),(.16,.5),(.3,.75),(.42,1.0),(.3,1.25),(.12,1.4),(.1,1.55),(.2,1.72),(.27,1.9),(.18,2.08),(.07,2.2),(.06,2.6),(.11,2.75),(.05,2.9),(.03,3.5),(0.001,4.2)]
    b.lathe(mat,[(r*s,q*s) for r,q in p],20,(x,y,z))
def dome(b,x,y,z,R,H,mat='dome',seg=8,n=96,fin=None,drum=None,drum_mat='stone_p',lip=1.14):
    if drum: b.lathe(drum_mat,[(R*(lip-.04),0),(R*(lip-.04),drum*.55),(R*lip,drum*.6),(R*lip,drum*.75),(R*1.05,drum*.8),(R*1.05,drum)],n,(x,y,z)); z+=drum
    b.lathe('gold',[(R*1.0,-.02),(R*1.035,0),(R*1.035,R*.03),(R*1.0,R*.04)],n,(x,y,z)); b.lathe(mat,dome_prof(R,H),n,(x,y,z),uv=(seg,1)); finial(b,x,y,z+H*.995,fin or R*.085)
