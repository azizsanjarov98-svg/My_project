import numpy as np, math
from geo import *
def palm(mats,seed=0,H=8.5,name='palm',lite=False):
    r=np.random.default_rng(seed); b=B(); z=np.linspace(0,H,46); w=.27+.07*np.exp(-z*1.3)+.035*(np.arange(46)%2)+.10*smooth01((z-H+1.2)/1.2)
    b.lathe('bark',np.stack([w,z],1),12); nf=38 if lite else 64
    for k in range(nf):
        el=math.radians(78-118*(k/nf)**.9+r.normal(0,5)); az=k*2.39996+r.normal(0,.12); L=3.7*r.uniform(.88,1.08); n=13 if lite else 34; t=np.linspace(0,1,n)
        e=el-1.25*t**1.5*(.8+.4*math.cos(el)); dx=np.cumsum(np.cos(e))*L/n; dz=np.cumsum(np.sin(e))*L/n
        p=np.stack([dx*math.cos(az),dx*math.sin(az),H+dz],1); lite or b.tube('frond',p[::3],np.linspace(.035,.006,len(p[::3])),4)
        side=np.array([-math.sin(az),math.cos(az),0]); tg=np.gradient(p,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; up=np.cross(tg,side); up*=np.sign(up[:,2:3]+1e-6)
        i=np.arange(3,n); l=(.62*np.sin(PI*np.clip(t[i]*.86+.13,0,1))**.7)[:,None]
        for s in(1,-1):
            for o in((0,) if lite else (0,.5)):
                q=p[i]+(tg[i]*L/n*o); d=side*s*.80+tg[i]*.55+up[i]*(.32+r.normal(0,.12,(len(i),1))); d/=np.linalg.norm(d,axis=1)[:,None]; d=d*l; wv=tg[i]*(.17 if lite else .022); m=q+d*.5; e2=q+d+np.array([0,0,-1])*l*.16
                b.add('frond',np.stack([q-wv,m-wv*1.3,e2,m+wv*1.3],1),np.zeros((len(i),4,2)))
    return b.obj(name,mats)
def smooth01(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def leaves(b,c,n,size,r,mat='leaf'):
    v=r.normal(size=(n,3)); v/=np.linalg.norm(v,axis=1)[:,None]; w=np.cross(v,r.normal(size=(n,3))); w/=np.linalg.norm(w,axis=1)[:,None]; s=size*r.uniform(.6,1.3,(n,1))
    b.add(mat,np.stack([c-v*s,c+w*s*.45,c+v*s,c-w*s*.45],1),np.zeros((n,4,2)))
def tree(mats,seed=1,name='tree',R=1.5,H=1.9,lite=False):
    r=np.random.default_rng(seed); b=B(); b.lathe('bark',[(.13,0),(.1,H)],8); n=1100 if lite else 9000; v=r.normal(size=(n,3)); v/=np.linalg.norm(v,axis=1)[:,None]; rad=R*(1-.28*r.random(n)**2.2)*(1+.06*np.sin(v[:,0]*9)*np.cos(v[:,2]*8)); leaves(b,v*rad[:,None]+[0,0,H+R*.75],n,.26 if lite else .085,r)
    b.lathe('leaf_dark',[(0.01,-R*.8),(R*.55,-R*.55),(R*.8,0),(R*.55,R*.55),(.01,R*.8)],16,(0,0,H+R*.75)); return b.obj(name,mats)
def hedge(mats,name='hedge',L=4,W=1.6,H=1.1,seed=2,lite=False):
    r=np.random.default_rng(seed); b=B(); n=700 if lite else 9000; f=r.integers(0,5,n); p=r.random((n,3))*[L,W,H]-[L/2,W/2,0]; d=.10*r.random(n)**2
    p[f==0,2]=H-d[f==0]; p[f==1,1]=-W/2+d[f==1]; p[f==2,1]=W/2-d[f==2]; p[f==3,2]=H-d[f==3]; p[f==4,0]=np.sign(p[f==4,0])*(L/2-d[f==4]); leaves(b,p,n,.2 if lite else .07,r)
    b.box('leaf_dark',(-L/2+.1,-W/2+.1,0),(L/2-.1,W/2-.1,H-.1)); return b.obj(name,mats)
def inst(o,M,coll): import bpy; q=bpy.data.objects.new(o.name,o.data); q.matrix_world=M; coll.objects.link(q); return q
