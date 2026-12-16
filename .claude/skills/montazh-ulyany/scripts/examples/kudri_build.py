# Рилс «Кудряшки за 5 минут» (16.12.2026): правила скилла montazh-ulyany — ×1,1, статичный хук Playfair вверху на первом плане,
# субтитры Inter по слову, со 2-й секунды на весь экран быстро вылетают комментарии (про укладку — крупно и первыми, про фен — мельче),
# резко исчезают перед словом «показываю»; плавные наезды, тёплая «как снято» обработка.
import json,os,sys,subprocess,io,glob
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'/home/user/personal/.claude/skills/montazh-ulyany/scripts')
from zoom_segments import zoom_expr
def save_png(im,fn):
    b=io.BytesIO(); im.save(b,'PNG'); b=b.getvalue()
    if os.path.exists(fn) and open(fn,'rb').read()==b: return
    open(fn+'.tmp','wb').write(b); os.replace(fn+'.tmp',fn)
K=float(os.environ.get('K','1')); FPS=int(os.environ.get('FPS','60')); SP=float(os.environ.get('SP','1.1')); OW,OH=int(1080*K),int(1920*K)
FD='/home/user/personal/.claude/skills/montazh-ulyany/fonts'
CD=f'cards/k{K}'; os.makedirs(CD,exist_ok=True)
END=39.40
CUTS=[0,3.16497,5.00489,7.32401,8.25392,9.92921,10.7122,11.6376,12.7273,13.6321,17.9725,18.7995,19.8712,21.6737,23.5918,24.8867,28.4086,29.2725,30.2287,31.1589,34.0716,35.5055,36.7255,38.5999,END]
C0,C1=2.00,4.13
HOOK_END=C0  # v4: заголовок уходит ровно в момент первого комментария, без наложения  # первый план закрывает стопка комментариев — заголовок уходит под вторым комментарием      # комментарии: со 2-й секунды и до слова «показываю» (4,15 по голосу) — резко убрать
words=[dict(w) for w in json.load(open('words.json'))]
FIX={'Тушу':'Сушу','ее':'её','Dyson':'DYSON','-диффузором,':'насадкой-диффузором,','озоне.':'OZON.','-то':'где-то','7.':'7.'}
out=[]
for w in words:
    t=w['w']
    if t in ('-диффузором,','-то') and out:  # склеить «насадкой -диффузором», «где -то»
        out[-1]['w']=FIX[t]; out[-1]['e']=w['e']; continue
    w['w']=FIX.get(t,t); out.append(w)
words=[]
for w in out:  # очень короткие служебные слова («и», «с», «у») — вместе со следующим
    if words and words[-1].get('glue'):
        p=words.pop(); w=dict(w); w['w']=p['w']+' '+w['w']; w['s']=p['s']
    if w['e']-w['s']<0.16 and len(w['w'].strip('.,'))<=2: w=dict(w); w['glue']=1
    words.append(w)
def ts(t): t=max(t,0); return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookP,PlayfairUGCSB,108,&H00D3EBF5,&H00D3EBF5,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1
Style: Sub,InterUGC,56,&H1AFFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,60,60,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
I='{\\fnPlayfairUGCItalicSB}'; R='{\\fnPlayfairUGCSB}'
HOOK=[(R+'те са'+I+'мые'+R+' куд'+I+'ряш'+R+'ки',540,275),(R+'за 5 ми'+I+'нут',540,345)]  # v3: «те самые кудряшки / за 5 минут», шаг строк 70 (было 80)
ev=[f"Dialogue: 1,{ts(0)},{ts(HOOK_END)},HookP,,0,0,0,,{{\\an8\\pos({x},{y})\\fsp-5}}{t}" for t,x,y in HOOK]
# v4: лёгкая мягкая тень под заголовком (просьба Ульяны 16.12), отдельным слоем
ev=[f"Dialogue: 0,{ts(0)},{ts(HOOK_END)},HookP,,0,0,0,,{{\\an8\\pos({x+2},{y+3})\\fsp-5\\1c&H1A1410&\\1a&H90&\\blur7}}{t}" for t,x,y in HOOK]+ev
# место субтитров по плану: где фон за словом не светлый (ванна и плитка белые — белый текст там не читается)
def shot_of(t): return max(i for i,c in enumerate(CUTS[:-1]) if c<=t)
def pick_y():
    if os.path.exists('suby.json'): return {int(k):v for k,v in json.load(open('suby.json')).items()}
    res={}
    for i in range(len(CUTS)-1):
        t=(CUTS[i]+CUTS[i+1])/2
        a=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i','source.mov','-frames:v','1','-vf','scale=270:480,format=gray','-f','rawvideo','-'],capture_output=True).stdout
        f=np.frombuffer(a,np.uint8).reshape(480,270)/255
        best=None
        for y in (1300,1180,1420,1060,940):
            yy=y//4; m=f[yy-10:yy+8,70:200].mean()
            if best is None or m<best[1]: best=(y,m)
            if m<0.55: best=(y,m); break
        res[i]=best[0]
    json.dump(res,open('suby.json','w')); return res
