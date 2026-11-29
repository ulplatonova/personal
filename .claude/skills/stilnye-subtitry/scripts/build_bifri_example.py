import json,os,subprocess,sys
from PIL import Image,ImageDraw,ImageFilter
K=float(os.environ.get('K','1')); FPS=os.environ.get('FPS','30'); OW,OH=int(1080*K),int(1920*K)
W=json.load(open('words.json'))['chunks'][0]['words']
def ts(x): return f'{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}'
# --- hook: слова всплывают по отдельности справа, уходят сразу после «нормальные?»
HOOK_END=W[4]['e']+0.05
HW=[('Befree',0,'HookB',(318,262)),('__VV__',2,'HookS',(420,326)),('нормальные?',4,'HookI',(448,352))]
ev=[]
for txt,i,st,(x,y) in HW:
    a=W[i]['s']
    if txt=='__VV__':
        ms=int((W[3]['s']-a)*1000); txt=f"вы {{\\alpha&HFF&\\t({ms},{ms+40},\\alpha&H00&)}}вообще"
    ev.append(f"Dialogue: 1,{ts(a)},{ts(HOOK_END)},{st},,0,0,0,,{{\\an7\\pos({x},{y}){'\\fsp-2' if st!='HookI' else ''}}}{txt}")
# --- базовые субтитры: по одному слову
import re
fix={0:None,1:None,2:None,3:None,4:None}
toks=[]
for i,w in enumerate(W):
    if i<5: continue
    s=re.sub(r'[.,?!]','',w['w']).lower()
    if s.startswith('-') and toks: toks[-1][0]+=s; toks[-1][2]=w['e']; continue
    s={'еще':'ещё','все':'всё'}.get(s,s)
    toks.append([s,w['s'],w['e']])
import wave as _wv, numpy as _np
_w=_wv.open('full.wav'); _a=_np.frombuffer(_w.readframes(_w.getnframes()),_np.int16).astype(float); _sr=_w.getframerate()
_hop=int(_sr*0.01); _env=_np.array([_np.sqrt((_a[i:i+_hop]**2).mean()) for i in range(0,len(_a)-_hop,_hop)])
_thr=_np.percentile(_env,55)*1.0
def _refine(s,e):
    i0=max(0,int((s-0.05)/0.01)); i1=min(len(_env)-1,int(e/0.01)+1)
    seg=_np.where(_env[i0:i1]>_thr)[0]
    if len(seg)==0: return s,min(e,s+0.6)
    on=(i0+seg[0])*0.01; off=(i0+seg[-1]+1)*0.01
    return on,min(off,on+0.9)
toks=[[s,*_refine(a,e)] if a<61.2 else [s,a,e] for s,a,e in toks]
for t in toks:
    if t[0]=='ну' and t[1]>64: t[1],t[2]=65.85,66.15
# слишком короткие слова склеиваем со следующим
_m=[]
for t in toks:
    if _m and _m[-1][2]-_m[-1][1]<0.15 and t[1]-_m[-1][2]<0.15:
        _m[-1][0]+=' '+t[0]; _m[-1][2]=t[2]
    else: _m.append(list(t))
toks=_m
for k,(s,a,e) in enumerate(toks):
    nb=toks[k+1][1] if k+1<len(toks) else e+0.3
    bb=min(nb,e+0.25)
    ev.append(f"Dialogue: 3,{ts(max(a,HOOK_END))},{ts(bb)},Sub,,0,0,0,,{{\\an2\\pos(540,1150)}}{s}")
