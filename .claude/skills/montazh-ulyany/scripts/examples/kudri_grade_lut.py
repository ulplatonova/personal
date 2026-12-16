# 3D LUT: убрать желтизну волос (оттенки ~32–55°), кожу (8–28°) сохранить тёплой, общая тёплая персиковая подкраска (не жёлтая)
import numpy as np,sys
HAIR=float(sys.argv[1]) if len(sys.argv)>1 else 0.45
N=33; v=np.linspace(0,1,N)
b,g,r=np.meshgrid(v,v,v,indexing='ij')  # .cube: r меняется быстрее всех
rgb=np.stack([r,g,b],-1).reshape(-1,3)
mx=rgb.max(1); mn=rgb.min(1); d=mx-mn+1e-9; s=d/(mx+1e-9)
R,G,B=rgb.T
h=np.where(mx==R,((G-B)/d)%6,np.where(mx==G,(B-R)/d+2,(R-G)/d+4))*60
def bump(x,c,w): return np.clip(np.cos(np.clip((x-c)/w,-1,1)*np.pi/2),0,1)**2
wh=bump(h,34,10)*np.clip((s-0.08)/0.15,0,1)*np.clip((mx-0.25)/0.3,0,1)
ws=bump(h,18,8)*np.clip((s-0.1)/0.15,0,1)
L=rgb@np.array([0.2126,0.7152,0.0722])
k=(1-HAIR*wh)*(1+0.04*ws)              # насыщенность
out=L[:,None]+(rgb-L[:,None])*k[:,None]
# у светлых прядей чуть уводим оттенок от лимонного к бежевому: B вверх немного
out[:,2]+=0.025*wh*mx
out*=np.array([1.018,1.0,0.99])     # тёплая персиковая подкраска
out=np.clip(out,0,1)
with open('grade/hair.cube','w') as f:
    f.write(f'LUT_3D_SIZE {N}\n')
    for o in out: f.write(f'{o[0]:.5f} {o[1]:.5f} {o[2]:.5f}\n')
