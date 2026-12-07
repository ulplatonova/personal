"""Чистая вертикальная видео-вставка: стабилизация (vidstab) + приглушение тёмных пятен в нижней части кадра (плита и т.п.).
Использование: python3 prep_ins.py ИСХОДНИК НАЧАЛО_С ДЛИТЕЛЬНОСТЬ_С ВЫХОД.mp4 ГОРИЗОНТАЛЬНЫЙ(0/1)
Выход: 2160x3840, 60 к/с, без звука. Затем в монтаже вставлять с -ss 0.
Пятна: маска с плавным переходом от 60 % до 74 % высоты кадра; поправить под кадр (MASK_FROM/MASK_TO)."""
import subprocess,sys
W,H=2160,3840; FPS=60; MASK_FROM,MASK_TO=0.60,0.74
CLEAN=("split[o][m];[m]curves=all='0/0 0.20/0.01 0.36/0.28 1/1'[d];"
       f"[d]format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip((Y/H-{MASK_FROM})/{MASK_TO-MASK_FROM},0,1)'[dm];"
       "[o][dm]overlay=format=auto")
def run(src,ss,dur,out,landscape):
    pad=0.5; s0=max(0,ss-pad); d=dur+2*pad
    crop="crop=ih*9/16:ih:iw*0.52-ih*9/32:0," if landscape else ""  # 0.52 — центр кадра по предмету
    base=f"fps={FPS},{crop}scale={W}:{H},format=yuv420p"
    trf=out+'.trf'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s0),'-t',str(d),'-i',src,'-an','-vf',
                    f"{base},vidstabdetect=shakiness=6:accuracy=12:result={trf}",'-f','null','-'],check=True)
    vf=(f"{base},vidstabtransform=input={trf}:smoothing=30:zoom=4:optzoom=0:interpol=bicubic,{CLEAN},"
        f"trim=start={ss-s0}:duration={dur},setpts=PTS-STARTPTS,format=yuv420p")
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s0),'-t',str(d),'-i',src,'-filter_complex',vf,
                    '-an','-c:v','libx264','-preset','medium','-crf','12',out],check=True)
if __name__=='__main__':
    run(sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],sys.argv[5]=='1')
