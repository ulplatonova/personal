# Рилс «Юкола» (18.12.2026): «что подарить девушке с изысканным вкусом» — 4 подарка.
# Правила montazh-ulyany: ×1,1, статичный хук Playfair Regular (не жирный) с курсивом на части слов, субтитры Inter по слову,
# на названии предмета — статичная картинка с тиком над головой (голова поверх карточки по маске RVM),
# на описании — видео на фоне + вырезанная Ульяна 50 % слева внизу (стандарт «Чехол»). Пивной букет: фото без подписи →
# на «Причём на PINTEREST» подменяется скрином «Мужской пивной букет»; «В смысле мужской?» — мем с гробом; дальше фон-корзина.
import json,os,sys,subprocess,io
from PIL import Image
sys.path.insert(0,'/home/user/personal/.claude/skills/montazh-ulyany/scripts')
from zoom_segments import zoom_expr
K=float(os.environ.get('K','1')); FPS=int(os.environ.get('FPS','60')); SP=float(os.environ.get('SP','1.1')); OW,OH=int(1080*K),int(1920*K)
FD='/home/user/personal/.claude/skills/montazh-ulyany/fonts'
END=55.19; M0=2.80   # маска считается с 2,80 с исходника
from cards import CARDS,LAYOUT
# (начало, конец, вид, что) — время исходника; границы по началу слов
# v2: видео на фоне не на всю речь — последняя фраза каждого фрагмента в полный кадр
WIN=[(2.88,4.90,'card','raki'),(4.90,17.80,'bg','bgv/bA.mp4'),(17.80,20.76,'card','yuk'),(20.76,25.56,'bg','bgv/bB.mp4'),
     (28.26,30.00,'card','buk'),(30.00,33.30,'front','pin'),(33.30,34.76,'white',0.68),(34.76,36.22,'bg','cards/korzina.png'),  # v5: вместо мема — кадр уменьшается в белой рамке на «В смысле мужской?»
     (38.36,43.32,'card','ikra'),(43.32,53.10,'bg','bgv/bD.mp4')]  # v7: раки на фоне до конца фрагмента («сводит скулы» тоже); икра — только сет крупно и как едят икру; v4: икра на фоне до «И запивать всё это водочкой»
TICKS=[a for a,b,k,_ in WIN if k in('card','front')]
HOOK_END=2.88
GR="colortemperature=temperature=5800:mix=0.25:pl=1,curves=master='0/0.012 0.25/0.245 0.5/0.5 0.75/0.755 1/0.985',hue=s=0.97"
# ---------- субтитры ----------
words=[dict(w) for w in json.load(open('words.json'))]
FIX={'скул,':'скулы,','Пинтерест':'PINTEREST'}
out=[]
for w in words:
    t=w['w']
    if t=='–': continue
    if t=='-то' and out: out[-1]['w']+='-то'; out[-1]['e']=w['e']; continue
    if t=='-юкола.': t='юкола.'
    w['w']=FIX.get(t,t); out.append(w)
