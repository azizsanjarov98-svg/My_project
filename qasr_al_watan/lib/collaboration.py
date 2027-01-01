"""Зал Spirit of Collaboration: круглый зал саммитов, 12 люнетов, хрустальная люстра."""
import bpy, math, numpy as np
from geo import *; import mats as MT
R=20; N=12; Z0=13; AP=14.5; EXP=.0; PLY=-11.4
def wallring(b):
    f=Fr(b,(0,0),PI/2,R,0,.5); C=2*PI*R; s=C/N; f.b=b
    f.wall('plaster_gold',0,C,0,Z0)
    for i in range(N):
        c=i*s; north=i==0; a0,a1=c-s/2,c+s/2
        # цоколь из дерева с орнаментом
        f.box('wood',a0+.9,a1-.9,0,4.2,-.16,0); k=3; w=(s-2.2)/k
        for j in range(k):
            u=a0+1.1+j*w; f.panel('hex_wood','wood',u+.08,u+w-.08,1.5,3.7,.12,.07,-.16,(.8,1.38)); f.panel('wood_dark','wood',u+.08,u+w-.08,.25,1.35,.1,.06,-.16)
        if i in(2,4,8,10):   # двери
            f.box('bronze',c-1.0,c+1.0,0,3.3,-.22,0); f.panel('wood_dark','gold_matte',c-.92,c-.02,.05,3.2,.1,.05,-.22); f.panel('wood_dark','gold_matte',c+.02,c+.92,.05,3.2,.1,.05,-.22)
        f.box('gold_matte',a0+.9,a1-.9,4.2,4.36,-.28,0); f.box('wood',a0+.9,a1-.9,4.36,4.6,-.2,0)
        # верхнее поле
        if north:
            f.box('wood',c-3.6,c+3.6,0,10.2,-.35,0); 
            for u,w_ in((-2.35,1.9),(2.35,1.9)): f.panel('grey_cloth','gold_matte',c+u-w_/2,c+u+w_/2,4.4,9.3,.16,.1,-.35)
            f.panel('star_brown','gold',c-1.2,c+1.2,.3,4.3,.16,.12,-.35,1.0); f.panel('arab_blue','gold',c-.95,c+.95,5.2,8.2,.2,.14,-.35,1.5); o=Op(c,2.9,4.7,8.4,1.3,'pointed'); f.band('gold',None,op=o,w=.2,d0=-.55,d1=-.35,legs=4.7)
        else:
            for u,w_,m in((-3.1,1.5,'plaster_w'),(0,3.9,'grey_cloth'),(3.1,1.5,'plaster_w')): f.panel(m,'wood',c+u-w_/2,c+u+w_/2,4.9,10.0,.14,.1,0)
            f.box('black',c-1.15,c+1.15,6.5,7.9,-.16,-.02); f.box('screen',c-1.1,c+1.1,6.55,7.85,-.17,-.15)
        # антаблемент
        f.box('wood',a0,a1,10.3,10.55,-.3,0); f.rect('star_gold',a0,a1,10.55,11.5,-.05,rep=(10,1)); f.box('wood',a0,a1,11.5,11.8,-.45,0); f.box('gold_matte',a0,a1,11.8,11.95,-.6,0); f.box('wood',a0,a1,11.95,12.15,-.8,0); f.box('cove',a0+.3,a1-.3,12.16,12.2,-.7,-.45)
        # пилястры: пара мраморных колонн на пьедестале + деревянные лопатки
        f.box('wood',a0-.95,a0+.95,0,10.3,-.22,0); f.box('wood',a0-.9,a0+.9,0,1.25,-1.0,0); f.box('gold_matte',a0-.98,a0+.98,1.25,1.4,-1.08,0)
        for e in(-.45,.45): p=f.at(a0+e,0,-.62); column(b,p[0],p[1],1.4,8.9,.27,'marble_white','gold',n=20)
        f.box('wood',a0-1,a0+1,10.3,12.15,-1.05,0); f.box('gold_matte',a0-1.08,a0+1.08,11.9,12.1,-1.15,0); f.panel('gird_gold','gold',a0-.75,a0+.75,12.2,14.3,.12,.07,-.75,(.8,1.38)); f.box('plaster_gold',a0-.8,a0+.8,12.15,14.4,-.75,0); f.box('gold',a0-1.0,a0+1.0,14.4,14.75,-1.05,0); f.box('gold_matte',a0-.9,a0+.9,12.15,12.4,-.95,0)
