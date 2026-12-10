import os
import sys,subprocess,numpy as np
exec(open("vcam.py").read().split("def read")[0].split("src,out=")[0])
p=sys.argv[1]; w,h=480,270
b=subprocess.run(["ffmpeg","-v","error","-ss",os.environ.get("SS","0.4"),"-t",os.environ.get("T","9"),"-i",p,"-vf",f"scale={w}:{h}","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
fr=np.frombuffer(b,np.uint8).reshape(-1,h,w,3).astype(np.float32)
src=open("vcam.py").read(); fn=src[src.index("def pcorr"):src.index("TX,TY")]; exec(fn)
TX,TY=4,3; th,tw=h//TY,w//TX; mot=[]
for i in range(1,len(fr)):
    a,b2=fr[i-1],fr[i]; vs=[]
    for ty in range(TY):
        for tx in range(TX):
            sl=(slice(ty*th,(ty+1)*th),slice(tx*tw,(tx+1)*tw)); pa=a[sl]
            if ((pa[...,0]>pa[...,1]+15)&(pa[...,0]>90)).mean()>0.08: continue
            dx,dy,_=pcorr(a[sl].mean(2),b2[sl].mean(2))
            if abs(dx)<tw/3 and abs(dy)<th/3: vs.append((dx,dy))
    mot.append(np.median(vs,0) if vs else (0,0))
m=np.array(mot)*4; k=np.ones(15)/15
sm=np.stack([np.convolve(m[:,j],k,'same') for j in range(2)],1); j=np.abs(m-sm).sum(1)
print(f"{p:28s} camera jitter(px@1080p) mean={j.mean():.2f} p95={np.percentile(j,95):.2f}")
