# Влог «Садовод» (10.12.2026): вырезаны 2 куска, ×1.1, субтитры, статичный заголовок, плашки павильонов, цены с Apple Pay
import json,os,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
import io
def save_png(im,fn):  # не трогать файл, если не изменился (импорт build из mix.py не должен ломать идущий рендер)
    b=io.BytesIO(); im.save(b,'PNG'); b=b.getvalue()
    if os.path.exists(fn) and open(fn,'rb').read()==b: return
    open(fn+'.tmp','wb').write(b); os.replace(fn+'.tmp',fn)
K=float(os.environ.get('K','1')); FPS=int(os.environ.get('FPS','60')); SP=float(os.environ.get('SP','1.05')); OW,OH=int(1080*K),int(1920*K)
FD='/home/user/personal/.claude/skills/stilnye-subtitry/fonts'
CD=f'cards/k{K}'; os.makedirs(CD,exist_ok=True)  # отдельные PNG на каждый масштаб
KEEP=[(0,13.855),(17.152,29.29),(30.772,44.45),(49.87,71.68),(73.92,74.918),(77.744,98.0255)]  # v12: вырезаны «Хотя всё равно трафик плотный» и «Лёша сказал… похожа на Коди»  # v11: финал на «…чем в корпусе Б.», без обуви и хинкальной  # 10.12 v3: вырезан и кадр «экошубки-поперечки» (44.453356–49.871668)  # 10.12 v2: границы строго до первого кадра нового плана (13.855604, 74.918208) — без лишнего кадра
def m(t):  # время исходника -> время после вырезки
    off=0
    for i,(a,b) in enumerate(KEEP):
        if i: off+=a-KEEP[i-1][1]
        if t<b or i==len(KEEP)-1: return max(t,a)-off
END=m(KEEP[-1][1])  # v12: реальный конец, чтобы затухание музыки попадало в финал
W=json.load(open('words.json'))
words=[]
for w in W:  # склеить «2» + «,500.» и «экошубки» + «-поперечки»
    t=w['w']
    if (t.startswith(',') or t.startswith('-')) and words:
        words[-1]['w']+=(' '+t[1:] if t.startswith(',') else t); words[-1]['e']=w['e']; continue
    words.append(dict(w))
FIX={'свитрочки':'свитерочки','нее':'неё','еще':'ещё','уги':'угги','8000.':'8 000.','9000,':'9 000,','1000':'1 000','охуеть.':'офигели.'}
for i,w in enumerate(words):
    w['w']=FIX.get(w['w'],w['w'])
    t=w['s']
    if w['w']=='Леша' or w['w']=='Лёша': w['w']='Лёша'
    if abs(t-36.58)<0.05: w['w']='эта'         # «вот эта очень красивая по цвету» — шуба, женский род
    if abs(t-37.16)<0.05: w['w']='красивая'
    if abs(t-86.56)<0.05: w['w']='эта'         # «но эта выглядит как натуральная»
    if abs(t-87.38)<0.05: w['w']='натуральная.'
    if abs(t-62.82)<0.05: w['w']='За'          # «за неё попросили 7 500»
    if w['w']=='идем': w['w']='идём'
    if w['w']=='хорошие.' and abs(t-58.72)<0.05: w['w']='хорошечки.'  # так говорит Ульяна
    if w['w']=='все' and words[i+1]['w'] in ('равно','оказалось'): w['w']='всё'
    if w['w'].rstrip('.,')=='2-3': w['w']='2–3'
def cut(t): return any(KEEP[i][1]<=t<KEEP[i+1][0] for i in range(len(KEEP)-1))
for w in words:  # v7: слово, начатое перед склейкой и звучащее после неё («В планах»), ставим на склейку
    for i in range(len(KEEP)-1):
        if KEEP[i][1]<=w['s']<KEEP[i+1][0] and w['e']>KEEP[i+1][0]+0.05: w['s']=KEEP[i+1][0]