def vault(b):
    s=2*PI*R/N; W=8.9; f=Fr(b,(0,0),PI/2,R,0,.4); pr=pointed(W,8.4,24); zd=lambda r:Z0+AP*np.sqrt(np.maximum(1-(r/R)**2,0)); rd=lambda z:R*np.sqrt(np.maximum(1-((z-Z0)/AP)**2,0))
    for i in range(N):
        c=i*s; u=np.r_[-s/2,pr[:,0],s/2]; a=np.r_[0,pr[:,1],0]; th=PI/2-(c+u)/R; rs=rd(Z0+a)
        q=np.linspace(0,1,7)[:,None]; r=R+(rs-R)*q; rise=a*0; P=np.stack([r*np.cos(th),r*np.sin(th),np.broadcast_to(Z0+a+rise,r.shape)],-1); L=np.r_[0,np.cumsum(np.hypot(np.diff(u),np.diff(a)))]
        b.grid('gird_blue',P[:,1:-1],np.stack([np.broadcast_to(L,r.shape),R-r],-1)[:,1:-1],True)
        # свод
        rc=5.2; q=np.linspace(0,1,26)[:,None]; r=rs+(rc-rs)*q; z=zd(r); P=np.stack([r*np.cos(th),r*np.sin(th),z],-1); U=np.stack([np.broadcast_to(u/s*10+.5,r.shape),(R-r)*.95],-1); b.grid('vault',P,U,True)
        cr=np.stack([rs*np.cos(th),rs*np.sin(th),Z0+a],-1)[1:-1]; b.tube('gold',cr,.13,8); f.band('gold',pr*.975+[c,Z0],pr*1.03+[c,Z0],-.25,.05); f.band('gird_gold',pr*.915+[c,Z0],pr*.98+[c,Z0],-.1,.05)
        for e in(-1,1):  # рёбра
            t=th[0]+e*.018; r=np.linspace(R-.05,rc,40); b.tube('gold',np.stack([r*np.cos(t),r*np.sin(t),zd(r)-.03],1),.075,6)
        # драпировка люнета
        o=Op(c,W-.3,Z0-.9,Z0,8.1,'pointed')
        if i==0:
            f.face('gird_gold',o,.06); 
            for k,h in((-2.7,4.2),(0,6.0),(2.7,4.2)): q2=Op(c+k,2.3,Z0-.5,Z0+h*.45,h*.28,'pointed'); f.face('star_brown',q2,0.0); f.band('gold',None,op=q2,w=.16,d0=-.12,legs=q2.z0)
            t=np.linspace(0,2*PI,41); [f.band('gold',np.stack([c+rr*np.cos(t),Z0+1.0+rr*np.sin(t)],1),None,-.35,-.05,w=.14) for rr in(1.25,.95,.35)]
            d=np.stack([c+1.3*np.cos(t),Z0+1+1.3*np.sin(t)],1); b.grid('arab_blue',np.stack([f.m(d[:,0],d[:,1],-.15),f.m(d[:,0]*0+c,d[:,1]*0+Z0+1,-.15)]),np.stack([d-[c,0],d*0]),False)
        else:
            x=np.linspace(-W/2+.15,W/2-.15,241); n=18
            for j in range(n*2):
                xs=x[int(j*240/(2*n)):int((j+1)*240/(2*n))+1]; zt=np.interp(c+xs,o.p[:,0]+np.arange(len(o.p))*1e-9,o.p[:,1]); d=.25+.11*np.sin(np.linspace(0,PI,len(xs)))*(1 if j%2 else -1); b.grid('navy' if j%2 else 'silk_white',np.stack([f.m(c+xs,Z0-.9,d),f.m(c+xs,zt,d)]),None,True)
    b.lathe('gold',[(5.35,zd(5.2)-.05),(5.2,zd(5.2)-.3),(4.9,zd(5.2)-.35),(4.8,zd(5.2)-.1)],96); b.lathe('arab_blue',[(4.8,zd(5.2)-.1),(2.0,zd(2))],96,uv=(12,2)); b.lathe('cove',[(4.86,zd(5.2)-.33),(5.1,zd(5.2)-.36)],96); b.lathe('gold',[(2.1,zd(2)-.05),(1.9,zd(2)-.3),(.4,zd(2)-.2),(0.01,zd(2)-.2)],48)
