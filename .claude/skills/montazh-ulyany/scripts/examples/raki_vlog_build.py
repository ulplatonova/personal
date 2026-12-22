# «Раки влог» (21.12.2026): классическая обработка (×1,1, субтитры Inter по слову над головой, зумы, белая рамка на акцентах).
# Ульяна склеила исходник сама — ничего не вырезаем.
# 2,44–7,12 «буквально вчера… с изысканным вкусом» — на фоне её рилс «Юкола», она вырезана (RVM) 50 % слева внизу (стандарт «Чехол»/«Юкола»).
# 7,12–11,12 «раки от Раки Оки» — фон раков из «Юколы» (bgv/bA.mp4).
# 11,12–15,30 «ребята сами мне написали» — скрин сообщения от Раки Оки, с тиком.
# 40,80 — машет крабами перед камерой: звук «67».
import json,os,sys,subprocess
sys.path.insert(0,'/home/user/personal/.claude/skills/montazh-ulyany/scripts')
from zoom_segments import zoom_expr
FPS=60; SP=1.1; SP0=1.14; B0=15.432   # v16: первые 3 плана (до 15,432) ×1,14, дальше ×1,1
OW,OH=1080,1920
FD='/home/user/personal/.claude/skills/montazh-ulyany/fonts'
END=85.55
M0=2.30
CUT=[(0,2.475),(15.432,18.554),   # v26: вырезан план «и сегодня ко мне приехала вот такая красота»
     (18.554,24.85),   # v30: и короткий кусок с крышкой тоже убран — сразу кадры сверху на «вау»; v29: вырезана фраза «тут целый килограмм раков и килограмм крабов с креветками» — сразу открытие крышки и «вау»
     (38.540,42.020),(43.6,48.3),(50.665,51.852),(56.371,62.519),(66.30,71.80),(29.20,30.094),(73.872,80.229)]   # v15: еда в середине сокращена до смешных моментов (крабы крупно, реакция с закрытыми глазами, клешня в камеру, голова назад)   # v10: вырезаны план «танцую и улыбаюсь» и план с собакой   # v8: вырезаны 1-й план «посмотрите на это», план «67» с клешнями, план «ем из клешни» (~50 с), пауза перед «я тебя подкармливаю»   # v34: срез с 38,54 — убрана вспышка 2 кадров с клешнями краба
GAP=(21.40,21.98)   # v6: вырезана пауза «…раков и [пауза] килограмм крабов» (тишина 21,35–22,02)
GR="colortemperature=temperature=6600:mix=0.12:pl=1,curves=master='0/0.006 0.25/0.236 0.5/0.478 0.75/0.725 0.9/0.865 1/0.95',eq=saturation=1.02"  # как «Раки 2» v5 (та же кухня)
# v3: все окна и рамки строго по склейкам исходника (кадровые метки)
WIN=[(2.475,7.047,'win','views.jpg'),(7.047,11.125,'win','ins/yuk_raki_me.mp4'),   # v4: кусок «Юколы», где девушка одна ест раков, а я маленькая внизу   # v2: не фоном, а окошком рядом — скрин с просмотрами, потом фрагмент «Юколы» про Раки Оки
     (24.85,26.128,'full','ins/top_box.mp4'),   # v12: на «вау» — два кадра сверху с открытием коробки из «Раки 2»
     (11.125,15.432,'card','msg.png')]   # v26: белых рамок нет (план с рамкой «приехала вот такая красота» вырезан; на следующем рамку не делаем — решение Ульяны)   # v15: финал «это очень вкусно» — во весь экран, без рамки   # v3: рамки не захватывают соседние планы
# поверх после зума: (с, по, файл, x, y) — мемы и вставка с дедом
# v5: мемы не ближе 110 px к бокам и ниже 250 px сверху — чтобы Instagram не обрезал
POST=[(27.066,30.094,'ins/corgi_small.png',110,280),   # v8: корги строго со склейки 27,066 (не заезжает на план с раком)
# v5: вместо звука «67» — мем «Балтика 6 / 7» ровно на махании клешнями     # v4: корги — исходная картинка без изменений, маленькая слева сверху, как мем
      (71.80,73.872,'ins/dog_small.png',670,280)]        # v4: собачка с тарелкой — маленькая справа сверху; деда убрали
