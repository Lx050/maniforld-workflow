import subprocess,numpy as np,wave
SR=48000
def rd(p,af=""):
    b=subprocess.run(["ffmpeg","-v","error","-i",p]+(["-af",af] if af else [])+["-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout
    return np.frombuffer(b,np.int16).astype(np.float32)/32768
def wr(p,x):
    x=np.clip(x,-1,1); w=wave.open(p,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
def smooth(g,n):
    k=np.ones(n)/n; return np.convolve(g,k,"same")
# 1) original chalk in 77447883
x=rd("quark/nwu/mmexport1796477447883.mp4","highpass=f=1800,highpass=f=1800,afftdn=nf=-40")
hop=SR//50; e=np.array([np.sqrt((x[i:i+hop]**2).mean()) for i in range(0,len(x)-hop,hop)])
th=np.percentile(e,55)*1.5; g=np.clip((e-th)/(th*1.5),0,1); g=smooth(g,4)
G=np.repeat(g,hop); G=np.pad(G,(0,len(x)-len(G)))
y=x*G; y/=np.abs(y).max()+1e-9; wr("sfx/chalk_open.wav",y*0.9)
print("open: active %.0f%%"%(100*(g>0.3).mean()), "gate20ms:", ''.join('#' if v>0.3 else '.' for v in g[100:450:5]))
# 2) motion-gated chalk for 77470724
W,H=320,180
b=subprocess.run(["ffmpeg","-v","error","-i","stab/nwu_77470724.mp4","-vf",f"scale={W}:{H},format=gray","-f","rawvideo","-"],capture_output=True).stdout
f=np.frombuffer(b,np.uint8).reshape(-1,H,W).astype(np.float32)
m=np.array([0]+[np.abs(f[i]-f[i-1]).mean() for i in range(1,len(f))])
lo,hi=np.percentile(m,30),np.percentile(m,85); gm=np.clip((m-lo)/(hi-lo+1e-6),0,1); gm=smooth(gm,3)
print("motion 6-12s:", ''.join('#' if v>0.4 else ('+' if v>0.15 else '.') for v in gm[180:360:3]))
ch=rd("sfx/chalk.wav"); L=len(f)*SR//30; ch=np.tile(ch,L//len(ch)+1)[:L]
Gm=np.interp(np.arange(L)/SR, np.arange(len(gm))/30, gm)
y=ch*Gm; y/=np.abs(y).max()+1e-9; wr("sfx/chalk_gate.wav",y*0.9)
