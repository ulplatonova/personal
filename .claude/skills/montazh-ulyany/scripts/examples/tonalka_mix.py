# звук: голос (как в «Кистях») + «Инст гламур» тихо под голосом (≈ −19 дБ), без ускорения
import subprocess
from build import END,SRC
VOICE="aresample=48000,highpass=f=70,acompressor=threshold=-30dB:ratio=2.5:attack=8:release=180,volume=16dB,alimiter=limit=0.89:attack=5:release=60:level=0"
MUS='../music/kisti/glamour_loop.wav'
fc=[f"[0:a]atrim=0:{END},{VOICE},asetpts=N/SR/TB,apad,atrim=0:{END}[vo]",
    f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,volume=-19dB,atrim=0:{END},afade=t=out:st={END-1.0}:d=1.0[mu]",
    "[vo][mu]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=0[a]"]
subprocess.run(['ffmpeg','-v','error','-y','-i',SRC,'-i',MUS,'-filter_complex',';'.join(fc),'-map','[a]','-ar','48000','mix.wav'],check=True)
