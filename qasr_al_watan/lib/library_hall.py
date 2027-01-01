"""Библиотека дворца: ротонда с изогнутыми стеллажами."""
import bpy, math, numpy as np
from geo import *; import mats as MT
R=11; EXP=-.55; BH=11.6
def shelves(b,M):
    r=np.random.default_rng(5); f=Fr(b,(0,0),PI/2,R,0,.35); q=2*PI*R/4
    for k in range(4):
        c=(k+.5)*q; W=8.6; u0,u1=c-W/2,c+W/2; D=.95; f0=-D
        f.box('oak',u0-.42,u0,0,BH,f0-.12,.1); f.box('oak',u1,u1+.42,0,BH,f0-.12,.1); f.box('oak',u0-.42,u1+.42,BH-.02,BH+.28,f0-.16,.1); f.box('oak',u0,u1,0,.42,f0-.05,0); f.rect('oak',u0,u1,0,BH,-.30)
        n=4; w=W/n; rows=17; h=(BH-.42)/rows
        for j in range(1,n): u=u0+j*w; f.box('oak',u-.05,u+.05,.42,BH,f0,-.3); f.box('led',u-.016,u+.016,.45,BH,f0-.012,f0)
        for u in(u0+.02,u1-.02): f.box('led',u-.016,u+.016,.45,BH,f0-.012,f0)
        for i in range(rows+1): z=.42+i*h; f.box('oak',u0,u1,z-.03,z+.03,f0+.03,-.3)
        for i in range(rows):
            z=.45+i*h
            for j in range(n):
                u=u0+j*w+.09; end=u0+(j+1)*w-.09; runs=i<4; 
                if not runs: u+=r.uniform(0,.5); end=min(end,u+r.uniform(.8,1.7))
                m=f'book{r.integers(0,8)}'
                while u<end:
                    t=r.uniform(.028,.07); hh=h*r.uniform(.60,.84); 
                    if r.random()<(.16 if runs else .35): m=f'book{r.integers(0,8)}'
                    dd=r.uniform(.20,.28); f.box(m,u,u+t*.94,z,z+hh,f0+.10,f0+.10+dd+.2); u+=t
