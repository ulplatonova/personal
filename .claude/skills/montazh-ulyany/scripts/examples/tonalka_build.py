# «Тоналка» — черновик. Без ускорения. Ретушь накрашенной половины лица (retouch.py) на кадрах с половиной лица (с 6,38 с).
import json,subprocess,sys,os,re
import numpy as np
from PIL import Image,ImageDraw
FD='/home/user/personal/.claude/skills/montazh-ulyany/fonts'
SRC='dl/src.mov'; FPS=60; K=float(os.environ.get('K','1')); OW,OH=int(1080*K),int(1920*K)
END=13.97; RT_FROM=6.383          # кадры «половина лица накрашена»
HOOK_END=1.733                    # первые 2 плана
GRADE=("colortemperature=temperature=7000:mix=0.5:pl=1,colorbalance=bm=0.03,curves=master='0/0.01 0.25/0.245 0.5/0.5 0.75/0.755 1/0.985',eq=saturation=1.03,"
       "format=gbrp,selectivecolor=correction_method=relative:yellows='0 0 -0.15 0':reds='0 0 -0.06 0',format=yuv420p")   # v2: картинка менее жёлтая (было тепло 5600)
SUBY,SUBY_LOW,SUBFS=430,1480,48   # v3: меньше (было 54); под заголовком и на кадрах с самой тоналкой — внизу
LOW=[(0,1.733),(4.575,6.383)]      # планы с баночкой кушона      # субтитры наверху на тёмном полотенце; во время заголовка — под ним
def ts(t): t=max(0,t); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
# --- слова
W=json.load(open('words.json')); ws=[]
for a,b,w in W:
    w=re.sub(r"[^\w\-ёЁ]","",w.lower())
    if w: ws.append([a,b,w])
ev=[]
for i,(a,b,w) in enumerate(ws):
    nb=ws[i+1][0] if i+1<len(ws) else END
    e=min(nb,b+0.25) if i+1<len(ws) else min(END,b+0.6)
    y=SUBY_LOW if any(p<=a<q for p,q in LOW) else SUBY
    ev.append(f"Dialogue: 0,{ts(a)},{ts(e)},Sub,,0,0,0,,{{\\pos(542,{y+3})\\c&H000000&\\1a&HE6&\\blur5}}{w}")
    ev.append(f"Dialogue: 1,{ts(a)},{ts(e)},Sub,,0,0,0,,{{\\pos(540,{y})}}{w}")
# --- заголовок: Playfair Regular + Italic (не жирный), курсив на случайных частях слов
I='{\\fnPlayfairUGCItalic}'; R='{\\fnPlayfairUGC}'
BOR='{\\c&H2C1E7A&}'; BEI='{\\c&HD3EBF5&}'   # v2: «sold out» бордовый #7A1E2C
HOOK=[(R+'при'+I+'гова'+R+'риваю эту',330),(I+'то'+R+'налку к '+BOR+I+'sol'+R+'d out'+BEI,396)]   # v2: ниже (было 260) и плотнее (шаг 66, было 72)
for t,y in HOOK: ev.append(f"Dialogue: 2,{ts(0)},{ts(HOOK_END)},Hook,,0,0,0,,{{\\an8\\pos(540,{y})\\fsp-4}}{t}")
ass=f"""[Script Info]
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
"""+'\n'.join(ev)+'\n'
open('subs.ass','w').write(ass)
# мягкое затемнение верха под заголовком
g=np.zeros((OH,OW,4),np.uint8); h=int(700*K); a=(np.linspace(1,0,h)**1.6*0.40*255).astype(np.uint8)
g[:h,:,3]=a[:,None]; Image.fromarray(g).save('grad.png')
FINAL=['-c:v','libx265','-preset','slow','-pix_fmt','yuv420p10le','-x265-params','log-level=error:aq-mode=1:psy-rd=4:psy-rdoq=15:deblock=-3,-3:no-sao=1',
       '-b:v','16M','-maxrate','22M','-bufsize','32M','-tag:v','hvc1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
if __name__=='__main__' and len(sys.argv)>2:
    rt,out=sys.argv[1],sys.argv[2]
    fc=(f"[0:v]format=rgb24,setpts=PTS-STARTPTS[b];[1:v]format=rgba,fade=t=out:st={HOOK_END-0.01}:d=0.01:alpha=1[gr];"
        f"[b][gr]overlay=0:0:enable='lt(t,{HOOK_END})':shortest=0,subtitles=subs.ass:fontsdir={FD},format=yuv420p[v]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',rt,'-loop','1','-t',str(END),'-i','grad.png','-filter_complex',fc,'-map','[v]','-t',str(END),'-r',str(FPS),
        *(FINAL if os.environ.get('FINAL') else ['-c:v','libx264','-crf',os.environ.get('CRF','15'),'-preset','slow','-tune','grain']),out],check=True)
