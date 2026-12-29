# мерцание с учётом движения: поправка в точке кожи vs поправка в той же точке на прошлом кадре (по потоку)
import sys,subprocess,numpy as np,cv2,collections
sys.path.insert(0,'.')
from build import SRC,FPS,GRADE,END
W,H=540,960
def rd(cmd): return subprocess.Popen(cmd,stdout=subprocess.PIPE)
o=rd(['ffmpeg','-v','error','-i',SRC,'-t',str(END),'-vf',f'fps={FPS},scale=1080:1920:flags=lanczos,{GRADE},scale={W}:{H}:flags=area,format=rgb24','-f','rawvideo','-'])
rs=[rd(['ffmpeg','-v','error','-i',p,'-vf',f'scale={W}:{H}:flags=area,format=rgb24','-f','rawvideo','-']) for p in sys.argv[1:]]
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
CUTS=[6.383,7.758,8.508,9.317,10.225,11.783]; pg=None; prev=[None]*len(rs); acc=[collections.defaultdict(list) for _ in rs]; n=0
while True:
    a=o.stdout.read(W*H*3)
    if len(a)<W*H*3: break
    A=np.frombuffer(a,np.uint8).reshape(H,W,3); t=n/FPS; g=cv2.cvtColor(A,cv2.COLOR_RGB2GRAY)
    fl=dis.calc(g,pg,None) if pg is not None else None
    for i,r in enumerate(rs):
        d=np.frombuffer(r.stdout.read(W*H*3),np.uint8).reshape(H,W,3).astype(np.float32)-A.astype(np.float32)
        d=cv2.GaussianBlur(d,(0,0),4)                       # видимая (не шумовая) часть поправки
        if fl is not None and t>=6.4 and not any(abs(t-c)<0.05 for c in CUTS):
            wp=cv2.remap(prev[i],gx+fl[...,0],gy+fl[...,1],cv2.INTER_LINEAR)
            e=np.abs(d-wp).sum(2); acc[i][round(t*2)/2].append(np.percentile(e,99.5))
        prev[i]=d
    pg=g; n+=1
for p,c in zip(sys.argv[1:],acc):
    allv=[x for v in c.values() for x in v]
    print(p,'mean %.2f p95 %.2f |'%(np.mean(allv),np.percentile(allv,95)),' '.join(f"{k}:{np.mean(v):.1f}" for k,v in sorted(c.items())))