words=[w for w in words if not cut(w['s'])]
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookP,PlayfairUGCSB,80,&H00D3EBF5,&H00D3EBF5,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1
Style: Sub,InterUGC,46,&H1AFFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
I='{\\fnPlayfairUGCItalic}'; R='{\\fnPlayfairUGC}'
SH=''  # 10.12 v2: без теней у всех текстов
HOOK_END=m(2.4002)  # v11: первые два плана — до «Туда надо одеваться»
IS='{\\fnPlayfairUGCItalicSB}'; RS='{\\fnPlayfairUGCSB}'
HOOK=[(I+'vlog'+R+' с '+I+'садо'+R+'вода',540,300,80,'{\\fnPlayfairUGC}\\fsp-4'),('шуба за 3500',540,368,112,'{\\fnInter SemiBold}\\fsp-4')]  # v6 (выбор Ульяны, вариант 2): Playfair не жирный, курсив «vlog» и «садо» / Inter SemiBold
ev=[]
for txt,x,y,fs,st in HOOK:
    fn,sp=st.split('}')
    ev.append(f"Dialogue: 1,{ts(0)},{ts(HOOK_END)},HookP,,0,0,0,,{{\\an8\\pos({x},{y})\\fs{fs}{sp}}}{fn}}}{txt}")
# v6: цена появляется плашкой на месте субтитров ровно пока Ульяна её произносит (начало слова с ценой -> следующее слово)
PRICES=[(32.64,33.32,'2 500',540,1300),(52.02,53.13,'2 000–3 000',540,1300),(55.6,56.54,'1 000',540,1300),
        (63.74,64.44,'7 500',540,1300),(74.28,74.918,'3 500',540,1300),(91.64,92.56,'8 000',540,1300)]
def inprice(t): return any(a<=t<b for a,b,*_ in PRICES)
PUNCH={'Так':(240,330,96),'выглядит':(740,330,96),'человек':(300,470,110),'которому':(780,560,90),  # один план: наезд от лица к общему
       'никогда':(290,1330,100),'не':(640,1330,96),'дадут':(330,1470,100),'скидку':(690,1480,130)}  # слова копятся до склейки
PUNCH_SHOT=[(9.806,13.855)]
def pshot(t): return next(((a,b) for a,b in PUNCH_SHOT if a<=t<b),None)
for i,w in enumerate(words):
    k=w['w'].rstrip('.,!?')
    if 9.7<w['s']<13.6 and k in PUNCH:
        x,y,fs=PUNCH[k]; a,b=pshot(w['s'])
        ev.append(f"Dialogue: 3,{ts(m(w['s']))},{ts(m(b)-0.01)},Sub,,0,0,0,,{{\\an5\\pos({x},{y})\\fs{fs}\\fsp-2}}{k.lower()}"); continue
    if inprice(w['s']): continue  # вместо субтитра — плашка с ценой
    s=w['w'].rstrip('.,!?'); s=s if s in ('Surf','Коди','Бургунди','Бэмби','ВБ','Лёша') or (s in ('А','Б') and i and words[i-1]['w'].startswith('корпус')) else s.lower()
    a=m(w['s']); nb=m(words[i+1]['s']) if i+1<len(words) else m(w['e'])+0.4
    nb=min([nb]+[m(p[0]) for p in PRICES if a<m(p[0])])
    ev.append(f"Dialogue: 3,{ts(a)},{ts(min(nb,m(w['e'])+0.25))},Sub,,0,0,0,,{{\\an5\\pos(540,1300)\\fs62}}{s}")  # v3: крупнее и выше; v9: ещё +10 %
# цены: время слова с ценой (исходник), до какого момента держать, текст, позиция
open('subs.ass','w').write(hdr+'\n'.join(ev)+'\n')
# плашки павильонов
BADGES=[(30.772,36.365,'Б','А','46'),(36.365,39.899,'Б','А','46'),(49.872,51.725,'Б','Г','23'),(51.725,53.133,'Б','Б','01'),
        (53.133,59.48,'Б','А','15'),(59.48,65.885,'Б','А','103'),(65.885,74.918,'Б','Д','15'),(81.162,92.707,'А','В','05')]