open('subs.ass','w').write("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,InterUGC,46,&H10FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,60,60,0,1
Style: HookB,InterUGCMedium,94,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,40,40,0,1
Style: HookS,InterUGCMedium,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,40,40,0,1
Style: HookI,PlayfairUGCItalicSB,92,&H00D3EBF5,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+'\n'.join(ev)+'\n')
# --- мемы: файл, начало, конец, центр, ширина
M=[('ahueli.jpg',W[5]['s'],W[5]['s']+1.0,(850,560),360),('shuba.jpg',W[25]['s'],W[25]['s']+1.1,(890,560),280),
   ('shuba_sigareta.jpg',W[45]['s'],W[45]['s']+1.1,(870,420),260),('kover.jpg',W[56]['s'],W[56]['s']+1.0,(235,430),320),
   ('makarony.jpg',W[68]['s'],W[68]['s']+1.0,(880,520),330)]
os.makedirs('cards',exist_ok=True); items=[]
for f,t0,t1,(cx,cy),w in M:
    im=Image.open('memes/'+f).convert('RGB'); w=int(w*K); h=int(im.height*w/im.width); im=im.resize((w,h),Image.LANCZOS)
    pad=int(24*K); cv=Image.new('RGBA',(w+2*pad,h+2*pad),(0,0,0,0))
    sh=Image.new('RGBA',cv.size,(0,0,0,0)); ImageDraw.Draw(sh).rectangle([pad,pad+int(5*K),pad+w,pad+h+int(5*K)],fill=(0,0,0,110))
    cv=Image.alpha_composite(cv,sh.filter(ImageFilter.GaussianBlur(10*K))); cv.paste(im,(pad,pad))
    p=f'cards/{f[:-4]}_{int(K)}.png'; cv.save(p); items.append((p,int(cx*K)-cv.width//2,int(cy*K)-cv.height//2,t0,t1))
cues=[{'t':round(t0,2),'sfx':'tick','db':-22} for _,_,_,t0,_ in items]
cues+= [{'t':22.68,'sfx':os.path.abspath('sfx/zipper.wav'),'db':-17},{'t':23.0,'sfx':os.path.abspath('sfx/cloth.wav'),'db':-22},{'t':29.3,'sfx':os.path.abspath('sfx/catch.wav'),'db':-13},{'t':25.0,'sfx':os.path.abspath('sfx/zip2.wav'),'db':-19},{'t':25.64,'sfx':os.path.abspath('sfx/fur.wav'),'db':-15},{'t':30.25,'sfx':os.path.abspath('sfx/fur.wav'),'db':-16},{'t':27.2,'sfx':os.path.abspath('sfx/fur.wav'),'db':-26},{'t':48.65,'sfx':os.path.abspath('sfx/zip_long.wav'),'db':-29},{'t':49.45,'sfx':os.path.abspath('sfx/zip_long.wav'),'db':-29}]
cues.append({'t':0,'sfx':os.path.abspath('sfx/bg.wav'),'db':-31})
json.dump(cues,open('cues_memes.json','w'))
out=sys.argv[1]; vargs=sys.argv[2].split('|')
cmd=['ffmpeg','-nostdin','-v','error','-y','-i','source.mov']
for p,x,y,t0,t1 in items: cmd+=['-loop','1','-framerate',FPS,'-t',f'{t1+0.2:.2f}','-i',p]
fc=[f"[0:v]scale={OW}:{OH},fps={FPS},format=yuv420p[b0]"]
for n,(p,x,y,t0,t1) in enumerate(items,1):
    fc.append(f"[b{n-1}][{n}:v]overlay={x}:{y}:enable='between(t,{t0:.2f},{t1:.2f})':eof_action=pass[b{n}]")
fc.append(f"[b{len(items)}]ass=subs.ass:fontsdir=fonts[v]")
fc.append("[0:a]aresample=48000,asplit=2[va][vb];[va]atrim=0:58.33,asetpts=PTS-STARTPTS,acompressor=threshold=-24dB:ratio=2.5:attack=5:release=150:makeup=2[vs];[vb]atrim=58.33,asetpts=PTS-STARTPTS,volume=-7dB[ve];[vs][ve]concat=n=2:v=0:a=1[aout]")
cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','[aout]',*vargs,out]
subprocess.run(cmd,check=True); print('ok')
