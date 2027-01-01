"""Большой зал: квадрат 54 м, купол Ø37 м, вершина 60 м."""
import bpy, math, numpy as np
from geo import *; import mats as MT
A=27; ZC=25; R=18.5; EXP=-.55
def podium(b,fr,u0,u1,H=9.4,pr=1.7):
    """мраморный цоколь с панно и угловыми колонками"""
    fr.box('marble_white',u0,u1,0,H,-pr,0); w=u1-u0
    for z,h,e in((0,.55,.22),(.55,.25,.12),(H-1.15,.18,.10),(H-.55,.25,.16),(H-.3,.3,.30)): fr.box('gold_matte' if h<.2 or h==.25 and z>1 else 'marble_beige',u0-e,u1+e,z,z+h,-pr-e,0)
    n=max(1,round(w/3.1)); s=(w-.9)/n
    for i in range(n):
        a=u0+.45+i*s+.18; c=a+s-.36; fr.panel('gird_gold' if i%2==0 else 'star_gold','gold',a,c,3.75,H-1.45,.16,.09,-pr,1.3 if i%2 else (1.15,1.99)); fr.panel('gird_blue','marble_brown',a,c,1.05,3.35,.16,.08,-pr,(1.0,1.73)); fr.frame('gold',a-.04,c+.04,1.0,3.4,.05,.12,-pr)
    for u in(u0,u1):
        p=fr.at(u,0,-pr); column(b,p[0],p[1],.8,H-1.5-.8+.55,.26,'marble_brown','gold',n=20)
    for sg,u in((-1,u0),(1,u1)):   # боковые грани
        q=fr.at(u,0,0)[:2]; ang=fr.a+(PI/2 if sg>0 else -PI/2); g=Fr(b,q,ang); a,c=(-pr+.35,-.25) if sg>0 else (.25,pr-.35); g.panel('gird_gold','gold',a,c,3.75,H-1.45,.14,.08,0,(1.15,1.99)); g.panel('gird_blue','marble_brown',a,c,1.05,3.35,.14,.08,0,(1,1.73))
def doorleaf(b,fr,u,w,h,d):
    for s in(-1,1):
        a,c=sorted((u+s*.02,u+s*w/2)); fr.box('wood',a,c,0,h,d-.10,d); 
        for z0,z1 in((.25,h*.30),(h*.33,h*.72),(h*.75,h-.2)): fr.panel('star_brown','gold_matte',a+.12,c-.12,z0,z1,.09,.05,d-.10,.62)
    fr.b.lathe('gold',[(0,-.35),(.035,-.33),(.035,.33),(0,.35)],8,tuple(fr.at(u+.14,h*.42,d-.2)))
    fr.b.lathe('gold',[(0,-.35),(.035,-.33),(.035,.33),(0,.35)],8,tuple(fr.at(u-.14,h*.42,d-.2)))