words=[]
for w in out:
    if words and words[-1].get('glue'):
        p=words.pop(); w=dict(w); w['w']=p['w']+' '+w['w']; w['s']=p['s']
    if w['e']-w['s']<0.2 and len(w['w'].strip('.,?'))<=2: w=dict(w); w['glue']=1
    words.append(w)
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookP,PlayfairUGC,HOOKFS,&H00D3EBF5,&H00D3EBF5,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1
Style: Sub,InterUGC,56,&H1AFFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
HOOKFS=98; LSTEP=70; BIG=98  # v11: «изысканным» того же размера, что остальные
hdr=hdr.replace('HOOKFS',str(HOOKFS))
I='{\\fnPlayfairUGCItalic}'; R='{\\fnPlayfairUGC}'
HOOK=[(R+'что '+I+'по'+R+'дарить дев'+I+'уш'+R+'ке',540,250),(R+'с из'+I+'ыск'+R+'анным',540,250+LSTEP),(I+'вк'+R+'усом',540,250+2*LSTEP)]  # v11: курсив на случайных частях слов (начало, середина), не только окончания
ev=[f"Dialogue: 0,{ts(0)},{ts(HOOK_END)},HookP,,0,0,0,,{{\\an8\\pos({x+2},{y+3})\\fsp-4\\1c&H1A1410&\\1a&H90&\\blur7}}{t}" for t,x,y in HOOK]
ev+=[f"Dialogue: 1,{ts(0)},{ts(HOOK_END)},HookP,,0,0,0,,{{\\an8\\pos({x},{y})\\fsp-4}}{t}" for t,x,y in HOOK]
SH='\\bord5\\3c&H000000&\\3a&H60&\\blur12'
for i,w in enumerate(words):
    a=w['s']
    if a<HOOK_END: continue           # хук повторяет речь — субтитров под ним нет
    s=w['w'].rstrip('.,!?')
    if s!='PINTEREST': s=s.lower()
    nb=words[i+1]['s'] if i+1<len(words) else w['e']+0.4
    inbg=any(x<=a<y for x,y,k,_ in WIN if k=='bg')
    inwh=any(x<=a<y for x,y,k,_ in WIN if k=='white')
    if inwh: pos='{\\an5\\pos(540,1400)\\fs44}'  # внутри уменьшенного кадра, на платье
    elif inbg: pos=f'{{\\an5\\pos(700,1330){SH}}}'
    else: pos= (f'{{\\an5\\pos(540,420){SH}}}' if LAYOUT=='B' else f'{{\\an5\\pos(540,1520){SH}}}')  # B: субтитры наверху, картинки под головой
    ev.append(f"Dialogue: 3,{ts(a)},{ts(min(nb,w['e']+0.25,END))},Sub,,0,0,0,,{pos}{s}")
open('subs.ass','w').write(hdr+'\n'.join(ev)+'\n')
json.dump({'ticks':TICKS,'end':END},open('cues.json','w'))
# ---------- зум: плавный наезд на хуке и на карточках, на видео-фоне 1.0 ----------
SEG=[(0,2.88,1.0,1.06),(25.56,28.26,1.0,1.04),(36.22,38.36,1.0,1.03),(53.10,END+1,1.0,1.04),(2.88,4.90,1.0,1.025),(17.80,20.76,1.0,1.03),(28.26,30.00,1.0,1.015),(30.00,33.30,1.015,1.035),
     (33.30,34.76,1.0,1.0),(38.36,43.32,1.0,1.04)]
CUT_X,CUT_Y=-40,1920   # вырезанная Ульяна: 50 % кадра, в 4K-координатах
def comp(i,a,b,kind,what):
    """готовый кусок (уже с цветом) в разрешении OW×OH, 60 к/с, время исходника a..b"""
    f=K/2; fn=f'bgv/cp{i}_k{K}{LAYOUT}.mp4'
    if os.path.exists(fn) and os.path.getmtime(fn)>max(os.path.getmtime(__file__),os.path.getmtime('cards.py')): return fn
    src=['-ss',str(a),'-t',str(b-a),'-i','source.mov']; mt=['-ss',f'{a-M0:.4f}','-t',str(b-a),'-i','matte.mkv']
    if kind=='white':
        sc=what; w,h=int(OW*sc)//2*2,int(OH*sc)//2*2
        ins=src
        fc=f"[0:v]fps=60,scale={w}:{h}:flags=lanczos,format=yuv444p,{GR},pad={OW}:{OH}:(ow-iw)/2:(oh-ih)/2:color=#FAF8F5,format=yuv420p[v]"
    elif kind in('card','front'):
        png,x,y=CARDS[what]
        ins=src+['-loop','1','-i',png]+mt
        fc=(f"[0:v]fps=60,scale={OW}:{OH}:flags=lanczos,format=yuv444p,{GR},split[base][cu];[1:v]format=rgba,scale=iw*{f}:ih*{f}:flags=lanczos[cd];"
            f"[base][cd]overlay={int(x*f)}:{int(y*f)}:shortest=1[bc];")
        if kind=='card' and LAYOUT=='A': fc+=f"[2:v]format=gray,scale={OW}:{OH}:flags=bicubic[ma];[cu]format=yuva444p[cua];[cua][ma]alphamerge[fg];[bc][fg]overlay=0:0,format=yuv420p[v]"
        else: fc+="[cu]nullsink;[bc]format=yuv420p[v]"
    else:
        bg=['-loop','1','-framerate','60','-t',str(b-a),'-i',what] if what.endswith('.png') else ['-i',what]
        ins=src+bg+mt
        hw,hh=int(1080*f),int(1920*f)
        fc=(f"[0:v]fps=60,scale={hw}:{hh}:flags=lanczos,format=yuv444p,{GR},format=yuva444p[cu];[2:v]format=gray,scale={hw}:{hh}[ma];[cu][ma]alphamerge[fg];"
            f"[1:v]fps=60,scale={OW}:{OH}:flags=lanczos,format=yuv420p,setsar=1[bg];[bg][fg]overlay={int(CUT_X*f)}:{int(CUT_Y*f)}:eof_action=pass,trim=0:{b-a:.4f},format=yuv420p[v]")
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*ins,'-filter_complex',fc,'-map','[v]','-an','-r','60','-c:v','libx264','-crf','12' if K>=2 else '16','-preset','fast',fn],check=True)
    return fn
