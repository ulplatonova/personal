# Концерт (12.12.2026): «дорогая» цветокоррекция без стиля блога — ниже насыщенность, зелёный приглушён сильнее, глубокий чёрный, мягкие света, лёгкое свечение;
# надпись первых строчек Inter, сверху, полупрозрачно, минимальный межстрочный, строки проявляются под пение
import os,sys,subprocess
K=float(os.environ.get('K','1')); OW,OH=int(1080*K),int(1920*K)
FD='/home/user/personal/.claude/skills/stilnye-subtitry/fonts'
GR=open('grade.txt').read().strip()
LINES=[('они хотят',0.03),('чтобы сдался,',0.78),('все они хотели',2.62),('чтоб сорвался',3.58)]  # финал 2: «чтоб», запятая только после 2-й строки  # v2: по огибающей голоса без музыки (demucs), за 2 кадра до звука
OUT_T=4.95  # следующая строчка начинается на 5,52
X,Y0,STEP,FS=540,260,38,56  # v4: ещё меньше, межстрочный плотнее
def ts(t): return f"0:00:{t:05.2f}"
hdr=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: L,InterUGCMedium,{FS},&H48FFFFFF,&H48FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,-1,0,1,0,0,8,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
# финал = v4: статично с первого кадра, гаснет после «чтобы сорвался»
ev=[f"Dialogue: 1,{ts(0)},{ts(OUT_T+0.6)},L,,0,0,0,,{{\\pos({X},{Y0+i*STEP})\\fad(0,500)\\blur0.6}}{txt}" for i,(txt,t) in enumerate(LINES)]
open('subs.ass','w').write(hdr+'\n'.join(ev)+'\n')
if len(sys.argv)>1:
    out=sys.argv[1]; vargs=sys.argv[2].split('|')
    fc=f"[0:v]fps=60,scale={OW}:{OH}:flags=lanczos,{GR},ass=subs.ass:fontsdir={FD}[v]"
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i','source.mov','-filter_complex',fc,'-map','[v]','-map','0:a',*vargs,out],check=True)
