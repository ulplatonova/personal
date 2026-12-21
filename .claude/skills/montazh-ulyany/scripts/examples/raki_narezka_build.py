# «Раки» (21.12.2026): 3 нарезки ~14,5 с под 3 трека, без подписей.
# v4: все планы ОДИНАКОВОЙ длины, склейка ровно на сильную долю (темп и фаза уточнены по всему треку: Ты в моих мыслях 150 уд/мин,
#     По ресторанам 145,7, Русская 89,4). Короткие по исходнику планы (крышка, краб, мясо в камеру) — лёгкий слоумо, чтобы влезли в долю.
# Грейд: белые чистые (снят тёплый налёт), интерьер без желтизны (жёлтые −), еда сочнее (красные +). Наезд 1.00→1.035 на каждом плане.
import subprocess,sys,os,json
K=float(os.environ.get('K','0.5')); OW,OH=int(1080*K)//2*2,int(1920*K)//2*2
G=("colorchannelmixer=rr=0.985:gg=1.0:bb=1.045,curves=master='0/0 0.25/0.26 0.5/0.53 0.75/0.775 1/0.99',"
   "huesaturation=colors=y:saturation=-0.45:strength=2,huesaturation=colors=r:saturation=0.25:strength=2,unsharp=5:5:0.3")
V={  # clips: (начало в исходнике, скорость)
 'mysli':dict(mus='m_mysli.wav',i0=3,nb=4,clips=[
   (2.45,1),(15.45,.77),(16.75,1),(22.95,.8),(24.35,1),(31.0,1),(69.95,.83),(47.4,1),(134.0,1)]),
 'rest':dict(mus='m_rest.wav',i0=2,nb=4,clips=[
   (0.3,1),(15.45,.75),(16.75,1),(22.95,.78),(24.35,1),(31.0,1),(69.95,.8),(47.4,1),(134.0,1)]),
 'russ':dict(mus='m_russ.wav',i0=4,nb=2,clips=[
   (2.6,1),(15.45,.85),(16.75,1),(22.9,1),(24.35,1),(31.0,1),(69.95,1),(34.3,1),(47.4,1),(72.0,1),(134.0,1)]),
}
def build(name,out,vargs):
    v=V[name]; FPS=60; fr=0; parts=[]
    B=json.load(open('beats.json'))[v['mus']]; st=B[v['i0']]   # v5: склейки ровно на найденные удары трека (как метки битов в CapCut)
    for i,(src,sp) in enumerate(v['clips']):
        f1=round((B[v['i0']+(i+1)*v['nb']]-st)*FPS); parts.append((src,sp,f1-fr)); fr=f1
    dur=fr/FPS; fc=[]; ins=[]
    for i,(src,sp,n) in enumerate(parts):
        ins+=['-ss',f'{src}','-t',f'{n/FPS*sp+0.3}','-i','src.mov']
        Z=f"(1+0.035*in/{n})"
        X0=f"(W/2-W/2/{Z})";Y0=f"(H/2-H/2/{Z})";X1=f"(W/2+W/2/{Z})";Y1=f"(H/2+H/2/{Z})"
        fc.append(f"[{i}:v]setpts=(PTS-STARTPTS)/{sp},fps={FPS},trim=end_frame={n},setpts=PTS-STARTPTS,scale={OW}:{OH}:flags=lanczos,format=gbrp,{G},format=yuv444p,perspective=x0='{X0}':y0='{Y0}':x1='{X1}':y1='{Y0}':x2='{X0}':y2='{Y1}':x3='{X1}':y3='{Y1}':interpolation=cubic:eval=frame,format=yuv420p,setsar=1[c{i}]")
    m=len(parts)
    fc.append(''.join(f'[c{i}]' for i in range(m))+f"concat=n={m}:v=1:a=0[v]")
    fc.append(f"[{m}:a]atrim={st}:{st+dur},asetpts=PTS-STARTPTS,aresample=48000,loudnorm=I=-11.5:TP=-1.5:LRA=11,afade=t=in:d=0.01,afade=t=out:st={dur-0.8}:d=0.8[a]")
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y',*ins,'-i',v['mus'],'-filter_complex',';'.join(fc),'-map','[v]','-map','[a]',*vargs,'-t',f'{dur}',out],check=True)
    print(name,round(dur,3),[round(p[2]/FPS,3) for p in parts])
if __name__=='__main__':
    build(sys.argv[1],sys.argv[2],sys.argv[3].split('|'))