def side(b,fr):
    big=Op(0,14,0,9.9,9.2,'pointed',2,None,'marble_beige'); sm=[Op(s*18.3,8.4,0,11.6,5.6,'pointed',2,None,'marble_beige') for s in(-1,1)]
    fr.wall('plaster',-A,A,0,ZC,[big]+sm)
    # центральная арка: алфиз, тимпан, зигзаг-архивольт
    fr.wall('arab_brown',-10.6,10.6,9.9,22.2,[Op(0,19,9.9,9.9,11.6,'pointed',.01,None)],-.10); fr.frame('gold',-11.0,11.0,9.4,22.6,.4,.32,bottom=False); fr.frame('marble_white',-11.75,11.75,9.4,23.35,.7,.18,bottom=False); fr.frame('gold',-11.95,11.95,9.4,23.55,.16,.25,bottom=False)
    fr.band('zigzag',None,op=big,w=2.25,d0=-.28); fr.band('gold',None,op=big,w=.28,d0=-.42); q=Op(0,14+4.5,0,9.9,9.2+2.45,'pointed'); fr.band('gold',q.p,None,-.42,0,w=.26); q=Op(0,14+5.1,0,9.9,9.2+2.8,'pointed'); fr.band('marble_white',q.p,None,-.25,0,w=.5)
    for o in sm:
        fr.wall('gird_gold',o.u-6.0,o.u+6.0,11.6,20.2,[Op(o.u,11.2,11.6,11.6,7.4,'pointed',.01,None)],-.08); fr.frame('gold',o.u-6.25,o.u+6.25,11.3,20.5,.26,.26,bottom=False)
        fr.band('zigzag',None,op=o,w=1.35,d0=-.22); fr.band('gold',None,op=o,w=.2,d0=-.34); q=Op(o.u,8.4+2.7,0,11.6,5.6+1.5,'pointed'); fr.band('gold',q.p,None,-.34,0,w=.2)
        for s in(-1,1):   # импосты под концами архивольтов
            u0,u1=sorted((o.u+s*4.2,o.u+s*6.3)); fr.box('marble_beige',u0,u1,11.2,11.58,-.44,0); fr.box('gold',u0,u1,11.58,11.68,-.52,0); fr.box('gold',u0,u1,11.1,11.2,-.32,0)
        for z0,z1 in((21.2,23.1),): fr.panel('arab_cream','gold',o.u-6.1,o.u+6.1,z0,z1,.14,.1,0,1.9)
    # цоколи
    for s in(-1,1):
        for a,c in((7.35,13.75),(22.9,A)): u0,u1=sorted((s*a,s*c)); podium(b,fr,u0,u1)
        for a in(7.9,13.3): # колонны второго яруса
            p=fr.at(s*a,0,-.75); column(b,p[0],p[1],9.4,2.6,.24,'marble_brown','gold',n=18)
    # антаблемент
    fr.rect('arab_cream',-A,A,23.75,24.6,-.06,rep=(28,.45)); fr.cornice('gold',-A,A,23.55,[(.12,.18)],ends=False); fr.cornice('gold',-A,A,24.55,[(.14,.3),(.2,.5)],ends=False)
    # центральный неф
    D=17; 
    for s in(-1,1):
        o=fr.at(s*8.2,0,0)[:2]; g=Fr(b,o,fr.a+(PI/2 if s>0 else -PI/2)) ; rng=(0,D) if s<0 else (-D,0)
        g=Fr(b,o,fr.a-(PI/2)*s); a,c=(0,D) if s<0 else (0,D)
        # u вдоль глубины
        uu=lambda d:-d if s>0 else d
        g=Fr(b,o,fr.a-PI/2*s); L0,L1=sorted((uu(2),uu(D)))
        ap=Op(uu(9.5),4.4,0,5.2,2.9,'foil',1.0,'marble_beige'); g.wall('marble_white',L0,L1,0,10.6,[ap]); g.band('zigzag',None,op=ap,w=.75,d0=-.14); g.band('gold',None,op=ap,w=.12,d0=-.2,legs=0)
        for d0,d1 in((2.6,6.2),(12.8,16.4)): u0,u1=sorted((uu(d0),uu(d1))); g.panel('gird_gold','gold',u0,u1,3.9,8.9,.16,.09,0,(1.1,1.9)); g.panel('gird_blue','marble_brown',u0,u1,1.0,3.5,.16,.09,0,(1,1.73))
        g.box('gold',L0,L1,9.6,9.75,-.18,0); g.box('gold',L0,L1,10.3,10.6,-.4,0); g.box('cove',L0,L1,10.62,10.70,-.3,-.1); g.box('marble_beige',L0,L1,0,.6,-.12,0)
        for d in(2.6,6.6,12.4,16.5): p=g.at(uu(d),0,-.25); column(b,p[0],p[1],0,9.6,.3,'marble_brown','gold',n=20)
    prof=pointed(16.4,9.6,20); ds=np.linspace(2,D,16); P=np.stack([fr.m(prof[:,0],prof[:,1]+10.6,d) for d in ds],1); L=np.r_[0,np.cumsum(np.hypot(*np.diff(prof,axis=0).T))]; U=np.stack([np.stack([0*L+d,L],-1) for d in ds],1); b.grid('gird_gold',P,U,False)
    for d in(2.3,7.2,12.1,16.6): fr.band('gold',prof*[.97,.97]+[0,10.6],None,d-.25,d+.25,w=.3); fr.band('marble_white',prof*[.95,.95]+[0,10.6],None,d-.45,d+.45,w=.25)
    # торцевая стена с тремя дверями
    O=[Op(0,3.4,0,4.1,2.0,'foil',.7,None,'marble_brown')]+[Op(s*5.1,2.3,0,3.6,1.4,'foil',.7,None,'marble_brown') for s in(-1,1)]
    fr.wall('marble_white',-8.3,8.3,0,21,O,D-.05)
    for o in O: fr.band('zigzag',None,op=o,w=.6,d0=D-.2,d1=D); fr.band('gold',None,op=o,w=.12,d0=D-.28,d1=D,legs=0); fr.face('star_gold',Op(o.u,o.w,o.zs-.3,o.zs,o.h,'foil'),D+.6); doorleaf(b,fr,o.u,o.w,o.zs-.3,D+.65)
    ea=Op(0,12.6,7.2,9.6,7.6,'pointed'); fr.face('gird_gold',ea,D-.10); fr.band('zigzag',None,op=ea,w=1.0,d0=D-.3,d1=D); fr.band('gold',None,op=ea,w=.2,d0=D-.4,d1=D)
    t=np.linspace(0,2*PI,49); 
    for r,m in((2.0,'gold'),(1.3,'gold'),(.5,'gold')): fr.band(m,np.stack([r*np.cos(t),11.4+r*np.sin(t)],1),None,D-.3,D,w=.14)
    b2=np.stack([1.95*np.cos(t),11.4+1.95*np.sin(t)],1); P=np.stack([fr.m(b2[:,0],b2[:,1],D-.16),fr.m(b2[:,0]*0,b2[:,1]*0+11.4,D-.16)]); b.grid('arab_blue',P,np.stack([np.stack([b2[:,0],b2[:,1]],-1),np.stack([b2[:,0]*0,b2[:,1]*0+11.4],-1)]),False)
    for s in(-1,1): fr.panel('star_gold','gold',s*2.95-.62,s*2.95+.62,1,6.6,.12,.08,D,.6)
    # боковые нефы с галереями
    for s in(-1,1):
        c=s*18.3; x0,x1=c-6.6,c+6.6; d1=13; w1=Op(c,4.6,0,5.4,3.0,'foil',1.2,'marble_beige'); win=[Op(c+k*2.1,1.35,14.2,16.3,.95,'pointed',.5,'glassblue') for k in range(-2,3)]
        fr.wall('marble_white',x0,x1,0,21.5,[w1]+win,d1); fr.band('zigzag',None,op=w1,w=.95,d0=d1-.2,d1=d1); fr.band('gold',None,op=w1,w=.15,d0=d1-.28,d1=d1,legs=0)
        for o in win: fr.band('gold',None,op=o,w=.14,d0=d1-.15,d1=d1,legs=o.z0)
        for k in range(-3,3): p=fr.at(c+k*2.1+1.05,0,d1-.25); column(b,p[0],p[1],13.9,2.5,.13,'marble_white','gold',n=12)
        fr.rect('gird_blue',x0,x1,9.9,12.9,d1-.05,rep=(8,1)); fr.box('gold',x0,x1,9.6,9.85,d1-.3,d1); fr.box('gold',x0,x1,12.95,13.3,d1-.45,d1); fr.box('gold',x0,x1,13.55,13.9,d1-.6,d1); fr.box('arab_cream',x0,x1,18.2,19.6,d1-.06,d1); fr.box('gold',x0,x1,19.7,20,d1-.4,d1); fr.box('cove',x0,x1,20.05,20.15,d1-.35,d1-.1)
        for q in(-1,1): u=c+q*4.55; fr.panel('gird_gold','gold',u-1.3,u+1.3,3.8,8.7,.15,.09,d1,(1.15,1.99)); fr.panel('gird_blue','marble_brown',u-1.3,u+1.3,1.05,3.4,.15,.09,d1,(1,1.73))
        for q in(-1,1):
            g=Fr(b,fr.at(c+q*6.6,0,0)[:2],fr.a-PI/2*q); uu=lambda d:-d if q>0 else d; L0,L1=sorted((uu(2),uu(d1))); g.wall('marble_white',L0,L1,0,21.5); g.panel('gird_gold','gold',L0+1,L1-1,3.8,8.7,.18,.1,0,(1.15,1.99)); g.panel('gird_blue','marble_brown',L0+1,L1-1,1.05,3.4,.18,.1,0,(1,1.73)); g.panel('star_gold','gold',L0+1,L1-1,13.5,19,.18,.1,0,1.3)
            g.box('gold',L0,L1,9.6,9.85,-.3,0); g.box('gold',L0,L1,13.55,13.9,-.4,0)
        b.add('lattice',[fr.m([x0,x1,x1,x0],21.4,[2,2,d1,d1])],[[(0,0),(6,0),(6,5),(0,5)]]) if False else b.add('lattice',[fr.m([x0,x1,x1,x0],21.4,[2,2,d1,d1])],[[(0,0),(13.2,0),(13.2,11),(0,11)]])
