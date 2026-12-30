# финал: 4K-кадры (тот же цвет) + поправка ретуши из одобренного черновика (rt.mkv − nort.mkv), увеличенная до 4K
import sys,subprocess,numpy as np,cv2
sys.path.insert(0,'.')
from build import SRC,FPS,GRADE,END
OW,OH=2160,3840; W,H=1080,1920
def rd(cmd): return subprocess.Popen(cmd,stdout=subprocess.PIPE)
big=rd(['ffmpeg','-v','error','-i',SRC,'-t',str(END),'-vf',f'fps={FPS},scale={OW}:{OH}:flags=lanczos,{GRADE},format=rgb24','-f','rawvideo','-'])
a=rd(['ffmpeg','-v','error','-i','nort.mkv','-f','rawvideo','-pix_fmt','rgb24','-'])
b=rd(['ffmpeg','-v','error','-i','rt.mkv','-f','rawvideo','-pix_fmt','rgb24','-'])
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','6','-preset','fast','-pix_fmt','yuv444p',sys.argv[1]],stdin=subprocess.PIPE)
n=0
while True:
    f=big.stdout.read(OW*OH*3)
    if len(f)<OW*OH*3: break
    x=np.frombuffer(a.stdout.read(W*H*3),np.uint8).reshape(H,W,3).astype(np.int16)
    y=np.frombuffer(b.stdout.read(W*H*3),np.uint8).reshape(H,W,3).astype(np.int16)
    d=(y-x).astype(np.float32)
    if np.abs(d).max()>0: 
        d=cv2.resize(d,(OW,OH),interpolation=cv2.INTER_CUBIC)
        f=np.clip(np.frombuffer(f,np.uint8).reshape(OH,OW,3).astype(np.float32)+d,0,255).astype(np.uint8).tobytes()
    wr.stdin.write(f); n+=1
wr.stdin.close(); wr.wait(); print('frames',n)
