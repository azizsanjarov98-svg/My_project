"""Процедурные исламские орнаменты и материалы-текстуры (цвет / высота / металл).
Звёздчатые узоры строятся методом Ханкина «полигоны в контакте»."""
import numpy as np, math, os, sys
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
rng = np.random.default_rng(7)

# ---------- утилиты ----------
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])
def noise(n, beta=1.8, seed=0, ax=1.0, ay=1.0):
    r=np.random.default_rng(seed); f=np.fft.fft2(r.standard_normal((n,n)))
    k=np.hypot(np.fft.fftfreq(n)[:,None]*ay,np.fft.fftfreq(n)[None]*ax); k[0,0]=1
    a=np.real(np.fft.ifft2(f/k**beta)); a-=a.mean(); return a/a.std()
def save(out,name,col,h=None,metal=None):
    Image.fromarray((np.clip(col,0,1)*255).astype('uint8')).save(f'{out}/{name}_c.jpg',quality=92,subsampling=0)
    if h is not None: Image.fromarray((np.clip(h,0,1)*255).astype('uint8')).save(f'{out}/{name}_h.jpg',quality=92)
    if metal is not None: Image.fromarray((np.clip(metal,0,1)*255).astype('uint8')).save(f'{out}/{name}_m.jpg',quality=90)
def smooth(e0,e1,x): t=np.clip((x-e0)/(e1-e0),0,1); return t*t*(3-2*t)

# ---------- Ханкин ----------
def hankin(poly, theta):
    """линии узора внутри выпуклого полигона; theta – угол к стороне"""
    n=len(poly); P=np.array(poly); out=[]; rays=[]
    for i in range(n):
        a,b=P[i],P[(i+1)%n]; m=(a+b)/2; e=(b-a)/np.linalg.norm(b-a); nn=np.array([-e[1],e[0]])
        c,s=math.cos(theta),math.sin(theta)
        rays.append((m,e*c+nn*s,-e*c+nn*s))        # к следующей стороне / к предыдущей
    for i in range(n):
        m1,d1,_=rays[i]; m2,_,d2=rays[(i+1)%n]
        M=np.array([d1,-d2]).T
        if abs(np.linalg.det(M))<1e-9: continue
        t=np.linalg.solve(M,m2-m1)
        x=m1+d1*t[0]; out+= [(m1,x),(m2,x)]
    return out
def regular(cx,cy,n,edge,rot=0):
    R=edge/(2*math.sin(math.pi/n)); return [(cx+R*math.cos(rot+2*math.pi*k/n),cy+R*math.sin(rot+2*math.pi*k/n)) for k in range(n)]
def tiling(kind,theta):
    """-> (ширина, высота периода, линии)"""
    L=[]
    if kind=='488':
        e=1/(1+math.sqrt(2)); W=H=1
        for i in range(-1,2):
            for j in range(-1,2):
                L+=hankin(regular(i,j,8,e,math.pi/8),theta); L+=hankin(regular(i+.5,j+.5,4,e,0),theta)
        return W,H,L
    if kind=='31212':
        e=1/(2+math.sqrt(3)); W=1; H=math.sqrt(3)
        for i in range(-1,3):
            for j in range(-1,3):
                for dx,dy in((0,0),(.5,H/2)):
                    cx,cy=i+dx,j*H+dy; L+=hankin(regular(cx,cy,12,e,math.pi/12),theta)
                    for sgn in(1,-1):
                        L+=hankin(regular(cx+.5,cy+sgn*.5/math.sqrt(3),3,e,(math.pi/2 if sgn>0 else -math.pi/2)+ (math.pi)),theta)
        return W,H,L
    if kind=='666':
        W=1;H=math.sqrt(3); e=1/math.sqrt(3)
        for i in range(-1,3):
            for j in range(-1,3):
                for dx,dy in((0,0),(.5,H/2)): L+=hankin(regular(i+dx,j*H+dy,6,e,math.pi/6),theta)
        return W,H,L
def star_field(kind,theta_deg,size=1024,reps=2,ss=2):
    W,H,L=tiling(kind,math.radians(theta_deg)); s=size*ss; sx=s/reps/W
    hpx=int(round(sx*H*reps)); im=Image.new('L',(s,hpx),0); d=ImageDraw.Draw(im)
    for i in range(-1,reps+1):
        for j in range(-1,reps+1):
            for a,b in L: d.line([((a[0]+i*W)*sx,(a[1]+j*H)*sx),((b[0]+i*W)*sx,(b[1]+j*H)*sx)],fill=255,width=2)
    A=np.array(im)>0; w=np.pad(A,64,mode='wrap'); D=ndi.distance_transform_edt(~w)[64:-64,64:-64]/sx
    return D,sx,hpx
