# Рилс «Распаковка с садовода» (11.12.2026): классический стиль влога — статичный заголовок, субтитры по слову, плашки цен + Apple Pay,
# плавные наезды на разговорных планах, 2-й план («Девочки, 2 шубы») отдалён на белом фоне, как в «Чехле».
import json,os,sys,subprocess,io
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'/home/user/personal/.claude/skills/stilnye-subtitry/scripts')
from zoom_segments import zoom_expr
def save_png(im,fn):
    b=io.BytesIO(); im.save(b,'PNG'); b=b.getvalue()
    if os.path.exists(fn) and open(fn,'rb').read()==b: return
    open(fn+'.tmp','wb').write(b); os.replace(fn+'.tmp',fn)
K=float(os.environ.get('K','1')); FPS=int(os.environ.get('FPS','60')); SP=float(os.environ.get('SP','1.1')); OW,OH=int(1080*K),int(1920*K)
FD='/home/user/personal/.claude/skills/stilnye-subtitry/fonts'
CD=f'cards/k{K}'; os.makedirs(CD,exist_ok=True)
END=47.733  # последний план кончается на склейке 47.7335 (дальше 1 кадр)
CUTS=[0,6.33648,8.03454,13.3333,15.1299,17.8276,20.1279,24.2617,26.7979,34.8873,40.8039,END]
WA,WB,SC=6.3364,8.0344,0.65   # v6: белый фон на всей фразе «Девочки, 2 шубы»   # v4: «Девочки,» — резкое приближение во весь кадр, с «2 шубы» — отдаление в белую рамку, без зума   # «Девочки, 2 шубы»: кадр уменьшен на белом фоне (#FAF8F5), как в «Чехле»
HOOK_END=CUTS[1]-0.001
words=[dict(w) for w in json.load(open('words.json'))]
FIX={'нее':'неё','ее':'её','еще':'ещё','читайте':'считайте','1000.':'1 000.','Распаковка':'Распаковка'}
for w in words: w['w']=FIX.get(w['w'],w['w'])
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
I='{\\fnPlayfairUGCItalicSB}'; R='{\\fnPlayfairUGCSB}'
HOOK=[(R+'зим'+I+'няя'+R+' распа'+I+'ков'+R+'ка',540,270,108,'{\\fnPlayfairUGCSB}\\fsp-5'),  # v3: 2 строки, чуть мельче
      (R+'с '+I+'садо'+R+'вода',540,350,108,'{\\fnPlayfairUGCSB}\\fsp-5')]
ev=[]
for txt,x,y,fs,st in HOOK:
    fn,sp=st.split('}')
    ev.append(f"Dialogue: 1,{ts(0)},{ts(HOOK_END)},HookP,,0,0,0,,{{\\an8\\pos({x},{y})\\fs{fs}{sp}}}{fn}}}{txt}")
# цены: плашка на месте субтитров, пока Ульяна произносит цену (от начала слова до следующего слова)
PRICES=[(1.62,2.96,'14 000'),(12.26,13.32,'800'),(14.46,15.16,'1 000'),(27.96,29.0,'3 500'),(36.6,37.78,'8 000')]
def inprice(t): return any(a<=t<b for a,b,_ in PRICES)
UP=8.0             # v3: с «Сначала покажу вам классные трикотажные» и до конца субтитры над головой (на одежде плохо читаются)
SUBY_UP=380
def sub_at(t): return (540,960+(1300-960)*SC,int(56*SC*1.05)) if WA<=t<WB else ((540,SUBY_UP,54) if t>=UP else (540,1300,56))
for i,w in enumerate(words):
    if w['s']<1.3: continue          # «Распаковка садовода» — это заголовок, субтитры с «на 14 тысяч рублей»
    if inprice(w['s']): continue
    s=w['w'].rstrip('.,!?').lower()
    a=w['s']; nb=words[i+1]['s'] if i+1<len(words) else w['e']+0.4
    nb=min([nb]+[p[0] for p in PRICES if a<p[0]]+[c for c in CUTS if a<c and (WA<=a<WB)!=(WA<=c<WB)])  # не переносить субтитр через край белой рамки
    x,y,fs=sub_at(a)
    ev.append(f"Dialogue: 3,{ts(a)},{ts(min(nb,w['e']+0.25,END))},Sub,,0,0,0,,{{\\an5\\pos({x},{y:.0f})\\fs{fs}}}{s}")
