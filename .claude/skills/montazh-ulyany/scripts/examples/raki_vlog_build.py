# «Раки влог» (21.12.2026): классическая обработка (×1,1, субтитры Inter по слову над головой, зумы, белая рамка на акцентах).
# Ульяна склеила исходник сама — ничего не вырезаем.
# 2,44–7,12 «буквально вчера… с изысканным вкусом» — на фоне её рилс «Юкола», она вырезана (RVM) 50 % слева внизу (стандарт «Чехол»/«Юкола»).
# 7,12–11,12 «раки от Раки Оки» — фон раков из «Юколы» (bgv/bA.mp4).
# 11,12–15,30 «ребята сами мне написали» — скрин сообщения от Раки Оки, с тиком.
# 40,80 — машет крабами перед камерой: звук «67».
import json,os,sys,subprocess
sys.path.insert(0,'/home/user/personal/.claude/skills/montazh-ulyany/scripts')
from zoom_segments import zoom_expr
FPS=60; SP=1.1; OW,OH=1080,1920
FD='/home/user/personal/.claude/skills/montazh-ulyany/fonts'
END=85.40; M0=2.30
GR="colortemperature=temperature=6600:mix=0.12:pl=1,curves=master='0/0.006 0.25/0.236 0.5/0.478 0.75/0.725 0.9/0.865 1/0.95',eq=saturation=1.02"  # как «Раки 2» v5 (та же кухня)
WIN=[(2.44,7.12,'win','views.jpg'),(7.12,11.12,'win','../Юкола_финал_4K.mp4'),   # v2: не фоном, а окошком рядом — скрин с просмотрами, потом фрагмент «Юколы» про Раки Оки
     (11.12,15.30,'card','msg.png'),
     (15.42,18.30,'white',0.65),(83.38,END,'white',0.65)]
TICKS=[2.44,11.12]; S67=40.80
# ---------- субтитры ----------
W=json.load(open('words.json'))
SKIP=[(33.0,36.9),(38.9,40.5),(51.0,75.0),(85.0,99)]   # невнятное/галлюцинации распознавания; 51–75 берём из large-v3 ниже
words=[w for w in W if not any(a<=w['s']<b for a,b in SKIP)]
P2=[(51.20,'знаешь,'),(51.75,'немножко'),(52.35,'накручиваешь'),(53.10,'и'),(53.35,'он'),(53.60,'должен…'),(54.98,'о-о-о!'),(56.26,'есть?'),
    (62.48,'будешь'),(62.95,'ещё?'),(63.54,'это'),(63.85,'еда'),(64.20,'моя.'),(66.74,'ну'),(66.95,'ладно,'),(67.45,'чего'),(67.85,'ты?'),
    (68.52,'я'),(68.70,'тебя'),(69.00,'не'),(69.20,'обделяю'),(69.75,'так'),(70.00,'сильно.'),(71.24,'я'),(71.45,'тебя'),(71.80,'подкармливаю'),(72.70,'тоже.')]
for i,(t,s) in enumerate(P2):
    nb=P2[i+1][0] if i+1<len(P2) else t+0.8
    words.append(dict(w=s,s=t,e=min(nb,t+0.9)))
words.sort(key=lambda w:w['s'])
FIX={'Оки.':'оки.','раки':'раки'}
out=[]
for w in words:
    w=dict(w); w['w']=FIX.get(w['w'],w['w'])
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
SH='\\bord0\\shad1\\4c&H000000&\\4a&HB0&\\blur1'   # минимальная тень (как просила в «Раки 2»)
ev=[]
for i,w in enumerate(words):
    a=w['s']
    if a>=END: continue
    s=w['w'].rstrip('.,!?').lower() if not w['w'].endswith(('?','!','…')) else w['w'].lower()
    nb=words[i+1]['s'] if i+1<len(words) else w['e']+0.4
    kind=next((k for x,y,k,_ in WIN if x<=a<y),None)
    if kind=='win': pos=f'{{\\an5\\pos(720,420){SH}}}'
    elif kind=='bg': pos=f'{{\\an5\\pos(700,1330){SH}}}'
    elif kind=='white': pos=f'{{\\an5\\pos(540,615)\\fs44{SH}}}'
    else: pos=f'{{\\an5\\pos(540,420){SH}}}'
    ev.append(f"Dialogue: 3,{ts(a)},{ts(min(nb,w['e']+0.25,END))},Sub,,0,0,0,,{pos}{s}")
