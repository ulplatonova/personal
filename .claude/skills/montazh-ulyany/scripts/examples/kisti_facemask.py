# v9: маска кожи лица (без волос/линии роста волос) → желтизна тональника убирается только там
import sys,subprocess,numpy as np,cv2,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
src,dst=sys.argv[1],sys.argv[2]; W,H=540,960
lm=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path='../models/face_landmarker.task'),running_mode=vision.RunningMode.VIDEO,num_faces=1,
    min_face_detection_confidence=0.4,min_tracking_confidence=0.4))
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
BROW_TOP=[10,338,297,332,284,251,21,54,103,67,109]   # верх лба — опускаем к бровям, чтобы не задеть линию роста волос
rd=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r','60','-i','-','-c:v','ffv1',dst],stdin=subprocess.PIPE)
prev=np.zeros((H,W),np.float32); n=0; hit=0
while True:
    b=rd.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    r=lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f)),int(n*1000/60))
    m=np.zeros((H,W),np.float32)
    if r.face_landmarks:
        hit+=1; L=r.face_landmarks[0]; P={i:np.array([L[i].x*W,L[i].y*H]) for i in OVAL}
        brow=np.mean([[L[i].x*W,L[i].y*H] for i in (70,63,105,66,107,336,296,334,293,300)],0)
        fh=np.linalg.norm(np.array([L[152].x*W,L[152].y*H])-np.array([L[10].x*W,L[10].y*H]))
        pts=[]
        for i in OVAL:
            p=P[i].copy()
            if i in BROW_TOP:   # лоб: не выше 0.07 высоты лица над бровями
                lim=brow[1]-0.07*fh
                if p[1]<lim: p[1]=lim
            pts.append(p)
        c=np.mean(pts,0); pts=[c+(p-c)*0.94 for p in pts]   # чуть внутрь от контура (волосы по бокам)
        cv2.fillPoly(m,[np.array(pts,np.int32)],1.0)
        k=int(fh*0.12)|1; m=cv2.GaussianBlur(m,(k,k),0)
    m=0.6*m+0.4*prev if m.any() and prev.any() else (m if m.any() else prev*0.7)
    prev=m; wr.stdin.write((np.clip(m,0,1)*255).astype(np.uint8).tobytes()); n+=1
wr.stdin.close(); wr.wait(); print('frames',n,'face',hit)
