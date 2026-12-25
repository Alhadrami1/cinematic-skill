"""Depth-parallax cinematic renderer: stills become slow 3D camera moves with haze, light shafts, rain and dust.
Everything is a pure function of the frame number, so chunks render in parallel and join seamlessly."""
import os,json,pathlib,numpy as np,cv2
cv2.setNumThreads(1)
FPS=24; DUR=180
W,H=[int(x) for x in os.environ.get('SIZE','3840x2160').split('x')]
S=pathlib.Path(os.environ['WORK']); LAY=pathlib.Path(os.environ['LAYERS'])
f32=np.float32
def ss(x): x=min(1.,max(0.,x)); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
# ---------- static fields (low res, upsampled per frame) ----------
LW,LH=W//8,H//8
_y,_x=np.mgrid[0:LH,0:LW].astype(f32); _nx=(_x+.5)/LW-.5; _ny=((_y+.5)/LH-.5)*H/W
def _noise(n,sig,seed):
    r=np.random.default_rng(seed); out=np.zeros((n,n),f32)
    for o,(s,a) in enumerate(((sig,1.),(sig/2,.5),(sig/4,.25),(sig/8,.12))):
        z=r.standard_normal((n,n)).astype(f32); F=np.fft.rfft2(z)
        ky=np.fft.fftfreq(n)[:,None]; kx=np.fft.rfftfreq(n)[None]
        z=np.fft.irfft2(F*np.exp(-2*(np.pi*s)**2*(kx**2+ky**2)),s=(n,n)); out+=a*(z/z.std()).astype(f32)
    out-=out.min(); return out/out.max()
