#!/usr/bin/env python3
"""pitch.py TARGET_HZ OUT_DIR files... : bring every narration take near one deep register (formants preserved). Never use on recitation."""
import sys,subprocess,pathlib,numpy as np
def f0(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,np.float32); F=[]
    for i in range(0,len(x)-400,160):
        w=x[i:i+400]
        if w.std()<.02: continue
        c=np.correlate(w,w,'full')[399:]; k=np.argmax(c[32:115])+32
        if c[k]>.5*c[0]: F.append(8000/k)
    return float(np.median(F))
if __name__=='__main__':
    T=float(sys.argv[1]); O=pathlib.Path(sys.argv[2]); O.mkdir(exist_ok=True)
    for f in sys.argv[3:]:
        a=f0(f); r=min(1,max(.78,T/a)); o=O/pathlib.Path(f).name
        subprocess.run(['ffmpeg','-v','error','-y','-i',f]+(['-af',f'rubberband=pitch={r}:formant=preserved:pitchq=quality'] if r<.985 else [])+[str(o)],check=True)
        print(o.name,round(a),'->',round(f0(str(o))),f'x{r:.2f}')