def ceiling(b):
    n=97; a=np.linspace(0,2*PI,n*4-3); r0=R+1.5; sq=A+.1; c,s=np.cos(a),np.sin(a); k=sq/np.maximum(abs(c),abs(s)); P=np.stack([np.stack([r0*c,r0*s,0*a+ZC],-1),np.stack([k*c,k*s,0*a+ZC],-1)]); b.grid('plaster',P,P[...,:2],False)
    M=lambda i:np.array(T(r=i*PI/2))
    def quad(mat,x0,x1,y0,y1,z,rep,i): P=np.array([[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]],float); b.add(mat,xf(P,M(i)),[[(0,0),(rep[0],0),(rep[0],rep[1]),(0,rep[1])]])
    def bx(mat,p,q,i): b.box(mat,p,q,T(r=i*PI/2))
    for i in range(4):
        y0,y1,x=R+2.9,A-1.1,19.3; quad('lattice',-x,x,y0,y1,ZC-.04,(38.6,4.5),i)
        for g,w,dz in((0,.35,.30),(.5,.12,.16)):
            X0,X1,Y0,Y1=-x-g,x+g,y0-g,y1+g; bx('gold' if g==0 else 'gold_matte',(X0-w,Y0-w,ZC-dz),(X1+w,Y0,ZC),i); bx('gold' if g==0 else 'gold_matte',(X0-w,Y1,ZC-dz),(X1+w,Y1+w,ZC),i); bx('gold' if g==0 else 'gold_matte',(X0-w,Y0,ZC-dz),(X0,Y1,ZC),i); bx('gold' if g==0 else 'gold_matte',(X1,Y0,ZC-dz),(X1+w,Y1,ZC),i)
        # угловые паруса с арабеской
        rr=R+2.1; L=20.6; aa=np.linspace(math.acos(L/rr) if L<rr else .0,PI/2-(math.acos(L/rr) if L<rr else .0),41); cc,ss=np.cos(aa),np.sin(aa); kk=(L-.5)/np.maximum(cc,ss)
        I=np.stack([rr*cc,rr*ss,0*aa+ZC-.05],-1); O=np.stack([np.maximum(kk,rr)*cc,np.maximum(kk,rr)*ss,0*aa+ZC-.05],-1); b.grid('arab_cream',xf(np.stack([I,(I+O)/2,O]),M(i)),np.stack([I,(I+O)/2,O])[...,:2]/1.0,False)
        b.tube('gold',xf(np.vstack([I,O[::-1],I[:1]]),M(i)),.10,8)
        bx('gold_matte',(L,L,ZC-.25),(L+.0+5.2,L+.15,ZC),i); bx('gold_matte',(L,L,ZC-.25),(L+.15,L+5.2,ZC),i); bx('arab_gold',(L+.6,L+.6,ZC-.06),(A-.7,A-.7,ZC),i)
