"""Экстерьер Qasr Al Watan. Фасад смотрит на -Y, метры."""
import bpy, math, numpy as np, random
from geo import *; import mats as MT; from plants import *
COR=[(.35,.15),(.25,.35),(.35,.6),(.5,.45)]; STR=[(.18,.12),(.22,.22)]
LIGHTS=[]   # (x,y,z,мощность,радиус) ночные светильники
def faces(b,x0,x1,y0,y1):
    return dict(f=(Fr(b,((x0+x1)/2,y0)),(x1-x0)/2),b=(Fr(b,((x0+x1)/2,y1),PI),(x1-x0)/2),r=(Fr(b,(x1,(y0+y1)/2),PI/2),(y1-y0)/2),l=(Fr(b,(x0,(y0+y1)/2),-PI/2),(y1-y0)/2))
def row(fr,hw,z0,zs,w,h=0,kind='rect',sp=4.2,back='glass',m=1.6,grp=1,trim=True,depth=.55,rev=None,cen=None):
    """ряд окон (группами по grp)"""
    L=2*hw-2*m; n=max(1,int(L//(sp*grp)))
    cs=[(i-(n-1)/2)*L/n for i in range(n)] if cen is None else cen; out=[]
    for c in cs:
        for g in range(grp):
            o=Op(c+(g-(grp-1)/2)*(w+.55),w,z0,zs,h,kind,depth,back,rev); out.append(o)
            if trim:
                if h: fr.band('stone_p',None,op=o,w=.22,d0=-.10,legs=z0)
                else: fr.frame('stone_p',o.u-w/2-.18,o.u+w/2+.18,z0-.18,zs+.18,.18,.10)
                fr.box('stone_p',o.u-w/2-.35,o.u+w/2+.35,z0-.38,z0-.16,-.22,0)
    return out
def block(b,x0,x1,y0,y1,h,rows=(),fs='frl',z=0,cor=COR,parapet=.9,skip=()):
    F=faces(b,x0,x1,y0,y1); top=h
    for k,(fr,hw) in F.items():
        ops=[]
        if k in fs:
            for r in rows: ops+=row(fr,hw,**r)
        fr.wall('stone',-hw,hw,z,h,ops); fr.cornice('stone_p',-hw,hw,h-.9,cor,ends=k in'fb')
        for s in [r['z0']-1.15 for r in rows if r['z0']>9]: fr.cornice('stone_p',-hw,hw,s,STR,ends=k in'fb')
        fr.box('stone_p',*((-hw-.15,hw+.15) if k in'fb' else (-hw,hw)),z,z+.9,-.15,0)
    e=.45; b.box('stone_p',(x0-e,y0-e,h+.5),(x1+e,y1+e,h+.62))
    if parapet:
        ring(b,x0,x1,y0,y1,h+.63,h+.55+parapet)
    w,l=x1-x0,y1-y0
    if z==0 and w>14 and l>20 and h>18: roof(b,x0+3,x1-3,y0+3,y1-3,h+.62)
def ring(b,x0,x1,y0,y1,z0,z1,t=.5):
    b.box('stone_p',(x0,y0,z0),(x1,y0+t,z1)); b.box('stone_p',(x0,y1-t,z0),(x1,y1,z1)); b.box('stone_p',(x0,y0+t,z0),(x0+t,y1-t,z1)); b.box('stone_p',(x1-t,y0+t,z0),(x1,y1-t,z1))
def roof(b,x0,x1,y0,y1,z):
    """световые фонари и техника на кровле"""
    r=random.Random(int(x0*7+y0)); nx,ny=max(1,int((x1-x0)//9)),max(1,int((y1-y0)//9)); b.box('roof',(x0-1.5,y0-1.5,z),(x1+1.5,y1+1.5,z+.06))
    for i in range(nx):
        for j in range(ny):
            cx,cy=x0+(i+.5)*(x1-x0)/nx,y0+(j+.5)*(y1-y0)/ny; k=r.random()
            if k<.34: b.box('stone_p',(cx-2,cy-2,z),(cx+2,cy+2,z+.7)); b.box('glass_dark',(cx-1.7,cy-1.7,z+.7),(cx+1.7,cy+1.7,z+.8)); [b.box('frame',(cx-1.7+q*.85-.04,cy-1.7,z+.8),(cx-1.7+q*.85+.04,cy+1.7,z+.86)) for q in range(5)]
            elif k<.56: b.box('metal',(cx-1.6,cy-1,z),(cx+1.6,cy+1,z+1.3)); b.lathe('frame',[(.0,0),(.7,0),(.7,.15),(0,.15)],16,(cx-.7,cy,z+1.3)); b.lathe('frame',[(.0,0),(.7,0),(.7,.15),(0,.15)],16,(cx+.8,cy,z+1.3))
def chandelier(b,x,y,z,s=1,glow='warm',metal='gold'):
    b.lathe(metal,[(.03*s,0),(.03*s,3*s)],8,(x,y,z)); b.lathe(metal,[(.0,-1.9*s),(.35*s,-1.7*s),(.5*s,-1.2*s),(1.5*s,-.5*s),(1.7*s,-.35*s),(1.55*s,-.3*s),(.3*s,0),(.05*s,.4*s)],20,(x,y,z))
    b.lathe(glow,[(.45*s,-1.15*s),(1.4*s,-.52*s),(1.5*s,-.28*s)],20,(x,y,z+.02*s))
    for k in range(8):
        a=k*PI/4; c=(x+2.3*s*math.cos(a),y+2.3*s*math.sin(a),z-.5*s); b.lathe(glow,[(.01,-.35*s),(.17*s,-.28*s),(.28*s,-.14*s),(.33*s,0),(.3*s,.14*s),(.18*s,.26*s),(.03*s,.3*s)],18,c); b.tube(metal,[(x+1.5*s*math.cos(a),y+1.5*s*math.sin(a),z-.5*s),(x+1.9*s*math.cos(a),y+1.9*s*math.sin(a),z-.75*s),c],.04*s,6)
def lantern(b,x,y,z,s=.5):
    b.lathe('bronze',[(.02,0),(.02,1.1)],6,(x,y,z)); b.lathe('bronze',[(.01,.25*s),(.35*s,0),(.42*s,-.1*s)],8,(x,y,z)); b.lathe('warm',[(.3*s,-.1*s),(.34*s,-.6*s),(.33*s,-.8*s),(.2*s,-1.0*s)],16,(x,y,z)); b.lathe('bronze',[(.22*s,-1.0*s),(.01,-1.25*s)],8,(x,y,z))
def kiosk(b,x,y,s,h,R,z=0,lit=True):
    """купольный павильон на колоннах"""
    F=faces(b,x-s/2,x+s/2,y-s/2,y+s/2); w=s*.58; zs=h*.52
    for k,(fr,hw) in F.items():
        o=Op(0,w,0,zs,w*.62,'foil',s*.13,None); fr.wall('stone_p',-hw,hw,0,h,[o]); fr.band('stone_p',None,op=o,w=.28,d0=-.12)
        fr.rect('carved',-w/2-.3,w/2+.3,h*.86,h*.95,-.03); fr.frame('stone_p',-w/2-.5,w/2+.5,h*.845,h*.965,.12,.1); fr.cornice('stone_p',-hw,hw,h-.35,[(.2,.12),(.25,.3),(.3,.2)],ends=k in'fb')
        for q in(-1,1): column(b,*fr.at(q*(w/2+.02),0,.25)[:2],0,zs,s*.032,'stone_p','stone_p')
    b.box('carved',(x-s/2+.1,y-s/2+.1,h*.90),(x+s/2-.1,y+s/2-.1,h*.97)); b.box('stone_p',(x-s/2,y-s/2,h+.2),(x+s/2,y+s/2,h+.45))
    dome(b,x,y,h+.4,R,R*.86,'dome_s',8,64,R*.16,drum=.5)
    if lit: lantern(b,x,y,h*.80,1.1); LIGHTS.append((x,y,h*.62,420,.3))
def arcade(b,o,ang,L,n,h=10.5,dep=6,wall=True,lit=True,both=False,spr=5.6):
    """аркада из фестончатых арок; o – левый конец фронта (в направлении u)"""
    fr=Fr(b,o,ang); sp=L/n; w=sp*.70; ops=[Op((i+.5)*sp,w,0,spr,w*.60,'foil',.8,None) for i in range(n)]
    def front(fr,ops,sg):
        fr.wall('stone_p',0,L,0,h,ops); fr.cornice('stone_p',0,L,h-.5,[(.25,.15),(.3,.4),(.45,.25)])
        fr.cornice('stone_p',0,L,h-2.05,[(.18,.12)],ends=False); fr.rect('carved',0,L,h-1.78,h-.62,-.03)
        for q in ops:
            fr.band('stone_p',None,op=q,w=.25,d0=-.10)
        for i in range(n+1):
            for e in((-.34,.34) if 0<i<n else ((.34,) if i==0 else (-.34,))):
                p=fr.at(i*sp+e,0,-.02); column(b,p[0],p[1],0,spr,.21,'stone_p','stone_p',n=16)
    front(fr,ops,1)
    fr.box('stone_p',0,L,h-1.1,h-.6,.8,dep); fr.box('stone_p',0,L,h,h+.25,0,dep); fr.box('marble_ext',0,L,0,.12,-.6,dep)
    if both:
        p=fr.at(L,0,dep); f2=Fr(b,p[:2],ang+PI); front(f2,[Op((i+.5)*sp,w,0,spr,w*.60,'foil',.8,None) for i in range(n)],-1)
    elif wall:
        f2=Fr(b,fr.at(0,0,dep)[:2],ang); ops=[Op((i+.5)*sp,sp*.42,.9 if i%2 else .12,4.4,0 if i%2 else sp*.24,'rect' if i%2 else 'pointed',.11,'glass') for i in range(n)]; f2.wall('stone',0,L,0,h,ops)
        for q in ops: f2.frame('stone_p',q.u-q.w/2-.2,q.u+q.w/2+.2,-.3,6.6,.2,.08)
    if lit:
        for i in range(n): p=fr.at((i+.5)*sp,0,dep*.45 if not both else dep*.5); lantern(b,p[0],p[1],h-2.2,.75); (i%2==0 or not both) and LIGHTS.append((p[0],p[1],h-3.6,170,.25))
def lamp(b):
    b.lathe('bronze',[(.45,0),(.45,.3),(.3,.4),(.3,.9),(.16,1.1),(.11,1.3),(.075,6.6),(.14,6.7),(.05,6.9),(.03,7.8),(.0,8.1)],12)
    for s in(-1,1): b.tube('bronze',[(0,0,6.3),(s*.5,0,6.9),(s*1.0,0,7.0),(s*1.15,0,6.75)],.035,6); lantern(b,s*1.15,0,6.4,.6)
def portal(b):
    F=faces(b,-18,18,0,22)
    for k,(fr,hw) in F.items():
        W,zs,h,A=(20,12,10.2,25) if k in'fb' else (12.5,12,8.4,16.5)
        sq=[Op(c,2.7,27.4,30.1,0,'rect',.5,'carved') for c in(-4.6,0,4.6)]
        fr.wall('stone',-hw,hw,0,33,[Op(0,A,0,25.6,0,'rect',.45,None,'stone_p')]+sq)
        for q in sq: fr.frame('stone_p',q.u-1.6,q.u+1.6,27.15,30.35,.22,.10)
        o=Op(0,W,0,zs,h,'four',2.3,None,'stone_p'); fr.wall('carved',-A/2,A/2,0,25.6,[o],.45); fr.frame('stone_p',-A/2-.35,A/2+.35,0,26,.4,.14,bottom=False); fr.band('stone_p',None,op=o,w=.65,d0=.22,d1=.46,legs=0)
        for s in(-1,1):
            p=fr.at(s*(W/2+1.0),0,.45) 
            for dd in(.75,2.0): p=fr.at(s*(W/2-.55),0,dd+.2); column(b,p[0],p[1],0,zs,.52,'stone_p','stone_p')
            c=fr.at(s*(A/2-2.0),23.3,.42); R=1.1   # розетки
            t=np.linspace(0,2*PI,33); pr=np.stack([s*(A/2-2.0)+R*np.cos(t),23.4+R*np.sin(t)],1); fr.band('stone_p',pr,None,.25,.45,w=.16)
        fr.cornice('stone_p',-hw,hw,32.1,COR,ends=k in'fb')
    b.box('stone_p',(-18.4,-.4,33.4),(18.4,25.2,33.9)); b.box('stone_p',(-17.6,22.02,30.9),(17.6,24.8,33.4))
    ring(b,-18,18,0,25,33.91,34.6,.5)
    b.box('carved_arab',(-16,2,24.6),(16,20,25.1)); b.box('gold_matte',(-9,5,24.45),(9,17,24.62)); b.box('carved',(-8.6,5.4,24.38),(8.6,16.6,24.46))
    chandelier(b,0,11,19.6,2.0)
    for s in(-1,1): chandelier(b,s*8,11,18.4,.8)
    LIGHTS.extend([(0,11,15.5,2600,1.2),(-8,11,16,700,.6),(8,11,16,700,.6)])
    for sx in(-1,1):
        for y0 in(-2.6,17.4):   # пилоны
            x0,x1=sorted((sx*14.2,sx*21.2)); y1=y0+7.2; G=faces(b,x0,x1,y0,y1)
            for k,(fr,hw) in G.items():
                n=Op(0,2.6,1.1,6.6,1.9,'foil',.7,'stone_p'); q=Op(0,2.6,10.6,13.2,0,'rect',.45,'carved'); fr.wall('stone',-hw,hw,0,15.6,[n,q]); fr.band('stone_p',None,op=n,w=.3,d0=-.1,legs=1.1); fr.frame('stone_p',-1.55,1.55,10.35,13.45,.22,.1); fr.box('stone_p',*((-hw-.15,hw+.15) if k in'fb' else (-hw,hw)),0,.9,-.15,0); fr.cornice('stone_p',-hw,hw,14.8,COR,ends=k in'fb')
            b.box('stone_p',(x0-.4,y0-.4,15.9),(x1+.4,y1+.4,16.3))
    dome(b,0,12.4,33.9,11.0,9.8,'dome',8,128,1.1,drum=1.0,lip=1.06)
def building(b):
    W=lambda **k:k
    sq=lambda z,sp=5.5:W(z0=z,zs=z+1.6,w=1.6,sp=sp,back='carved',depth=.35)
    arch=lambda z,sp=2.4,g=2:W(z0=z,zs=z+2.7,w=1.5,h=1.0,kind='pointed',sp=sp,grp=g)
    rect=lambda z,sp=2.4,g=2:W(z0=z,zs=z+2.8,w=1.5,sp=sp,grp=g)
    # входной корпус и второй купол
    block(b,-21,21,22.25,68,31,[arch(4,3,2),arch(12.2,3,2),rect(18.4,3,2),sq(25.5)],'rl'); dome(b,0,45,31.6,14.2,12.4,'dome',8,128,1.35,drum=2.2)
    fr=Fr(b,(0,20.6)); dr=Op(0,9,0,7.2,4.6,'four',1.2,'door_back'); fr.wall('carved',-12,12,0,25,[dr]); fr.band('gold_matte',None,op=dr,w=.5,d0=-.2,legs=0); [(fr.panel('door','gold_matte',s*2.2-2.15,s*2.2+2.15,z0,z1,.16,.1,1.14,1.43)) for s in(-1,1) for z0,z1 in((.1,2.3),(2.35,7.1))]; fr.face('lat_gold',Op(0,8.9,7.2,7.25,4.5,'four'),1.1); LIGHTS.append((0,16,8,900,.5))
    for s in(-1,1): column(b,s*5.4,19.9,0,7.2,.42,'marble_white','gold')
    # главный купол 37 м
    block(b,-27,27,68,122,38,[rect(21,3,2),arch(27.3,3,2),sq(33.2)],'frlb')
    for x in(-23.5,23.5):
        for y in(71.5,118.5): block(b,x-5,x+5,y-5,y+5,43,[arch(38.3,3,2)],'frlb',z=36)
    b.lathe('stone',[(22.6,38),(22.6,42.0)],96,(0,95,0)); fr=Fr(b,(0,95),0,None)
    for k in range(32):
        a=k*2*PI/32; M=Fr(b,(22.6*math.sin(a),95-22.6*math.cos(a)),a); M.face('glass_dark',Op(0,1.5,38.9,40.5,.9,'pointed'),-.05); M.band('stone_p',None,op=Op(0,1.5,38.9,40.5,.9,'pointed'),w=.3,d0=-.28,legs=38.9)
    dome(b,0,95,42,20.3,17.6,'dome',12,160,1.7,drum=1.6)
    for s in(-1,1):
        X=lambda a,c:tuple(sorted((s*a,s*c)))
        # ярусы
        x=X(18,42); block(b,*x,20,60,20,[arch(11.5,3.2,2),sq(16.6,4)],'frl'); x0,x1=x
        x=X(24,47); block(b,*x,35,74,27,[rect(21.2,2.2,3),W(z0=24.5,zs=25.6,w=1.2,sp=2.2,grp=3,back='niche_lit',depth=.5)],'frl'); dome(b,s*41.5,40.5,27.6,3.9,3.4,'dome_s',8,64,.6,drum=.8)
        x=X(15,37); block(b,*x,52,86,31.5,[sq(27.6,4)],'frl'); dome(b,s*27,60,32,6.0,5.2,'dome_s',8,80,.75,drum=1)
        # цокольная аркада у портала
        o=(18.6,16) if s>0 else (-33,16); arcade(b,o,0,14.4,3,9.6,3.7)
        b.box('stone_p',(*[min(s*18.6,s*33),16],9.8),(max(s*18.6,s*33),20.2,10.2))
        # павильон
        cx=s*38.5; kiosk(b,cx,11.5,11,13.2,4.0)
        block(b,*X(33.5,43.5),16.5,21,13,[], 'f',parapet=0)
        # крыло вдоль фасада
        block(b,*X(42,92),20,58,19.5,[rect(12,3,2),sq(16.6,4.2)] ,'frl'); arcade(b,(44 if s>0 else -84,14),0,40,8,10.6,5.7)
        block(b,*X(60,74),17.5,40,23.5,[arch(12,2.6,2),rect(18,2.6,2)],'frl',z=10)
        # выдвинутое вперёд крыло
        block(b,*X(91,118),-22,58,19.5,[arch(12,3,2),sq(16.6,4.2)],'frlb'); 
        b.box('stone_p',(X(90.9,92.1)[0],-20,20.0),(X(90.9,92.1)[1],58.05,21.02))   # общий парапет на стыке крыльев
        if s>0: arcade(b,(85,14),-PI/2,34,7,10.6,5.7)
        else: arcade(b,(-85,-20),PI/2,34,7,10.6,5.7)
        block(b,*X(88,121),-34,-20,23.5,[arch(12,3,2),rect(18,3,2)],'frlb'); dome(b,s*104.5,-27,24,5.6,4.9,'dome_s',8,80,.7,drum=1)
        # задние корпуса
        block(b,*X(26,92),74,150,22,[rect(4,3.4,2),arch(11.5,3.4,2),sq(17.6)],'frlb'); dome(b,s*60,112,22.6,10.5,9,'dome',8,112,1.,drum=1.6); block(b,*X(36,50),125,160,26,[arch(20,3,2)],'frlb'); dome(b,s*43,142,26.6,5,4.4,'dome_s',8,80,.7,drum=.8)
        # галереи вокруг площади
        if s>0: arcade(b,(95,-36),-PI/2,110,20,9.2,6,wall=False,both=True,lit=True,spr=4.9)
        else: arcade(b,(-95,-146),PI/2,110,20,9.2,6,wall=False,both=True,spr=4.9)
        for y in(-60,-92,-124): kiosk(b,s*94,y,9.4,10.6,3.5)
        kiosk(b,s*98,-149,11,12,4.1); arcade(b,(s*17 if s>0 else -92.5,-152),0,75.5,14,9.2,6,wall=False,both=True,spr=4.9)
    block(b,-30,30,122,160,24,[rect(4,3.4,2),arch(11.5,3.4,2),sq(18.6)],'frlb')
def gate(b):
    """въездные ворота с куполом"""
    F=faces(b,-15,15,-162,-144)
    for k,(fr,hw) in F.items():
        W=10.5 if k in'fb' else 7; o=Op(0,W,0,7.2,5.6,'four',2,None,'stone_p'); fr.wall('stone',-hw,hw,0,18.5,[Op(0,W+4,0,14.6,0,'rect',.35,None,'stone_p')]); fr.wall('carved',-W/2-2,W/2+2,0,14.6,[o],.35); fr.band('stone_p',None,op=o,w=.5,d0=.15,d1=.36,legs=0); fr.frame('stone_p',-W/2-2.3,W/2+2.3,0,14.9,.32,.12,bottom=False); fr.cornice('stone_p',-hw,hw,17.6,COR,ends=k in'fb')
        if k in'fb':
            for s in(-1,1): n=Op(s*11.2,3,1,5.4,1.9,'foil',.5,'stone_p'); fr.band('stone_p',None,op=n,w=.3,d0=-.12,legs=1); fr.face('carved',n,-.02)
    b.box('stone_p',(-15.4,-162.4,18.9),(15.4,-143.6,19.4)); b.box('carved_arab',(-14,-161,15.2),(14,-145,15.6)); chandelier(b,0,-153,12,1.1); LIGHTS.append((0,-153,9.5,1200,.7))
    dome(b,0,-153,19.4,7.9,7.0,'dome',8,112,.9,drum=1.0,lip=1.08)
def plaza(b):
    z=0; b.add('plaza',[[(-75,-131,z),(75,-131,z),(75,19,z),(-75,19,z)]],[[(0,0),(1,0),(1,1),(0,1)]])
    for a,c in[((-92,-145),(-75,16)),((75,-145),(92,16)),((-75,-145),(75,-131)),((-75,19),(75,24))]: b.box('paving',(*a,-.3),(*c,-.002))
def ground(b):
    [b.box('paving',(*p,-.5),(*q,-.03)) for p,q in(((-150,-215),(150,-131)),((-150,19),(150,175)),((-150,-131),(-75,19)),((75,-131),(150,19)))];   # вырез под мозаикой площади
    b.box('asphalt',(-900,-236,-.5),(900,-218,-.02)); b.box('grass',(-420,-214.5,-.6),(420,420,-.22)); b.box('sand',(-900,-420,-1),(900,520,-.55));
    b.box('paving',(-14,-218,-.3),(14,-160,.0))
    for s in(-1,1):
        x0,x1=sorted((s*12.2,s*29)); b.box('stone_p',(x0,-5.5,0),(x1,-1.2,.85)); b.box('soil',(x0+.25,-5.25,.8),(x1-.25,-1.45,.9))
        for k in range(8): b.box('zebra',(-9+k*1.2 if s>0 else 400,-1.5+0,.004),(-8.4+k*1.2 if s>0 else 401,1.5,.008)) if False else None
        # бассейны в саду
        for y in(-60,-110): b.box('stone_p',(s*128-9,y-16,-.05),(s*128+9,y+16,.45)); b.box('pool',(s*128-8.3,y-15.3,.3),(s*128+8.3,y+15.3,.46))
def bollard(b): b.lathe('granite',[(.34,0),(.34,.12),(.24,.2),(.2,.32),(.28,.4),(.28,.46),(.14,.5)]+[(.36*math.sin(a),.84-.36*math.cos(a)) for a in np.linspace(.35,PI,16)],20)
def skyline(b):
    r=np.random.default_rng(12)
    for i in range(46):
        a=math.radians(r.uniform(28,150) if i%2 else r.uniform(30,60)); d=r.uniform(1700,2900); x,y=d*math.cos(a)*(1 if i%3 else -1),d*math.sin(a)*.9+200; w=r.uniform(22,42); h=r.uniform(90,330)*(1 if i%4 else 1.15); b.box('tower',(x-w/2,y-w/2,-1),(x+w/2,y+w/2,h)); 
        if i%3==0: b.box('tower',(x-w/3,y-w/3,h),(x+w/3,y+w/3,h+r.uniform(15,45)))
    b.box('sand',(-5000,1500,-1.38),(5000,5000,-.8))
def windows(m):
    """сетка этажей и простенков на башнях заднего плана"""
    n=m.node_tree.nodes; L=m.node_tree.links; N=lambda k:n.new('ShaderNode'+k); g=N('NewGeometry'); s=N('SeparateXYZ'); ad=N('Math'); c=N('CombineXYZ'); k=N('TexBrick')
    L.new(g.outputs['Position'],s.inputs[0]); L.new(s.outputs[0],ad.inputs[0]); L.new(s.outputs[1],ad.inputs[1]); L.new(ad.outputs[0],c.inputs[0]); L.new(s.outputs[2],c.inputs[1]); L.new(c.outputs[0],k.inputs['Vector'])
    k.offset=0; k.inputs['Scale'].default_value=1; k.inputs['Brick Width'].default_value=6.5; k.inputs['Row Height'].default_value=9; k.inputs['Mortar Size'].default_value=1.3; k.inputs['Mortar Smooth'].default_value=.2
    k.inputs['Color1'].default_value=(.05,.11,.18,1); k.inputs['Color2'].default_value=(.12,.20,.28,1); k.inputs['Mortar'].default_value=(.62,.62,.60,1); L.new(k.outputs[0],n['Principled BSDF'].inputs['Base Color'])
def extra(M):
    mk=MT.mk
    M['dome_s']=mk('dome_s',tex='dome',scale=(1,1),rough=.25,metal='map',bump=.4,dist=.03,coat=.3,tint=(.93,.95,1)); M['marble_ext']=mk('marble_ext',tex='marble_white',scale=(4.8,4.8),rough=.3); M['paving']=mk('paving',tex='ashlar',scale=(4.8,4.8),rough=.45,bump=.25,dist=.02,tint=(.70,.66,.60)); M['asphalt']=mk('asphalt',color=(.06,.06,.065),rough=.8,fine=(3,.3))
    M['grass']=mk('grass',tex='grass',scale=(3,3),rough=.9,tint=(.42,.72,.30)); M['roof']=mk('roof',color=(.55,.51,.45),rough=.9,fine=(2,.2)); M['metal']=mk('metal',color=(.55,.56,.57),rough=.45,metal=.7); M['door']=mk('door',tex='star_brown',scale=(1,1),rough=.3,metal='map',bump=.7,tint=(.28,.2,.15)); M['door_back']=mk('door_back',color=(.03,.018,.01),rough=.3); M['lat_gold']=mk('lat_gold',tex='star_brown',scale=(1.2,1.2),rough=.3,metal='map',bump=.8,tint=(.45,.3,.2)); M['sand']=mk('sand',color=(.50,.40,.28),rough=.95,fine=(.5,.3)); M['soil']=mk('soil',color=(.05,.035,.02),rough=1); M['pool']=mk('pool',color=(.01,.10,.13),rough=.02,spec=.6,fine=(1.6,.10)); M['granite']=mk('granite',color=(.28,.26,.24),rough=.25,fine=(30,.1)); M['tower']=mk('tower',color=(.30,.38,.46),rough=.25,metal=.1); windows(M['tower'])
    M['niche_lit']=mk('niche_lit',color=(.8,.68,.5),rough=.6); M['bark']=mk('bark',color=(.13,.085,.05),rough=.95,fine=(12,.6))
    for n,c,t in(('frond',(.10,.17,.045),.25),('leaf',(.045,.12,.02),.25),('leaf_dark',(.012,.03,.008),0),('bloom',(.5,.02,.12),.2)):
        m=mk(n,color=c,rough=.5); M[n]=m
        if t: N=m.node_tree; p=N.nodes['Principled BSDF']; tr=N.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value=(c[0]*2.2,c[1]*2,c[2]*1.5,1); mx=N.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=t; o=N.nodes['Material Output']; N.links.new(p.outputs[0],mx.inputs[1]); N.links.new(tr.outputs[0],mx.inputs[2]); N.links.new(mx.outputs[0],o.inputs[0])
    M['water']=mk('water2',color=(.015,.10,.13),rough=.12,spec=.5,fine=(.05,.5))
def haze(m,col=(.50,.60,.72),d0=350,d1=5200,mx=.80,e=.55):
    """морская дымка: чем дальше от камеры, тем ближе цвет к небу"""
    n=m.node_tree.nodes; L=m.node_tree.links; o=n['Material Output']; s=o.inputs[0].links[0].from_socket; c=n.new('ShaderNodeCameraData'); r=n.new('ShaderNodeMapRange'); r.inputs[1].default_value=d0; r.inputs[2].default_value=d1; r.inputs[4].default_value=mx; r.interpolation_type='SMOOTHSTEP'; r.name='haze'
    em=n.new('ShaderNodeEmission'); em.name='haze_em'; em.inputs[0].default_value=(*col,1); em.inputs[1].default_value=e; lp=n.new('ShaderNodeLightPath'); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; x=n.new('ShaderNodeMixShader'); L.new(c.outputs['View Distance'],r.inputs[0]); L.new(r.outputs[0],mu.inputs[0]); L.new(lp.outputs['Is Camera Ray'],mu.inputs[1]); L.new(mu.outputs[0],x.inputs[0]); L.new(s,x.inputs[1]); L.new(em.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0])
def build(M,lite=False):
    extra(M); [haze(M[k]) for k in('tower','sand','water','grass','frond','leaf')]; sc=bpy.context.scene; C=lambda n:(lambda c:(sc.collection.children.link(c),c)[1])(bpy.data.collections.new(n)); ar,ld,pl=C('Дворец'),C('Площадь и ландшафт'),C('Растения')
    b=B(); portal(b); kiosk(b,0,-9.5,8.4,9.6,3.3); b.obj('Портал',M,ar); b=B(); building(b); b.obj('Корпуса дворца',M,ar); b=B(); gate(b); b.obj('Ворота',M,ar); b=B(); ground(b); b.obj('Земля',M,ld); b=B(); plaza(b); b.obj('Площадь',M,ld); b=B(); w=2600 if lite else 500000; b.box('water',(-w,-w,-3),(w,w,-1.4)); b.obj('Море',M,ld); b=B(); skyline(b); lite or b.obj('Город',M,ld)
    b=B(); lamp(b); L=b.obj('Фонарь',M,ld); L.location=(-31,-9,0); b=B(); bollard(b); Bo=b.obj('Тумба',M,ld); Bo.location=(-34,-20,0)
    for s in(-1,1):
        for y in(-9,-40,-70,-100,-130):
            for x in(31,70):
                if not(s<0 and y==-9 and x==31): inst(L,T(s*x,y),ld)
        for k in range(14): inst(Bo,T(s*74.5,-128+k*10.3),ld)
    for k in range(12): inst(Bo,T(-70+k*12.7,-131),ld)
    P=[palm(M,i,H,f'Пальма{i}',lite) for i,H in((0,8.5),(1,10.5),(2,7.2))]; Tr=tree(M,lite=lite); Tr2=tree(M,5,'дерево',R=2.6,H=1.6,lite=lite); He=hedge(M,lite=lite)
    for o in P+[Tr,Tr2,He]: pl.objects.link(o); sc.collection.objects.unlink(o); o.location=(0,0,-60); o.hide_render=True
    r=random.Random(3)
    def pa(x,y): inst(P[r.randrange(3)],T(x+r.uniform(-.4,.4),y+r.uniform(-.4,.4),-.1,r.uniform(0,6.28),r.uniform(.9,1.15)),pl)
    for s in(-1,1):
        for x0 in(14,18.5,23,27): inst(He,T(s*(x0+0),-3.35,.85),pl)
        for x in(106,116,140,150,162,176):
            for y in range(-205,-40,11): pa(s*x,y)
        for y in range(-30,160,11):
            for x in(128,140,154,170): pa(s*x,y)
        for x in range(20,100,10): pa(s*x,-172); pa(s*x,-186); pa(s*(x+5),-203)
        for x in range(108,180,7):
            for y in range(-210,-30,18):
                m=T(s*(x+2),y+5,-.1,r.uniform(0,6),r.uniform(.8,1.3))
                if not(117.5<x+2<138.5 and min(abs(y+5+60),abs(y+5+110))<17.5): inst(Tr,m,pl)   # не сажать в бассейны
        for x in range(18,104,5): inst(He,T(s*x,-165.5,0),pl)
        for x in range(46,84,10): inst(He,T(s*x,10.5,0),pl); inst(Tr,T(s*(x+5),10.2,0,0,.7),pl)
    for _ in range(420 if lite else 2600):
        x,y=(r.uniform(-290,290),r.uniform(-212,250)) if lite else (r.uniform(-400,400),r.uniform(-212,410))
        if abs(x)<182 and y<172: continue
        (pa(x,y) if r.random()<.42 else inst(Tr2,T(x,y,-.3,r.uniform(0,6),(lambda q:(q*r.uniform(.9,1.5),q*r.uniform(.9,1.5),q))(r.uniform(.8,1.9))),pl))
