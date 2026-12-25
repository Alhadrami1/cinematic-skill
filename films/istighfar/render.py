#!/usr/bin/env python3
"""render.py still OUT.jpg t1 t2 ...   |   render.py chunk OUT.mp4 firstframe lastframe(exclusive)"""
import sys,subprocess,cv2,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import engine as E; from timeline import TL
if sys.argv[1]=='still':
    for t in map(float,sys.argv[3:]): cv2.imwrite(sys.argv[2]%t if '%' in sys.argv[2] else sys.argv[2],E.frame(int(round(t*24)),TL),[cv2.IMWRITE_JPEG_QUALITY,93])
else:
    out,a,b=sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{E.W}x{E.H}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','15','-threads','2','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out+'.part.mp4'],stdin=subprocess.PIPE)
    for n in range(a,b): p.stdin.write(E.frame(n,TL).tobytes())
    p.stdin.close(); assert p.wait()==0; pathlib.Path(out+'.part.mp4').rename(out)