def hall(b):
    f=Fr(b,(0,0),PI/2,R,0,.35); C=2*PI*R; q=C/4; ops=[Op(k*q,5.6,0,9.6,0,'rect',1.5,None,'marble_white') for k in range(1,4)]+[Op(C,0.01,0,.02,0,'rect',.01,None)][:0]
    f.wall('marble_white',2.8,C-2.8,0,11.9,ops); f.wall('marble_white',-2.8,2.8,9.6,11.9); 
    o=Op(0,5.6,0,9.6,0,'rect',1.5,None,'marble_white'); f.reveal(o,'marble_white',0)
    for k in range(4):
        c=k*q; f.rect('hex_lib',c-2.75,c+2.75,9.9,14.2,-.06,rep=(5,2)); f.box('marble_white',c-3.1,c-2.7,0,14.2,-.22,0); f.box('marble_white',c+2.7,c+3.1,0,14.2,-.22,0); f.box('plaster',c-2.8,c+2.8,9.5,9.9,-.18,0); f.box('bronze',c-1.9,c+1.9,11.35,11.42,-.08,0)
        # ограждение галереи
        for z in(14.5,14.62,15.5): f.box('frame',c-2.0,c+2.0,z,z+.05,.05,.10)
        for u in np.linspace(c-2,c+2,25): f.box('frame',u-.018,u+.018,14.5,15.5,.06,.09)
        for u in np.linspace(c-1.6,c+1.6,5): t=np.linspace(0,2*PI,17); f.band('frame',np.stack([u+.2*np.cos(t),15.08+.2*np.sin(t)],1),None,.05,.1,w=.03)
    f.rect('hex_lib',0,C,11.9,14.2,0,rep=(60,2)); f.box('plaster',0,C,14.15,14.5,-.28,0)
    n=16; s=C/n; A=[Op(i*s,3.3 if i%4==0 else 2.5,14.5,17.4,2.5 if i%4==0 else 2.0,'pointed',.7,None,'plaster') for i in range(n)]
    f.wall('plaster',-s/2,C-s/2,14.2,22.2,A)
    for i,o in enumerate(A):
        f.band('stone_p',None,op=o,w=.32,d0=-.12); u=(i+.5)*s
        f.box('sand_col',u-.34,u+.34,14.5,21.4,-.25,0) if i%4 in(0,3) else f.box('marble_white',u-.34,u+.34,14.5,21.4,-.25,0)
    for z,h,e in((21.4,.25,.3),(21.65,.3,.45),(21.95,.3,.65)): f.box('plaster',0,C,z,z+h,-e,0)
    f.box('cove',0,C,22.27,22.31,-.5,-.2)
    t=np.linspace(0,PI/2*.985,40); H=8; b.lathe('dome_lib',[((R-.1)*math.cos(a),22.3+H*math.sin(a)) for a in t],128,uv=(24,7)); b.lathe('gold',[(1.5,30.0),(1.3,29.9),(.4,29.7),(.01,29.6)],32)
    for k in range(16): a=k*PI/8; b.tube('plaster',[((R-.15)*math.cos(q_)*math.cos(a),(R-.15)*math.cos(q_)*math.sin(a),22.3+H*math.sin(q_)) for q_ in t],.13,6)
    # кольцевая галерея второго яруса и коридоры
    b.lathe('plaster',[(R+.7,14.4),(R+6,14.4),(R+6,21.5),(R+.7,21.5)],96,smooth=False); b.lathe('coolglow',[(R+2.4,21.46),(R+3.6,21.46)],96); b.lathe('plaster',[(R+5.9,17),(R+5.7,17.1),(R+5.7,17.4),(R+5.9,17.5)],96)
    for k in range(4):
        M=T(r=-k*PI/2); g=B(); w=3.6; y0,y1=R+1.6,R+(11 if k==0 else 14)
        fr=Fr(g,(0,y1)); d=Op(0,2.0,0,3.9,0,'rect',.25,None)
        fr.wall('plaster',-w,w,0,10.2,[d]); fr.box('wood_dark',-1,-.01,0,3.9,.12,.2); fr.box('wood_dark',.01,1,0,3.9,.12,.2); [fr.panel('wood_dark','oak',s*.5-.42,s*.5+.42,z0,z1,.09,.05,.12) for s in(-1,1) for z0,z1 in((.2,1.5),(1.6,3.7))]; fr.frame('marble_beige',-1.35,1.35,0,4.25,.33,.12,bottom=False); fr.frame('plaster',-2.3,2.3,4.6,8.6,.16,.10)
        th=np.linspace(0,2*PI,49)
        for r_,wd in((1.35,.16),(1.0,.07),(.62,.07),(.25,.06)): fr.band('stone_p',np.stack([r_*np.cos(th),6.6+r_*np.sin(th)],1),None,-.14,0,w=wd)
        dd=np.stack([1.4*np.cos(th),6.6+1.4*np.sin(th)],1); g.grid('carved_arab',np.stack([fr.m(dd[:,0],dd[:,1],-.05),fr.m(dd[:,0]*0,dd[:,1]*0+6.6,-.05)]),np.stack([dd*1.6,dd*0+[0,10.56]]),False)
        fr.rect('hex_lib',-w,-1.4,1.0,2.3,-.03,rep=(3,1)); fr.rect('hex_lib',1.4,w,1.0,2.3,-.03,rep=(3,1)); fr.box('marble_beige',-w,-1.35,0,.9,-.06,0); fr.box('marble_beige',1.35,w,0,.9,-.06,0)
        for s in(-1,1): fr.panel('arab_cream','gold',s*2.5-.28,s*2.5+.28,2.9,3.6,.06,.04,0,.6)
        for s in(-1,1): g.box('marble_white',(min(s*2.79,s*3.8),R+1.35,0),(max(s*2.79,s*3.8),R+1.62,10.3))
        g.box('marble_white',(-3.8,R+1.35,9.6),(3.8,R+1.62,10.4))
        for s in(-1,1):
            h=Fr(g,(s*w,(y0+y1)/2),-PI/2*s); L=(y1-y0)/2+.2; h.wall('plaster',-L,L,0,10.2); h.rect('hex_lib',-L,L,1.0,2.3,-.03,rep=(8,1)); h.box('marble_beige',-L,L,0,.9,-.06,0); h.box('marble_beige',-L,L,2.3,2.45,-.08,0); h.box('plaster',-L,L,9.1,9.4,-.5,0); h.box('coolglow',-L,L,9.42,9.46,-.45,-.15)
        g.box('plaster',(-w,y0-.5,10.2),(w,y1,10.4)); g.box('coolglow',(-w+1.6,y0+1.5,10.16),(w-1.6,y1-1.5,10.19)); b.merge(g,M)
