import json,sys,torch,soundfile as sf,os
torch.set_num_threads(4); torch.jit.script=lambda f,*a,**k:f
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained('openbmb/VoxCPM2',load_denoiser=False,optimize=False)
L=json.load(open('tts/lines.json')); J=json.load(open('tts/lines.json'))['s1a']
seed=int(sys.argv[1]);
for k in (sys.argv[2:] or L):
    torch.manual_seed(seed); w=m.generate(text='(slow, calm, solemn, deep voice)'+L[k],reference_wav_path='tts/d0.wav',cfg_value=2.0,inference_timesteps=10)
    sf.write(f'tts/l/{k}_{seed}.wav',w,m.tts_model.sample_rate); print('DONE',k,round(len(w)/m.tts_model.sample_rate,2),flush=True)