open('subs.ass','w').write(hdr+'\n'.join(ev)+'\n')
PICS=[]
pf=ImageFont.truetype(f'{FD}/InterUGCMedium.ttf',int(58*K*2))
for j,(a,b,txt) in enumerate(PRICES):
    S=2; t=txt+' ₽'; bb=pf.getbbox(t); tw=bb[2]-bb[0]
    pw,ph=tw+int(66*K*S),int(96*K*S)
    im=Image.new('RGBA',(pw,ph),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,pw-1,ph-1),radius=ph//2,fill=(245,235,211,255))
    d.text((pw//2,ph//2),t,font=pf,fill=(58,46,40,255),anchor='mm')
    im=im.resize((pw//S,ph//S),Image.LANCZOS); fn=f'{CD}/price{j}.png'; save_png(im,fn)
    PICS.append((fn,(OW-im.width)//2,int((SUBY_UP if a>=UP else 1300)*K)-im.height//2,a,b))
# заголовок на светлой стене: мягкое затемнение верха кадра на время заголовка (не тень у букв)
gh=int(900*K); g=Image.new('RGBA',(1,gh)); 
for yy in range(gh):
    f=yy/gh; a=0.42*(1-f)**1.3
    g.putpixel((0,yy),(40,30,25,int(255*a)))
g=g.resize((OW,gh)); fn=f'{CD}/topgrad.png'; save_png(g,fn); PICS.insert(0,(fn,0,0,0,WA)); PICS.insert(1,(fn,0,0,WB,END+1))  # v6: на белой рамке без затемнения
# v3: вырезанные снежинки рядом с заголовком (PNG от Ульяны), статично, пока висит заголовок
SNOW=[(172,312,180,-12),(768,446,190,14),(898,322,110,30)]  # v7: каждая снежинка чуть заходит лучами на текст; центр x, центр y, размер, поворот
sn=Image.open('img/snow.png')
for j,(cx,cy,sz,rot) in enumerate(SNOW):
    im=sn.rotate(rot,resample=Image.BICUBIC,expand=True); r=sz*K/max(im.size); im=im.resize((round(im.width*r),round(im.height*r)),Image.LANCZOS)
    fn=f'{CD}/snow{j}.png'; save_png(im,fn); PICS.append((fn,int(cx*K)-im.width//2,int(cy*K)-im.height//2,0,HOOK_END))
json.dump({'prices':[p[0] for p in PRICES],'end':END},open('cues.json','w'))
# плавные наезды только на разговорных планах (примерки шуб и кофт — без зума, чтобы вещь была видна целиком)
SEG=[(0,CUTS[1],1.0,1.12),               # v4: первый план — наезд активнее
     (CUTS[2],CUTS[3],1.0,1.05),
     (CUTS[5],CUTS[6],1.12,1.12),          # v4: «Какие же они приятные на ощупь, я не могу» — приближение
     (CUTS[6],CUTS[7],1.0,1.05),(CUTS[7],CUTS[8],1.0,1.04),
     (30.10,31.95,1.12,1.12),              # v2: «Просто считайте даром»
     (CUTS[10],END+1,1.0,1.06)]
# v2: обработка «натурально и чуть теплее» (как влог v14), без зерна/свечения — зерно «кипело» на статичных планах
GR="colortemperature=temperature=5600:mix=0.35:pl=1,curves=master='0/0.01 0.25/0.245 0.5/0.5 0.75/0.755 1/0.985',eq=saturation=1.03"
if __name__=='__main__' and len(sys.argv)>1:
    out=sys.argv[1]; vargs=sys.argv[2].split('|')
    cmd=['ffmpeg','-nostdin','-v','error','-y','-i',f'mix_{SP}.wav','-i','source.mov']
    for p in PICS: cmd+=['-loop','1','-framerate',str(FPS*SP),'-i',p[0]]
    W2,H2=OW,OH
    FR=FPS*SP; Z=zoom_expr(SEG).replace('it',f'(in/{FR})')
    X0=f"(W/2-W/2/({Z}))"; Y0=f"(H*0.40-H*0.40/({Z}))"; X1=f"(W/2+W/2/({Z}))"; Y2=f"(H*0.40+H*0.60/({Z}))"
    # v6: пятно на бежевой кофте (план 8.03–13.33): по ключевым точкам трекинга закрываем его соседним участком вязки (на 52 px ниже, рубчики совпадают), мягкая маска
    KEYS=json.load(open('spot/keys.json')); PW,PH,DY=56,80,-62
    def lin(i):
        parts=[]
        for sg in KEYS:
            for (a,*p),(b,*q) in zip(sg,sg[1:]): parts.append(f"between(t,{a:.4f},{b:.4f})*({p[i]:.1f}+{q[i]-p[i]:.2f}*(t-{a:.4f})/{b-a:.4f})")
        return '+'.join(parts)
    EN='('+'+'.join(f"between(t,{sg[0][0]:.4f},{sg[-1][0]:.4f})" for sg in KEYS)+')*not(between(t,12.900,12.945))'  # v7: здесь рука проходит прямо по пятну
    XE,YE=lin(0),lin(1)
    mk=Image.new('L',(PW,PH),0); ImageDraw.Draw(mk).ellipse((8,8,PW-9,PH-9),fill=255); mk=mk.filter(ImageFilter.GaussianBlur(6)); mk.save('spot/mask.png')
    cmd+=['-loop','1','-i','spot/mask.png']; MI=len(PICS)+2
    fc=[f"[1:v]trim=end={END},setpts=PTS-STARTPTS,format=gbrp,split[sp0][sp1]",
        f"[sp1]crop={PW}:{PH}:x='max(0,{XE}-{PW//2})':y='max(0,{YE}-{PH//2}+{DY})',format=gbrap[pt0]",
        f"[{MI}:v]format=gray,scale={PW}:{PH}[pm]",
        f"[pt0][pm]alphamerge[pt]",
        f"[sp0][pt]overlay=x='{XE}-{PW//2}':y='{YE}-{PH//2}':eval=frame:format=gbrp:enable='{EN}',format=yuv420p10le,scale={W2}:{H2}:flags=lanczos,{GR},format=yuv420p,split[s0][s1]",
        f"[s1]scale=iw*{SC}:ih*{SC}:flags=lanczos,pad={W2}:{H2}:(ow-iw)/2:(oh-ih)/2:color=#FAF8F5[wz]",
        f"[s0][wz]overlay=0:0:enable='between(t,{WA},{WB})'[sw]",
        f"[sw]fps={FR},format=yuv444p,perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y2}':x3='{X1}':y3='{Y2}':interpolation=cubic:eval=frame,format=yuv420p,setsar=1[b0]"]
    for j,(fn,x,y,t0,t1) in enumerate(PICS):
        fc.append(f"[b{j}][{j+2}:v]overlay={x}:{y}:enable='between(t,{t0:.4f},{t1-0.001:.4f})':eof_action=pass[b{j+1}]")
    fc.append(f"[b{len(PICS)}]ass=subs.ass:fontsdir={FD},setpts=PTS/{SP},fps={FPS}[v]")
    cmd+=['-filter_complex',';'.join(fc),'-map','[v]','-map','0:a',*vargs,'-shortest',out]
    subprocess.run(cmd,check=True)
