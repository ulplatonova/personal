# «Раки десерт» (22.12.2026): 0–5,625 — тёмное фото (не трогаем), дальше нарезка с едой — притушить экспозицию и светлые, мягко, без контраста. Звук до −11,5 LUFS.
import subprocess,sys
CUT=5.625
CRV="curves=master='0/0 0.25/0.215 0.5/0.435 0.75/0.665 0.9/0.795 1/0.885'"   # минус ~0,4 ступени в середине, светлые прижаты сильнее, чёрные на месте
VF=f"{CRV}:enable='gte(t,{CUT})',eq=saturation=1.04:enable='gte(t,{CUT})'"
GAIN=float(sys.argv[2]) if len(sys.argv)>2 else 3.6
AF=f"aresample=192000,volume={GAIN}dB,alimiter=limit=0.84:level=0,aresample=48000"
subprocess.run(['ffmpeg','-v','error','-y','-i','dl/desert.mov','-vf',VF,'-af',AF,'-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p',
  '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',sys.argv[1]],check=True)