def beads(b,prof,sp=.15,size=.066,seed=1,mat='crystal'):
    """хрустальные подвески-октаэдры вдоль профиля вращения"""
    r=np.random.default_rng(seed); p=np.array(prof,float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; C=[]
    for k,l in enumerate(np.arange(0,L[-1],sp)):
        rr,z=np.interp(l,L,p[:,0]),np.interp(l,L,p[:,1]); m=max(6,int(2*PI*rr/sp)); a=(np.arange(m)+.5*(k%2))*2*PI/m; C.append(np.stack([rr*np.cos(a),rr*np.sin(a),0*a+z],1))
    C=np.vstack(C); n=len(C); s=size*r.uniform(.8,1.2,(n,1)); up=np.array([0,0,1.])*s*1.5; a=r.uniform(0,6.28,n); x=np.stack([np.cos(a),np.sin(a),0*a],1)*s; y=np.stack([-np.sin(a),np.cos(a),0*a],1)*s; E=[x,y,-x,-y]
    for k in range(4):
        A,Bq=C+E[k],C+E[(k+1)%4]; b.add(mat,np.stack([A,Bq,C+up,C+up],1),np.zeros((n,4,2))); b.add(mat,np.stack([Bq,A,C-up,C-up],1),np.zeros((n,4,2)))
    return n
def chandelier(b,z=11.2):
    """ярусная чаша Ø~11 м"""
    n=0; c=lambda r0,z0,r1,z1,bul,k=18:[(r0+(r1-r0)*t+bul*math.sin(PI*t),z0+(z1-z0)*t-bul*.55*math.sin(PI*t)) for t in np.linspace(0,1,k)]
    T_=[c(.05,0,1.35,1.15,.28),c(1.05,1.25,3.5,3.4,.62),c(2.9,3.5,5.1,5.9,.62),c(3.4,6.6,4.0,7.7,.25),c(2.2,7.9,2.8,8.9,.2),c(1.1,9.1,1.6,10,.15)]
    for i,p in enumerate(T_):
        q=[(r,z+h) for r,h in p]; n+=beads(b,q,.14 if i>0 else .11,.062,i); b.lathe('crystal_core',[(max(r-.22,.01),h+.06) for r,h in q],72); r,h=q[-1]
        for dz,dr in((.0,.0),(.16,.09)): b.lathe('gold',[(r-.12+dr,h+.02+dz),(r+.10+dr,h+.0+dz),(r+.13+dr,h+.12+dz),(r-.10+dr,h+.15+dz)],96)
        n+=beads(b,[(r+.10,h-.55),(r+.10,h)],.13,.055,i+9)
    for rr,h,m,hh in((5.75,z+6.1,28,.95),(5.15,z+7.2,24,.9),(4.15,z+8.2,20,.85),(3.0,z+9.2,14,.8)):   # свечные плафоны
        b.tube('gold',[(rr*math.cos(a),rr*math.sin(a),h-.12) for a in np.linspace(0,2*PI,97)],.06,6)
        for k in range(m):
            a=k*2*PI/m; p=(rr*math.cos(a),rr*math.sin(a),h); b.lathe('gold',[(.01,-.35),(.10,-.25),(.24,-.05),(.26,.02),(.05,.05)],10,p); b.lathe('candle',[(.19,.03),(.235,hh*.5),(.20,hh)],12,p); b.lathe('gold',[(.21,hh),(.25,hh+.03),(.2,hh+.06)],12,p)
            b.tube('gold',[p[:2]+(h-.2,),(p[0]*.8,p[1]*.8,h-.45),(p[0]*.6,p[1]*.6,h-.1)],.035,5)
    b.lathe('gold',[(.5,z+9.8),(.35,z+10.4),(.14,z+10.8),(.10,z+16.3)],20); return n
def chair(M):
    b=B(); 
    b.box('leather',(-.36,-.30,.34),(.36,.34,.50)); P=[]
    for t in np.linspace(0,1,7): P.append([(x,.30+.05*t+.10*t*t+.05*(x/.36)**2*-1,.44+.72*t-(.05*(x/.36)**4 if t==1 else 0)) for x in np.linspace(-.36,.36,9)])
    P=np.array(P); Bk=P+[0,.13,0]; b.grid('leather',P); b.grid('leather',Bk); 
    for e in(np.s_[-1],): b.grid('leather',np.stack([P[e],Bk[e]]))
    for e in(0,-1): b.grid('leather',np.stack([P[:,e],Bk[:,e]]))
    for s in(-1,1): b.box('leather',(s*.43-.07,-.30,.30),(s*.43+.07,.40,.68)); b.box('wood_dark',(s*.43-.06,-.32,.66),(s*.43+.06,.38,.71)); b.box('wood_dark',(s*.43-.05,-.28,0),(s*.43+.05,-.20,.32)); b.box('wood_dark',(s*.43-.05,.30,0),(s*.43+.05,.38,.32))
    return b.obj('Кресло',M)
def furniture(b,M):
    co=bpy.context.scene.collection; ch=chair(M); ch.location=(0,0,-20); ch.hide_render=True
    def desk(r,h=.80):
        a0=math.asin((PLY+.9)/r) if r>abs(PLY+.9) else -PI/2+.16; A0,A1=a0,PI-a0
        K=dict(a0=A0,a1=A1); b.lathe('wood',[(r,0),(r,h)],120,**K); b.lathe('wood_dark',[(r-.05,h),(r-.05,h+.05),(r+.75,h+.05),(r+.75,h),(r-.05,h)],120,smooth=False,**K); b.lathe('gold_matte',[(r-.015,h-.14),(r-.015,h-.10)],120,**K); b.lathe('gold_matte',[(r-.015,.10),(r-.015,.14)],120,**K)
        for k in range(int((A1-A0)*r/1.25)): a=A0+(k+.5)*1.25/r; g=Fr(b,(r*math.cos(a),r*math.sin(a)),a-PI/2); g.panel('hex_wood','gold_matte',-.52,.52,.18,h-.18,.05,.03,0,(.5,.866))
        for k in range(int((A1-A0)*r/2.5)): a=A0+(k+.5)*2.5/r; c=(r+.28)*math.cos(a),(r+.28)*math.sin(a); b.tube('black',[(c[0],c[1],h+.05),(c[0]*.998,c[1]*.998,h+.3),(c[0]*.99,c[1]*.99,h+.42)],.008,5)
    def chairs(r):
        m=int(2*PI*r/1.18)
        for k in range(m):
            a=PI/2+k*2*PI/m; x,y=r*math.cos(a),r*math.sin(a)
            if y>PLY+1.1: q=bpy.data.objects.new('Кресло',ch.data); q.matrix_world=T(x,y,.0,a-PI/2); co.objects.link(q)
    desk(10.9); chairs(12.35); desk(13.5); chairs(14.95); chairs(16.9)
    # центральный подиум
    b.lathe('wood',[(3.1,0),(3.1,.34),(3.2,.36),(3.2,.44),(0.01,.44)],96,smooth=False); b.lathe('gold_matte',[(3.12,.10),(3.12,.16)],96); b.add('dais',[[(-3.15,-3.15,.446),(3.15,-3.15,.446),(3.15,3.15,.446),(-3.15,3.15,.446)]],[[(.14,.14),(.86,.14),(.86,.86),(.14,.86)]]) if False else b.lathe('dais',[(3.16,.446),(0.01,.446)],96,uv=(1,1))
def platform(b):
    x=math.sqrt(R*R-PLY*PLY); a=np.linspace(-PI+math.asin(-PLY/R),-math.asin(-PLY/R),60); arc=np.stack([R*np.cos(a),R*np.sin(a)],1); z=.62
    b.grid('blue_tile',np.stack([np.c_[arc,arc[:,0]*0+z],np.c_[arc[:,0],0*arc[:,0]+PLY,arc[:,0]*0+z]]),np.stack([arc,np.c_[arc[:,0],0*arc[:,0]+PLY]]),False); b.box('navy_gloss',(-x,PLY-.05,0),(x,PLY,z)); b.box('gold_matte',(-x,PLY-.07,z-.05),(x,PLY+.02,z+.012))
    for h in(.35,.70,1.05): b.tube('bronze_l',[(-x,PLY-.22,z+h),(x,PLY-.22,z+h)],.022 if h<1 else .032,8)
    for k in np.linspace(-x+.3,x-.3,17): b.box('bronze_l',(k-.025,PLY-.25,z),(k+.025,PLY-.19,z+1.05))
    for cx in(-7.5,-2.6,2.6,7.5):   # пюпитры
        for s in(-1,1): b.tube('bronze_l',[(cx+s*.75,PLY-.7,z),(cx+s*.5,PLY-.55,z+.95)],.025,6); b.tube('bronze_l',[(cx+s*.35,PLY-.35,z),(cx+s*.5,PLY-.55,z+.95)],.025,6)
        M=T(cx,PLY-.6,z+1.02)@Matrix.Rotation(.42,4,'X'); b.box('wood_dark',(-.85,-.34,-.03),(.85,.34,.02),M); b.box('screen',(-.78,-.28,.02),(.78,.28,.03),M)
def extra(M):
    mk=MT.mk; M['plaster_gold']=mk('plaster_gold2',color=(.72,.61,.45),rough=.5); M['wood']=mk('wood_hall',tex='wood',scale=(1.6,1.6),rough=.3,coat=.3,tint=(1.0,1.08,1.18)); M['leather']=mk('leather_hall',tex='leather',scale=(.6,.6),tint=(2.3,1.75,1.35),rough=.42); M['grey_cloth']=mk('grey_cloth2',color=(.42,.42,.43),rough=.9); M['plaster_w']=mk('plaster_w',tex='gird_gold',scale=(.9,1.56),rough=.6,bump=.3,tint=(.95,.90,.78)); M['hex_wood']=mk('hex_wood',tex='hex_beige',scale=(1,1),rough=.35,bump=.6,tint=(.88,.72,.52)); M['vault']=mk('vault',tex='star_gold',scale=(1,1),rough=.5,metal='map',bump=.6,tint=(.80,.76,.70))
    M['crystal']=mk('crystal2',color=(1,.95,.88),rough=.03,metal=0,trans=.75,ior=1.7,spec=1,emit=.10,ecol=(1,.74,.47)); M['crystal_core']=mk('crystal_core',color=(1,.8,.6),emit=.95,ecol=(1,.66,.38)); M['candle']=mk('candle',color=(1,.85,.65),emit=3,ecol=(1,.72,.42)); M['blue_tile']=mk('blue_tile',tex='marble_blue',scale=(2.4,2.4),rough=.10,coat=.4,tint=(.55,.65,1)); M['navy_gloss']=mk('navy_gloss',color=(.01,.02,.09),rough=.2); M['bronze_l']=mk('bronze_l',color=(.42,.28,.14),rough=.3,metal=1); M['dais']=mk('dais',tex='star_brown',scale=(.05,.5),rough=.15,coat=.5,tint=(.8,.55,.35)); M['silk_white']=mk('silk2',color=(.55,.64,.78),rough=.6,sheen=.3)
def build(M):
    extra(M); b=B(); wallring(b); b.obj('Стены',M); b=B(); vault(b); b.obj('Свод',M); b=B(); print('crystals',chandelier(b)); b.obj('Люстра',M)
    b=B(); b.add('carpet_ring',[[(-16,-16,0),(16,-16,0),(16,16,0),(-16,16,0)]],[[(0,0),(1,0),(1,1),(0,1)]]); b.lathe('carpet_geo',[(16,0.002),(R,.002)],96); furniture(b,M); platform(b); b.obj('Пол и мебель',M)
def lights(light,world):
    world(flat=(.9,.93,1),strength=.02); W=(1,.86,.68); s=2*PI/N
    light('POINT','люстра',(0,0,9.6),2600,W,2.5); light('AREA','люстра-вниз',(0,0,10.6),3600,W,7,(0,0,0)); light('POINT','люстра-верх',(0,0,22.5),2600,W,1.5)
    for i in range(N):
        a=PI/2-i*s; light('SPOT','люнет',(17.8*math.cos(a),17.8*math.sin(a),12.6),650,(.90,.94,1),.5,(Vector((21*math.cos(a),21*math.sin(a),18))-Vector((17.8*math.cos(a),17.8*math.sin(a),12.6))).to_track_quat('-Z','Y').to_euler(),spot=2.3)
        light('SPOT','стена',(15.5*math.cos(a),15.5*math.sin(a),12.4),640,(1,.86,.66),.4,(Vector((20*math.cos(a),20*math.sin(a),6))-Vector((15.5*math.cos(a),15.5*math.sin(a),12.4))).to_track_quat('-Z','Y').to_euler(),spot=1.9)