TICKS=[11.125,27.066,71.80]; S67=(40.524,42.020)   # «67» ровно на махании клешнями, обрыв на склейке
DED=(1e9,1e9)   # v4: дед убран
# ---------- субтитры ----------
W=json.load(open('words.json'))
SKIP=[(83.0,86.0),(25.0,26.2),(33.0,36.9),(55.6,57.7),(38.9,40.5),(51.0,75.0),(85.0,99)]   # невнятное/галлюцинации распознавания; 51–75 берём из large-v3 ниже
TFIX={'Вкусно?':(37.20,37.50),'Угу.':(37.75,38.30)}   # v31: по реальному звуку
for w in W:
    if w['w'] in TFIX and 36.5<w['s']<38.5: w['s'],w['e']=TFIX[w['w']]
words=[w for w in W if not any(a<=w['s']<b for a,b in SKIP) and not any(a<=w['s'] and w['e']<=b+0.05 for a,b in CUT)]
P2=[(35.40,'почему'),(35.84,'я'),(36.00,'раньше'),(36.20,'это'),(36.42,'не'),(36.54,'ела?'),   # v23: по реальному звуку (было на ~0,5 с раньше)
    
    (51.90,'знаешь,'),(52.40,'немножко'),(52.95,'накручиваешь'),(53.70,'и'),(53.90,'он'),(54.15,'должен'),(54.98,'о-о-о!'),
    (62.48,'будешь'),(62.95,'ещё?'),(63.94,'также'),(64.22,'еда'),(64.42,'моя.'),(66.74,'ну'),(66.95,'ладно,'),(67.45,'чего'),(67.85,'ты?'),
    (68.52,'я'),(68.70,'тебя'),(69.00,'не'),(69.20,'обделяю'),(69.75,'так'),(70.00,'сильно.'),(84.10,'это'),(84.45,'очень'),(84.85,'вкусно'),(71.87,'я'),(72.06,'тебя'),(72.24,'подкармливаю'),(73.22,'тоже.')]
P2.sort()
for i,(t,s) in enumerate(P2):
    nb=P2[i+1][0] if i+1<len(P2) else t+0.8
    words.append(dict(w=s,s=t,e=min(nb,t+0.9)))
words.sort(key=lambda w:w['s'])
FIX={'Оки.':'оки.','раки':'раки'}
out=[]
for w in words:
    w=dict(w); w['w']=FIX.get(w['w'],w['w']).replace('…','').replace('...','')
    if out and out[-1].get('glue'):
        p=out.pop(); w['w']=p['w']+' '+w['w']; w['s']=p['s']
    if w['e']-w['s']<0.2 and len(w['w'].strip('.,?!…'))<=2: w['glue']=1
    out.append(w)
