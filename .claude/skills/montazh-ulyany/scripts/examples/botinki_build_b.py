# «Ботинки wysh», часть B (v3): спокойный финал в стиле Ульяны (активная нарезка с пульсом и коллаж не понравились).
# Обычные склейки на сильные доли трека, на каждом плане плавный субпиксельный наезд 1.00→1.04 (perspective),
# последний план — ботинки сверху в белой рамке (68 % на #FAF8F5), музыка затухает.
# Кадры: этот исходник + ботинки из «Распаковки виш».
import os,subprocess
K=float(os.environ.get('K','1')); FPS=60; OW,OH=int(1080*K),int(1920*K)
HB=0.8707/2      # v4: полдоли «I Run»
GR="colortemperature=temperature=5600:mix=0.35:pl=1,curves=master='0/0.012 0.25/0.245 0.5/0.5 0.75/0.755 1/0.985',eq=saturation=1.03"
B='source.mov'; V='../vish/source.mov'
# v3: только кадры с ботинками, где рот закрыт (ботинки в руках и разговор у зеркала из «Распаковки виш» убраны)
CLIPS=[(B,15.92,3,'zoom'),    # проходка, ноги в ботинках
       (V,42.90,4,'zoom'),    # «Распаковка виш»: примерка платья в ботинках
       (B,18.35,2,'zoom'),    # в зеркале в полный рост (вторая половина, губы сомкнуты)
       (V,32.92,3,'zoom'),    # «Распаковка виш»: вид сверху
       (V,44.62,3,'zoom'),    # «Распаковка виш»: идёт к камере в платье и ботинках
       (B,19.38,4,'white')]   # вид сверху — в белой рамке, финал
import json; CC=json.load(open('ccs/filters.json'))
TMP='bparts4'; os.makedirs(TMP,exist_ok=True)
ENC=['-c:v','libx264','-preset','medium','-crf','10','-pix_fmt','yuv420p','-r',str(FPS)]
def run(a): subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*a],check=True)
parts=[]; cum=0
for i,(src,a,n,kind) in enumerate(CLIPS):
    nf=round((cum+n)*HB*FPS)-round(cum*HB*FPS); cum+=n; d=nf/FPS
    fn=f'{TMP}/c{i}_k{K}.mp4'; parts.append(fn)
    if os.path.exists(fn): continue
    base=f"fps={FPS},scale={OW}:{OH}:flags=lanczos,format=yuv444p,{GR},"+','.join(CC[f'B{i}'])   # v4: цвет выровнен по планам
    if kind=='zoom':
        Z=f"(1+0.04*(in/{FPS})/{d:.4f})"
        X0=f"(W/2-W/2/{Z})"; Y0=f"(H*0.45-H*0.45/{Z})"; X1=f"(W/2+W/2/{Z})"; Y2=f"(H*0.45+H*0.55/{Z})"
        vf=f"{base},perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y2}':x3='{X1}':y3='{Y2}':interpolation=cubic:eval=frame,format=yuv420p"
    else:
        w,h=int(OW*0.68)//2*2,int(OH*0.68)//2*2
        vf=f"{base},scale={w}:{h}:flags=lanczos,pad={OW}:{OH}:(ow-iw)/2:(oh-ih)/2:color=#FAF8F5,format=yuv420p"
    run(['-ss',str(a),'-t',f'{d+0.1:.3f}','-i',src,'-vf',f"{vf},trim=end_frame={nf},setsar=1",'-an',*ENC,fn])
open(f'{TMP}/list_k{K}.txt','w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in parts))
run(['-f','concat','-safe','0','-i',f'{TMP}/list_k{K}.txt','-c','copy',f'part_b_k{K}.mp4'])
print('B',round(cum*HB,3))
