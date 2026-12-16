# Звук «Кудряшки»: голос из demucs + EQ под эталон «Чехол» (цепочка из «Распаковки»), выравнивание по планам,
# Sunshine (минус) тихо на фоне, сухой тик на каждый вылетающий комментарий
import json,subprocess,sys,os
from build import SP,END
C=json.load(open('cues.json'))
OUT=sys.argv[1] if len(sys.argv)>1 else f'mix_{SP}.wav'
MUS=os.environ.get('MUS','../chehol1/mus/sep/htdemucs/sunshine/no_vocals.wav'); MOFF=float(os.environ.get('MOFF','1.35'))  # v5: в треке 1,35 с тишины — музыка с первого кадра
TICK='/home/user/personal/.claude/skills/vstavki-so-zvukami/sfx/tick.wav'
CHAIN='aresample=48000,highpass=f=80,equalizer=f=220:t=q:w=1:g=-3,equalizer=f=500:t=q:w=1.2:g=-1.5,equalizer=f=2400:t=q:w=1:g=3,equalizer=f=4500:t=q:w=0.9:g=9,highshelf=f=7000:g=3,aexciter=amount=1.5:drive=5:freq=3500:ceil=14000:blend=0,deesser=i=0.5:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2.5:attack=5:release=150:makeup=2,loudnorm=I=-11:TP=-1.5:LRA=7'  # вернули голос первого финала (Ульяна 16.12): варианты «чище» и «проф. микрофон» отклонены
GAINS=json.load(open('gains.json')) if os.path.exists('gains.json') else []
LEV=(','+','.join(f"volume={g:.2f}dB:enable='between(t,{a},{b})'" for a,b,g in GAINS)) if GAINS else ''
dur=END/SP
ins=['-i','sep/htdemucs/full/vocals.wav','-ss',str(MOFF),'-i',MUS]; fc=[]
fc.append(f"[0:a]atrim=0:{END},asetpts=PTS-STARTPTS,apad=pad_dur=2,{CHAIN}{LEV},atrim=0:{END},atempo={SP},apad=whole_dur={dur},afade=t=out:st={dur-0.03}:d=0.03,aformat=channel_layouts=stereo[v]")
fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,volume=-23dB,atrim=0:{dur},afade=t=in:d=0.02,afade=t=out:st={dur-2.0}:d=2.0[m]")
k=2; mixin=['[v]','[m]']
for t in C['comments']:
    ins+=['-i',TICK]; ms=int(t/SP*1000); fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-26dB,adelay={ms}|{ms}[x{k}]"); mixin.append(f'[x{k}]'); k+=1
fc.append(''.join(mixin)+f"amix=inputs={len(mixin)}:normalize=0:duration=first,aresample=192000,alimiter=limit=0.84:level=0,aresample=48000[o]")
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le',OUT],check=True)
