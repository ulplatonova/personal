# «Раки» (21.12.2026): 3 нарезки ~14 с под 3 трека, склейки в бит, без подписей.
# Грейд «как снято + сочнее»: тепло, чуть контраста и насыщенности, мягкий vibrance. Лёгкий наезд 1.00→1.035 на каждом плане.
import subprocess,sys,os,math
K=float(os.environ.get('K','0.5')); OW,OH=int(1080*K)//2*2,int(1920*K)//2*2
G="colortemperature=temperature=6800:mix=0.35:pl=1,eq=saturation=0.96,vibrance=intensity=0.07,curves=master='0/0.015 0.25/0.26 0.5/0.51 1/0.985'"   # v2: мягче и холоднее (v1 был контрастный и жёлто-оранжевый)
V={
 'mysli':dict(mus='m_mysli.wav',start=0.209,beat=0.3947,clips=[   # (начало в исходнике, долей)
   (2.45,4),(10.35,2),(13.4,2),(15.45,3),(16.75,3),(18.5,2),(19.6,2),(23.0,3),(24.35,3),(26.2,2),(31.0,4),(99.0,2),(134.0,4)]),   # v2: по порядку — ведро, распаковка, еда
 'rest':dict(mus='m_rest.wav',start=0.348,beat=0.418,clips=[
   (0.3,4),(15.45,3),(16.75,4),(19.5,4),(24.35,4),(31.0,4),(102.0,4),(57.0,4),(135.0,3)]),
 'russ':dict(mus='m_russ.wav',start=2.810,beat=0.6734,clips=[
   (2.45,4),(15.5,1),(16.75,2),(18.5,1),(19.6,1),(22.85,2),(24.35,2),(26.2,1),(31.0,2),(38.4,1),(102.0,2),(134.0,3)]),
}
def build(name,out,vargs):
    v=V[name]; FPS=60; fr=0; parts=[]; acc=0
    for src,nb in v['clips']:
        acc+=nb; f1=round(acc*v['beat']*FPS); n=f1-fr; fr=f1; parts.append((src,n))
    dur=fr/FPS
    fc=[];ins=[]
    for i,(src,n) in enumerate(parts):
        ins+=['-ss',f'{src}','-t',f'{n/FPS+0.2}','-i','src.mov']
        Z=f"(1+0.035*in/{n})"
        X0=f"(W/2-W/2/{Z})";Y0=f"(H/2-H/2/{Z})";X1=f"(W/2+W/2/{Z})";Y1=f"(H/2+H/2/{Z})"
        fc.append(f"[{i}:v]fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,scale={OW}:{OH}:flags=lanczos,format=yuv444p,{G},perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y1}':x3='{X1}':y3='{Y1}':interpolation=cubic:eval=frame,format=yuv420p,setsar=1[c{i}]")
    m=len(parts)
    fc.append(''.join(f'[c{i}]' for i in range(m))+f"concat=n={m}:v=1:a=0[v]")
    fc.append(f"[{m}:a]atrim={v['start']}:{v['start']+dur},asetpts=PTS-STARTPTS,aresample=48000,loudnorm=I=-11.5:TP=-1.5:LRA=11,afade=t=in:d=0.02,afade=t=out:st={dur-0.8}:d=0.8[a]")
    cmd=['ffmpeg','-nostdin','-v','error','-y',*ins,'-i',v['mus'],'-filter_complex',';'.join(fc),'-map','[v]','-map','[a]',*vargs,'-t',f'{dur}',out]
    subprocess.run(cmd,check=True); print(name,round(dur,3),[p[0] for p in parts])
if __name__=='__main__':
    build(sys.argv[1],sys.argv[2],sys.argv[3].split('|'))
