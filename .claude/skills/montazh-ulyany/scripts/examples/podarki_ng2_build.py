# «Подарки НГ 2» (тот же подход, что «Подарки НГ» v2; без надписи): выравнивание яркости планов, гирлянды без мерцания (deflicker.py), надпись Inter по центру
import subprocess,sys
FD='/home/user/personal/.claude/skills/montazh-ulyany/fonts'
B1,B2=8.655,9.745   # склейки
GA,GB,GC=0.86,1.18,1.28
open('subs.ass','w').write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: T,InterUGC,58,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,-2,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:12.00,T,,0,0,0,,{{\\pos(541,342)\\c&H000000&\\1a&HB0&\\blur6}}отдельный вид кайфа
Dialogue: 1,0:00:00.00,0:00:12.00,T,,0,0,0,,{{\\pos(540,340)}}отдельный вид кайфа
""")
# v2: первый план — эталон (не трогаем). Второй и третий подгоняем к нему кривыми по перцентилям яркости
# (тени остаются глубокими), шумодав до подъёма, лёгкая резкость, цвет второго плана теплее — как у первого.
CB="0.000/0.000 0.031/0.024 0.094/0.086 0.341/0.408 0.616/0.675 0.753/0.788 1.000/1.000"   # v2: меньше подъём, тени глубже исходника
CC="0.000/0.000 0.024/0.016 0.043/0.035 0.243/0.314 0.643/0.682 0.773/0.796 1.000/1.000"   # v2: меньше подъём, тени глубже исходника
v=(f"[0:v]split=3[a0][b0][c0];"
   f"[a0]trim=0:{B1},setpts=PTS-STARTPTS[a];"
   f"[b0]trim={B1}:{B2},setpts=PTS-STARTPTS,hqdn3d=2.5:2:3:2.5,curves=master='{CB}',colorbalance=rs=0.05:bs=-0.05:rm=0.04:bm=-0.04,eq=saturation=1.2,cas=0.45[b];"
   f"[c0]trim={B2},setpts=PTS-STARTPTS,hqdn3d=2:1.5:2.5:2,curves=master='{CC}',eq=saturation=1.16,colorbalance=rs=0.02:bs=-0.03,cas=0.6[c];"
   f"[a][b][c]concat=n=3:v=1:a=0,format=yuv420p[v]")
out=sys.argv[1]
subprocess.run(['ffmpeg','-v','error','-y','-i','dfl.mp4','-i','dl/src.mov','-filter_complex',v+";[1:a]volume=3.5dB,alimiter=limit=0.84:level=0[a]",
  '-map','[v]','-map','[a]','-c:v','libx264','-crf','17','-preset','medium','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',out],check=True)
