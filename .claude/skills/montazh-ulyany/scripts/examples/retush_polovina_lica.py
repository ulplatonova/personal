# Ретушь кожи только на накрашенной половине лица (слева в кадре = правая щека Ульяны).
# Точечно: комедоны/прыщики/точки заменяются соседней кожей с её же зерном; лёгкое выравнивание
# средних частот (пятнистость), мелкая текстура (поры) не трогается — без эффекта «блюра».
import numpy as np,cv2,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
MID=[10,151,9,8,168,6,197,195,5,4,1,19,94,2,164,0,11,12,13,14,15,16,17,18,200,199,175,152]
LOV=[148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
LIPS=[61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]
EYE=[33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]
BROW=[70,63,105,66,107,55,65,52,53,46]
NOSE=[168,193,245,188,174,236,198,209,129,98,97,2,326,327,358,429,420,456,399,412,465,417]
def make_lm(video=True):
    return vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path='/home/user/personal/montage/models/face_landmarker.task'),
        running_mode=vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE,num_faces=1,
        min_face_detection_confidence=0.4,min_tracking_confidence=0.4))
def odd(x): x=int(x); return x+1-x%2
def half_mask(L,W,H):
    P=lambda i: (L[i].x*W,L[i].y*H)
    fw=np.hypot(*(np.subtract(P(234),P(454))))
    m=np.zeros((H,W),np.float32)
    cv2.fillPoly(m,[np.array([P(i) for i in MID+LOV],np.int32)],1)
    cut=np.zeros_like(m)
    for poly,grow in ((LIPS,0.04),(EYE,0.09),(BROW,0.05),(NOSE,0.03)):
        pts=np.array([P(i) for i in poly],np.float32); c=pts.mean(0); pts=c+(pts-c)*(1+grow*8)
        cv2.fillPoly(cut,[pts.astype(np.int32)],1)
    cut=cv2.dilate(cut,np.ones((odd(fw*0.04),)*2,np.uint8))
    m=m*(1-cut)
    m=cv2.erode(m,np.ones((odd(fw*0.05),)*2,np.uint8))
    m=cv2.GaussianBlur(m,(0,0),fw*0.025)
    return m,fw
def retouch(rgb,m,fw,strength=1.0):
    if m.max()<0.01: return rgb
    lab=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB).astype(np.float32)
    Lc,ac,bc=lab[...,0],lab[...,1],lab[...,2]
    k=odd(max(5,fw*0.05))
    B=cv2.medianBlur(Lc.astype(np.uint8),k).astype(np.float32)
    Am=cv2.medianBlur(ac.astype(np.uint8),k).astype(np.float32)
    Bm=cv2.medianBlur(bc.astype(np.uint8),k).astype(np.float32)
    D=B-Lc; R=ac-Am
    w=np.maximum(np.clip((D-3)/9,0,1),np.clip((R-2.5)/7,0,1))*(m>0.02)*np.clip((16-D)/4,0,1)
    w=cv2.dilate(w,np.ones((odd(fw*0.006),)*2,np.uint8)); w=cv2.GaussianBlur(w,(0,0),max(0.8,fw*0.003))
    w=np.clip(w,0,1)*m*strength
    s=max(0.7,fw*0.0035); hp=Lc-cv2.GaussianBlur(Lc,(0,0),s)
    off=int(k*0.8); hp_n=np.roll(hp,off,axis=1)      # зерно соседней кожи
    Lr=Lc+w*((B+hp_n)-Lc); ar=ac+w*(Am-ac); br=bc+w*(Bm-bc)
    s1,s2=fw*0.007,fw*0.035                           # выравнивание пятнистости (средние частоты)
    band=cv2.GaussianBlur(Lr,(0,0),s1)-cv2.GaussianBlur(Lr,(0,0),s2)
    banda=cv2.GaussianBlur(ar,(0,0),s1)-cv2.GaussianBlur(ar,(0,0),s2)
    Lr=Lr-0.15*strength*m*np.clip(band,-4,4); ar=ar-0.2*strength*m*np.clip(banda,-3,3)
    out=np.stack([Lr,ar,br],-1).clip(0,255).astype(np.uint8)
    return cv2.cvtColor(out,cv2.COLOR_LAB2RGB)