words=out
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,InterUGC,62,&H1AFFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
SH='\\bord0\\shad0'   # v5: сам текст чёткий; размытая тень — отдельным слоем под ним (см. ниже)   # минимальная тень (как просила в «Раки 2»)
ev=[]
for i,w in enumerate(words):
    a=w['s']
    if a>=END: continue
    for x0,x1,_,_ in WIN:                 # слово начинается в последние 80 мс плана — переносим на следующий план
        for x in (x0,x1):
            if 0<x-a<0.08: a=x
    if 0<27.066-a<0.4: a=27.066          # v13: «почти» не заезжает на план с раком — начинается со склейки на корги
    s=w['w'].rstrip('.,!?').lower() if not w['w'].endswith(('?','!','…')) else w['w'].lower()
    nb=words[i+1]['s'] if i+1<len(words) else w['e']+0.4
    kind=next((k for x,y,k,_ in WIN if x<=a<y),None)
    if a>=84.0: continue                  # v15: финал отдельно, крупно
    if kind=='win' and a<7.047: pos=f'{{\\an5\\pos(720,484){SH}}}'   # v31: на 5 % выше (было 580 — на голове)   # v15: под заголовком
    elif kind=='win': pos=f'{{\\an5\\pos(720,420){SH}}}'
    elif kind=='card': pos=f'{{\\an4\\pos(112,585)\\fs46{SH}}}'   # v4: слева под скрином, на шторе, не левее края скрина
    elif kind=='bg': pos=f'{{\\an5\\pos(700,1330){SH}}}'
    elif kind=='white': pos=f'{{\\an5\\pos(540,615)\\fs44{SH}}}'
    elif 27.066<=a<30.094: pos=f'{{\\an5\\pos(610,420){SH}}}'   # корги слева сверху
    elif 71.80<=a<73.872: pos=f'{{\\an5\\pos(470,420){SH}}}'   # собачка справа сверху
    else: pos=f'{{\\an5\\pos(540,420){SH}}}'
    e_=ts(min(nb,w['e']+0.25,END,min([x for x0,x1,_,_ in WIN for x in (x0,x1) if x>a+0.05]+[1e9])))
    shp=pos.replace('\\bord0\\shad0','\\bord0\\shad0\\1c&H000000&\\1a&HC0&\\blur5\\fscx101\\fscy101')
    import re as _re; shp=_re.sub(r'pos\((\d+),(\d+)\)',lambda m_:f'pos({int(m_.group(1))+2},{int(m_.group(2))+3})',shp)
    ev.append(f"Dialogue: 2,{ts(a)},{e_},Sub,,0,0,0,,{shp}{s}")   # размытая мягкая тень
    ev.append(f"Dialogue: 3,{ts(a)},{ts(min(nb,w['e']+0.25,END,min([x for x0,x1,_,_ in WIN for x in (x0,x1) if x>a+0.05]+[1e9])))},Sub,,0,0,0,,{pos}{s}")
# v17: заголовок чуть меньше и на 2 % выше, очень лёгкая размытая тень (слой 3 под ним)
# v15: заголовок на первом плане (как «Садовод»): Playfair, курсив «впервые» / Inter SemiBold
T0,T1=2.475,7.047
ev.append(f"Dialogue: 4,{ts(T0)},{ts(T1)},Sub,,0,0,0,,{{\\an8\\pos(540,240)\\fs74\\fsp-4\\bord0\\shad0\\c&HD3EBF5&\\1a&H00&\\fnPlayfairUGCItalic}}впер{{\\fnPlayfairUGC}}вые про{{\\fnPlayfairUGCItalic}}бую")
ev.append(f"Dialogue: 4,{ts(T0)},{ts(T1)},Sub,,0,0,0,,{{\\an8\\pos(540,303)\\fs85\\fsp-4\\bord0\\shad0\\c&HD3EBF5&\\1a&H00&\\fnInter SemiBold}}2 кг раков и крабов")
# v17: финал «это очень вкусно» — разбросанные слова над головой, как «Так выглядит человек…» в «Садоводе»; копятся до конца
FW=[(84.10,'это',300,250,84),(84.45,'очень',740,240,90),(84.85,'вкусно',470,345,108)]   # v18: выше, «вкусно» не касается головы; нежирный шрифт
for t,wd,x,y,fs in FW:
    st=f'\\an5\\fs{fs}\\fnInterUGC\\fsp-2\\bord0\\shad0'
    ev.append(f"Dialogue: 2,{ts(t)},{ts(END)},Sub,,0,0,0,,{{{st}\\pos({x+2},{y+3})\\1c&H000000&\\1a&HC0&\\blur5}}{wd}")
    ev.append(f"Dialogue: 3,{ts(t)},{ts(END)},Sub,,0,0,0,,{{{st}\\pos({x},{y})\\1a&H00&}}{wd}")
TL=[e for e in ev if e.startswith('Dialogue: 4,')]
import re as _r
for e in TL:
    sh_=_r.sub(r'pos\((\d+),(\d+)\)',lambda m_:f'pos({int(m_.group(1))+2},{int(m_.group(2))+3})',e.replace('Dialogue: 4,','Dialogue: 3,',1)).replace('\\c&HD3EBF5&\\1a&H00&','\\c&H000000&\\1a&HD0&\\blur4')
    ev.append(sh_)