def desks(b):
    for k in range(4):
        a=PI/2-k*PI/2; w=.66; ri,ro=4.1,5.15; K=dict(a0=a-w,a1=a+w); b.lathe('oak',[(ri,.74),(ri,.98),(ro,.98),(ro,.74),(ri,.74)],60,smooth=False,**K); K2=dict(a0=a-.24,a1=a+.24); b.lathe('black_top',[(ri-.012,.735),(ri-.012,.992),(ro+.012,.992),(ro+.012,.735)],30,smooth=False,**K2)
        for s in(-1,1):
            K=dict(a0=a+s*w-.085,a1=a+s*w+.085); b.lathe('oak',[(ri,0),(ri,.98),(ro,.98),(ro,0)],8,smooth=False,**K)
            for e in(-.085,.085): q=a+s*w+e; b.add('oak',[[(ri*math.cos(q),ri*math.sin(q),0),(ro*math.cos(q),ro*math.sin(q),0),(ro*math.cos(q),ro*math.sin(q),.98),(ri*math.cos(q),ri*math.sin(q),.98)]])
def extra(M):
    mk=MT.mk; M['oak']=mk('oak',tex='wood',scale=(1.4,1.4),rough=.35,coat=.2,tint=(.98,.96,.90)); M['led']=mk('led',color=(1,.85,.65),emit=9,ecol=(1,.80,.55)); M['hex_lib']=mk('hex_lib',tex='hex_beige',scale=(1,1),rough=.5,bump=.5,tint=(.97,.90,.84)); M['dome_lib']=mk('dome_lib',tex='gird_dome',scale=(1,1),rough=.45,metal='map',bump=.8); M['sand_col']=mk('sand_col',tex='marble_beige',scale=(3,3),rough=.25); M['black_top']=mk('black_top',color=(.012,.012,.014),rough=.18,coat=.4)
    for i,c in enumerate([(.30,.025,.02),(.02,.05,.17),(.42,.38,.30),(.05,.11,.06),(.16,.08,.035),(.55,.50,.42),(.03,.03,.035),(.38,.24,.09)]): M[f'book{i}']=mk(f'book{i}',color=c,rough=.55)
def build(M):
    extra(M); b=B(); hall(b); b.obj('Ротонда',M); b=B(); shelves(b,M); b.obj('Стеллажи и книги',M); b=B(); desks(b); b.obj('Столы',M); b=B(); b.add('floor_lib',[[(-14,-14,0),(14,-14,0),(14,14,0),(-14,14,0)]],[[(0,0),(1,0),(1,1),(0,1)]]); b.box('marble_white',(-28,-28,-.2),(28,28,-.01)); b.obj('Пол',M)
def lights(light,world):
    world(flat=(.9,.94,1),strength=.05); W=(1,.96,.90)
    light('AREA','верх',(0,0,20.8),2600,W,14,(0,0,0)); light('AREA','купол',(0,0,20),1100,W,14,(PI,0,0))
    for k in range(4):
        a=PI/2-k*PI/2; r=R+6; light('AREA','коридор',(r*math.cos(a),r*math.sin(a),9.9),620,(1,.97,.92),5,(0,0,a),7); light('AREA','галерея',((R+3)*math.cos(a),(R+3)*math.sin(a),21.3),420,W,5,(0,0,a),3)
        a+=PI/4; light('AREA','полки',(5*math.cos(a),5*math.sin(a),11),240,(1,.88,.70),3,(Vector((10*math.cos(a),10*math.sin(a),5))-Vector((5*math.cos(a),5*math.sin(a),11))).to_track_quat('-Z','Y').to_euler())