# --- тело: шея, плечи, декольте (v3) ---
def make_hands(video=True):
    return vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path='/home/user/personal/montage/models/hand_landmarker.task'),
        running_mode=vision.RunningMode.VIDEO if video else vision.RunningMode.IMAGE,num_hands=2,
        min_hand_detection_confidence=0.2,min_hand_presence_confidence=0.2,min_tracking_confidence=0.2))
def body_mask(rgb,L,hands,fw):
    H,W=rgb.shape[:2]
    chin=L[152].y*H; jaw=max(L[172].y,L[397].y)*H
    lab=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB).astype(np.float32)
    a,b=lab[...,1]-128,lab[...,2]-128
    skin=((a>6)&(b>6)&(lab[...,0]>60)).astype(np.float32)          # кожа (полотенце, шторка — без цвета)
    yy=np.arange(H)[:,None]; reg=(yy>chin+0.04*fw).astype(np.float32)*np.ones((1,W),np.float32)
    m=skin*reg
    face=np.zeros((H,W),np.float32)
    cv2.fillPoly(face,[np.array([(L[i].x*W,L[i].y*H) for i in [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]],np.int32)],1)
    m*=1-cv2.dilate(face,np.ones((odd(fw*0.06),)*2,np.uint8))
    hm=np.zeros((H,W),np.float32)
    for hl in (hands or []):                                        # руки не трогаем (складки, ногти, тату)
        pts=np.array([(p.x*W,p.y*H) for p in hl],np.float32)
        cv2.fillPoly(hm,[cv2.convexHull(pts).astype(np.int32)],1)
    if hm.any(): hm=cv2.dilate(hm,np.ones((odd(fw*0.22),)*2,np.uint8)); m*=1-hm
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((odd(fw*0.02),)*2,np.uint8))
    m=cv2.erode(m,np.ones((odd(fw*0.06),)*2,np.uint8))
    return cv2.GaussianBlur(m,(0,0),fw*0.03)
def retouch_body(rgb,m,fw):
    if m.max()<0.01: return rgb
    lab=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB).astype(np.float32)
    Lc,ac,bc=lab[...,0],lab[...,1],lab[...,2]
    k=odd(max(7,fw*0.07))
    B=cv2.medianBlur(Lc.astype(np.uint8),k).astype(np.float32)
    Am=cv2.medianBlur(ac.astype(np.uint8),k).astype(np.float32); Bm=cv2.medianBlur(bc.astype(np.uint8),k).astype(np.float32)
    D=B-Lc; R=ac-Am
    ink=np.clip(np.maximum(((D-7)/4)*(R<1),(D-12)/4),0,1)                     # тату и родинки (заметно темнее) — не трогать
    ink=cv2.GaussianBlur(cv2.dilate(ink.astype(np.float32),np.ones((odd(fw*0.03),)*2,np.uint8)),(0,0),fw*0.006)
    w=np.maximum(np.clip((D-3)/9,0,1),np.clip((R-2.5)/7,0,1))*(m>0.02)*(1-ink)
    w=cv2.dilate(w,np.ones((odd(fw*0.008),)*2,np.uint8)); w=cv2.GaussianBlur(w,(0,0),max(0.8,fw*0.004))
    w=np.clip(w,0,1)*m
    hp=Lc-cv2.GaussianBlur(Lc,(0,0),max(0.7,fw*0.0035)); hp_n=np.roll(hp,int(k*0.8),axis=1)
    Lr=Lc+w*((B+hp_n)-Lc); ar=ac+w*(Am-ac); br=bc+w*(Bm-bc)
    s1,s2=fw*0.01,fw*0.06                                           # покраснения пятнами — заметнее
    ar=ar-0.45*m*(1-ink)*np.clip(cv2.GaussianBlur(ar,(0,0),s1)-cv2.GaussianBlur(ar,(0,0),s2),-4,4)
    Lr=Lr-0.15*m*(1-ink)*np.clip(cv2.GaussianBlur(Lr,(0,0),s1)-cv2.GaussianBlur(Lr,(0,0),s2),-4,4)
    out=np.stack([Lr,ar,br],-1).clip(0,255).astype(np.uint8)
    return cv2.cvtColor(out,cv2.COLOR_LAB2RGB)
