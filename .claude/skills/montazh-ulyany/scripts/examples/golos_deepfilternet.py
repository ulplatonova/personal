# DeepFilterNet3: шум и эхо ванной из голоса (вход — vocals.wav после demucs)
import sys,subprocess,numpy as np,torch
from df.enhance import init_df,enhance
inp,out,att=sys.argv[1],sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 100
model,st,_=init_df()
sr=st.sr()
a=subprocess.run(['ffmpeg','-v','error','-i',inp,'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
x=torch.from_numpy(np.frombuffer(a,np.float32).copy())[None]
y=enhance(model,st,x,atten_lim_db=att)
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-',out],input=y.numpy().astype(np.float32).tobytes(),check=True)
