import math
# Рилс «Распаковка виш» (19.12.2026): классическая обработка montazh-ulyany — ×1,1, тёплая цветокоррекция, голос (demucs + цепочка
# «Распаковки»), музыка тихо, субтитры Inter по слову, статичный хук Playfair Regular (не жирный) с курсивом на случайных частях слов —
# со 2-го кадра до первой склейки после «…этой недели»; плавные наезды по планам, белые рамки (кадр 68 % на #FAF8F5) на акцентах.
import json,os,sys,subprocess
from PIL import Image
sys.path.insert(0,'/home/user/personal/.claude/skills/montazh-ulyany/scripts')
from zoom_segments import zoom_expr
K=float(os.environ.get('K','1')); FPS=int(os.environ.get('FPS','60')); SP=float(os.environ.get('SP','1.1')); OW,OH=int(1080*K),int(1920*K)
FD='/home/user/personal/.claude/skills/montazh-ulyany/fonts'
END=49.50
# v3: склейки = точные слоты кадров после fps=66 (минус 3 мс), иначе белая рамка ловила кадр соседнего плана
OCUTS=[0]+[x-0.003 for x in (3.0303,5.40909,8.78788,11.9242,13.4848,18.8939,23.197,25.5758,29.3485,32.8788,34.3636,42.8485,46.0455)]+[END]
# v10 (20.12): первые два плана поменяны местами — сначала план с заголовком, потом полу-ч/б «сдайте меня в рехаб».
# Новое время: [c1,c2) исходника → [0,L1), [0,c1) → [L1,c2), дальше без изменений (L1 = 157 кадров при 66 к/с)
C1,C2=OCUTS[1],OCUTS[2]; L1=round(157/66,6)
def remap(t):
    if t<C1: return t+L1
    if t<C2: return t-C1
    return t
CUTS=[0,L1-0.003]+OCUTS[2:]
HOOK_A,HOOK_B=0,CUTS[1]   # заголовок на первом плане; второй (полу-ч/б) — ни заголовка, ни субтитров
VOC='sep/htdemucs/full/vocals_re.wav'
if not os.path.exists(VOC):
    subprocess.run(['ffmpeg','-v','error','-y','-i','sep/htdemucs/full/vocals.wav','-filter_complex',
        f"[0:a]asplit=3[a][b][c];[a]atrim={C1}:{C2},asetpts=PTS-STARTPTS[x];[b]atrim=0:{C1},asetpts=PTS-STARTPTS[y];[c]atrim={C2},asetpts=PTS-STARTPTS[z];[x][y][z]concat=n=3:v=0:a=1[o]",
        '-map','[o]','-c:a','pcm_f32le',VOC],check=True)   # v2: «со 2-го кадра» = со второго плана; на первом (полу-ч/б) ни заголовка, ни субтитров
# белые рамки на акцентах: (начало, конец, масштаб) — время исходника
WHITE=[(CUTS[7],CUTS[8],0.68),       # «Мне прям очень нравится такое сочетание» — v2: ровно со склейки (не видно кадра с собакой)
       (CUTS[10],CUTS[11],0.68)]      # v2: снимаю ботинки, вид сверху вниз (примерка в платье — без рамки)
GLOW=(CUTS[11],CUTS[13])              # v2: колготки со стразами — сильнее сверкание (свечение светлых бликов + резкость)
# v2: скорость по планам — быстрые куски медленнее, медленные быстрее (слоги/с выровнены), без речи ×1,1
SPS=[1.04,1.05,1.0,1.0,1.15,1.15,1.1,1.0,1.1,1.1,1.1,1.06,1.1,1.09]   # v3: «сдайте меня в рехаб» 1.05; v7: носочки calzedonia 1.15
def tmap(t):
    o=0.0
    for i in range(len(CUTS)-1):
        a,b=CUTS[i],CUTS[i+1]
        if t<b: return o+(t-a)/SPS[i]
        o+=(b-a)/SPS[i]
    return o
DUR=tmap(END)
GR="colortemperature=temperature=5600:mix=0.35:pl=1,curves=master='0/0.012 0.25/0.245 0.5/0.5 0.75/0.755 1/0.985',eq=saturation=1.03"
# ---------- субтитры ----------
words=[]
for w in json.load(open('words.json')):
    w=dict(w); d=w['e']-w['s']; w['s']=remap(w['s']); w['e']=w['s']+d; words.append(w)
words.sort(key=lambda w:w['s'])
FIX={'Шапоголизм.':'шопоголизма.','Утепленные':'утеплённые','теплые':'тёплые','Калзидонии,':'calzedonia,','Калзидония':'calzedonia',
     'пришел':'пришёл','пришел?':'пришёл?','черных':'чёрных','Виш.':'wysh.','Плэзендропа.':'poison drop.','Еще':'Ещё'}  # v3: бренды строчными
