# проход ретуши: исходник → (масштаб, цвет) → ретушь половины лица с RT_FROM → ffv1
import sys,subprocess,numpy as np,cv2,mediapipe as mp
sys.path.insert(0,'.')
from retouch import make_lm,half_mask,retouch,make_hands,body_mask,retouch_body
from build import SRC,FPS,OW,OH,GRADE,RT_FROM,END
out=sys.argv[1]; DW,DH=540,960
rd=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-t',str(END),'-vf',f'fps={FPS},scale={OW}:{OH}:flags=lanczos,{GRADE},format=rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-c:v','ffv1','-pix_fmt','yuv444p',out],stdin=subprocess.PIPE)
lm=make_lm(True); hd=make_hands(True); n=0; pm=None; bm=None; hit=0
while True:
    b=rd.stdout.read(OW*OH*3)
    if len(b)<OW*OH*3: break
    f=np.frombuffer(b,np.uint8).reshape(OH,OW,3); t=n/FPS
    if t>=RT_FROM:
        small=cv2.resize(f,(DW,DH),interpolation=cv2.INTER_AREA)
        r=lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(small)),int(n*1000/FPS))
        if r.face_landmarks:
            hit+=1; m,fw=half_mask(r.face_landmarks[0],OW,OH)
            pm=m if pm is None else 0.6*m+0.4*pm          # маска без дрожания
            f=retouch(f.copy(),pm,fw)
            h=hd.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(small)),int(n*1000/FPS))
            b=body_mask(f,r.face_landmarks[0],h.hand_landmarks,fw)          # v3: шея, плечи, декольте
            bm=b if bm is None else 0.6*b+0.4*bm
            f=retouch_body(f,bm,fw)
    wr.stdin.write(f.tobytes()); n+=1
wr.stdin.close(); wr.wait(); print('frames',n,'face',hit,flush=True)
