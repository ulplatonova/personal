# Звук «Кистей»: голос (минимальная обработка, громкость), Sunshine без вокала тихо под голосом (≈−19 дБ),
# после последнего слова (+0,5 с) — резко громко; Apple Pay на «двух тысячах»; тик на появление скринов.
import json,subprocess
C=json.load(open('cues.json')); END=C['end']; SE=C['speech_end']+0.5
import os
MUS=os.environ.get('MUS','../music/kisti/glamour_loop.wav')   # v3: варианты — Инст гламур / All I want for Christmas (целиком, вокал не отделяем)
OUT=os.environ.get('OUT','mix.wav')
TICK='/home/user/personal/.claude/skills/vstavki-so-zvukami/sfx/tick.wav'
LO,HI=10**(-19/20),10**(3/20)   # в конце — громко, почти на уровне голоса
MV=f"volume='{LO:.4f}+{HI-LO:.4f}*clip((t-{SE:.3f})/0.03,0,1)':eval=frame"
VOICE="aresample=48000,highpass=f=70,acompressor=threshold=-30dB:ratio=2.5:attack=8:release=180,volume=16dB,alimiter=limit=0.89:attack=5:release=60:level=0"
ins=['-i','dl/src.mov','-i',MUS,'-i','applepay.mp3']; from build import SP,TB,SPT,SEND,D
fc=[f"[0:a]atrim=0:{SEND},asplit[s1][s2];[s1]atrim=0:{TB},atempo={SP}[p1];[s2]atrim={TB},asetpts=PTS-STARTPTS,atempo=0.85,atempo={SPT/0.85:.4f}[p2];[p1][p2]concat=n=2:v=0:a=1,{VOICE},adelay={int(D*1000)}|{int(D*1000)},asetpts=N/SR/TB,apad,atrim=0:{END}[vo]",
 f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14:linear=true,{MV},atrim=0:{END},afade=t=out:st={END-1.5}:d=1.5[mu]"]
ms=int(C['pics'][0]*1000); fc.append(f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=-8dB,adelay={ms}|{ms}[ap]")   # v3: Apple Pay — на появлении скрина из «Золотого яблока»
mix=['[vo]','[mu]','[ap]']
for k,t in enumerate([]):   # v3: тик не нужен — на скрине звучит Apple Pay
    ins+=['-i',TICK]; ms=int(max(t,0.05)*1000); fc.append(f"[{3+k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=-24dB,adelay={ms}|{ms}[t{k}]"); mix.append(f'[t{k}]')
fc.append(''.join(mix)+f"amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.84:level=0[a]")
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fc),'-map','[a]','-ar','48000',OUT],check=True)