if __name__=='__main__' and len(sys.argv)>1:
    out=sys.argv[1]; vargs=sys.argv[2].split('|')
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex: CPS=list(ex.map(lambda p: comp(p[0],*p[1]),enumerate(WIN)))
    cmd=['ffmpeg','-nostdin','-v','error','-y','-i',f'mix_{SP}.wav','-i','source.mov']
    # затемнение верха под хуком
    gh=int(800*K); g=Image.new('RGBA',(1,gh))
    for yy in range(gh): g.putpixel((0,yy),(40,30,25,int(255*0.40*(1-yy/gh)**1.3)))
    g=g.resize((OW,gh))
    # v3: золотые звёздочки по бокам слова «изысканным» (картинка Ульяны), чуть касаются букв; центр и высота в 1080-координатах
    for fn,cx,cy,hh in (('cards/star0.png',292,380,84),('cards/star1.png',788,384,72))  # v11: звёзды меньше:
        st=Image.open(fn); w=round(st.width*hh*K/st.height); st=st.resize((w,round(hh*K)),Image.LANCZOS)
        sh=Image.new('RGBA',st.size,(20,14,10,0)); sh.putalpha(st.getchannel('A').point(lambda v:int(v*0.45)))
        from PIL import ImageFilter
        sh=sh.filter(ImageFilter.GaussianBlur(4*K)); x,y=int(cx*K-w/2),int(cy*K-hh*K/2)
        g.alpha_composite(sh,(x+int(2*K),y+int(3*K))); g.alpha_composite(st,(x,y))
    g.save(f'cards/topgrad_k{K}.png')
    cmd+=['-loop','1','-framerate','60','-t','4','-i',f'cards/topgrad_k{K}.png']
    for c in CPS: cmd+=['-i',c]
    FR=FPS*SP; Z=zoom_expr(SEG).replace('it',f'(in/{FR})')
    X0=f"(W/2-W/2/({Z}))"; Y0=f"(H*0.40-H*0.40/({Z}))"; X1=f"(W/2+W/2/({Z}))"; Y2=f"(H*0.40+H*0.60/({Z}))"
    fc=[f"[1:v]trim=end={END},setpts=PTS-STARTPTS,fps=60,scale={OW}:{OH}:flags=lanczos,format=yuv444p,{GR},format=yuv420p,setsar=1[s0]"]
    for i,(a,b,k,w) in enumerate(WIN):
        fc.append(f"[{3+i}:v]setpts=PTS-STARTPTS+{a}/TB[c{i}];[s{i}][c{i}]overlay=0:0:enable='between(t,{a},{b-0.0005})':eof_action=pass[s{i+1}]")
    n=len(WIN)
    fc.append(f"[s{n}]fps={FR},format=yuv444p,perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y2}':x3='{X1}':y3='{Y2}':interpolation=cubic:eval=frame,format=yuv420p[z]")
    fc.append(f"[z][2:v]overlay=0:0:enable='lt(t,{HOOK_END})'[g];[g]ass=subs.ass:fontsdir={FD},setpts=PTS/{SP},fps={FPS}[v]")
    cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','0:a',*vargs,'-shortest',out]
    subprocess.run(cmd,check=True)
