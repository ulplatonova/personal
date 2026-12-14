# Звук: голос (обработка как во влоге) + Sunshine тихо + Apple Pay на ценах
import json,subprocess,sys
from build import SP,END
C=json.load(open('cues.json'))
OUT=sys.argv[1] if len(sys.argv)>1 else f'mix_{SP}.wav'
import os
MUS=os.environ.get('MUS','../music/manh/manh.wav'); MOFF=float(os.environ.get('MOFF','0'))  # v3: «I Run» не понравился, ждём «Last Christmas»; пусто = без музыки
CHAIN='aresample=48000,highpass=f=80,equalizer=f=220:t=q:w=1:g=-3,equalizer=f=500:t=q:w=1.2:g=-1.5,equalizer=f=2400:t=q:w=1:g=3,equalizer=f=4500:t=q:w=0.9:g=9,highshelf=f=7000:g=3,aexciter=amount=1.5:drive=5:freq=3500:ceil=14000:blend=0,deesser=i=0.5:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2.5:attack=5:release=150:makeup=2,loudnorm=I=-10.5:TP=-1.5:LRA=7'  # v4: голос из demucs, тембр подогнан по спектру под «Чехол»
dur=END/SP
# v7: выравнивание голоса по планам (замер LUFS по каждому плану, цель ≈ −11,5): коричневая кофта была тише на 1,5 дБ
GAINS=[(8.0345,13.3333,1.0),(20.1279,24.2617,1.6),(24.2617,26.7979,0.5),(26.7979,34.8873,0.8)]
LEV=','.join(f"volume={g}dB:enable='between(t,{a},{b})'" for a,b,g in GAINS)
ins=['-i','sep/htdemucs/full/vocals.wav']+(['-ss',str(MOFF),'-i',MUS] if MUS else ['-f','lavfi','-t','1','-i','anullsrc=r=48000:cl=stereo']); fc=[]
fc.append(f"[0:a]atrim=0:{END},asetpts=PTS-STARTPTS,apad=pad_dur=2,{CHAIN},{LEV},atrim=0:{END},atempo={SP},apad=whole_dur={dur},afade=t=out:st={dur-0.03}:d=0.03,aformat=channel_layouts=stereo[v]")
fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,volume=-19dB,atrim=0:{dur},afade=t=in:d=0.4,afade=t=out:st={dur-2.0}:d=2.0[m]" if MUS else "[1:a]aformat=channel_layouts=stereo,volume=0[m]")
k=2; mixin=['[v]','[m]']
for t in C['prices']:
    ins+=['-i','applepay.mp3']; ms=int(t/SP*1000); fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-8dB,adelay={ms}|{ms}[x{k}]"); mixin.append(f'[x{k}]'); k+=1
fc.append(''.join(mixin)+f"amix=inputs={len(mixin)}:normalize=0:duration=first,aresample=192000,alimiter=limit=0.84:level=0,aresample=48000[o]")
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le',OUT],check=True)
