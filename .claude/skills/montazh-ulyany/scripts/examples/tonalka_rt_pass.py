# v4: проход ретуши без мерцания. Поправка (ретушь − оригинал) сглаживается во времени
# с компенсацией движения (оптический поток DIS): предыдущая поправка «едет» вместе с кожей
# и смешивается с текущей; на склейках — сброс. Маски рук держатся несколько кадров при пропуске детекции.
import sys,subprocess,numpy as np,cv2,mediapipe as mp
sys.path.insert(0,'.')
from retouch import make_lm,half_mask,retouch,make_hands,body_mask,retouch_body
from build import SRC,FPS,OW,OH,GRADE,RT_FROM,END
CUTS=[6.383,7.758,8.508,9.317,10.225,11.783]; A=0.25
out=sys.argv[1]; DW,DH=540,960
rd=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-t',str(END),'-vf',f'fps={FPS},scale={OW}:{OH}:flags=lanczos,{GRADE},format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-c:v','ffv1','-pix_fmt','yuv444p',out],stdin=subprocess.PIPE)
lm=make_lm(True); hd=make_hands(True); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
gx,gy=np.meshgrid(np.arange(OW,dtype=np.float32),np.arange(OH,dtype=np.float32))
n=0; mvs=0; pm=bm=None; sm=None; pg=None; lasthands=[]; miss=99; hit=0
while True:
    b=rd.stdout.read(OW*OH*3)
    if len(b)<OW*OH*3: break
    f=np.frombuffer(b,np.uint8).reshape(OH,OW,3); t=n/FPS
    if t>=RT_FROM:
        cut=any(abs(t-c)<0.5/FPS for c in CUTS)
        small=cv2.resize(f,(DW,DH),interpolation=cv2.INTER_AREA); gray=cv2.cvtColor(small,cv2.COLOR_RGB2GRAY)
        img=mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(small)); ms=int(n*1000/FPS)
        r=lm.detect_for_video(img,ms); h=hd.detect_for_video(img,ms)
        if h.hand_landmarks: lasthands=h.hand_landmarks; miss=0
        else: miss+=1
        hands=lasthands if miss<=12 else []
        g=f
        if r.face_landmarks:
            hit+=1; L=r.face_landmarks[0]; m,fw=half_mask(L,OW,OH)
            pm=m if (pm is None or cut) else 0.5*m+0.5*pm
            g=retouch(f.copy(),pm,fw)
            bmask=body_mask(f,L,hands,fw)
            bm=bmask if (bm is None or cut) else 0.5*bmask+0.5*bm
            g=retouch_body(g,bm,fw)
        d=g.astype(np.float32)-f.astype(np.float32)
        if sm is None or cut or pg is None: sm=d; mv=0; mvs=0
        else:
            fl=dis.calc(gray,pg,None)*(OW/DW)                  # текущий → предыдущий
            fl=cv2.resize(fl,(OW,OH),interpolation=cv2.INTER_LINEAR)
            warped=cv2.remap(sm,gx+fl[...,0],gy+fl[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            fls=cv2.resize(fl,(DW,DH))*(DW/OW); sx,sy=np.meshgrid(np.arange(DW,dtype=np.float32),np.arange(DH,dtype=np.float32))
            pw=cv2.remap(pg,sx+fls[...,0],sy+fls[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            err=cv2.GaussianBlur(np.abs(gray.astype(np.float32)-pw.astype(np.float32)),(0,0),3)
            am=cv2.resize(np.clip(err/8,A,1),(OW,OH))[...,None]   # где поток ошибается (быстрые руки) — без «хвостов»
            sm=am*d+(1-am)*warped
            mv1=cv2.GaussianBlur(np.clip((am-A)/(1-A),0,1)[...,0],(0,0),25)[...,None]
            mv=mv1 if np.isscalar(mvs) else 0.15*mv1+0.85*mvs; mvs=mv   # плавно во времени и по площади
        pg=gray
        f=np.clip(f.astype(np.float32)+sm*(1-0.7*mv),0,255).astype(np.uint8)
    wr.stdin.write(f.tobytes()); n+=1
wr.stdin.close(); wr.wait(); print('frames',n,'face',hit,flush=True)
