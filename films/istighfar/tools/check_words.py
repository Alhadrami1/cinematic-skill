import sys
from faster_whisper import WhisperModel
import subprocess,numpy as np
D=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
m=WhisperModel('Systran/faster-whisper-medium',device='cpu',compute_type='int8',cpu_threads=2)
for f in sys.argv[1:]:
    s,_=m.transcribe(D(f),language='ar',word_timestamps=True,beam_size=3)
    print(f.split('/')[-1],' '.join(f'{w.word.strip()}[{w.start:.2f}-{w.end:.2f}]' for x in s for w in x.words),flush=True)