def rotunda(b):
    L=lambda m,p,uv=None,n=160:b.lathe(m,p,n,(0,0,0),uv=uv)
    L('gold',[(R+1.6,ZC),(R+1.55,ZC-.35),(R+1.3,ZC-.45),(R+1.25,ZC-.2)]); L('gird_blue',[(R+1.25,ZC-.2),(R+.1,ZC+.45)],uv=(200,2.771)); L('gold',[(R+.1,ZC+.45),(R-.15,ZC+.35),(R-.25,ZC+.6),(R,ZC+.8)])
    L('arab_gold',[(R,ZC+.8),(R,ZC+2.0)],uv=(160,2)); L('gold',[(R,ZC+2.0),(R-.3,ZC+2.1),(R-.35,ZC+2.3),(R,ZC+2.35)]); L('cove',[(R-.25,ZC+2.37),(R-.05,ZC+2.37)])
    f=Fr(b,(0,0),PI/2,R,ZC+2.35); C=2*PI*R; n=32; s=C/n
    f.wall('plaster',0,C,0,7.0)
    for i in range(n):
        c=(i+.5)*s; f.panel('gird_blue' if i%2 else 'arab_cream','gold',c-s*.33,c+s*.33,1.6,5.0,.14,.1,0,(1.15,1.7)); 
        for e in(-.17,.17): p=f.at(i*s+e,0,-.25); column(b,p[0],p[1],ZC+2.35+.9,5.0,.15,'marble_white','gold',n=12)
        f.box('marble_beige',i*s-.45,i*s+.45,0,.9,-.5,0)
    z=ZC+9.35; f.box('gold',0,C,5.9,6.15,-.35,0); f.box('arab_cream',0,C,6.15,6.75,-.2,0); f.box('gold',0,C,6.75,7.05,-.75,0); L('cove',[(R-.6,z+.06),(R-.2,z+.06)])
    f=Fr(b,(0,0),PI/2,R,z); n=24; s=C/n; ops=[Op((i+.5)*s,1.9,1.0,4.5,1.5,'foil',.7,'glassblue') for i in range(n)]; f.wall('gird_white',0,C,0,7.4,ops)
    for i,o in enumerate(ops):
        f.band('gold',None,op=o,w=.18,d0=-.14,legs=1.0); q=Op(o.u,2.7,0,4.5,2.1,'pointed'); f.band('zigzag',q.p,None,-.1,0,w=.42)
        for e in(-1.38,1.38): p=f.at(o.u+e,0,-.15); column(b,p[0],p[1],z+.6,3.9,.12,'marble_white','gold',n=12)
    z2=z+7.4; L('gold',[(R,z2-.1),(R-.3,z2),(R-.3,z2+.3),(R,z2+.4)]); H=60-z2-.5
    t=np.linspace(0,PI/2*.985,60); L('dome_in',[(R*math.cos(q),z2+.4+H*(math.sin(q)*.95+.05*math.sin(q)**5)) for q in t],uv=(28,9))
    for k in range(28):   # гурты
        a=k*2*PI/28; b.tube('gold',[((R-.06)*math.cos(q)*math.cos(a),(R-.06)*math.cos(q)*math.sin(a),z2+.38+H*(math.sin(q)*.95+.05*math.sin(q)**5)) for q in t[:52]],np.linspace(.09,.035,52),6)
    zt=z2+.4+H; L('gold',[(2.6,zt-.95),(2.3,zt-1.15),(1.6,zt-.95),(.6,zt-1.3),(0.01,zt-1.5)]); L('cove',[(2.75,zt-1.0),(2.65,zt-.9)])
