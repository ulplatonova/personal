# выравнивание цвета по планам: нейтральные светлые участки (плитка, шторка) каждого плана -> общая тёплая точка, яркость на 60 % к общей
import subprocess,numpy as np,json,sys
sys.path.insert(0,'.')
from build import CUTS
TR,TB=1.035,0.955; GL=0.645
out=[]
for i in range(len(CUTS)-1):
    a,b=CUTS[i],CUTS[i+1]; acc=[]
    for t in np.linspace(a+0.1,b-0.1,3):
        raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i','source.mov','-frames:v','1','-vf','scale=270:480','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
        f=np.frombuffer(raw,np.uint8).reshape(480,270,3)/255.
        mx=f.max(2); mn=f.min(2); sat=(mx-mn)/(mx+1e-6); L=f.mean(2)
        n=(L>0.45)&(sat<0.12)
        if n.sum()>200: acc.append(f[n].mean(0))
    R,G,B=np.mean(acc,0)
    lg=(GL/G)**0.6
    out.append([a,b,round(TR*G/R*lg,4),round(lg,4),round(TB*G/B*lg,4)])
    print(a,(R,G,B),out[-1][2:])
json.dump(out,open('grade/gains.json','w'))
