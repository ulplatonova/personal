# «Кисти» (25.12.2026): исходник уже склеен Ульяной — ничего не режем, без ускорения.
# Цвет: «как снято», без тепла + снижена желтизна тональника (selectivecolor: жёлтые и красные — меньше жёлтого,
# чуть больше пурпурного; румяна и губы не тускнеют). Субтитры по словам Inter, плашка «2 000 ₽», скрины кисти и набора.
import json,subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont
FD='/home/user/personal/.claude/skills/montazh-ulyany/fonts'
SRC='dl/src.mov'; SEND=29.48; FPS=60
# v2: длина ровно 31 с — речь ×0,98 (почти незаметно), хвост после слов (веер кистей) ×0,68
# v4: слова сразу с 0 (без паузы), первый кадр по-прежнему плавно замедлен (+0,5 с); эти 0,5 с голос «впитывает»
#     на первых двух фразах (до «в подарок», 6,46 с): они звучат на ~7 % медленнее, дальше голос и губы снова синхронны.
#     Последний кадр (поцелуй в камеру) — начало обрезано на 0,5 с, остаток сильно и плавно замедлен; итог 31 с.
SP=0.98; C1=0.91968; P2=6.46; TB=27.45; CUTL=(28.3884,28.43); D=0.5   # v6: поцелуйчик (губы сложены 28,40–28,80) не режем; D=0.5
S1=C1/(C1/SP+D)
SA=P2/(C1/S1+(P2-C1)/SP)                # темп голоса на первых двух фразах
SFAN=0.815                               # веер кистей после слов
SLAST=(SEND-CUTL[1])/(31.0-(P2/SA+(TB-P2)/SP+(CUTL[0]-TB)/SFAN))
# сегменты видео: (начало, конец, скорость, интерполяция кадров)
VSEG=[(0,C1,S1,1),(C1,TB,SP,0),(TB,CUTL[0],SFAN,1),(CUTL[1],SEND,SLAST,1)]
OT=lambda t: t/SA if t<P2 else P2/SA+(t-P2)/SP        # время слов на выходе
END=round(sum((b-a)/sp for a,b,sp,_ in VSEG),3)
SUBY=int(os.environ.get('SUBY','385')); SUBFS=54   # v4: чуть ниже и крупнее   # v3: чуть меньше (было 56)   # v2: субтитры сверху (над головой; выше 250 — зона Reels)   # на шее/свитере: выше — попадает на подбородок на крупных планах
YEL="format=gbrp,selectivecolor=correction_method=relative:yellows='0 0.08 -0.42 0':reds='0 0.045 -0.21 0',format=yuv420p,"
GRADE="curves=master='0/0.01 0.25/0.245 0.5/0.5 0.75/0.755 1/0.985',"+("" if os.environ.get('NOYEL') else YEL)+"eq=saturation=1.03"   # v9: при NOYEL желтизну убирает facemask.py только на коже лица
PRICE=(0.58,1.48,'2 000')                       # «две тысячи рублей» — v3: обычными субтитрами, без плашки
PICS=[('brush1.jpg',0.58,1.84,'R')]   # v7: появляется ровно на «2 000»            # v2: «кисть за две тысячи рублей» — справа вверху; скрин набора (WB) убран
FIX={'еще':'ещё','растушевываются':'растушёвываются','две':'2000₽'}   # v8: «2000₽» держится всё «две тысячи рублей»
W=json.load(open('words.json'))
ws=[]
for w in W:
    t=w['w'].strip(' ,.!?').lower()
    if t=='-то' and ws: ws[-1][2]+='-то'; ws[-1][1]=w['e']; continue
    t=FIX.get(t,t)
    ws.append([OT(w['s']),OT(w['e']),t])
PRICE=(OT(PRICE[0]),OT(PRICE[1]),PRICE[2]); PICS=[(f,OT(a),OT(b),sd) for f,a,b,sd in PICS]
ws2=[]
for x in ws:
    if x[2] in ('тысячи','рублей') and ws2 and ws2[-1][2]=='2000₽': ws2[-1][1]=x[1]; continue
    ws2.append(x)
