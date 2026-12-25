#!/usr/bin/env python3
"""mix.py VOICE_DIR QURAN_DIR SFX.wav OUT_DIR : places narration and recitation on the clock, ducks the nature bed, writes stems + mix.
The recitation is only trimmed at its silent ends and level-matched; it is never stretched, filtered or overlapped."""
import sys,json,subprocess,pathlib,numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
H=pathlib.Path(__file__).parent; V,Q,SF,O=map(pathlib.Path,sys.argv[1:5]); O.mkdir(exist_ok=True,parents=True)
C=json.loads((H/'cues.json').read_text()); SR=48000; N=SR*180
def rd(f,af='anull'): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-af',af,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
def trim(x):
    x=x.astype(np.float64); e=np.sqrt(np.maximum(uniform_filter1d(x*x,960),0)); i=np.where(e>.012*max(e.max(),1e-6)*2)[0]; a=max(0,i[0]-int(.06*SR)); b=min(len(x),i[-1]+int(.18*SR)); x=x[a:b]
    k=int(.03*SR); x[:k]*=np.linspace(0,1,k); x[-k*3:]*=np.linspace(1,0,k*3); return x
def lev(x,rms): m=np.abs(x)>.02*np.abs(x).max(); return x*(rms/np.sqrt((x[m]**2).mean()))
def one(d,k): return next(iter(sorted(d.glob(k+'.*')) or sorted(d.glob(k+'_*'))))
nar=np.zeros(N); qur=np.zeros(N); T={}; prev=0; bad=0
for kind,D,bus,r,af in(('voice',V,nar,.105,'highpass=f=65,equalizer=f=130:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=1.5,acompressor=threshold=0.12:ratio=2.2:attack=12:release=180'),('quran',Q,qur,.105,'anull')):
    for k,t in C[kind].items():
        x=lev(trim(rd(one(D,k),af)),r); a=int(t*SR); bus[a:a+len(x)]+=x[:N-a]; T[k]=[t,round(t+len(x)/SR,2)]
seq=sorted((v[0],v[1],k) for k,v in T.items())
for i,(a,b,k) in enumerate(seq):
    nx=seq[i+1][0] if i+1<len(seq) else 179.6; f='' if b<=nx else '  << OVERLAP'; bad+=b>nx; print(f'{k:5s} {a:7.2f} -> {b:7.2f}  gap {nx-b:5.2f}{f}')
(H/'data'/'timing.json').write_text(json.dumps(T,indent=1))
# light natural room on the narrator only
ir=np.random.default_rng(1).standard_normal(int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR*7.5); ir[:int(.018*SR)]=0
from scipy.signal import fftconvolve,butter,sosfilt
wet=sosfilt(butter(2,[250,3800],'band',fs=SR,output='sos'),fftconvolve(nar,ir/np.sqrt((ir**2).sum()))[:N]); narr=nar+wet*.10
sr,sfx=wavfile.read(SF); sfx=sfx.astype(float)/32768
e=lambda x,s:np.clip(uniform_filter1d(np.sqrt(np.maximum(uniform_filter1d(x*x,4800),0)),int(s*SR))/.05,0,1)
duck=1-.50*e(nar,.6)-.0; duck*=1-.72*e(qur,.9)
bed=sfx*1.25*duck[:,None]; mix=np.stack([narr+qur]*2,1)+bed
for n,x in(('stem_narration',narr),('stem_quran',qur),('stem_nature',bed),('premix',mix)): wavfile.write(O/f'{n}.wav',SR,np.clip(x,-1,1).astype(np.float32))
import re
p=O/'premix.wav'; r=subprocess.run(['ffmpeg','-i',str(p),'-af','loudnorm=I=-16:TP=-1.5:LRA=14:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; m=json.loads(re.search(r'\{[^{}]*input_i[^{}]*\}',r,re.S)[0])
g=-16-float(m['input_i']); print('measured',m['input_i'],'LUFS, gain',round(g,2))
subprocess.run(['ffmpeg','-v','error','-y','-i',str(p),'-af',f'volume={g}dB,alimiter=limit=0.82:level=disabled:attack=3:release=80','-ar','48000','-t','180',str(O/'mix.wav')],check=True)
sys.exit(1 if bad else 0)
