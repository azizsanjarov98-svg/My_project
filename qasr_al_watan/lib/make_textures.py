"""Сборка всех текстур макета: python make_textures.py <out> [имя ...]"""
from patterns import *
from multiprocessing import Pool
OUT=sys.argv[1]
GOLD='#c8984a'; CREAM='#f1e7d3'; BLUE='#2d5c96'; WHITE='#f6f3ec'; BROWN='#8a5a30'; BEIGE='#d9bf97'
def rot(p,a): c,s=math.cos(a),math.sin(a); return (p[0]*c-p[1]*s,p[0]*s+p[1]*c)
def linesD(size,lines,circles,ext):
    """EDT (м) до набора отрезков и окружностей; поле 2*ext метров"""
    im=Image.new('L',(size,size),0); d=ImageDraw.Draw(im); k=size/(2*ext); T=lambda p:((p[0]+ext)*k,(ext-p[1])*k)
    for a,b in lines: d.line([T(a),T(b)],fill=255,width=3)
    for cx,cy,r in circles: x,y=T((cx,cy)); d.ellipse([x-r*k,y-r*k,x+r*k,y+r*k],outline=255,width=3)
    return ndi.distance_transform_edt(np.array(im)==0)/k
def star(n,m,r,a0=0): return [(rot((r,0),a0+2*math.pi*i/n),rot((r,0),a0+2*math.pi*(i+m)/n)) for i in range(n)]
def fill(D,w,pal,keyfun,seed=5,jit=.02):
    lab,n=ndi.label(D>w); ar=np.bincount(lab.ravel(),minlength=n+1); cy,cx=np.array(ndi.center_of_mass(np.ones_like(lab),lab,np.arange(1,n+1))).T
    idx=np.zeros(n+1,int)
    for i in range(1,n+1): idx[i]=keyfun(ar[i],cx[i-1],cy[i-1])
    P=np.array([hexc(p) for p in pal]); j=np.random.default_rng(seed).normal(0,jit,n+1)
    return P[idx[lab]]*(1+j[lab][...,None]),lab
