# «Собакен зимняя поездка» — черновик. Без ускорения. Дорогая естественная цветокоррекция (свитер с цветочками — коричнево-бежевый, не оливковый).
import json,subprocess,sys,os,re
import numpy as np
from PIL import Image
FD='/home/user/personal/.claude/skills/montazh-ulyany/fonts'
SRC='dl/src.mov'; FPS=60; K=float(os.environ.get('K','1')); OW,OH=int(1080*K),int(1920*K)
END=22.98; HOOK_END=2.524            # первые 2 плана
GRADE=("colorbalance=rm=0.015:gm=-0.035:bm=0.01,curves=master='0/0.04 0.25/0.27 0.5/0.52 0.75/0.76 1/0.96',eq=saturation=0.92,"   # v2: мягко, не контрастно, не ярко
       "format=gbrp,selectivecolor=correction_method=relative:yellows='-0.2 0.07 0.03 0':greens='-0.3 0.14 0 0':reds='0.1 0 0.02 0',format=yuv420p")
SUBY,SUBFS=1480,48   # v3: субтитры внизу (заголовок остаётся сверху)
def ts(t): t=max(0,t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
FIX={'бакена':'собакена','берем':'берём','пеленки':'пелёнки'}
W=json.load(open('words.json')); ws=[]
for a,b,w in W:
    w=re.sub(r"[^\w\-ёЁ]","",w.lower()); w=FIX.get(w,w)
    if w and a>=2.2: ws.append([a,b,w])            # слова заголовка («собираем собакена в зимнюю поездку») не дублируем
ws2=[]
for x in ws:                                        # «и», «с», «в» склеиваем со следующим словом
    if ws2 and ws2[-1][2] in ('и','с','в') : ws2[-1]=[ws2[-1][0],x[1],ws2[-1][2]+' '+x[2]]; continue
    ws2.append(x)
ws=ws2; ev=[]
for i,(a,b,w) in enumerate(ws):
    nb=ws[i+1][0] if i+1<len(ws) else END
    e=min(nb,b+0.25) if i+1<len(ws) else min(END,b+0.7)
    ev.append(f"Dialogue: 0,{ts(a)},{ts(e)},Sub,,0,0,0,,{{\\pos(542,{SUBY+3})\\c&H000000&\\1a&HE6&\\blur5}}{w}")
    ev.append(f"Dialogue: 1,{ts(a)},{ts(e)},Sub,,0,0,0,,{{\\pos(540,{SUBY})}}{w}")
I='{\\fnPlayfairUGCItalic}'; R='{\\fnPlayfairUGC}'; BOR='{\\c&H2C1E7A&}'; BEI='{\\c&HD3EBF5&}'
HOOK=[(R+'собираем '+I+'соба'+R+'кена',330),(R+'в '+I+'зим'+R+'нюю по'+I+'ез'+R+'дку',396)]   # как в «Тоналке»: Playfair Regular+Italic, бежевый; бордовый на тёмном полу не читается — весь бежевый
for t,y in HOOK: ev.append(f"Dialogue: 2,{ts(0)},{ts(HOOK_END)},Hook,,0,0,0,,{{\\an8\\pos(540,{y})\\fsp-4}}{t}")
import re as _re
for t,y in HOOK:   # v4: лёгкая тень под заголовком — читается на фоне гирлянд
    tt=_re.sub(r"\\c&H[0-9A-F]+&","",t)
    ev.append(f"Dialogue: 1,{ts(0)},{ts(HOOK_END)},Hook,,0,0,0,,{{\\an8\\pos(542,{y+3})\\fsp-4\\1c&H1A1410&\\1a&H60&\\blur10}}{tt}")
    ev.append(f"Dialogue: 0,{ts(0)},{ts(HOOK_END)},Hook,,0,0,0,,{{\\an8\\pos(540,{y+2})\\fsp-4\\1c&H1A1410&\\1a&HA8&\\blur22}}{tt}")   # v5: тень сильнее + мягкий ореол
open('subs.ass','w').write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,InterUGC,{SUBFS},&H1AFFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,60,60,0,1
Style: Hook,PlayfairUGC,96,&H00D3EBF5,&H00D3EBF5,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+'\n'.join(ev)+'\n')
g=np.zeros((OH,OW,4),np.uint8); h=int(700*K); a=(np.linspace(1,0,h)**1.6*0.45*255).astype(np.uint8); g[:h,:,3]=a[:,None]; Image.fromarray(g).save('grad.png')
FINAL=['-c:v','libx265','-preset','slow','-pix_fmt','yuv420p10le','-x265-params','log-level=error:aq-mode=1:psy-rd=4:psy-rdoq=15:deblock=-3,-3:no-sao=1',
       '-b:v','16M','-maxrate','22M','-bufsize','32M','-tag:v','hvc1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
if __name__=='__main__' and len(sys.argv)>1:
    out=sys.argv[1]
    fc=(f"[0:v]fps={FPS},scale={OW}:{OH}:flags=lanczos,{GRADE}[b];[1:v]format=rgba[gr];"
        f"[b][gr]overlay=0:0:enable='lt(t,{HOOK_END})',subtitles=subs.ass:fontsdir={FD},format=yuv420p[v]")
    enc=FINAL if os.environ.get('FINAL') else ['-c:v','libx264','-crf','16','-preset','slow']
    subprocess.run(['ffmpeg','-v','error','-y','-i',SRC,'-loop','1','-t',str(END),'-i','grad.png','-filter_complex',fc,'-map','[v]','-t',str(END),'-r',str(FPS),*enc,out],check=True)