# v3: начало слова — по реальному началу голоса (whisper ставит раньше, особенно после пауз)
import numpy as np, subprocess
_raw=subprocess.run(['ffmpeg','-v','error','-i',VOC,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
_x=np.frombuffer(_raw,np.float32); _db=20*np.log10(np.sqrt(np.convolve(_x**2,np.ones(160)/160,'same'))[::160]+1e-9)
_thr=np.percentile(_db,95)-30
for w in words:
    j=int(w['s']*100)
    while j<int(w['e']*100)-3 and _db[j]<_thr: j+=1
    if j/100-w['s']>0.03: w['s']=j/100
out=[]
for w in words:
    w['w']=FIX.get(w['w'],w['w']); out.append(w)
words=[]
for w in out:
    if words and words[-1].get('glue'):
        p=words.pop(); w=dict(w); w['w']=p['w']+' '+w['w']; w['s']=p['s']
    if w['e']-w['s']<0.2 and len(w['w'].strip('.,?'))<=2: w=dict(w); w['glue']=1
    words.append(w)
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def tsf(t): t=math.floor(max(t,0)*100)/100; return ts(t)   # v10: конец — вниз до сотых, чтобы заголовок не залезал на кадр следующего плана
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookP,PlayfairUGC,104,&H00D3EBF5,&H00D3EBF5,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1
Style: Sub,InterUGC,48,&H1AFFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
I='{\\fnPlayfairUGCItalic}'; R='{\\fnPlayfairUGC}'; LSTEP=74
# курсив на случайных частях слов (начало, середина, конец вперемешку), все слова одного размера
HOOK=[(R+'боль'+I+'шая'+R+' рас'+I+'па'+R+'ковка',540,250),(I+'эт'+R+'ой не'+I+'де'+R+'ли',540,250+LSTEP)]
ev=[f"Dialogue: 0,{ts(HOOK_A)},{tsf(HOOK_B)},HookP,,0,0,0,,{{\\an8\\pos({x+2},{y+3})\\fsp-4\\1c&H1A1410&\\1a&H60&\\blur9}}{t}" for t,x,y in HOOK]
ev+=[f"Dialogue: 1,{ts(HOOK_A)},{tsf(HOOK_B)},HookP,,0,0,0,,{{\\an8\\pos({x},{y})\\fsp-4}}{t}" for t,x,y in HOOK]
SH='\\bord1\\3c&H000000&\\3a&HB0&\\blur3'; SUBY=330   # v3: выше, меньше, тень минимальная
for i,w in enumerate(words):
    a=w['s']
    if a<CUTS[2]: continue      # v2: первый план без субтитров; «Большая распаковка…» повторяет заголовок
    s=w['w'].rstrip('.,!?')
    s=s.lower()
    nb=words[i+1]['s'] if i+1<len(words) else w['e']+0.4
    c=min(x for x in CUTS if x>a)
    if w['e']<=c+0.03: nb=min(nb,c)   # v2: субтитр не заезжает на следующий план
    wh=[sc for x,y,sc in WHITE if x<=a<y]
    pos=f'{{\\an5\\pos(540,{int(960+(SUBY-960)*wh[0])})\\fs40{SH}}}' if wh else f'{{\\an5\\pos(540,{SUBY}){SH}}}'
    ev.append(f"Dialogue: 3,{ts(a)},{ts(min(nb,w['e']+0.25,END))},Sub,,0,0,0,,{pos}{s}")
open('subs.ass','w').write(hdr+'\n'.join(ev)+'\n')
# ---------- зум: плавный наезд на каждом плане, в белой рамке — без зума ----------
SEG=[]
for i in range(len(CUTS)-1):
    a,b=CUTS[i],CUTS[i+1]
    if any(x<=a+0.01 and b<=y+0.01 for x,y,_ in WHITE): continue
    z1=1.06 if b-a<4 else 1.05
    for x,y,_ in WHITE:
        if a<x<b: b=x
    SEG.append((a,b,1.0,z1))
if __name__=='__main__' and len(sys.argv)>1:
    out=sys.argv[1]; vargs=sys.argv[2].split('|')
    gh=int(800*K); g=Image.new('RGBA',(1,gh))   # v2: затемнение мягкое (сильное не понравилось), на всё видео под верхними субтитрами
    for yy in range(gh): g.putpixel((0,yy),(40,30,25,int(255*0.30*(1-yy/gh)**1.3)))
    g.resize((OW,gh)).save(f'topgrad_k{K}.png')
    # v8: маленькие серебряные цветочки (картинка Ульяны) по бокам строки «этой недели», только пока виден заголовок
    from PIL import ImageFilter
    fl=Image.new('RGBA',(OW,OH),(0,0,0,0))
    # v8c: серебро как на картинке, без тени, непрозрачность 80 %; у «недели» с отступом от слова, маленький справа внизу
    for cx,cy,hh,rot in ((190,296,64,-14),(796,398,98,16),(842,452,48,-30)):   # v8d: все крупнее ~15 %, правые ближе к тексту
        st=Image.open('cards/flower.png').rotate(rot,resample=Image.BICUBIC,expand=True)
        w=round(st.width*hh*K/st.height); st=st.resize((w,round(hh*K)),Image.LANCZOS)
        st.putalpha(st.getchannel('A').point(lambda v:int(v*0.8)))
        fl.alpha_composite(st,(int(cx*K-w/2),int(cy*K-hh*K/2)))
    fl.save(f'cards/flowers_k{K}.png')
    cmd=['ffmpeg','-nostdin','-v','error','-y','-i',f'mix_{SP}.wav','-i','source.mov','-loop','1','-framerate','60','-t',str(END+2),'-i',f'topgrad_k{K}.png','-loop','1','-framerate','60','-t',str(END+2),'-i',f'cards/flowers_k{K}.png']
    FR=FPS*SP; Z=zoom_expr(SEG).replace('it',f'(in/{FR})')
    X0=f"(W/2-W/2/({Z}))"; Y0=f"(H*0.40-H*0.40/({Z}))"; X1=f"(W/2+W/2/({Z}))"; Y2=f"(H*0.40+H*0.60/({Z}))"
    fc=[f"[1:v]trim=end={END},setpts=PTS-STARTPTS,fps={FR},split=3[q0][q1][q2];[q1]trim={C1}:{C2},setpts=PTS-STARTPTS[r0];[q0]trim=end={C1},setpts=PTS-STARTPTS[r1];[q2]trim=start={C2},setpts=PTS-STARTPTS[r2];[r0][r1][r2]concat=n=3:v=1:a=0,setpts=N/({FR}*TB),scale={OW}:{OH}:flags=lanczos,format=yuv444p,{GR},perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y2}':x3='{X1}':y3='{Y2}':interpolation=cubic:eval=frame,format=yuv420p,setsar=1,split={len(WHITE)+2}[m0][gw]"+''.join(f'[w{i}]' for i in range(len(WHITE)))]
    for i,(a,b,sc) in enumerate(WHITE):
        w,h=int(OW*sc)//2*2,int(OH*sc)//2*2
        k0=math.ceil(a*FR-1e-6)   # v9: ветка не «молчит» до окна (tpad), иначе в 4K overlay копил кадры и падал по памяти
        fc.append(f"[w{i}]trim={a}:{b},setpts=PTS-STARTPTS,scale={w}:{h}:flags=lanczos,pad={OW}:{OH}:(ow-iw)/2:(oh-ih)/2:color=#FAF8F5,tpad=start={k0}:color=#FAF8F5[wp{i}];[m{i}][wp{i}]overlay=0:0:enable='between(t,{a},{b-0.0005})':eof_action=pass[m{i+1}]")
    n=len(WHITE); ga,gb=GLOW
    kg=math.ceil(ga*FR-1e-6)
    fc.append(f"[gw]trim={ga}:{gb},setpts=PTS-STARTPTS,format=gbrp,split[g1][g2];[g2]curves=all='0/0 0.86/0 1/1',gblur=sigma={6*K}[gl];[g1]format=yuv444p,unsharp=5:5:0.7,format=gbrp[gs];[gs][gl]blend=all_mode=screen:all_opacity=0.55,format=yuv420p,tpad=start={kg}[gx];[m{n}][gx]overlay=0:0:enable='between(t,{ga},{gb-0.0005})':eof_action=pass[mg]")
    TE='+'.join([])
    o=0.0; ex=''
    for i in range(len(CUTS)-1):
        a,b2=CUTS[i],CUTS[i+1]
        ex+=f"if(lt(T,{b2}),{o:.6f}+(T-{a})/{SPS[i]},"
        o+=(b2-a)/SPS[i]
    ex+=f"{o:.6f}"+')'*(len(CUTS)-1)
    fc.append(f"[mg][2:v]overlay=0:0:enable='not(between(t,{CUTS[1]},{CUTS[2]-0.0005}))"+''.join(f"*not(between(t,{x},{y}))" for x,y,_ in WHITE)+f"'[g0];[g0][3:v]overlay=0:0:enable='between(t,{HOOK_A},{HOOK_B-0.0005})'[g];[g]ass=subs.ass:fontsdir={FD},setpts='({ex})/TB',fps={FPS}[v]")
    cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','0:a',*vargs,'-shortest',out]
    subprocess.run(cmd,check=True)