open('subs.ass','w').write(hdr+'\n'.join(ev)+'\n')
json.dump({'ticks':TICKS,'s67':S67,'end':END},open('cues.json','w'))
# ---------- зумы (время исходника) ----------
SEG=[(0,2.44,1.0,1.08),                       # «посмотрите на это» — активный наезд
     (15.30,15.42,1.0,1.0),(18.30,18.76,1.0,1.0),
     (18.76,21.12,1.11,1.11),                 # резкий: «тут целый килограмм раков»
     (21.12,25.06,1.0,1.04),
     (25.06,26.13,1.12,1.12),                 # резкий: «вау!»
     (26.13,27.07,1.0,1.03),(27.07,30.00,1.0,1.03),
     (30.00,31.50,1.11,1.11),                 # резкий: «впервые пробую рака»
     (31.50,38.64,1.0,1.04),(38.64,42.02,1.0,1.03),(42.02,44.34,1.0,1.03),(44.34,50.67,1.0,1.04),(50.67,58.57,1.0,1.04),
     (58.57,80.23,1.0,1.05),(80.23,81.48,1.0,1.02),(81.48,83.38,1.0,1.03)]
CUT_X,CUT_Y=-20,960
def comp(i,a,b,kind,what):
    fn=f'cp/cp{i}.mp4'; os.makedirs('cp',exist_ok=True)
    if os.path.exists(fn) and os.path.getmtime(fn)>os.path.getmtime(__file__): return fn
    src=['-ss',str(a),'-t',str(b-a),'-i','source.mov']; mt=['-ss',f'{a-M0:.4f}','-t',str(b-a),'-i','matte.mkv']
    if kind=='white':
        w,h=int(OW*what)//2*2,int(OH*what)//2*2; ins=src
        fc=f"[0:v]fps=60,scale={w}:{h}:flags=lanczos,format=yuv444p,{GR},pad={OW}:{OH}:(ow-iw)/2:(oh-ih)/2:color=#FAF8F5,format=yuv420p[v]"
    elif kind=='card':
        ins=src+['-loop','1','-i',what]
        fc=(f"[0:v]fps=60,scale={OW}:{OH}:flags=lanczos,format=yuv444p,{GR}[base];[1:v]format=rgba,scale=960:-1:flags=lanczos[cd];"
            f"[base][cd]overlay=(W-w)/2:1060:shortest=1,format=yuv420p[v]")
    elif kind=='win':
        WW,WH=300,540; WX,WY=48,270   # окошко слева над плечом (справа задевало голову), скруглённые углы
        if what.endswith('.jpg'): ins=src+['-loop','1','-framerate','60','-i',what]
        else: ins=src+['-ss','4.45','-an','-i',what]   # «Юкола»: кусок про раки Раки Оки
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
    FR=FPS*SP; Z=zoom_expr(SEG).replace('it',f'(in/{FR})')
    X0=f"(W/2-W/2/({Z}))"; Y0=f"(H*0.40-H*0.40/({Z}))"; X1=f"(W/2+W/2/({Z}))"; Y2=f"(H*0.40+H*0.60/({Z}))"
    fc=[f"[1:v]trim=end={END},setpts=PTS-STARTPTS,fps=60,scale={OW}:{OH}:flags=lanczos,format=yuv444p,{GR},format=yuv420p,setsar=1[s0]"]
    for i,(a,b,k,w) in enumerate(WIN):
        fc.append(f"[{2+i}:v]setpts=PTS-STARTPTS+{a}/TB[c{i}];[s{i}][c{i}]overlay=0:0:enable='between(t,{a},{b-0.0005})':eof_action=pass[s{i+1}]")
    n=len(WIN)
    fc.append(f"[s{n}]fps={FR},format=yuv444p,perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y2}':x3='{X1}':y3='{Y2}':interpolation=cubic:eval=frame,format=yuv420p[z]")
    fc.append(f"[z]ass=subs.ass:fontsdir={FD},setpts=PTS/{SP},fps={FPS}[v]")
    cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','0:a','-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',out]
    subprocess.run(cmd,check=True)