def regions(D,w):
    lab,n=ndi.label(D>w); # склейка через границы периода
    par=np.arange(n+1)
    def f(x):
        while par[x]!=x: x=par[x]
        return x
    for a,b in list(zip(lab[0],lab[-1]))+list(zip(lab[:,0],lab[:,-1])):
        if a and b: par[f(a)]=f(b)
    rt=np.array([f(i) for i in range(n+1)]); lab=rt[lab]; ar=np.bincount(lab.ravel(),minlength=n+1); return lab,ar
def mosaic(kind,theta,pal,strap,w=.028,size=1024,reps=2,edge=None,inset=None,metal_strap=False,metal_cls=(),jitter=.03):
    D,sx,h=star_field(kind,theta,size,reps); lab,ar=regions(D,w)
    u=np.unique(ar[1:][ar[1:]>40]); cl=[]   # классы площадей
    for a in u[::-1]:
        if not cl or a<cl[-1]*.93: cl.append(a)
    cls=np.zeros(len(ar),int)
    for i,a in enumerate(ar): cls[i]=int(np.argmin([abs(a-c) for c in cl])) if a else 0
    C=cls[lab]; P=np.array([hexc(pal[i%len(pal)]) for i in range(len(cl))]); col=P[C]
    jit=np.random.default_rng(3).normal(0,jitter,len(ar))[lab][...,None]; col=col*(1+jit)
    st=D<=w; col=np.where(st[...,None],hexc(strap),col)
    if edge: e=(D>w*.72)&(D<=w*1.12); col=np.where(e[...,None],hexc(edge),col)
    if inset:
        q=(D>w*1.9)&(D<=w*2.35); col=np.where(q[...,None],hexc(inset),col)
        q2=(D>w*4.2); col=np.where((q2&(C==0))[...,None],col*.55+.45*hexc(pal[1%len(pal)]),col)
    H=np.where(st,.62+.38*np.sqrt(np.clip(1-(D/w)**2,0,1)),.35+.12*smooth(w,w*2.2,D))
    M=np.zeros(D.shape); 
    if metal_strap: M[st]=1
    for c in metal_cls: M[(C==c)&~st]=1
    f=lambda a:ndi.zoom(a,(.5,.5)+((1,) if a.ndim==3 else ()),order=1)
    return f(col),f(H),f(M)

# ---------- арабеска ----------
def arabesque(size=1024,nx=1,seed=1):
    """завитковый растительный узор: зеркальный раппорт; возвращает EDT стебля и маску листьев/цветов"""
    s=size*2; im=Image.new('L',(s,s),0); lf=Image.new('L',(s,s),0); fl=Image.new('L',(s,s),0)
    d,dl,df=ImageDraw.Draw(im),ImageDraw.Draw(lf),ImageDraw.Draw(fl)
    def put(dr,pts,fill=255,width=None,poly=False):
        for ox in(-1,0,1):
            for oy in(-1,0,1):
                for m in(1,-1):
                    q=[((m*x+ox)*s,(y+oy)*s) for x,y in pts]
                    (dr.polygon(q,fill=fill) if poly else dr.line(q,fill=fill,width=width,joint='curve'))
    def leaf(x,y,a,L,Wd):
        t=np.linspace(0,1,14); w=Wd*np.sin(np.pi*t**.75); cx=L*t; bend=.25*L*t**2
        up=[(x+math.cos(a)*c-math.sin(a)*(b+ww),y+math.sin(a)*c+math.cos(a)*(b+ww)) for c,b,ww in zip(cx,bend,w)]
        dn=[(x+math.cos(a)*c-math.sin(a)*(b-ww),y+math.sin(a)*c+math.cos(a)*(b-ww)) for c,b,ww in zip(cx,bend,w)]
        put(dl,up+dn[::-1],poly=True)
    def spiral(cx,cy,R,a0,turns,sg):
        t=np.linspace(0,1,90); r=R*(1-.86*t); a=a0+sg*turns*2*np.pi*t
        p=list(zip(cx+r*np.cos(a),cy+r*np.sin(a))); put(d,p,width=int(s*.011))
        for k in range(5,84,8):
            x,y=p[k]; ta=math.atan2(p[k+1][1]-y,p[k+1][0]-x); q=.62*(1-.6*t[k])
            leaf(x,y,ta-sg*.9,R*.95*q,R*.25*q); 
            leaf(x,y,ta+sg*.75,R*.72*q,R*.19*q)
        x,y=p[-1]; rr=R*.17
        for k in range(8):
            b=k*math.pi/4; put(df,[(x+rr*.95*math.cos(b)+rr*.42*math.cos(c),y+rr*.95*math.sin(b)+rr*.42*math.sin(c)) for c in np.linspace(0,6.28,12)],poly=True)
    for (cx,cy,R,a,t,sg) in [(.25,.25,.215,np.pi*.5,1.7,1),(.25,.75,.215,-np.pi*.5,1.7,-1),(.0,.0,.12,0,1.0,1),(.5,.5,.12,0,1.0,1),(.0,.5,.15,0,1.1,1),(.5,.0,.15,0,1.1,1)]:
        spiral(cx,cy,R,a,t,sg)
    for y0 in(0,.5):
        t=np.linspace(0,1,60); put(d,list(zip(.25+.25*np.cos(np.pi*t)*(1),y0+.035*np.sin(2*np.pi*t))),width=int(s*.0085))
    f=lambda i:np.array(i.resize((size,size),Image.LANCZOS))/255.
    st,l,fw=f(im),f(lf),f(fl); m=np.clip(st+l+fw,0,1)
    wp=np.pad(m>.5,40,mode='wrap'); H=np.clip(ndi.distance_transform_edt(wp)[40:-40,40:-40]/(size*.011),0,1)**.6
    return st,l,fw,m,H
