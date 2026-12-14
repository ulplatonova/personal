# Покадровая проверка: где после заплатки пятно ещё видно (детектор «темнее и краснее вязки» вокруг ожидаемой точки)
import json,subprocess,re,threading,numpy as np,cv2,sys
KEYS=json.load(open('spot/keys.json')); PW,PH,DY=[int(v) for v in sys.argv[1:4]] if len(sys.argv)>3 else (56,80,60)
def lin(i):
    parts=[]
    for sg in KEYS:
        for (a,*p),(b,*q) in zip(sg,sg[1:]): parts.append(f"between(t,{a:.4f},{b:.4f})*({p[i]:.1f}+{q[i]-p[i]:.2f}*(t-{a:.4f})/{b-a:.4f})")
    return '+'.join(parts)
EN='+'.join(f"between(t,{sg[0][0]:.4f},{sg[-1][0]:.4f})" for sg in KEYS); XE,YE=lin(0),lin(1)
X0,Y0,W,H=200,2300,1500,1540
fc=(f"[0:v]trim=start=8.0345:end=13.3333,format=gbrp,split[sp0][sp1];[sp1]crop={PW}:{PH}:x='max(0,{XE}-{PW//2})':y='max(0,{YE}-{PH//2}+{DY})',format=gbrap[pt0];[1:v]format=gray,scale={PW}:{PH}[pm];[pt0][pm]alphamerge[pt];"
    f"[sp0][pt]overlay=x='{XE}-{PW//2}':y='{YE}-{PH//2}':eval=frame:format=gbrp:enable='{EN}',crop={W}:{H}:{X0}:{Y0},showinfo[v]")
p=subprocess.Popen(['ffmpeg','-v','info','-nostats','-copyts','-ss','7.5','-t','6','-i','source.mov','-loop','1','-t','6','-i','spot/mask.png','-filter_complex',fc,'-map','[v]','-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
LOG=[]
def rd():
    for line in iter(p.stderr.readline,b''): LOG.append(line.decode(errors='ignore'))
th=threading.Thread(target=rd,daemon=True); th.start()
# ожидаемая позиция = исходный трекинг (A до 10.56, B после)
A={round(t,3):(x,y,ok) for t,x,y,v,ok in json.load(open('spot/track.json'))}; B={round(t,3):(x,y,ok) for t,x,y,v,ok in json.load(open('spot/track_b.json'))}
def exp(t):
    import bisect
    for sg in KEYS:
        if sg[0][0]<=t<=sg[-1][0]:
            for (a,*p),(b,*q) in zip(sg,sg[1:]):
                if a<=t<=b: f=(t-a)/(b-a); return p[0]+f*(q[0]-p[0]),p[1]+f*(q[1]-p[1])
    return None
bad=[];n=0;PI=[0];PT=[]
while True:
    bb=p.stdout.read(W*H*3)
    if len(bb)<W*H*3: break
    f=np.frombuffer(bb,np.uint8).reshape(H,W,3); t=None
    n+=1
    import time
    while True:
        while PI[0]<len(LOG):
            m=re.search(r'pts_time:([\d.]+)',LOG[PI[0]]); PI[0]+=1
            if m: PT.append(float(m.group(1)))
        if len(PT)>=n: t=PT[n-1]; break
        time.sleep(0.005)
    e=exp(t)
    if not e: continue
    x,y=int(e[0])-X0,int(e[1])-Y0; R=40; P=40
    c=f[y-R-P:y+R+P,x-R-P:x+R+P]; lab=cv2.cvtColor(c,cv2.COLOR_BGR2LAB).astype(np.float32)
    dL=cv2.GaussianBlur(lab[...,0],(0,0),2.5)-cv2.GaussianBlur(lab[...,0],(0,0),15); da=cv2.GaussianBlur(lab[...,1],(0,0),2.5)-cv2.GaussianBlur(lab[...,1],(0,0),15)
    s=(-dL/3.5+da/0.45)[P:-P,P:-P]; yy,xx=np.unravel_index(s.argmax(),s.shape); v=float(s.max())
    if v>11 and float(da[P+yy,P+xx])>1.2: bad.append((round(t,3),int(xx-R),int(yy-R),round(v,1)))
print('frames',n,'residual',len(bad))
for b in bad: print(b)
