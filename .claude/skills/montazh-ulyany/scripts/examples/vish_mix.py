# Звук «Распаковка виш»: голос из demucs + цепочка «Распаковки» (одобрена), музыка «Swimming» (v5)
# (по умолчанию «Baby» как в «Юколе»: со словами, тише мелодии на 7 дБ, −25 дБ; звонок в начале трека отрезан)
import subprocess,sys,os
from build import SP,END,CUTS,SPS,DUR
OUT=sys.argv[1] if len(sys.argv)>1 else f'mix_{SP}.wav'
MUS=os.environ.get('MUS','../music/dl/mangoes.wav'); MOFF=float(os.environ.get('MOFF','0'))  # v5: «Swimming» (Flawed Mangoes), I Run не понравился
CHAIN='aresample=48000,highpass=f=80,agate=threshold=0.003:ratio=3:attack=5:release=150:range=0.12,equalizer=f=220:t=q:w=1:g=-3,equalizer=f=500:t=q:w=1.2:g=-1.5,equalizer=f=2400:t=q:w=1:g=2,equalizer=f=4500:t=q:w=0.9:g=4.5,highshelf=f=7000:g=1.5,aexciter=amount=1:drive=4:freq=3500:ceil=12000:blend=0,deesser=i=0.8:m=0.6:f=0.5,acompressor=threshold=-24dB:ratio=2.5:attack=5:release=150:makeup=2,loudnorm=I=-11:TP=-1.5:LRA=7'  # v6: мягче верха, сильнее де-эссер, лёгкий гейт в паузах (было резковато на «с/ш»)
dur=DUR
n=len(CUTS)-1
# v4: голос сначала обрабатываем в отдельный файл — в одном графе loudnorm+asplit съедали конец («poison drop» обрывался)
subprocess.run(['ffmpeg','-v','error','-y','-i','sep/htdemucs/full/vocals.wav','-af',f"atrim=0:{END},asetpts=PTS-STARTPTS,apad=pad_dur=2,{CHAIN},aresample=48000,atrim=0:{END}",'-c:a','pcm_s24le','voice_proc.wav'],check=True)
fc=[f"[0:a]asplit={n}"+''.join(f'[s{i}]' for i in range(n))]
for i in range(n):  # v2: свой темп у каждого плана (как у видео)
    fc.append(f"[s{i}]atrim={CUTS[i]}:{CUTS[i+1]},asetpts=PTS-STARTPTS,atempo={SPS[i]}[t{i}]")
fc.append(''.join(f'[t{i}]' for i in range(n))+f"concat=n={n}:v=0:a=1,apad=whole_dur={dur},atrim=0:{dur},afade=t=out:st={dur-0.03}:d=0.03,aformat=channel_layouts=stereo[v]")
fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,volume=-20.5dB,atrim=0:{dur},afade=t=in:d=0.02,afade=t=out:st={dur-2.0}:d=2.0[m]")
fc.append("[v][m]amix=inputs=2:normalize=0:duration=first,aresample=192000,alimiter=limit=0.84:level=0,aresample=48000[o]")
subprocess.run(['ffmpeg','-v','error','-y','-i','voice_proc.wav','-ss',str(MOFF),'-i',MUS,'-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le',OUT],check=True)
