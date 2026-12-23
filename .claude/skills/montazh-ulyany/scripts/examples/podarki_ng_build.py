# «Подарки НГ»: выравнивание яркости планов, гирлянды без мерцания (deflicker.py), надпись Inter по центру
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
Style: T,InterUGC,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,-2,0,1,0,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:12.00,T,,0,0,0,,{{\\pos(542,963)\\c&H000000&\\1a&HB0&\\blur6}}отдельный вид кайфа
Dialogue: 1,0:00:00.00,0:00:12.00,T,,0,0,0,,{{\\pos(540,960)}}отдельный вид кайфа
""")
v=(f"[0:v]format=yuv420p,"
   f"eq=gamma={GA}:enable='lt(t,{B1})',"
   f"eq=gamma={GB}:saturation=1.03:enable='between(t,{B1},{B2})',colorbalance=rm=0.04:bm=-0.04:enable='between(t,{B1},{B2})',"
   f"eq=gamma={GC}:enable='gte(t,{B2})',"
   f"subtitles=subs.ass:fontsdir={FD},format=yuv420p[v]")
out=sys.argv[1]
subprocess.run(['ffmpeg','-v','error','-y','-i','dfl.mp4','-i','dl/src.mov','-filter_complex',v+";[1:a]volume=3.5dB,alimiter=limit=0.84:level=0[a]",
  '-map','[v]','-map','[a]','-c:v','libx264','-crf','17','-preset','medium','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',out],check=True)