FOG=_noise(1024,90,3)
RAYN=_noise(1024,14,5)[0]                          # periodic 1-D angular noise
VIG=1-.62*np.clip((np.hypot(_nx*1.0,_ny*1.25)-.16)/.52,0,1)**1.7
_g=np.random.default_rng(9)
GRAIN=[cv2.resize(cv2.GaussianBlur(_g.standard_normal((H//2,W//2)).astype(f32),(0,0),.7),(W,H),interpolation=cv2.INTER_LINEAR)*.0125 for _ in range(3)]
def up(a): return cv2.resize(a,(W,H),interpolation=cv2.INTER_LINEAR)
def fog(t,speed,scale=1.):
    n=1024; mx=((_x*scale*(480/LW)*2+t*speed*22)%n).astype(f32); my=((_y*scale*(480/LW)*2+t*speed*5)%n).astype(f32)
    return cv2.remap(FOG,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def rays(t,sx,sy,spread=1.):
    dx=_nx-sx; dy=_ny-sy*H/W; a=np.arctan2(dy,dx); r=np.hypot(dx,dy)
    k=(a/(2*np.pi)*1024*spread)
    i=lambda o:np.interp((k+o)%1024,np.arange(1024),RAYN).astype(f32)
    v=np.clip((i(t*2.2)*i(300-t*1.5)-.18)/.3,0,1)
    return (v*np.exp(-r*2.3)*np.clip(r/.05,0,1)).astype(f32)
# rain: three tiled streak layers
def _rain(n,ln,seed,w):
    r=np.random.default_rng(seed); h_,w_=1080,1920; im=np.zeros((h_*2,w_),f32)
    for _ in range(n):
        x=r.uniform(0,w_); y=r.uniform(0,h_); L=ln*r.uniform(.6,1.3); b=r.uniform(.25,1)
        for o in(0,h_): cv2.line(im,(int(x*8),int((y+o)*8)),(int((x-L*.10)*8),int((y+o+L)*8)),float(b),w,cv2.LINE_AA,3)
    im[:h_]=np.maximum(im[:h_],im[h_:]); return cv2.GaussianBlur(im[:h_],(0,0),.8*w)
_RAIN=None
def rain(t):
    global _RAIN
    if _RAIN is None: _RAIN=[_rain(420,34,1,1),_rain(200,70,2,1),_rain(46,150,4,2)]
    out=np.zeros((1080,1920),f32)
    for (im,v,g) in zip(_RAIN,(1500,2300,3300),(.30,.34,.26)):
        dy=int(t*v)%1080; out+=g*np.roll(np.roll(im,dy,0),-int(t*v*.10)%1920,1)
    return cv2.resize(out,(W,H),interpolation=cv2.INTER_LINEAR)
_d=np.random.default_rng(21); DUST=_d.uniform(0,1,(90,6))
def dust(img,t,amt):
    k=W/1920
    for x,y,z,p,q,s in DUST:
        px=((x+.012*t*(.4+z)+.012*np.sin(t*.35+p*6.28))%1.08-.04)*W; py=((y-.010*t*(.3+q)+.01*np.sin(t*.27+q*6.28))%1.08-.04)*H
        r=(1.0+3.6*z**3)*k; tw=.55+.45*np.sin(t*(.6+s)+p*6.28); R=int(r*3)+2; ix,iy=int(px),int(py)
        if ix-R<0 or iy-R<0 or ix+R+1>=W or iy+R+1>=H: continue
        yy,xx=np.mgrid[-R:R+1,-R:R+1]; b=np.exp(-((xx-(px-ix))**2+(yy-(py-iy))**2)/(2*r*r)).astype(f32)*(amt*tw*(.75-.5*z**2))
        img[iy-R:iy+R+1,ix-R:ix+R+1]+=b[...,None]*np.array([.42,.74,1.],f32)
# ---------- shots ----------
_C={}
def load(name):
    if name not in _C:
        if len(_C)>=3: _C.pop(next(iter(_C)))
        im=cv2.imread(str(S/f'{name}.png'),cv2.IMREAD_UNCHANGED)          # graded 16-bit BGR
        s=W/3840
        if s<1: im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
        _C[name]=(im.astype(f32)/65535.,np.load(S/f'{name}_d.npy').astype(f32))
    return _C[name]
def shot(s,t):
    im,dep=load(s['src']); u=(t-s['t0'])/(s['t1']-s['t0']); e=u*.75+.25*ss(u)     # near-linear drift, soft ends
    a,b=s['cam']; z=np.exp(lerp(np.log(a[2]),np.log(b[2]),e)); cx=lerp(a[0],b[0],e); cy=lerp(a[1],b[1],e)
    ih,iw=im.shape[:2]; px,py=s.get('par',(.010,0)); k=(e-.5)*2; dz=s.get('dolly',.02)*k
    base=1/z; X=(cx+_nx*base*1.0); Y=(cy+(_ny*W/H)*base)                       # normalised source coords (0..1)
    dh,dw=dep.shape; d=0.45
    for _ in range(2):
        sx=X+(d-.45)*(px*k-(X-cx)*dz*2); sy=Y+(d-.45)*(py*k-(Y-cy)*dz*2)
        d=cv2.remap(dep,(sx*dw-.5).astype(f32),(sy*dh-.5).astype(f32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    mx=up((sx*iw-.5).astype(f32)); my=up((sy*ih-.5).astype(f32))
    out=cv2.remap(im,mx,my,cv2.INTER_CUBIC if z>1.05 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    low=None
    ex=lerp(*s.get('exp',(1,1)),e); 
    if ex!=1: out*=ex
    add=np.zeros((LH,LW,3),f32); T=t
    if s.get('haze'):
        h=s['haze']; f=fog(T,s.get('wind',1.))*np.clip(1.05-d,0,1)**1.5*h
        add+=f[...,None]*np.array(s.get('hazec',(.34,.40,.33)),f32)
    if s.get('rays'):
        rx,ry,ra=s['rays']; add+=(rays(T,rx-.5,ry-.5)*ra)[...,None]*np.array(s.get('raysc',(.36,.66,.92)),f32)
    # bloom
    lo=cv2.resize(out,(LW,LH),interpolation=cv2.INTER_AREA); hi=np.clip(lo-.62,0,None); add+=cv2.GaussianBlur(hi,(0,0),LW/42)*s.get('bloom',.55)
    A=up(add); out=out+A*(1-np.clip(out,0,1)*.7)
    if s.get('rain'): out+=(rain(T)*s['rain'])[...,None]*np.array([.78,.80,.72],f32)
    if s.get('dust'): dust(out,T,s['dust'])
    return out
# ---------- text ----------
_T={}
def text(name):
    if name not in _T:
        im=cv2.imread(str(LAY/f'{name}.png'),cv2.IMREAD_UNCHANGED).astype(f32)/255
        if W!=3840: im=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
        a=im[...,3:]; rgb=im[...,:3]*(1 if W==3840 else 1)
        sm=cv2.resize(a[...,0],(LW,LH),interpolation=cv2.INTER_AREA)
        ys,xs=np.where(sm>.02); y0,y1=max(0,ys.min()*8-16),min(H,ys.max()*8+24); x0,x1=max(0,xs.min()*8-16),min(W,xs.max()*8+24)
        # soft dark plate that follows the text block, plus a tight contact shadow around the letters
        ry,rx=np.where(sm>.03); m=np.zeros_like(sm); iw=(rx.max()-rx.min())//24; ih=(ry.max()-ry.min())//14
        m[ry.min()+ih:ry.max()-ih,rx.min()+iw:rx.max()-iw]=1
        halo=cv2.GaussianBlur(m,(0,0),LW/19); shd=np.clip(cv2.GaussianBlur(sm,(0,0),LW/230)*2.2,0,1); halo=1-(1-halo)*(1-.45*shd)
        glow=cv2.GaussianBlur(sm,(0,0),LW/160)
        _T[name]=(rgb[y0:y1,x0:x1],a[y0:y1,x0:x1],halo,glow,(y0,y1,x0,x1))
    return _T[name]
def draw_text(out,c,t):
    if not(c['t0']<=t<=c['t1']): return out
    rgb,a,halo,glow,(y0,y1,x0,x1)=text(c['layer']); fi=c.get('in',1.8); fo=c.get('out',1.0)
    p=(t-c['t0'])/fi; q=ss((c['t1']-t)/fo); dy=int(round(c.get('dy',0)*H))
    env=ss(p)*q; M=np.float32([[1,0,0],[0,1,c.get('dy',0)*LH]])
    ha=cv2.warpAffine(halo,M,(LW,LH))*env*c.get('plate',.62); out=out*(1-up(ha))[...,None]
    g=cv2.warpAffine(glow,M,(LW,LH))*env*(.10+.10*np.exp(-((p-1)**2)*3)); out+=up(g)[...,None]*np.array([.30,.62,.95],f32)
    xs=(np.arange(x0,x1,dtype=f32)/W); fr=1.12-ss(p*.62)*1.35 if p<1.62 else -1      # right-to-left reveal
    w=np.clip((xs-fr)/.14,0,1)*q; Y0,Y1=y0+dy,y1+dy
    al=a*w[None,:,None]; roi=out[Y0:Y1,x0:x1]
    sh=np.clip((xs-(fr+.06))/.10,0,1)*np.clip(1-(xs-(fr+.06))/.10,0,1)*1.2 if p<1.62 else 0*xs
    out[Y0:Y1,x0:x1]=roi*(1-al)+al*np.clip(rgb*(1+sh[None,:,None]),0,1.0)
    return out
# ---------- frame ----------
def frame(n,TL):
    t=n/FPS; act=[s for s in TL['shots'] if s['t0']-s.get('xin',0)/2<=t<s['t1']+s.get('xout',0)/2]
    out=None
    for s in act:
        im=shot({**s,'t0':s['t0']-s.get('xin',0)/2,'t1':s['t1']+s.get('xout',0)/2},t)
        if out is None: out=im
        else:
            w=ss((t-(s['t0']-s['xin']/2))/s['xin']); out=out*(1-w)+im*w
    if out is None: out=np.zeros((H,W,3),f32)
    out*=up(VIG.astype(f32))[...,None]
    for c in TL['texts']: out=draw_text(out,c,t)
    k=1.
    for (c,half) in TL['dips']: k*=min(1,ss(abs(t-c)/half))
    k*=ss(t/1.6)*ss((DUR-1/FPS-t)/1.5)
    np.clip(out,0,None,out); hi=out>.82; out[hi]=.82+.18*(1-np.exp(-(out[hi]-.82)/.18))     # filmic shoulder
    out*=k
    g=GRAIN[n%3]; 
    if n%2: g=g[::-1]
    if n%4>1: g=g[:,::-1]
    out+=(g*(.35+.65*k))[...,None]
    return (np.clip(out,0,1)*255+.5).astype(np.uint8)
