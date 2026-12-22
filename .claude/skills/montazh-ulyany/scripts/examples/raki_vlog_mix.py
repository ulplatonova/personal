# Звук «Раки влог»: оригинальный звук (голос + хруст) через одобренную цепочку «Распаковки», ×1,1; тик на скрин; «67» на махании крабами
import json,subprocess
from build import SP,END,SP0,B0
C=json.load(open('cues.json')); CUT=C['cut']; L=END-sum(b-a for a,b in CUT)
sh=lambda t: t-sum(min(b,t)-a for a,b in CUT if t>a)   # v8: время после всех вырезанных кусков
BB=sh(B0); dur=BB/SP0+(L-BB)/SP
OT=lambda t: sh(t)/SP0 if sh(t)<BB else BB/SP0+(sh(t)-BB)/SP   # выходное время
SEL='+'.join(f'between(t,{a},{b})' for a,b in CUT)
# v8: музыка громче там, где Ульяна молчит (−23 дБ под речью, −15 дБ в паузах)
# v31: тишина по реальному звуку голоса (а не по субтитрам): музыка громче только там, где Ульяна действительно молчит ≥0,5 с
import wave,numpy as np
_w=wave.open('vad16.wav'); _a=np.frombuffer(_w.readframes(_w.getnframes()),np.int16).astype(np.float32)/32768
FR_=0.02; _n=int(16000*FR_); _r=20*np.log10(np.sqrt((_a[:len(_a)//_n*_n].reshape(-1,_n)**2).mean(1))+1e-9)
MUTE0=[(38.85,40.5),(56.1,56.85),(59.75,60.5)]   # заглушённые фоновые голоса = тишина
_act=np.zeros(int(dur/FR_)+2,bool); _seen=np.zeros_like(_act)
for k,db in enumerate(_r):
    t=k*FR_
    if t>=END or any(a<=t<b for a,b in CUT): continue
    o=int(OT(t)/FR_)
    if o<len(_act):
        _seen[o]=True
        if db>-60 and not any(a<=t<b for a,b in MUTE0): _act[o]=True
# дыры внутри речи короче 0,35 с — это речь
k=0; A=_act.copy()
while k<len(A):
    if not A[k]:
        e=k
        while e<len(A) and not A[e]: e+=1
        if k>0 and e<len(A) and (e-k)*FR_<0.35: A[k:e]=True
        k=e
    else: k+=1
# громкие отрезки = тишина ≥0,5 с
M=[]; k=0
while k<len(A):
    if not A[k]:
        e=k
        while e<len(A) and not A[e]: e+=1
        if (e-k)*FR_>=0.6: M.append([k*FR_+0.08,e*FR_-0.15])
        k=e
    else: k+=1
# короткие всплески без слов (хруст, шорох) между паузами не опускают музыку
WT=[OT(w0) for w0,w1 in C['speech'] if not any(x<=w0<y for x,y in CUT)]
Q=[]
for a_,b_ in M:
    if Q and a_-Q[-1][1]<1.2 and not any(Q[-1][1]-0.1<=t<=a_+0.1 for t in WT): Q[-1][1]=b_
    else: Q.append([a_,b_])
QUIET=[[q[0]+0.47,q[1]] for q in Q if q[1]-q[0]>=1.5]   # v33: музыка поднимается через ~0,5 с после последнего слова, а не сразу на нём   # v32: короткие паузы (после «о-о-о!» и т.п.) не поднимаем — только длинные
LO,HI=10**(-20/20),10**(-4/20)   # v22: под речью громче (было −23), в паузах ещё громче (было −7)
#   # v21: в паузах ещё громче (было −11)   # v13: в паузах ещё громче (было −15)
LOUD='min(1,'+'+'.join(f'clip(min((t-{a:.3f})/0.03,({b:.3f}-t)/0.03),0,1)' for a,b in QUIET)+')'   # резко (30 мс)
MV=f"volume='{LO:.4f}+{HI-LO:.4f}*{LOUD}':eval=frame"
if __name__=='__main__': print('тишина (громкая музыка):',[(round(a,2),round(b,2)) for a,b in QUIET])
TICK='/home/user/personal/.claude/skills/vstavki-so-zvukami/sfx/tick.wav'
CHAIN='aresample=48000,highpass=f=70,acompressor=threshold=-32dB:ratio=3:attack=8:release=180,volume={VG}dB,alimiter=limit=0.89:attack=5:release=60:level=0'   # v21: голос почти как в оригинале — без EQ-подъёма верхов, экзайтера, шумодава и loudnorm (звучало хуже исходника)
VG=27.5
MUS='../music/daynight/bed.wav'; MOFF=0.8; MDEL=0.5   # v25: трек вступает на 0,5 с позже — «day» и бит не перебивают первые слова   # v20: «Day 'n' Nite» — минус + слова тише на 9 дБ (было: Sunshine минус)
ins=['-i','source.mov','-i','dl/s67.mp4','-ss',str(MOFF),'-i',MUS]+sum([['-i',TICK] for _ in C['ticks']],[])
a67,b67=C['s67']; t67=int(OT(a67)*1000); L67=(b67-a67)/SP; 
# v7: глушим невнятные голоса на фоне
MUTE=[(38.85,40.5),(56.1,56.85),(59.75,60.5)]
def _g(a,b,r=0.06): return f"clip(min((t-{a-r})/{r},({b+r}-t)/{r}),0,1)"
DUCK="volume='1-0.97*("+'+'.join(_g(a,b) for a,b in MUTE)+")':eval=frame"
fc=[f"[0:a]atrim=0:{END},{DUCK},volume=5dB:enable='between(t,29.95,31.65)',equalizer=f=3000:t=q:w=1:g=3:enable='between(t,29.95,31.65)',aselect='not({SEL})',asetpts=N/SR/TB,apad=pad_dur=2,{CHAIN.format(VG=VG)},atrim=0:{L},asplit[va][vb];[va]atrim=0:{BB},atempo={SP0}[v1];[vb]atrim={BB}:{L},asetpts=PTS-STARTPTS,atempo={SP}[v2];[v1][v2]concat=n=2:v=0:a=1,apad=whole_dur={dur},afade=t=out:st={dur-0.05}:d=0.05,aformat=channel_layouts=stereo[v]",
    f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,volume=-90dB,atrim=0:{L67:.4f},afade=t=out:st={L67-0.012:.4f}:d=0.012,adelay={t67}|{t67}[s]",
    f"[2:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,adelay={int(MDEL*1000)}|{int(MDEL*1000)},{MV},atrim=0:{dur},afade=t=in:st={MDEL}:d=0.03,afade=t=out:st={dur-2.0}:d=2.0[d]",
    *[f"[{3+j}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-24dB,adelay={int(OT(t)*1000)}|{int(OT(t)*1000)}[t{j}]" for j,t in enumerate(C['ticks'])],
    "[v][s][d]"+''.join(f'[t{j}]' for j in range(len(C['ticks'])))+f"amix=inputs={3+len(C['ticks'])}:normalize=0:duration=first,aresample=192000,alimiter=limit=0.84:level=0,aresample=48000[o]"]
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fc),'-map','[o]','-c:a','pcm_s24le',f'mix_{SP}.wav'],check=True)
