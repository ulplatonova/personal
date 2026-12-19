# «Ботинки wysh», часть B: эффектный финал без речи — нарезка ботинок в ритм музыки «Swimming»
# (доля 0,7314 с), на каждой склейке «наезд-пульс» (кадр начинается чуть крупнее и мягко возвращается),
# потом на светлом фоне #FAF8F5 по одной на долю выезжают три живые картинки ботинок и надпись «wysh».
# Кадры: ботинки (этот исходник) + ботинки из «Распаковки виш».
import os,sys,subprocess,math
from PIL import Image, ImageDraw, ImageFont
K=float(os.environ.get('K','1')); FPS=60; OW,OH=int(1080*K),int(1920*K)
BEAT=0.7314
GR="colortemperature=temperature=5600:mix=0.35:pl=1,curves=master='0/0.012 0.25/0.245 0.5/0.5 0.75/0.755 1/0.985',eq=saturation=1.03"
B='source.mov'; V='../vish/source.mov'
# (исходник, начало, долей) — скорость подбирается так, чтобы кусок лёг ровно в доли (≈1.0)
CLIPS=[(B,15.92,2),   # проходка, ноги в ботинках
       (V,26.55,1),   # «Распаковка виш»: держу ботинки в руках
       (B,17.70,2),   # в зеркале в полный рост
       (V,30.05,1),   # «Распаковка виш»: в зеркале с носочками
       (V,32.92,1),   # «Распаковка виш»: вид сверху
       (B,19.38,2)]   # вид сверху
NFIN=4               # финальный коллаж — 4 доли
PANELS=[(V,26.55,2.75),(B,17.35,1.93),(B,19.38,2.0)]   # (исходник, начало, сколько можно взять внутри плана) — короткие растягиваем лёгким слоумо
FD='/home/user/personal/.claude/skills/montazh-ulyany/fonts'
TMP='bparts'; os.makedirs(TMP,exist_ok=True)
ENC=['-c:v','libx264','-preset','medium','-crf','10','-pix_fmt','yuv420p','-r',str(FPS)]
def pulse(d):   # зум 1.10 → 1.00 за 0,28 с (ease-out), дальше лёгкий наезд до 1.03
    z=f"if(lt(t,0.28),1.10-0.10*(1-pow(1-t/0.28,3)),1.0+0.03*(t-0.28)/{d-0.28:.4f})"
    return f"scale=w='ceil({OW}*({z})/2)*2':h='ceil({OH}*({z})/2)*2':eval=frame:flags=lanczos,crop={OW}:{OH}"
def run(a): subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*a],check=True)
parts=[]; cum=0   # длины в кадрах по накопленной сетке долей, чтобы ритм не «уплывал» от округлений
for i,(src,a,n) in enumerate(CLIPS):
    nf=round((cum+n)*BEAT*FPS)-round(cum*BEAT*FPS); cum+=n; d=nf/FPS; fn=f'{TMP}/c{i}_k{K}.mp4'; parts.append(fn)
    if os.path.exists(fn): continue
    # исходник 60 к/с, берём ровно d секунд (скорость 1.0), пульс на старте
    run(['-ss',str(a),'-t',f'{d+0.1:.3f}','-i',src,'-vf',f"fps={FPS},scale={OW}:{OH}:flags=lanczos,format=yuv444p,{GR},format=yuv420p,{pulse(d)},trim=end_frame={nf},setsar=1",'-an',*ENC,fn])
# финал-коллаж
nf=round((cum+NFIN)*BEAT*FPS)-round(cum*BEAT*FPS); d=nf/FPS; fn=f'{TMP}/fin_k{K}.mp4'; parts.append(fn)
if not os.path.exists(fn):
    pw,ph=int(320*K)//2*2,int(568*K)//2*2; gap=int(22*K); x0=(OW-3*pw-2*gap)//2; y0=int(560*K)
    # надпись wysh (Playfair Italic, бежево-коричневая, без тени)
    t=Image.new('RGBA',(OW,int(220*K)),(0,0,0,0)); dr=ImageDraw.Draw(t)
    f=ImageFont.truetype(f'{FD}/PlayfairUGCItalic.ttf',int(150*K))
    w=dr.textlength('wysh',font=f); dr.text(((OW-w)/2,0),'wysh',font=f,fill=(74,58,44,255))
    t.save(f'{TMP}/wysh_k{K}.png')
    inp=['-f','lavfi','-i',f'color=c=#FAF8F5:s={OW}x{OH}:r={FPS}:d={d:.4f}']
    fc=[]
    for j,(src,a,L) in enumerate(PANELS):
        inp+=['-ss',str(a),'-t',f'{L:.3f}','-i',src]
        st=(j*0.5)*BEAT   # панели появляются на каждые полдоли
        sl=max(1.0,(d-st)/L)
        # въезд снизу вверх на 60 px + проявление, 0,3 с
        fc.append(f"[{j+1}:v]setpts={sl:.4f}*PTS,fps={FPS},scale={pw}:{ph}:force_original_aspect_ratio=increase:flags=lanczos,crop={pw}:{ph},format=yuv444p,{GR},format=yuva420p,tpad=stop_mode=clone:stop_duration=3,setpts=PTS+{st:.4f}/TB,fade=t=in:st={st:.4f}:d=0.3:alpha=1[p{j}]")
    inp+=['-loop','1','-framerate',str(FPS),'-t',f'{d:.3f}','-i',f'{TMP}/wysh_k{K}.png']
    cur='[0:v]'
    for j in range(3):
        st=(j*0.5)*BEAT; x=x0+j*(pw+gap)
        fc.append(f"{cur}[p{j}]overlay=x={x}:y='{y0}+{int(60*K)}*max(0,1-(t-{st:.4f})/0.3)^3':eval=frame:enable='gte(t,{st:.4f})'[o{j}]"); cur=f'[o{j}]'
    wt=1.5*BEAT
    fc.append(f"[4:v]format=yuva420p,fade=t=in:st={wt:.4f}:d=0.35:alpha=1[wy];{cur}[wy]overlay=0:{y0+ph+int(70*K)}:enable='gte(t,{wt:.4f})',trim=end_frame={nf},format=yuv420p[v]")
    run([*inp,'-filter_complex',';'.join(fc),'-map','[v]','-an',*ENC,fn])
open(f'{TMP}/list_k{K}.txt','w').write(''.join(f"file '{os.path.basename(p)}'\n" for p in parts))
run(['-f','concat','-safe','0','-i',f'{TMP}/list_k{K}.txt','-c','copy',f'part_b_k{K}.mp4'])
# времена появления панелей (для тиков в миксе) — от начала части B
TICKS=[sum(n for _,_,n in CLIPS)*BEAT+(j*0.5)*BEAT for j in range(3)]+[sum(n for _,_,n in CLIPS)*BEAT+1.5*BEAT]
print('B dur',sum(n for _,_,n in CLIPS)*BEAT+d,'ticks',[round(x,3) for x in TICKS])
