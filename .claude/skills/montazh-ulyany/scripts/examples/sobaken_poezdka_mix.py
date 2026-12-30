# звук: голос (как в «Кистях»/«Тоналке»); музыка — по выбору Ульяны (MUS=…), иначе без музыки
import subprocess,os
from build import END,SRC
VOICE="aresample=48000,highpass=f=70,acompressor=threshold=-30dB:ratio=2.5:attack=8:release=180,volume=18.5dB,alimiter=limit=0.89:attack=5:release=60:level=0"
MUS=os.environ.get('MUS')
ins=['-i',SRC]; fc=[f"[0:a]atrim=0:{END},{VOICE},asetpts=N/SR/TB,apad,atrim=0:{END}[vo]"]
if MUS:
    ins+=['-i',MUS]; fc.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,volume=-19dB,atrim=0:{END},afade=t=out:st={END-1.2}:d=1.2[mu]")
    fc.append("[vo][mu]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.8:level=0[a]")
else: fc.append("[vo]alimiter=limit=0.8:level=0[a]")
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fc),'-map','[a]','-ar','48000','mix.wav'],check=True)