SUBY=pick_y()
SUBY_UP=360
for i,w in enumerate(words):
    a=w['s']
    if C0-0.2<=a<C1: continue          # под комментариями субтитров нет
    s=w['w'].rstrip('.,!?')
    if s not in ('DYSON','OZON'): s=s.lower()
    nb=words[i+1]['s'] if i+1<len(words) else w['e']+0.4
    if a<C0: nb=min(nb,C0)
    
    y=SUBY[shot_of(a)] if a<C0 else SUBY_UP  # v2: после заголовка субтитры наверху
    ev.append(f"Dialogue: 3,{ts(a)},{ts(min(nb,w['e']+0.25,END))},Sub,,0,0,0,,{{\\an5\\pos(540,{y})}}{s}")
open('subs.ass','w').write(hdr+'\n'.join(ev)+'\n')
PICS=[]
# затемнение верха под заголовком (плитка светлая)
gh=int(800*K); g=Image.new('RGBA',(1,gh))
for yy in range(gh): g.putpixel((0,yy),(40,30,25,int(255*0.40*(1-yy/gh)**1.3)))
g=g.resize((OW,gh)); fn=f'{CD}/topgrad.png'; save_png(g,fn); PICS.append((fn,0,0,0,END+1))  # v2: и под субтитрами наверху
# комментарии: крупные (про укладку) — первыми, ширина 900; про фен — 620; плотной стопкой на весь экран, лёгкий наклон
CM='comments_raw/комменты укладка/IMG_{}.jpg'
BIG=[('4803',540,480,-1.2),('4811',555,1000,1.0),('4806',525,740,0.8),('4807',545,1260,-0.9),('4813',535,1520,1.1)]  # v2: ближе к центру
SMALL=[('4808',420,610,-2.5),('4810',665,870,2.2),('4812',415,1130,-2.0),('4809',670,1390,2.6),('4805',450,360,1.8),('4804',640,1645,-2.2)]
CS=[]
for j,(n,cx,cy,rot,wd) in enumerate([(*b,860) for b in BIG]+[(*s,620) for s in SMALL]):
    im=Image.open(CM.format(n)).convert('RGB')
    W1=int(wd*K); H1=round(im.height*W1/im.width); im=im.resize((W1,H1),Image.LANCZOS).convert('RGBA')
    r=int(30*K*wd/900); mk=Image.new('L',(W1,H1),0); ImageDraw.Draw(mk).rounded_rectangle((0,0,W1-1,H1-1),radius=r,fill=255); im.putalpha(mk)
    pad=int(40*K); c=Image.new('RGBA',(W1+2*pad,H1+2*pad),(0,0,0,0))
    sh=Image.new('L',c.size,0); ImageDraw.Draw(sh).rounded_rectangle((pad,pad+int(6*K),pad+W1,pad+H1+int(6*K)),radius=r,fill=70); sh=sh.filter(ImageFilter.GaussianBlur(14*K))
    c.paste(Image.new('RGBA',c.size,(0,0,0,255)),(0,0),sh); c.alpha_composite(im,(pad,pad))
    c=c.rotate(rot,resample=Image.BICUBIC,expand=True)
    fn=f'{CD}/c{j}.png'; save_png(c,fn)
    t0=C0+j*0.13
    PICS.append((fn,int(cx*K)-c.width//2,int(cy*K)-c.height//2,t0,C1)); CS.append(t0)
json.dump({'comments':CS,'end':END},open('cues.json','w'))
SEG=[(0,CUTS[1],1.0,1.10),
     (13.6321,17.9725,1.0,1.05),(24.8867,28.4086,1.0,1.05),(31.1589,34.0716,1.0,1.05),
     (34.0716,35.5055,1.0,1.04),(35.5055,36.7255,1.0,1.04),(36.7255,38.5999,1.0,1.05),(38.5999,END+1,1.0,1.03)]
GR0="colortemperature=temperature=5600:mix=0.35:pl=1,curves=master='0/0.01 0.25/0.245 0.5/0.5 0.75/0.755 1/0.985',eq=saturation=1.03"
sys.path.insert(0,'grade')
from chain import grade
GR=grade()  # v2: цвет выровнен по планам, желтизна с волос убрана, кожа тёплая, общая тёплая подкраска
if __name__=='__main__' and len(sys.argv)>1:
    out=sys.argv[1]; vargs=sys.argv[2].split('|')
    cmd=['ffmpeg','-nostdin','-v','error','-y','-i',f'mix_{SP}.wav','-i','source.mov']
    for p in PICS: cmd+=['-loop','1','-framerate',str(FPS*SP),'-t',str(END/SP+5),'-i',p[0]]
    FR=FPS*SP; Z=zoom_expr(SEG).replace('it',f'(in/{FR})')
    X0=f"(W/2-W/2/({Z}))"; Y0=f"(H*0.40-H*0.40/({Z}))"; X1=f"(W/2+W/2/({Z}))"; Y2=f"(H*0.40+H*0.60/({Z}))"
    fc=[f"[1:v]trim=end={END},setpts=PTS-STARTPTS,scale={OW}:{OH}:flags=lanczos,{GR},fps={FR},format=yuv444p,perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y2}':x3='{X1}':y3='{Y2}':interpolation=cubic:eval=frame,format=yuv420p,setsar=1[b0]"]
    for j,(fn,x,y,t0,t1) in enumerate(PICS):
        fc.append(f"[b{j}][{j+2}:v]overlay={x}:{y}:enable='between(t,{t0:.4f},{t1-0.001:.4f})':eof_action=pass[b{j+1}]")
    fc.append(f"[b{len(PICS)}]ass=subs.ass:fontsdir={FD},setpts=PTS/{SP},fps={FPS}[v]")
    cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','0:a',*vargs,'-shortest',out]
    subprocess.run(cmd,check=True)
