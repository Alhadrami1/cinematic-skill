#!/usr/bin/env python3
"""Synthesised nature beds only (rain, wind, sea, dawn stream). No instruments, no percussion."""
import sys,numpy as np
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000;D=180;N=SR*D;r=np.random.default_rng(4)
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,a:sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
t=np.arange(N)/SR
def env(pts): p=np.array(pts,float); return np.interp(t,p[:,0],p[:,1])
def slow(s,lo,hi,sec):
    q=np.random.default_rng(s); k=np.arange(0,D+2*sec,sec); v=q.uniform(lo,hi,len(k)); u=t/sec; i=u.astype(int); f=u-i; f=f*f*(3-2*f); return v[i]*(1-f)+v[i+1]*f
def white(): return r.standard_normal(N)
out=np.zeros((N,2))
for ch in(0,1):
    rain=bp(white(),900,9000)*.055+bp(white(),250,900)*.045
    d=np.zeros(N); idx=r.integers(0,N-900,D*95); amp=r.exponential(.5,len(idx))
    ker=np.exp(-np.arange(700)/70)*np.sin(2*np.pi*np.arange(700)*(2300/SR)*np.linspace(1,1.5,700))
    d[idx]=amp; from scipy.signal import fftconvolve; rain=rain+fftconvolve(d,ker)[:N]*.032
    out[:,ch]+=rain*env([(0,0),(2,.9),(13,.85),(19,.45),(21,.6),(26,.5),(31,.12),(38,0),(66,0),(68.5,.32),(75,.28),(78,0),(155,0),(157.5,.42),(164,.34),(168,0),(180,0)])
    w=bp(white(),90,420)*slow(10,.3,1,5)*1.0+bp(white(),420,950)*slow(11+ch,.0,.55,3.2)*.5
    out[:,ch]+=w*.24*env([(0,.15),(13,.4),(20,.5),(40,.75),(60,.85),(68,.4),(85,.55),(92,.25),(105,.25),(113,.6),(125,.35),(145,.22),(155,.4),(168,.42),(180,.25)])
    sea=lp(white(),650)*(.25+.75*np.clip(np.sin(2*np.pi*t/7.3+ch*.5),0,1)**1.6)+bp(white(),1500,5000)*.10*np.clip(np.sin(2*np.pi*t/7.3-.7+ch*.5),0,1)**3
    out[:,ch]+=sea*.42*env([(0,0),(20,0),(22,.35),(27,0),(84,0),(86.5,.9),(90,.8),(94,0),(154,0),(157,.75),(165,.6),(169.5,0),(180,0)])
    b=bp(white(),500,2600)*slow(30+ch,.4,1,.7)*slow(33+ch,.6,1,.23)
    out[:,ch]+=b*.045*env([(0,0),(126,0),(131,.8),(150,.9),(154,.2),(156,0),(167,0),(171,1),(177,.9),(180,0)])
f=np.ones(N); k=int(1.2*SR); f[:k]=np.linspace(0,1,k); f[-2*SR:]=np.linspace(1,0,2*SR); out*=f[:,None]
wavfile.write(sys.argv[1],SR,(np.clip(out,-1,1)*32767).astype(np.int16)); print('peak',abs(out).max(),'rms',out.std())
