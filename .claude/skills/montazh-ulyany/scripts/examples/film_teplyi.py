# «Подарки НГ 2» v4: оригинальный цвет/свет + лёгкая «плёнка» на весь ролик:
# чуть приподнятые чёрные и мягкие света, тёплый коричневатый тон (красный вверх, синий вниз, зелёный не трогаем — без желтизны),
# лёгкое снижение насыщенности, мелкое зерно
import subprocess,sys
IN,OUT=sys.argv[1],sys.argv[2]
vf=("format=gbrp,"
    "curves=master='0/0.035 0.25/0.245 0.5/0.5 0.75/0.745 1/0.955',"
    "colorbalance=rs=0.035:gs=0.0:bs=-0.03:rm=0.03:gm=-0.005:bm=-0.03:rh=0.01:bh=-0.02,"
    "eq=saturation=0.94,"
    "format=yuv420p,noise=c0s=6:c0f=t+u:c1s=0:c2s=0")
subprocess.run(['ffmpeg','-v','error','-y','-i',IN,'-i','dl/src.mov','-map','0:v','-map','1:a','-vf',vf,
  '-c:v','libx264','-crf','16','-preset','medium','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',OUT],check=True)