def cube(b,x,y,s=3.6,rz=.3):
    """зеркальный куб с гранёной поверхностью"""
    r=np.random.default_rng(int(abs(x)*10+y)); n=4; M=T(x,y,0,rz)
    for ax in range(6):
        if ax==5: continue
        g=np.stack(np.meshgrid(np.linspace(-.5,.5,n+1),np.linspace(-.5,.5,n+1),indexing='ij'),-1); d=np.zeros((n+1,n+1)); d[1:-1,1:-1]=r.uniform(-.11,.02,(n-1,n-1)); g[1:-1,1:-1]+=r.uniform(-.06,.06,(n-1,n-1,2)); h=.5+d
        P={0:np.stack([h,g[...,0],g[...,1]],-1),1:np.stack([-h,g[...,0],g[...,1]],-1),2:np.stack([g[...,0],h,g[...,1]],-1),3:np.stack([g[...,0],-h,g[...,1]],-1),4:np.stack([g[...,0],g[...,1],h],-1)}[ax]*s+[0,0,s/2+.08]
        for i in range(n):
            for j in range(n):
                if ax==3 and i in(1,2) and j<3: continue
                a,q,c,e=P[i,j],P[i+1,j],P[i+1,j+1],P[i,j+1]; b.add('mirror_dark',xf(np.array([[a,q,c,c],[a,c,e,e]]),M),np.zeros((2,4,2)))
