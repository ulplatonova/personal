# «Подарки НГ»: убираем мерцание гирлянд на плане с Ульяной (с 9,745 с).
# Мерцание с периодом 3 кадра → среднее по 3 кадрам гасит его. Применяем только там, где нет движения (фон),
# движение меряем по разнице усреднённых кадров (в них мерцания уже нет).
import subprocess,sys,numpy as np
from scipy.ndimage import uniform_filter
SRC,OUT,T0=sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 9.745
W,H,FPS=1080,1920,60
rd=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','8','-preset','fast','-pix_fmt','yuv444p',OUT],stdin=subprocess.PIPE)
N=W*H*3
def get():
    b=rd.stdout.read(N); return None if len(b)<N else np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)
from collections import deque
k0=int(round(T0*FPS)); buf={}; A={}; j=0; eof=False; nxt=0; n=None
def load(upto):
    global nxt,n
    while n is None and nxt<=upto:
        f=get()
        if f is None: n=nxt; break
        buf[nxt]=f; nxt+=1
def F(q):
    load(q); return buf[min(q,(n or nxt)-1)] if q>=0 else buf[0]
def avg(q): return (F(max(q-1,k0))+F(q)+F(q+1))/3
while True:
    load(j+3)
    if n is not None and j>=n: break
    if j<k0: wr.stdin.write(F(j).astype(np.uint8).tobytes())
    else:
        for q in (j-2,j,j+2):
            q=max(q,k0)
            if q not in A: A[q]=avg(q)
        a=avg(j) if j not in A else A[j]; A[j]=a
        p=A[max(j-2,k0)]; nx=A[j+2] if (j+2) in A else avg(j+2)
        mot=uniform_filter(np.abs(nx-p).mean(2),9); mot=np.maximum(mot,uniform_filter(mot,41))   # v2: строже — коробки в медленном движении не размываются
        w=np.clip((mot-2.0)/2.5,0,1)[...,None]   # v2: фон усредняем смелее
        # v2: в движущихся местах (Ульяна, коробки) — не усредняем кадры (размоет), а выравниваем локальную яркость
        # кадра под среднее по 3 кадрам: мерцание света на лице и коробках уходит, резкость остаётся
        fj=F(j); bl=lambda x: uniform_filter(x,(31,31,1))
        r=np.clip((bl(a)+2)/(bl(fj)+2),0.85,1.15)
        mov=fj*r
        wr.stdin.write(np.clip(a*(1-w)+mov*w,0,255).astype(np.uint8).tobytes())
    for q in [q for q in buf if q<j-3]: del buf[q]
    for q in [q for q in A if q<j-3]: del A[q]
    j+=1
wr.stdin.close(); wr.wait(); print('frames',j)
