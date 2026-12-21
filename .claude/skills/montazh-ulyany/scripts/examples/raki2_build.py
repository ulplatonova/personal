# «Раки 2» (21.12.2026). Ульяна смонтировала сама под «Русскую»: склейка на КАЖДОЙ метке бита (~0,67 с), порядок — ведро → распаковка → еда.
# 1) grade: её монтаж как есть + цветокоррекция (белые чистые, интерьер без желтизны, еда сочнее).
# 2) mysli / rest: те же кадры в том же порядке, склейка на каждом 2-м ударе трека (0,80 / 0,82 с — ближе всего к её темпу 0,67).
import subprocess,sys,json
FD='/home/user/personal/.claude/skills/montazh-ulyany/fonts'
TXT={'grade':['мальчик: куплю ей шоколадку,','подниму настроение','мужчина:'],'mysli':['мальчик: не знаю,','чем её удивить','мужчина:'],'rest':['он: тебе что к чаю купить?','я:']}
FS=54; STEP=42; YC=350   # v4: над головой (не слишком высоко), +20 % к размеру, плотнее строки, минимальная тень
def ass(key,dur):
    L=TXT[key]; y0=YC-STEP*(len(L)-1)/2
    ev=''.join(f'Dialogue: 0,0:00:00.00,0:00:{dur:05.2f},T,,0,0,0,,{{\\an5\\pos(540,{y0+i*STEP:.0f})\\bord0\\shad1\\4c&H000000&\\4a&HB0&\\blur1}}{t}\n' for i,t in enumerate(L))
    open(f'txt_{key}.ass','w').write(f'''[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: T,InterUGC,{FS},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n'''+ev)
    return f"ass=txt_{key}.ass:fontsdir={FD}"

G=("colortemperature=temperature=6600:mix=0.12:pl=1,curves=master='0/0.006 0.25/0.236 0.5/0.478 0.75/0.725 0.9/0.865 1/0.95',eq=saturation=1.02")   # v5: экспозиция и света чуть ниже («засветлено»); v3: почти оригинал — чуть меньше желтизны, без контраста и лишней насыщенности
# (начало плана в её монтаже, начало в исходнике raki/src.mov) — найдено сопоставлением кадров
HER=[(0,0.03),(1.062,9.76),(1.740,10.44),(2.432,11.77),(3.135,15.43),(3.836,16.70),(4.498,18.53),(5.171,21.77),(5.841,23.17),
     (6.536,24.29),(7.222,26.97),(7.853,29.67),(8.523,31.33),(9.409,33.50),(10.058,34.48),(10.723,38.37),(11.381,43.67),(12.024,45.20),
     (12.756,46.60),(13.458,49.07),(14.101,92.73),(14.697,128.40),(15.448,134.97),(16.090,52.73),(16.745,54.80),(17.391,59.83),
     (18.031,64.80),(18.698,67.00),(19.369,70.33),(20.039,71.63)]
OK=[(0,6.67),(9.22,15.44),(15.44,16.71),(16.71,18.48),(18.48,19.43),(19.43,21.70),(21.70,24.27),(24.27,26.12),(26.12,27.90),(27.90,29.60),
    (29.60,38.33),(38.33,50.35),(50.35,69.89),(69.89,71.36),(71.36,77.06),(77.06,81.49),(81.49,133.0),(133.4,138.2)]
T={'russ':('src2.mov',1),'mysli':('../raki/m_mysli.wav',2),'rest':('../raki/m_rest.wav',2)}
import os
# v6 «уник»: Instagram считал варианты одинаковыми рилс. Свой первый кадр и своё кадрирование у каждого.
UNIQ=os.environ.get('UNIQ')=='1'
FIRST={}
# v9: сильнее перемешано, видео отличаются друг от друга. Русская — начинается с открывания крышки (план 4),
# По ресторанам — с кадра, где я ем с повёрнутой головой (72,45 с). Перчатки и ножницы (1–3) — в середину.
# Дробное число = доп. план из исходника с этого места. Внутри одного дубля порядок всегда прямой.
ORDER={'russ':[4,5,6,7,8,9,10,15,16,17,18,19,1,11,12,13,14,22,20,21,23,24,25,26,27,29,28,75.10],
       'rest':[72.45,23,24,25,26,27,9,10,1,2,3,4,5,6,7,8,11,12,13,14,20,21,22,15,16,17,18,19,28,29]}
CROP={'russ':(1.06,0.50),'rest':(1.10,0.46)}   # (зум, центр по высоте)
def crop(k):
    if not UNIQ or k not in CROP: return ''
    z,cy=CROP[k]; return f",crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})*{cy},scale=1080:1920:flags=lanczos"