def arab_tex(out,name,bg,stem,leaf,flower,metal=True,size=1024):
    st,l,fw,m,H=arabesque(size); c=np.ones((size,size,3))*hexc(bg)
    for a,h in((l,leaf),(fw,flower),(st,stem)): c=c*(1-a[...,None])+hexc(h)*a[...,None]
    save(out,name,c,.3+.7*H*m,(m if metal else m*0))

# ---------- камень ----------
def marble(out,name,base,vein,size=2048,seed=1,strength=.5,cloud=.05,slabs=0,scale=1.0):
    w1,w2=noise(size,2.2,seed),noise(size,2.2,seed+1); n=noise(size,1.7,seed+2)
    yy,xx=np.mgrid[0:size,0:size]; 
    f=ndi.map_coordinates(n,[(yy+w1*70*scale)%size,(xx+w2*70*scale)%size],order=1,mode='wrap')
    v=np.exp(-np.abs(f)*16)*smooth(-.6,1.4,w2)+.45*np.exp(-np.abs(f-.7)*30)*smooth(-.2,1.6,w1)
    c=hexc(base)*(1+cloud*w1[...,None]*.6); v=np.clip(v*strength,0,1)[...,None]; c=c*(1-v)+hexc(vein)*v
    h=None
    if slabs:
        s=size//slabs; k=rng.integers(0,8,(slabs,slabs)); o=c.copy()
        for i in range(slabs):
            for j in range(slabs):
                oy,ox=rng.integers(0,size-s,2); t=c[oy:oy+s,ox:ox+s]; t=np.rot90(t,k[i,j]%4); o[i*s:(i+1)*s,j*s:(j+1)*s]=t*(1+rng.normal(0,.018))
        c=o; g=np.minimum(np.minimum(yy%s,s-1-yy%s),np.minimum(xx%s,s-1-xx%s)); j=(g<1.2)[...,None]; c=np.where(j,c*.72,c); h=np.where(g<1.5,.3,.6)
    save(out,name,c,h)
def ashlar(out,name,base,size=2048,rows=8,cols=4,seed=3,var=.022,joint=.80):
    """тёсаный камень: ряды 0.6×1.2 м, раппорт 4.8 м"""
    yy,xx=np.mgrid[0:size,0:size]; rh=size//rows; cw=size//cols; r=yy//rh; xo=(xx+(r%2)*cw//2)%size; c=xo//cw
    r2=np.random.default_rng(seed); t=r2.normal(0,var,(rows,cols)); hue=r2.normal(0,.008,(rows,cols))
    gy=np.minimum(yy%rh,rh-1-yy%rh); gx=np.minimum(xo%cw,cw-1-xo%cw); g=np.minimum(gy,gx)
    n=noise(size,1.5,seed); f=noise(size,.6,seed+5)
    col=hexc(base)*(1+t[r,c]+.012*n+.012*f)[...,None]; col[...,2]*=1-hue[r,c]; col[...,0]*=1+hue[r,c]*.5
    j=smooth(0,2.6,g)[...,None]; col=col*(joint+(1-joint)*j)
    save(out,name,col,.2+.6*smooth(0,5,g)+.03*f+.02*n)
def wood(out,name,base,dark,size=1024,seed=4,inlay=False):
    n=noise(size,1.9,seed,ax=14,ay=1); m=noise(size,1.0,seed+1,ax=40,ay=1); g=.5+.5*np.sin(n*5+m*.5)
    c=hexc(base)*(1-g[...,None]*.5)+hexc(dark)*g[...,None]*.5; c*=1+.04*m[...,None]
    save(out,name,c,.5+.05*m)