def extra(M):
    mk=MT.mk; M['marble_white']=mk('marble_hall',tex='marble_white',scale=(4.8,4.8),rough=.12,coat=.3,tint=(.93,.84,.72)); M['plaster']=mk('plaster_hall',color=(.74,.63,.48),rough=.55); M['glass_blue']=mk('glass_teal',color=(.0,.10,.16),rough=.08,emit=.55,ecol=(.0,.17,.27)); M['lattice']=mk('lattice_hall',tex='lattice',scale=(1.15,1.15),rough=.5,emit=.75); M['gird_white']=mk('gird_white',tex='gird_blue',scale=(1.6,2.771),rough=.45,bump=.6,tint=(1,.97,.90)); M['dome_in']=mk('dome_in',tex='gird_dome',scale=(1,1),rough=.4,metal='map',bump=.9,dist=.06); M['floor_band']=mk('floor_band',tex='hex_beige',scale=(2.4,4.157),rough=.08,coat=.4); M['mirror_dark']=mk('mirror_dark',color=(.50,.49,.50),rough=.02,metal=1)
def build(M):
    extra(M); c=bpy.context.scene.collection; b=B(); b.add('floor_hall',[[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)]],[[(0,0),(1,0),(1,1),(0,1)]]); b.box('marble_white',(-48,-48,-.2),(48,48,-.01)); 
    for i in range(4): q=Fr(b,(A*math.sin(i*PI/2),A*math.cos(i*PI/2)),-i*PI/2); b.add('floor_band',[q.m([-8.2,8.2,8.2,-8.2],.004,[3.1,3.1,17,17])],[[(0,0),(16.4,0),(16.4,13.9),(0,13.9)]])
    b.obj('Пол зала',M); b=B(); ceiling(b); rotunda(b); b.obj('Потолок и купол',M); b=B(); side(b,Fr(b,(0,A))); o=b.obj('Стена',M)
    for i in range(1,4): q=bpy.data.objects.new('Стена',o.data); q.matrix_world=T(r=i*PI/2); c.objects.link(q)
    b=B(); [cube(b,sx*17.5,sy*13.5,3.5,.35*sx*sy) for sx in(-1,1) for sy in(-1,1)]; b.obj('Зеркальные кубы',M)
def lights(light,world):
    world(flat=(.9,.93,1),strength=.05); W=(1,.93,.82)
    light('AREA','купол',(0,0,38),15000,(1,.96,.90),30,(0,0,0)); light('AREA','купол-вверх',(0,0,35.2),9000,(.93,.96,1),24,(PI,0,0)); light('AREA','заполнение',(0,0,23),5200,W,30,(0,0,0)); light('AREA','подсвет потолка',(0,0,3),2600,W,34,(PI,0,0))
    for i in range(4):
        a=i*PI/2; f=lambda u,z,d:(u*math.cos(a)-(A+d)*math.sin(a),u*math.sin(a)+(A+d)*math.cos(a),z)
        light('AREA','неф',f(0,18.4,9.5),2200,W,7,(0,0,a),11); light('AREA','неф-двери',f(0,9,7),500,W,5,(math.radians(75),0,a),3)
        for s in(-1,1): light('AREA','галерея',f(s*18.3,20.8,7.5),2300,(1,.95,.88),9,(0,0,a),8)