ws=ws2
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ev=[]
for i,(a,b,t) in enumerate(ws):
    nb=ws[i+1][0] if i+1<len(ws) else END
    e=min(nb,b+0.25) if nb-b>0.02 else nb
    if e-a<0.12: e=min(nb,a+0.12)
    ev.append(f"Dialogue: 0,{ts(a)},{ts(e)},Sub,,0,0,0,,{{\\pos(542,{SUBY+3})\\c&H000000&\\1a&HE6&\\blur5}}{t}")   # легчайшая тень 10 % (как в «Подарках НГ 2»): без неё белое не читается на кремовом свитере
    ev.append(f"Dialogue: 1,{ts(a)},{ts(e)},Sub,,0,0,0,,{{\\pos(540,{SUBY})}}{t}")
open('subs.ass','w').write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,InterUGC,{SUBFS},&H1AFFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+'\n'.join(ev)+'\n')
# плашка цены (как во влоге «Садовод»): Inter Medium на бежевом овале, со знаком ₽
pf=ImageFont.truetype(f'{FD}/InterUGCMedium.ttf',64*2); t=PRICE[2]+' ₽'; bb=pf.getbbox(t); tw=bb[2]-bb[0]
pw,ph=tw+72*2,106*2
im=Image.new('RGBA',(pw,ph),(0,0,0,0)); d=ImageDraw.Draw(im)
d.rounded_rectangle((0,0,pw-1,ph-1),radius=ph//2,fill=(245,235,211,255))
d.text((pw//2,ph//2),t,font=pf,fill=(58,46,40,255),anchor='mm')
im=im.resize((pw//2,ph//2),Image.LANCZOS); im.save('price.png')
OV=[]   # v3: плашки нет   # левее центра — не под скрином кисти
# скрины: скруглённые углы, ширина 330, низ не ниже y=1480 (безопасная зона), справа не дальше x=890 (зона реакций)
KS=float(os.environ.get('K','1'))   # финал 4K: K=2
for fn,a,b,side in PICS:
    s=Image.open(fn).convert('RGB'); CW=int(300*KS); k=CW/s.width; s=s.resize((CW,int(s.height*k)),Image.LANCZOS)
    m=Image.new('L',s.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,s.width-1,s.height-1),radius=int(22*KS),fill=255)
    s=s.convert('RGBA'); s.putalpha(m); out=fn.replace('.jpg','_card.png'); s.save(out)
    x=int((650 if side=='R' else 110)*KS); y=int(270*KS)   # v2: сверху
    OV.append((out,x,y,a,b))
json.dump({'price':PRICE[0],'pics':[p[1] for p in PICS],'end':END,'speech_end':ws[-1][1]},open('cues.json','w'))
if __name__=='__main__' and len(sys.argv)>1:
    out=sys.argv[1]; ins=['-i',SRC]
    n=len(VSEG); fc=[f"[0:v]scale={int(1080*KS)}:{int(1920*KS)}:flags=lanczos,split={n}"+''.join(f"[s{k}]" for k in range(n))]
    for k,(a,b,sp,ip) in enumerate(VSEG):
        tail=f"minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" if ip else f"fps={FPS}"
        fc.append(f"[s{k}]trim={a}:{b},setpts=(PTS-STARTPTS)/{sp:.5f},{tail}[g{k}]")
    fc.append(''.join(f"[g{k}]" for k in range(n))+f"concat=n={n}:v=1:a=0,fps={FPS},{GRADE}[v0]"); last='v0'
    for j,(fn,x,y,a,b) in enumerate(OV):
        ins+=['-loop','1','-i',fn]
        fc.append(f"[{j+1}:v]format=rgba,fade=t=in:st={a}:d=0.12:alpha=1,fade=t=out:st={b-0.12}:d=0.12:alpha=1[o{j}];[{last}][o{j}]overlay={x}:{y}:enable='between(t,{a},{b})':shortest=1[v{j+1}]"); last=f'v{j+1}'
    fc.append(f"[{last}]subtitles=subs.ass:fontsdir={FD},format=yuv420p[v]")
    subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fc),'-map','[v]','-an','-t',str(END),'-r',str(FPS),'-c:v','libx264','-crf',os.environ.get('CRF','18'),'-preset',os.environ.get('PRESET','medium'),out],check=True)