open('subs.ass','w').write(hdr+'\n'.join(ev)+'\n')
json.dump({'cut':CUT,'speech':[(w['s'],w['e']) for w in words if not any(a<=w['s']<b for a,b in CUT)],'gap':GAP,'ticks':TICKS,'s67':S67,'ded':DED,'end':END},open('cues.json','w'))
# ---------- зумы (время исходника) ----------
CUTS=[0,2.475,7.047,11.125,15.432,18.554,26.128,27.066,30.094,38.640,40.524,42.020,44.339,45.778,47.852,50.665,51.852,56.371,58.566,60.177,62.519,73.872,75.028,78.075,80.229,81.476,84.108]
SPEC={0:(1.0,1.08),18.554:(1.0,1.10),   # v4: заметный зум на распаковке
                           # «посмотрите на это» — активный наезд
      11.125:(1.0,1.0),15.432:(1.0,1.0),  # скрин над головой / белая рамка — без зума
      84.108:(1.0,1.07)}   # v15: финал во весь экран с лёгким наездом
SEG=[]
for i,a in enumerate(CUTS):
    b=CUTS[i+1] if i+1<len(CUTS) else END+1
    z0,z1=SPEC.get(a,(1.0,1.04))          # v3: на 2-м и 3-м плане тоже плавный зум; после рамки резкого зума нет
    SEG.append((a,b,z0,z1))
def put(a,b,z):                           # резкий акцент на фразу (в пределах плана)
    global SEG; out=[]
    for x,y,z0,z1 in SEG:
        if y<=a or x>=b: out.append((x,y,z0,z1)); continue
        if x<a: out.append((x,a,z0,z0+(z1-z0)*(a-x)/(y-x)))
        out.append((max(a,x),min(b,y),z,z))
        if y>b: out.append((b,y,z0+(z1-z0)*(b-x)/(y-x),z1))
    SEG=out
# v29: план 18,554 начинается с 24,20 (открытие крышки) — обычный плавный зум
put(25.06,26.128,1.12)                    # «вау!»
put(30.094,31.50,1.11)                    # «впервые пробую рака» (с начала плана, не через склейку)
CUT_X,CUT_Y=-20,960
def comp(i,a,b,kind,what):
    fn=f'cp/cp{i}.mp4'; os.makedirs('cp',exist_ok=True)
    if os.path.exists(fn) and os.path.getmtime(fn)>os.path.getmtime(__file__): return fn
    src=['-ss',str(a),'-t',str(b-a),'-i','source.mov']; mt=['-ss',f'{a-M0:.4f}','-t',str(b-a),'-i','matte.mkv']
    if kind=='full':
        ins=src+['-an','-i',what]
        fc=f"[1:v]fps=60,scale={OW}:{OH}:flags=lanczos,format=yuv444p,{GR},format=yuv420p,setsar=1,tpad=stop_mode=clone:stop_duration=1,trim=0:{b-a:.4f}[v]"
    elif kind=='white':
        w,h=int(OW*what)//2*2,int(OH*what)//2*2; ins=src
        fc=f"[0:v]fps=60,scale={w}:{h}:flags=lanczos,format=yuv444p,{GR},pad={OW}:{OH}:(ow-iw)/2:(oh-ih)/2:color=#FAF8F5,format=yuv420p[v]"
    elif kind=='card':
        ins=src+['-loop','1','-i',what]
        fc=(f"[0:v]fps=60,scale={OW}:{OH}:flags=lanczos,format=yuv444p,{GR}[base];[1:v]format=rgba,scale=860:-1:flags=lanczos[cd];"
            f"[base][cd]overlay=(W-w)/2:262:shortest=1,format=yuv420p[v]")
    elif kind=='win':
        WW,WH,WX,WY={2.475:(240,432,100,440),7.047:(300,540,150,240)}[a]   # v19: 1-е окошко меньше, над рукой, с отступом от лица справа   # v18: 2-е окошко ещё выше — не задевает лицо   # v17: 1-й план — под головой, ближе к центру; 2-й — вверху, ближе к центру   # окошко слева над плечом (справа задевало голову), скруглённые углы
        if what.endswith('.jpg'): ins=src+['-loop','1','-framerate','60','-i',what]
        else: ins=src+['-an','-i',what]
        fc=(f"[0:v]fps=60,scale={OW}:{OH}:flags=lanczos,format=yuv444p,{GR},format=yuva444p[base];"
            f"[1:v]fps=60,scale={WW}:{WH}:force_original_aspect_ratio=increase:flags=lanczos,crop={WW}:{WH},format=yuva444p,"
            f"geq=lum='lum(X,Y)':cb='cb(X,Y)':cr='cr(X,Y)':a='255*lte(hypot(max(0,max(28-X,X-{WW-29})),max(0,max(28-Y,Y-{WH-29}))),28)'[w];"
            f"[base][w]overlay={WX}:{WY}:eof_action=repeat,trim=0:{b-a:.4f},format=yuv420p[v]")
    else:
        ins=src+['-an','-i',what]+mt; hw,hh=OW//2,OH//2
        fc=(f"[0:v]fps=60,scale={hw}:{hh}:flags=lanczos,format=yuv444p,{GR},format=yuva444p[cu];[2:v]format=gray,scale={hw}:{hh}[ma];[cu][ma]alphamerge[fg];"
            f"[1:v]fps=60,scale={OW}:{OH}:flags=lanczos,format=yuv420p,setsar=1[bg];[bg][fg]overlay={CUT_X}:{CUT_Y}:eof_action=pass,trim=0:{b-a:.4f},format=yuv420p[v]")
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*ins,'-filter_complex',fc,'-map','[v]','-an','-r','60','-c:v','libx264','-crf','14','-preset','fast',fn],check=True)
    return fn
