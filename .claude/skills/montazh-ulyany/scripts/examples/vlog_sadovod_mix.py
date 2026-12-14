# Звук влога: чистый голос (demucs) + немного атмосферы рынка + очень тихо Sunshine (инструментал) + Apple Pay на ценах + тик на плашках
import json,subprocess,sys
from build import KEEP,SP,END
C=json.load(open('cues.json'))
OUT=sys.argv[1] if len(sys.argv)>1 else f'mix_{SP}.wav'
V='sep/htdemucs/full/vocals.wav'; A='sep/htdemucs/full/no_vocals.wav'
import os
MUS=os.environ.get('MUS','../chehol1/mus/sep/htdemucs/sunshine/no_vocals.wav'); MOFF=float(os.environ.get('MOFF','0'))  # v13: варианты музыки
tick='/home/user/personal/.claude/skills/vstavki-so-zvukami/sfx/tick.wav'
CHAIN='aresample=48000,highpass=f=75,equalizer=f=250:t=q:w=1.2:g=-2.5,equalizer=f=3500:t=q:w=1.4:g=2.5,highshelf=f=9000:g=2,deesser=i=0.4:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2.5:attack=5:release=150:makeup=2,loudnorm=I=-10.5:TP=-1.5:LRA=7'
ins=['-i',V,'-i',A,'-ss',str(MOFF),'-i',MUS]; fc=[]
fc.append(f"[0:a]asplit={len(KEEP)}"+''.join(f'[v_{i}]' for i in range(len(KEEP))))
fc.append(f"[1:a]asplit={len(KEEP)}"+''.join(f'[a_{i}]' for i in range(len(KEEP))))
for src,tag in (('v_','vc'),('a_','ac')):
    parts=[]
    for i,(a,b) in enumerate(KEEP):
        fc.append(f"[{src}{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b-a-0.008}:d=0.008[{tag}{i}]"); parts.append(f'[{tag}{i}]')
    fc.append(''.join(parts)+f"concat=n={len(KEEP)}:v=0:a=1[{tag}]")
fc.append(f"[vc]apad=pad_dur=4,{CHAIN},atrim=0:{END},atempo={SP},volume=4.5dB:enable='between(t,{9.75/SP:.3f},{13.5/SP:.3f})',aformat=channel_layouts=stereo[v]")
fc.append(f"[ac]aresample=48000,highpass=f=120,loudnorm=I=-32:linear=true,atempo={SP},aformat=channel_layouts=stereo[amb]")
dur=END/SP
fc.append(f"[2:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,volume=-19dB,atrim=0:{dur},afade=t=in:d=0.4,afade=t=out:st={dur-2.5}:d=2.5[m]")
k=3; mixin=['[v]','[amb]','[m]']
for t in C['prices']:
    ins+=['-i','applepay.mp3']; ms=int(t/SP*1000); fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-8dB,adelay={ms}|{ms}[x{k}]"); mixin.append(f'[x{k}]'); k+=1
for t in C['badges']+C['pics']:
    ins+=['-i',tick]; ms=int(t/SP*1000); fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-26dB,adelay={ms}|{ms}[x{k}]"); mixin.append(f'[x{k}]'); k+=1
fc.append(''.join(mixin)+f"amix=inputs={len(mixin)}:normalize=0:duration=first,aresample=192000,alimiter=limit=0.84:level=0,aresample=48000[o]")
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le',OUT],check=True)
