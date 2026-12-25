#!/usr/bin/env python3
"""Grade each still into one emerald / antique-gold / deep-black look and estimate its depth.
usage: prep.py IMG_DIR OUT_DIR DEPTH.onnx [ids...]"""
import sys,pathlib,numpy as np,cv2,onnxruntime as ort
sys.path.insert(0,str(pathlib.Path(__file__).parent)); from timeline import GRADE
I,O,M=map(pathlib.Path,sys.argv[1:4]); ids=sys.argv[4:] or list(GRADE); O.mkdir(exist_ok=True,parents=True)
so=ort.SessionOptions(); so.intra_op_num_threads=2; net=ort.InferenceSession(str(M),so)
W=4224; H=2376
for k in ids:
    g=dict(cy=.5,cx=.5,fit=1.,exp=1.,gam=1.,sat=.8,teal=.85,tone=.5,con=1.,gold=1.); g.update(GRADE[k])
    im=cv2.imread(str(I/f'{k}.jpg')).astype(np.float32)/255; h,w=im.shape[:2]
    cw=min(w,h*16/9)*g['fit']; ch=cw*9/16; x=int(np.clip(g['cx']*w-cw/2,0,w-cw)); y=int(np.clip(g['cy']*h-ch/2,0,h-ch))
    im=im[y:y+int(ch),x:x+int(cw)]; print(k,'src',im.shape[1],'x',im.shape[0],flush=True)
    im=np.clip(cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4 if im.shape[1]<W else cv2.INTER_AREA),0,1)
    # depth (1 = near)
    s=cv2.resize(im,(924,518),interpolation=cv2.INTER_AREA)[...,::-1]; s=((s-[.485,.456,.406])/[.229,.224,.225]).astype(np.float32).transpose(2,0,1)[None]
    d=net.run(None,{net.get_inputs()[0].name:s})[0].squeeze(); lo,hi=np.percentile(d,[1,99]); d=np.clip((d-lo)/(hi-lo+1e-6),0,1).astype(np.float32)
    d=cv2.dilate(d,np.ones((7,7))); d=cv2.GaussianBlur(d,(0,0),5); np.save(O/f'{k}_d.npy',cv2.resize(d,(960,540)))
    # hue: pull blue / violet to emerald, keep warm hues, tame saturation
    hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); hu=hsv[...,0]
    wb=np.clip((hu-165)/25,0,1)*np.clip((325-hu)/25,0,1)*g['teal']; hsv[...,0]=hu*(1-wb)+162*wb
    hsv[...,1]*=g['sat']*(1-.35*wb); im=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
    im=np.power(np.clip(im,0,1),g['gam'])*g['exp']; L=(im@np.float32([.114,.587,.299]))[...,None]
    c=g['con']; im=np.clip(im,0,None); m=.38; im=np.where(im<m,m*np.power(np.clip(im/m,0,1),1+.35*c),im)
    # split tone
    sh=np.exp(-(L/.26)**2); hl=np.clip((L-.30)/.5,0,1)
    im=im*(1-sh*g['tone']*.55)+sh*g['tone']*.55*L*np.float32([1.02,1.22,.62])
    im*=1-hl*g['gold']*np.float32([.30,.07,0.]); im+=np.float32([.010,.014,.006])*sh
    im=np.where(im>.8,.8+.2*(1-np.exp(-(im-.8)/.2)),im)
    cv2.imwrite(str(O/f'{k}.png'),(np.clip(im,0,1)*65535).astype(np.uint16),[cv2.IMWRITE_PNG_COMPRESSION,1])
