# «Ботинки wysh», звук: голос части A (demucs + цепочка «Распаковки виш» v6, темп по планам) + «Swimming» (Flawed Mangoes).
# Музыка сдвинута так, чтобы сильная доля пришлась ровно на начало финальной нарезки; в нарезке музыка поднимается
# (голоса нет), на появление каждой картинки коллажа — сухой тик.
import subprocess,sys,os
sys.argv=['x']
from build_a import CUTS,SPS,END,DUR
DA=DUR; BEAT=0.7314; B0=0.3947
CLIPS_BEATS=9; FIN=4
DB=(CLIPS_BEATS+FIN)*BEAT; TOT=DA+DB
k=next(k for k in range(100) if B0+k*BEAT>=DA); MOFF=B0+k*BEAT-DA
MUS='../music/dl/mangoes.wav'; TICK='/home/user/personal/.claude/skills/vstavki-so-zvukami/sfx/tick.wav'
CHAIN='aresample=48000,highpass=f=80,agate=threshold=0.003:ratio=3:attack=5:release=150:range=0.12,equalizer=f=220:t=q:w=1:g=-3,equalizer=f=500:t=q:w=1.2:g=-1.5,equalizer=f=2400:t=q:w=1:g=2,equalizer=f=4500:t=q:w=0.9:g=4.5,highshelf=f=7000:g=1.5,aexciter=amount=1:drive=4:freq=3500:ceil=12000:blend=0,deesser=i=0.8:m=0.6:f=0.5,acompressor=threshold=-24dB:ratio=2.5:attack=5:release=150:makeup=2,loudnorm=I=-11:TP=-1.5:LRA=7'
subprocess.run(['ffmpeg','-v','error','-y','-i','sep/htdemucs/src/vocals.wav','-af',f"atrim=0:{END+1},asetpts=PTS-STARTPTS,apad=pad_dur=2,{CHAIN},aresample=48000,atrim=0:{END}",'-c:a','pcm_s24le','voice_proc.wav'],check=True)
n=len(CUTS)-1
fc=[f"[0:a]asplit={n}"+''.join(f'[s{i}]' for i in range(n))]
for i in range(n): fc.append(f"[s{i}]atrim={CUTS[i]}:{CUTS[i+1]},asetpts=PTS-STARTPTS,atempo={SPS[i]}[t{i}]")
fc.append(''.join(f'[t{i}]' for i in range(n))+f"concat=n={n}:v=0:a=1,afade=t=out:st={DA-0.04}:d=0.04,apad=whole_dur={TOT},atrim=0:{TOT},aformat=channel_layouts=stereo[v]")
# музыка: −19 дБ под голосом, в нарезке +6 дБ (подъём 0,25 с до склейки), затухание в конце
fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,volume=-19dB,volume='if(lt(t,{DA-0.25}),1,if(lt(t,{DA}),pow(10,6/20*(t-{DA-0.25})/0.25),pow(10,6/20)))':eval=frame,atrim=0:{TOT},afade=t=in:d=0.02,afade=t=out:st={TOT-1.6}:d=1.6[m]")
ins=['-i','voice_proc.wav','-ss',str(MOFF),'-i',MUS]; mix=['[v]','[m]']
for j,t in enumerate([DA+CLIPS_BEATS*BEAT+x*BEAT for x in (0,0.5,1.0)]):
    ms=int(t*1000); ins+=['-i',TICK]; fc.append(f"[{j+2}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-24dB,adelay={ms}|{ms}[k{j}]"); mix.append(f'[k{j}]')
fc.append(''.join(mix)+f"amix=inputs={len(mix)}:normalize=0:duration=first,aresample=192000,alimiter=limit=0.84:level=0,aresample=48000[o]")
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le','mix.wav'],check=True)
print('A',round(DA,3),'B',round(DB,3),'MOFF',round(MOFF,3))
