# Пятно на бежевой кофте: трекинг по цвету (темнее и краснее вязки), координаты исходника по меткам кадров
import subprocess,re,json,numpy as np,cv2,threading
X0,Y0,W,H=200,2300,1500,1540
p=subprocess.Popen(['ffmpeg','-v','info','-nostats','-copyts','-ss','7.5','-i','source.mov','-vf',f'trim=start=8.0345:end=13.3333,crop={W}:{H}:{X0}:{Y0},showinfo',
                    '-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
err=[]; th=threading.Thread(target=lambda: err.append(p.stderr.read().decode())); th.start()
F=[]
while True:
    b=p.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    F.append(np.frombuffer(b,np.uint8).reshape(H,W,3))
p.wait(); th.join(); pts=[float(v) for v in re.findall(r'pts_time:([\d.]+)',err[0])]
def find(f,x,y,R):
    P=40; a,b=max(y-R-P,0),max(x-R-P,0); c=f[a:y+R+P,b:x+R+P]
    lab=cv2.cvtColor(c,cv2.COLOR_BGR2LAB).astype(np.float32)
    dL=cv2.GaussianBlur(lab[...,0],(0,0),2.5)-cv2.GaussianBlur(lab[...,0],(0,0),15)
    da=cv2.GaussianBlur(lab[...,1],(0,0),2.5)-cv2.GaussianBlur(lab[...,1],(0,0),15)
    s=(-dL/3.5+da/0.45)
    s=s[P-(y-R-a if False else 0):,:] if False else s
    yy,xx=np.unravel_index(s[P//2:-P//2,P//2:-P//2].argmax(),s[P//2:-P//2,P//2:-P//2].shape)
    v=float(s[P//2+yy,P//2+xx]); return b+P//2+int(xx),a+P//2+int(yy),v,float(dL[P//2+yy,P//2+xx]),float(da[P//2+yy,P//2+xx])
i0=min(i for i in range(len(pts)) if pts[i]>=8.5)
x0,y0,v0,_,_=find(F[i0],757-X0,3045-Y0,25); print('start',x0+X0,y0+Y0,round(v0,1))
def run(order):
    x,y=x0,y0; vx=vy=0; out={}
    for i in order:
        nx,ny,v,dl,da=find(F[i],int(x+vx),int(y+vy),40)
        ok=v>12 and dl<-6 and da>1.2
        if ok: vx,vy=0.5*(nx-x),0.5*(ny-y); x,y=nx,ny
        out[i]=(x+X0,y+Y0,round(v,1),ok)
    return out
R={**run(range(i0,len(F))),**run(range(i0,-1,-1))}
out=[(pts[i],*R[i]) for i in range(len(F))]
json.dump(out,open('spot/track.json','w'))
print('ok',sum(o[4] for o in out),'/',len(out))
for o in out[::12]: print(o)
# второй отрезок: после того как рука уходит (≈11.2 с), заново находим пятно
j0=min(i for i in range(len(pts)) if pts[i]>=11.30)
x1,y1,v1,_,_=find(F[j0],742-X0,3082-Y0,40); print('restart',pts[j0],x1+X0,y1+Y0,round(v1,1))
def run2(order,x,y):
    vx=vy=0; out={}
    for i in order:
        nx,ny,v,dl,da=find(F[i],int(x+vx),int(y+vy),30)
        ok=v>12 and dl<-6 and da>1.2 and v<30   # v≥30 — это уже ногти/пальцы
        if ok: vx,vy=0.5*(nx-x),0.5*(ny-y); x,y=nx,ny
        out[i]=(x+X0,y+Y0,round(v,1),ok)
    return out
R2={**run2(range(j0,len(F)),x1,y1),**run2(range(j0,-1,-1),x1,y1)}
out2=[(pts[i],*R2[i]) for i in range(len(F))]
json.dump(out2,open('spot/track_b.json','w'))
for o in out2[150::8]: print(o)
