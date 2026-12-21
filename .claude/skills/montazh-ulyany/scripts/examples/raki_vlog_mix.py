# Звук «Раки влог»: оригинальный звук (голос + хруст) через одобренную цепочку «Распаковки», ×1,1; тик на скрин; «67» на махании крабами
import json,subprocess
from build import SP,END
C=json.load(open('cues.json')); G0,G1=C['gap']; dur=(END-(G1-G0))/SP
sh=lambda t: t-(G1-G0) if t>=G1 else t   # время после вырезанной паузы
TICK='/home/user/personal/.claude/skills/vstavki-so-zvukami/sfx/tick.wav'
CHAIN='aresample=48000,highpass=f=80,equalizer=f=220:t=q:w=1:g=-3,equalizer=f=500:t=q:w=1.2:g=-1.5,equalizer=f=2400:t=q:w=1:g=3,equalizer=f=4500:t=q:w=0.9:g=9,highshelf=f=7000:g=3,aexciter=amount=1.5:drive=5:freq=3500:ceil=14000:blend=0,deesser=i=0.5:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2.5:attack=5:release=150:makeup=2,loudnorm=I=-11:TP=-1.5:LRA=7'
MUS='../chehol1/mus/sep/htdemucs/sunshine/no_vocals.wav'; MOFF=1.35   # v4: лёгкая фоновая Sunshine (минус)
ins=['-i','source.mov','-i','dl/s67.mp4','-ss',str(MOFF),'-i',MUS]+sum([['-i',TICK] for _ in C['ticks']],[])
a67,b67=C['s67']; t67=int(sh(a67)/SP*1000); L67=(b67-a67)/SP; 
# v7: глушим невнятные голоса на фоне
MUTE=[(38.85,40.5),(56.1,56.85),(59.75,60.5)]
def _g(a,b,r=0.06): return f"clip(min((t-{a-r})/{r},({b+r}-t)/{r}),0,1)"
DUCK="volume='1-0.97*("+'+'.join(_g(a,b) for a,b in MUTE)+")':eval=frame"
fc=[f"[0:a]atrim=0:{END},{DUCK},aselect='not(between(t,{G0},{G1}))',asetpts=N/SR/TB,apad=pad_dur=2,{CHAIN},volume=2.6dB,atrim=0:{END-(G1-G0)},atempo={SP},apad=whole_dur={dur},afade=t=out:st={dur-0.05}:d=0.05,aformat=channel_layouts=stereo[v]",
    f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,volume=-90dB,atrim=0:{L67:.4f},afade=t=out:st={L67-0.012:.4f}:d=0.012,adelay={t67}|{t67}[s]",
    f"[2:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,volume=-23dB,atrim=0:{dur},afade=t=in:d=0.02,afade=t=out:st={dur-2.0}:d=2.0[d]",
    *[f"[{3+j}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-24dB,adelay={int(sh(t)/SP*1000)}|{int(sh(t)/SP*1000)}[t{j}]" for j,t in enumerate(C['ticks'])],
    "[v][s][d]"+''.join(f'[t{j}]' for j in range(len(C['ticks'])))+f"amix=inputs={3+len(C['ticks'])}:normalize=0:duration=first,aresample=192000,alimiter=limit=0.84:level=0,aresample=48000[o]"]
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le',f'mix_{SP}.wav'],check=True)