FIN=os.environ.get('FINAL')=='1'; UP=',scale=2160:3840:flags=lanczos' if FIN else ''   # финал 4K: апскейл до текста, текст рисуется в 4K
X265=['-c:v','libx265','-preset','slow','-pix_fmt','yuv420p10le','-x265-params','aq-mode=1:psy-rd=4:psy-rdoq=15:deblock=-3,-3:no-sao=1','-b:v','16M','-maxrate','22M','-bufsize','32M','-tag:v','hvc1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
def enc(fast): return (X265 if FIN else ['-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p'] if fast else [])+['-r','60','-c:a','aac','-b:a','320k' if FIN else '256k','-ar','48000','-movflags','+faststart']
if sys.argv[1]=='grade':
    if UNIQ:   # первый план её монтажа (0–1,062) заменяем другим кадром той же длины
        fc=(f"[1:v]setpts=PTS-STARTPTS,fps=60,scale=1080:1920,trim=end_frame=64,setpts=PTS-STARTPTS+0/TB[h];[0:v]fps=60[b];[b][h]overlay=0:0:enable='lt(t,1.062)':eof_action=pass,"
            f"format=gbrp,{G},format=yuv420p{crop('grade')}{UP},{ass('grade',59)}[v];[0:a]aresample=48000,loudnorm=I=-11.5:TP=-1.5:LRA=9,aresample=192000,alimiter=limit=0.84:level=0,aresample=48000[a]")   # громкость как у остальных
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i','src2.mov','-ss',str(FIRST['grade']),'-t','1.3','-i','../raki/src.mov','-filter_complex',fc,'-map','[v]','-map','[a]',*enc(1),sys.argv[2]],check=True)
    else:
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i','src2.mov','-vf',f'format=gbrp,{G},format=yuv420p{UP},{ass("grade",59)}','-map','0:v','-map','0:a',*enc(1),sys.argv[2]],check=True)
else:
    # v2: сетка = равные отрезки строго по бочке («туц»): По ресторанам 0,822 с, Ты в моих мыслях 0,800 с.
    # Соседние планы из одного дубля не перекрываются (продолжаем с места, где закончился прошлый) — иначе движение повторялось и «мелькало».
    # Если плану не хватает длины до границы дубля — замедляем только его.
    mode=sys.argv[1]; mus,step=T[sys.argv[1]]
    KG=json.load(open('russ_kick.json')) if mode=='russ' else None
    NP=len(ORDER[mode]) if (UNIQ and mode in ORDER) else len(HER)
    M=[KG['phase']+k*KG['P'] for k in range(NP+1)] if mode=='russ' else json.load(open('../raki/kickgrid.json'))[mus.split('/')[-1]]   # v8: Русская — тоже равные отрезки строго по бочке (0,677 с), музыка с первого удара
    st=M[0]; FPS=60; fr=0; fc=[]; ins=[]; prev=None
    OR=ORDER.get(mode,list(range(len(HER)))) if UNIQ else list(range(len(HER)))
    NP=len(OR)
    for j in range(NP):
        f1=round((M[j+1]-st)*FPS); n=f1-fr; fr=f1; d=n/FPS; i=OR[j]
        R=json.load(open('her_src.json'))
        if isinstance(i,float): sa,se=i,i+1.2; i=-1
        else: sa,se=R[i]   # точные начало/конец её куска в исходнике (по кадрам)
        if i==0 and not (UNIQ and mode in ORDER): sa,se=0.0,2.2      # ведро: она замедляла, у нас обычная скорость
        if i==0 and UNIQ and mode in FIRST: sa,se=FIRST[mode],FIRST[mode]+1.2
        if i==18: se=47.10
        if i==1: se=10.34   # v3: без смаза руки в конце
        if i==2: se=11.15   # v3: без выпада ножницами в камеру (мелькал 2 кадра)
        sp=max(0.5,min(1.0,(se-0.02-sa)/d))   # не хватает до удара — замедляем только этот план
        ins+=['-ss',f'{sa}','-t',f'{d*sp+0.3}','-i','../raki/src.mov']
        fc.append(f"[{j}:v]setpts=(PTS-STARTPTS)/{sp:.4f},fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,format=gbrp,{G},format=yuv420p,setsar=1[c{j}]")
        print(i,sa,round(d,3),round(sp,3))
    m=NP; dur=fr/FPS
    fc.append(''.join(f'[c{i}]' for i in range(m))+f"concat=n={m}:v=1:a=0{crop(mode)}{UP},{ass('grade' if mode=='russ' else mode,59)}[v]")
    fc.append(f"[{m}:a]atrim={st}:{st+dur},asetpts=PTS-STARTPTS,aresample=48000,loudnorm=I=-11.5:TP=-1.5:LRA=11,"+("aresample=192000,alimiter=limit=0.84:level=0,aresample=48000," if mode=='russ' else '')+f"afade=t=in:d=0.01,afade=t=out:st={dur-0.8}:d=0.8[a]")
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*ins,'-i',mus,'-filter_complex',';'.join(fc),'-map','[v]','-map','[a]',*enc(1),'-t',f'{dur}',sys.argv[2]],check=True)
    print('dur',round(dur,3))