if __name__=='__main__' and len(sys.argv)>1:
    out=sys.argv[1]
    CPS=[comp(i,*p) for i,p in enumerate(WIN)]
    cmd=['ffmpeg','-nostdin','-v','error','-y','-i',f'mix_{SP}.wav','-i','source.mov']
    for c in CPS: cmd+=['-i',c]
    for a,b,f,x,y in POST: cmd+=(['-loop','1','-framerate','60','-i',f] if f.endswith('.png') else ['-i',f])
    FR=FPS*SP; Z=zoom_expr(SEG).replace('it',f'(in/{FR})')
    X0=f"(W/2-W/2/({Z}))"; Y0=f"(H*0.40-H*0.40/({Z}))"; X1=f"(W/2+W/2/({Z}))"; Y2=f"(H*0.40+H*0.60/({Z}))"
    fc=[f"[1:v]trim=end={END},setpts=PTS-STARTPTS,fps=60,scale={OW}:{OH}:flags=lanczos,format=yuv444p,{GR},hue=s=0.5:enable='between(t,62.519,73.872)',format=yuv420p,setsar=1[s0]"]   # v5: смешной кусок (рыбки) — приглушённый цвет
    for i,(a,b,k,w) in enumerate(WIN):
        fc.append(f"[{2+i}:v]setpts=PTS-STARTPTS+{a}/TB[c{i}];[s{i}][c{i}]overlay=0:0:enable='between(t,{a},{b-0.0005})':eof_action=pass[s{i+1}]")
    n=len(WIN)
    fc.append(f"[s{n}]fps={FR},format=yuv444p,perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y2}':x3='{X1}':y3='{Y2}':interpolation=cubic:eval=frame,format=yuv420p[z]")
    k0=2+n; prev='z'
    for j,(a,b,f,x,y) in enumerate(POST):
        fc.append(f"[{k0+j}:v]format=rgba,setpts=PTS-STARTPTS+{a}/TB[p{j}];[{prev}][p{j}]overlay={x}:{y}:enable='between(t,{a},{b-0.0005})':eof_action=pass:format=auto[q{j}]"); prev=f'q{j}'
    fc.append(f"[{prev}]format=yuv420p[zz]")
    BB=B0-sum(min(b,B0)-a for a,b in CUT if B0>a)
    SEL='+'.join(f'between(t,{a},{b-0.001})' for a,b in CUT)
    fc.append(f"[zz]ass=subs.ass:fontsdir={FD},select='not({SEL})',setpts=N/{FR}/TB,setpts='if(lt(T,{BB}),T/{SP0},{BB}/{SP0}+(T-{BB})/{SP})/TB',fps={FPS}[v]")
    cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','0:a','-c:v','libx264','-preset',os.environ.get('PRESET','medium'),'-crf',os.environ.get('CRF','20'),'-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',out]
    subprocess.run(cmd,check=True)