fnt=ImageFont.truetype(f'{FD}/InterUGCMedium.ttf',int(38*K*2))
PICS=[]
for j,(a,b,korp,ryad,mesto) in enumerate(BADGES):
    txt=f'корпус {korp} · этаж 2 · ряд {ryad} · место {mesto}'
    S=2; bb=fnt.getbbox(txt); tw,th=bb[2]-bb[0],int(38*K*S)
    pw,ph=tw+int(56*K*S),int(76*K*S)
    im=Image.new('RGBA',(pw,ph),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,pw-1,ph-1),radius=ph//2,fill=(250,246,240,232))
    d.text((pw//2,ph//2),txt,font=fnt,fill=(58,46,40,255),anchor='mm')
    im=im.resize((pw//S,ph//S),Image.LANCZOS); fn=f'{CD}/badge{j}.png'; save_png(im,fn)
    PICS.append((fn,(OW-im.width)//2,int(300*K),m(a),min(m(b),m(a)+1.8*SP)))  # v4: плашка ~1,8 с
# v3: цены — Inter на бежевой овальной плашке (цвет заголовка), со знаком рубля
pf=ImageFont.truetype(f'{FD}/InterUGCMedium.ttf',int(64*K*2))
for j,(a,b,txt,x,y) in enumerate(PRICES):
    S=2; t=txt+' ₽'; bb=pf.getbbox(t); tw=bb[2]-bb[0]
    pw,ph=tw+int(72*K*S),int(106*K*S)
    im=Image.new('RGBA',(pw,ph),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,pw-1,ph-1),radius=ph//2,fill=(245,235,211,255))
    d.text((pw//2,ph//2),t,font=pf,fill=(58,46,40,255),anchor='mm')
    im=im.resize((pw//S,ph//S),Image.LANCZOS); fn=f'{CD}/price{j}.png'; save_png(im,fn)
    PICS.append((fn,int(x*K)-im.width//2,int(y*K)-im.height//2,m(a),m(b)))  # v6: пока произносит цену
# v5: вставки-картинки на «длинную гладкую коричневую» и «короткую пушистую светлую»: по всему экрану внахлёст, одна за другой, с тиком
INS=[(['img/03656bb1-image.jpg','img/b1878d74-image.jpg','img/f9341048-image.jpg'],[19.18,19.48,19.78],21.14),
     (['img/f58b24e4-image.jpg','img/80a9f1dd-image.jpg','img/eacd408a-image.jpg'],[21.14,21.44,21.74],22.9224)]
SLOTS=[(360,630,540,720),(720,930,540,720),(380,1200,540,720)]  # центр x, центр y, макс. ширина, макс. высота (в пределах безопасной зоны)
PIC_T=[]
for g,(files,starts,end) in enumerate(INS):
    for i,(f,t0) in enumerate(zip(files,starts)):
        cx,cy,bw,bh=SLOTS[i]; im=Image.open(f).convert('RGBA'); r=min(bw/im.width,bh/im.height)*K
        im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS); fn=f'{CD}/ins{g}_{i}.png'; save_png(im,fn)
        PICS.append((fn,int(cx*K)-im.width//2,int(cy*K)-im.height//2,m(t0),m(end))); PIC_T.append(m(t0))
# v9: одиночные фото: её фото в длинной шубе на «4 комплимента», Коди на «похожа на Коди»; над субтитрами, с тиком
ONE=[('img/me_coat.jpg',88.06,90.92,800,720,340,620,(0.48,0.6,0.75))]  # v12: Коди убран вместе с фразой  # кроп: центр x,y и доля кадра (приближение внутри рамки)  # справа, чтобы не закрывать лицо
for i,(f,a,b,cx,cy,bw,bh,(fx,fy,z)) in enumerate(ONE):
    im=Image.open(f).convert('RGBA'); w,h=round(im.width*z),round(im.height*z)
    x0=min(max(round(im.width*fx-w/2),0),im.width-w); y0=min(max(round(im.height*fy-h/2),0),im.height-h); im=im.crop((x0,y0,x0+w,y0+h))
    r=min(bw/im.width,bh/im.height)*K
    im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS); fn=f'{CD}/one{i}.png'; save_png(im,fn)
    PICS.append((fn,int(cx*K)-im.width//2,int(cy*K)-im.height//2,m(a),m(b))); PIC_T.append(m(a))
json.dump({'pics':PIC_T,'badges':[m(p[0]) for p in BADGES],'prices':[m(p[0]) for p in PRICES],'end':END},open('cues.json','w'))
# v3: цветокоррекция «дорогая, естественная»: приглушённая тёплая кривая (как «Чехол» v8) + 20 % переноса цвета «Тревожки»
GR="curves=master='0/0.01 0.25/0.235 0.5/0.475 0.75/0.725 1/0.96':r='0/0 0.5/0.506 1/1':g='0/0 0.5/0.498 1/0.997':b='0/0 0.5/0.49 1/0.99',eq=saturation=0.97"  # v7: ещё естественнее, тепло совсем лёгкое
# v14 (финал-2): «профкамера» с зерном и свечением отклонена («как древний телефон»). Теперь: почти оригинал, чуть теплее;
# фронталка: убираем квадратики сжатия (деблок + дебандинг на 1080p) и возвращаем чёткость краёв (CAS), без мыла и зерна
GR0=(f"scale=1080:1920:flags=area,pp=ha/va/dr,gradfun=strength=1.2:radius=16,scale={OW}:{OH}:flags=lanczos,cas=strength=0.6,"
     "colortemperature=temperature=5600:mix=0.35:pl=1,curves=master='0/0.01 0.25/0.245 0.5/0.5 0.75/0.755 1/0.985',eq=saturation=1.03")
if __name__=='__main__' and len(sys.argv)>1:
    out=sys.argv[1]; vargs=sys.argv[2].split('|')
    # v12: план с пакетами (91.5825–92.707): начинаем позже, где не видно лица Лёши, и чуть замедляем на ту же длину
    VMAP={(91.5825,92.707008):91.8658}
    pieces=[]
    for i,(a,b) in enumerate(KEEP):
        cur=a
        for (x0,x1),ns in VMAP.items():
            if a<=x0<b:
                pieces.append((i,cur,x0,'')); pieces.append((i,ns,x1,f',setpts=PTS*{(x1-x0)/(x1-ns):.6f}')); cur=x1
        pieces.append((i,cur,b,''))
    cmd=['ffmpeg','-nostdin','-v','error','-y','-copyts','-i',f'mix_{SP}.wav']
    for i,a,b,st in pieces: cmd+=['-ss',str(max(a-1,0)),'-i','source.mov']  # -copyts: режем trim по настоящим меткам кадров
    for p in PICS: cmd+=['-loop','1','-framerate',str(FPS*SP),'-i',p[0]]
    fc=[]
    for k,(i,a,b,st) in enumerate(pieces): fc.append(f"[{k+1}:v]trim=start={a}:end={b},setpts=PTS-STARTPTS{st},scale={OW}:{OH}:flags=lanczos,{GR0 if i==0 else GR},format=yuv420p[c{k}]")
    fc.append(''.join(f'[c{k}]' for k in range(len(pieces)))+f"concat=n={len(pieces)}:v=1:a=0,fps={FPS*SP}[b0]")
    for j,(fn,x,y,t0,t1) in enumerate(PICS):
        fc.append(f"[b{j}][{j+1+len(pieces)}:v]overlay={x}:{y}:enable='between(t,{t0:.4f},{t1-0.001:.4f})':eof_action=pass[b{j+1}]")
    fc.append(f"[b{len(PICS)}]ass=subs.ass:fontsdir={FD},setpts=PTS/{SP},fps={FPS}[v]")
    cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','0:a',*vargs,'-shortest',out]
    subprocess.run(cmd,check=True)