def vein(size,seed=9,s=.06):
    n=noise(1024,1.7,seed); w=noise(1024,2.2,seed+1); yy,xx=np.mgrid[0:1024,0:1024]
    f=ndi.map_coordinates(n,[(yy+w*60)%1024,(xx+w[::-1]*60)%1024],order=1,mode='wrap'); v=1-.22*np.exp(-np.abs(f)*14)*smooth(-.4,1.3,w)+s*.35*w
    r=-(-size//1024); return np.tile(v,(r,r))[:size,:size][...,None]

def t_basic():
    def go(n,*a,**k): save(OUT,n,*mosaic(*a,**k))
    go('gird_gold','31212',75,[CREAM,'#e2cfa6',BLUE,'#ffffff'],GOLD,w=.016,inset=GOLD,metal_strap=True,edge='#8c6226')
    go('gird_blue','31212',75,['#eef1f2','#4f86b8','#cfdde8',GOLD],WHITE,w=.016,inset='#b9954f',edge='#8fa9bf')
    go('star_gold','488',67.5,[CREAM,'#d9bd88',BROWN,'#ffffff'],GOLD,w=.02,inset='#b9874a',metal_strap=True,edge='#8c6226')
    go('star_brown','488',67.5,['#caa36a','#8d5f34',CREAM,'#e7d2a8'],'#e9cf95',w=.018,inset='#f0dfb8',metal_strap=True,edge='#6b4523')
    go('hex_beige','666',60,['#efe3cb','#d5bb8e','#b48b56'],'#f9f4ea',w=.03,reps=4,inset='#c39a5c')
    go('carved','31212',75,['#ece3d3','#e3d9c7','#e6dccb'],'#f1e9da',w=.022,inset='#ddd2be',jitter=.0)
    go('lattice','488',67.5,['#f2f6ff','#dfeaf8','#eef4ff'],'#c9b48a',w=.026,inset='#9db6cf',edge='#8d7748',jitter=.01)
    go('carpet_geo','31212',75,['#26436e','#c7a873','#8d3b2e','#e9dcc2'],'#d8bb7c',w=.018,inset='#e4d3ab')
    go('gird_dome','31212',75,['#f1f0ea','#dfe5ea','#9fbcd6','#ffffff'],'#d9bd80',w=.015,inset='#c9a763',metal_strap=True,edge='#a98a54')
def t_arab():
    arab_tex(OUT,'arab_cream','#f4ecda',GOLD,'#bf8a42','#4d83b5')
    arab_tex(OUT,'arab_brown','#7d5330','#e6c88c','#dcb877','#f2e6cb')
    arab_tex(OUT,'arab_gold','#e7cf9d','#b27c34','#a8722e','#f6ead0')
    arab_tex(OUT,'arab_stone','#e9dfce','#f1e9da','#f1e9da','#f1e9da',metal=False)
    arab_tex(OUT,'arab_blue','#234f86','#e3c584','#dcb97a','#f4ead2')
def t_stone():
    ashlar(OUT,'ashlar','#eee6d8'); marble(OUT,'marble_white','#f3f0ea','#8f8a85',seed=11,strength=.55,slabs=4)
    marble(OUT,'marble_beige','#e3cda6','#a77b46',size=1024,seed=21,strength=.5); marble(OUT,'marble_brown','#a06a3c','#e8cfa6',size=1024,seed=31,strength=.7)
    marble(OUT,'marble_blue','#1f3f74','#9db4d6',size=1024,seed=41,strength=.35,slabs=2)
    wood(OUT,'wood','#b77a45','#7d4a24'); wood(OUT,'wood_dark','#8a4a22','#4f2610',seed=8)
def t_band():
    """зигзаг-кайма для клинчатых арок: повтор по U"""
    s=512; yy,xx=(np.mgrid[0:s,0:s]+.5)/s; z=np.abs((xx*2)%1-.5)*2
    c=np.ones((s,s,3))*hexc(CREAM); h=np.full((s,s),.4); m=np.zeros((s,s))
    for k,(col,off,w) in enumerate([(GOLD,.05,.05),(BROWN,.18,.06),(GOLD,.32,.03),('#4d83b5',.42,.045),(GOLD,.52,.03)]):
        q=np.abs(yy-(.12+.30*z+off))<w/2; c[q]=hexc(col); h[q]=.8; m[q]=float(col==GOLD)
    for y0,w,col in((.03,.06,GOLD),(.97,.06,GOLD)): q=np.abs(yy-y0)<w/2; c[q]=hexc(col); h[q]=.95; m[q]=1
    dx=((xx*4)%1-.5)/4; q=np.hypot(dx,yy-.92)<.022; c[q]=hexc('#4d83b5'); save(OUT,'zigzag',c,ndi.gaussian_filter(h,1),m)
def t_dome():
    """сектор 1/8 наружного купола: золотая вязь по белой мозаике"""
    w,h=1024,2048; W,Hh=w*2,h*2; im=Image.new('L',(W,Hh),0); d=ImageDraw.Draw(im); lf=Image.new('L',(W,Hh),0); dl=ImageDraw.Draw(lf)
    def line(p,wd):
        for o in(-1,0,1):
            for m in(0,1): d.line([(((1-x if m else x)+o)*W,(1-y)*Hh) for x,y in p],fill=255,width=wd,joint='curve')
    def leaf(x,y,a,L,wd,bd=.25):
        t=np.linspace(0,1,24); ww=wd*np.sin(np.pi*t**.7)
        for o in(-1,0,1):
            for m in(1,-1):
                f=lambda c,b:(((.5+m*(x-.5+(math.cos(a)*c-math.sin(a)*b)*2))+o)*W,(1-(y+(math.sin(a)*c+math.cos(a)*b)))*Hh)
                dl.polygon([f(L*q,k+bd*L*q*q) for q,k in zip(t,ww)]+[f(L*q,-k+bd*L*q*q) for q,k in zip(t[::-1],ww[::-1])],fill=255)
    v=np.linspace(.11,.93,200); L=30
    line(list(zip(.5+.5*np.sin((v-.11)/.82*np.pi*2)*(1),v)),L); line(list(zip(.5+.27*np.sin((v-.11)/.82*np.pi*3+.4),v)),int(L*.7))
    a=np.linspace(0,2*np.pi,120); line(list(zip(.5+.30*np.cos(a),.43+.15*np.sin(a))),L); line(list(zip(.5+.17*np.cos(a),.43+.085*np.sin(a))),int(L*.6))
    line(list(zip(0+.25*np.cos(a),.27+.12*np.sin(a))),int(L*.8))
    for (x,y,s) in((.5,.25,1.),(.5,.60,1.),(0.,.43,1.),(1.,.43,1.),(.5,.43,.6),(0.,.70,.7),(1.,.70,.7)):
        
        leaf(x,y,math.radians(90),.085*s,.017*s,0); leaf(x,y,math.radians(-90),.045*s,.009*s,0); leaf(x,y+.004,math.radians(66),.058*s,.008*s,-.35)
        for sc,y0 in((1,.0),(.62,.030)):
            q=np.linspace(0,1,40); a=math.radians(-60)+q*math.radians(330); rr=.030*s*sc*(1-.72*q); cx,cy=.030*s*sc,y+y0*s+.022*s*sc; line(list(zip(x+(cx+rr*np.cos(a-math.pi/2-.5))*2,cy+rr*np.sin(a-math.pi/2-.5))),int(L*.75))
    g=np.array(im.resize((w,h),Image.LANCZOS))/255.; l=np.array(lf.resize((w,h),Image.LANCZOS))/255.; m=np.clip(g+l,0,1)
    yy,xx=np.mgrid[0:h,0:w]; vv=1-yy/h; tile=32; tv=np.random.default_rng(2).normal(0,.018,(h//tile,w//tile))[yy//tile,xx//tile]
    jt=(np.minimum(xx%tile,yy%tile)<1); c=hexc('#eceff0')*(1+tv-.10*jt)[...,None]
    dk=np.clip(ndi.gaussian_filter(m,2.2)*1.6,0,1)[...,None]; c=c*(1-.35*dk)
    lace=(vv>.055)&(vv<.10)&(np.abs(((xx/w*24)%1)-.5)*2<1-np.clip((vv-.055)/.045,0,1)**1.5); m=np.where(lace|(vv<.05)|((vv>.10)&(vv<.107))|(vv>.955),1,m)
    c=c*(1-m[...,None])+hexc('#d9a23c')*m[...,None]; save(OUT,'dome',c,.35+.5*ndi.gaussian_filter(m,1.5),m*.45)
def t_plaza():
    """мозаичная площадь 150×150 м"""
    n=6144; ext=75; W,H,L=tiling('31212',math.radians(75)); k=30.
    ln=[((a[0]*k+i*W*k,a[1]*k+j*H*k),(b[0]*k+i*W*k,b[1]*k+j*H*k)) for i in range(-4,5) for j in range(-3,4) for a,b in L]
    R=29; ln=[l for l in ln if min(math.hypot(*l[0]),math.hypot(*l[1]))>R*.98]
    ln+=star(16,6,R)+star(16,3,R*.55)+[((0,-75),(0,-R)),((0,R),(0,75)),((-75,0),(-R,0)),((R,0),(75,0))]
    D=linesD(n,ln,[(0,0,R),(0,0,R*.55),(0,0,5)],ext); w=.75
    c,lab=fill(D,w,['#d9c7a6','#cbb797','#b9a68a','#e2d3b6'],lambda a,x,y:0 if a>9e4 else (1 if a>2.5e4 else (3 if a>8e3 else 2)),jit=.03)
    inlay(c,D,n,ext,[(w*.5,w+.42,'#4a4541'),(None,w,'#b7ada0')])
    q=12; yy,xx=np.mgrid[0:n,0:n]; t=np.random.default_rng(4).normal(0,.035,(n//q,n//q))[yy//q,xx//q]; c*=(1+t)[...,None]
    c*=(1-.10*((xx%q==0)|(yy%q==0)))[...,None]; c*=vein(n,15,.10); save(OUT,'plaza',c,None)
def inlay(c,D,n,ext,bands):
    """сглаженные полосы инкрустации: (от, до, цвет), границы мягче пикселя"""
    px=2*ext/n; d=ndi.gaussian_filter(D,1.8)
    for a,b,col in bands:
        m=np.clip((b-d)/px+.5,0,1)*(1 if a is None else np.clip((d-a)/px+.5,0,1)); c*=(1-m)[...,None]; c+=m[...,None]*hexc(col)
def medal(name,n,ext,ln,ci,w,pal,key,strap,edge,ew,seed):
    D=linesD(n,ln,ci,ext); c,lab=fill(D,w,pal,key)
    inlay(c,D,n,ext,[(w+ew*3,w+ew*3.8,'#c9a46a'),(w*.5,w+ew,edge),(None,w,strap)]); c*=vein(n,seed,.08); save(OUT,name,c,None)
def t_floorGH():
    n=6144; ext=30; ln=[];R=18.5
    ln+=star(24,9,R-1)+star(24,7,R-1)+star(12,4,8)+star(12,5,8)
    for s in(-1,1):
        for t in(-1,1): ln+=[((a[0]+s*23,a[1]+t*23),(b[0]+s*23,b[1]+t*23)) for a,b in star(8,3,6)+star(8,2,6)]
    for s in(-1,1):
        for x in np.arange(-24,25,6.): 
            sq=[((3*math.cos(q),3*math.sin(q)),(3*math.cos(q+1.5708),3*math.sin(q+1.5708))) for q in np.arange(4)*1.5708]
            for a,b in sq: ln+=[((a[0]+x,a[1]+s*27),(b[0]+x,b[1]+s*27)),((a[1]+s*27,a[0]+x),(b[1]+s*27,b[0]+x))]
    for v in(20,24,30): 
        for s in(-1,1): ln+=[((-v,s*v),(v,s*v)),((s*v,-v),(s*v,v))]
    ci=[(0,0,R),(0,0,R-1),(0,0,8),(0,0,8.8),(0,0,2.2)]+[(13*math.cos(a),13*math.sin(a),2.6) for a in np.arange(12)*math.pi/6]
    def key(a,x,y):
        r=math.hypot(x-n/2,y-n/2)/n*60; return (1 if a<9000 else (2 if a<26000 else 0)) if r<19 else (3 if a<45000 else 0)
    medal('floor_hall',n,ext,ln,ci,.11,['#f4f0e8','#3e6c9c','#d8b27a','#e6cfa6'],key,'#dcc090','#8d6a45',.07,51)
def t_floorLib():
    n=3072; ext=14; ln=star(16,6,10.2,math.pi/16)+star(16,7,10.2,math.pi/16)+star(16,5,4.6); ci=[(0,0,r) for r in(10.2,10.9,11.6,12.4,4.6,1.2)]
    def key(a,x,y):
        r=math.hypot(x-n/2,y-n/2)/n*28
        if r>10.1: return 0
        return 1 if a<5000 else (2 if a<14000 else (3 if 6<r<9 else 0))
    medal('floor_lib',n,ext,ln,ci,.07,['#f5f2ec','#6d7686','#e3c389','#cfa76a'],key,'#efe6d6','#9a938a',.06,61)
def t_carpet():
    """кольцевой ковёр зала саммитов (20×2 м поле)"""
    n=4096; st,l,fw,m,H=arabesque(1024); yy,xx=np.mgrid[0:n,0:n]; X=(xx-n/2)/n*32; Y=(yy-n/2)/n*32; r=np.hypot(X,Y); a=np.arctan2(Y,X)/(2*np.pi)
    c=np.ones((n,n,3))*hexc('#ece7da')
    def ring(r0,r1,bg,s,lc,f,rep):
        nonlocal c
        q=(r>=r0)&(r<r1); u=((a[q]*rep)%1*1023).astype(int); v=((r[q]-r0)/(r1-r0)%1*1023).astype(int); z=np.ones((q.sum(),3))*hexc(bg)
        for M,h in((l,lc),(fw,f),(st,s)): k=M[v,u][:,None]; z=z*(1-k)+hexc(h)*k
        c[q]=z
    ring(3.2,6.6,'#eae4d5','#2f5c98','#c8a25c','#2f5c98',8); ring(6.9,8.2,'#2b548c','#e9dcc0','#d9bb7c','#ffffff',26)
    ring(8.5,12.6,'#efeadf','#3a68a2','#cdab68','#21457a',14); ring(12.9,14.2,'#c9a768','#f3ead6','#2f5c98','#ffffff',40); ring(14.5,16.5,'#ece6d8','#3a68a2','#cdab68','#21457a',34)
    for x in(3.2,6.75,8.35,12.75,14.35): q=np.abs(r-x)<.12; c[q]=hexc('#234877' if x!=6.75 else '#b98c45')
    c*=(1+.06*noise(1024,.3,71)[yy%1024,xx%1024])[...,None]; save(OUT,'carpet_ring',c,None)
ALL={k[2:]:v for k,v in list(globals().items()) if k.startswith('t_')}
def run(k): ALL[k](); return k
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); ks=sys.argv[2:] or list(ALL)
    with Pool(4) as p:
        for k in p.imap_unordered(run,ks): print(k,flush=True)
