# virtual camera: keep slow pan, remove jitter. usage: vcam.py src out [sigma]
import sys,subprocess,numpy as np
src,out=sys.argv[1],sys.argv[2]; sigma=float(sys.argv[3]) if len(sys.argv)>3 else 12
W,H=1920,1080; w,h=480,270
B="scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,setsar=1"
def read(vf,ww,hh):
    p=subprocess.Popen(["ffmpeg","-v","error","-i",src,"-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(ww*hh*3)
        if len(b)<ww*hh*3: break
        yield np.frombuffer(b,np.uint8).reshape(hh,ww,3)
small=list(read(B+f",scale={w}:{h}",w,h))
def pcorr(a,b):
    hw=np.hanning(a.shape[0])[:,None]*np.hanning(a.shape[1])[None]
    F=np.fft.fft2(a*hw)*np.conj(np.fft.fft2(b*hw)); F/=abs(F)+1e-6
    r=np.fft.ifft2(F).real; y,x=np.unravel_index(r.argmax(),r.shape); hh,ww=r.shape
    def sub(c,m,n):  # parabolic subpixel
        l,cc,rr=m[(c-1)%n],m[c],m[(c+1)%n]; d=l-2*cc+rr
        return c+(0.5*(l-rr)/d if d!=0 else 0)
    sx=sub(x,r[y,:],ww); sy=sub(y,r[:,x],hh)
    if sx>ww/2: sx-=ww
    if sy>hh/2: sy-=hh
    return sx,sy,r.max()
TX,TY=4,3; th,tw=h//TY,w//TX
mot=[(0.0,0.0)]
for i in range(1,len(small)):
    a=small[i-1].astype(np.float32); b=small[i].astype(np.float32)
    ga,gb=a.mean(2),b.mean(2); vs=[]
    for ty in range(TY):
        for tx in range(TX):
            sl=(slice(ty*th,(ty+1)*th),slice(tx*tw,(tx+1)*tw))
            pa=a[sl]; skin=((pa[...,0]>pa[...,1]+15)&(pa[...,0]>90)).mean()
            if skin>0.08: continue
            dx,dy,pk=pcorr(ga[sl],gb[sl])
            if abs(dx)<tw/3 and abs(dy)<th/3: vs.append((dx,dy))
    if not vs: vs=[pcorr(ga,gb)[:2]]
    v=np.median(np.array(vs),0); mot.append((v[0],v[1]))
# pcorr(a,b) returns shift of a relative to b => camera content moved by -v; trajectory of content
traj=-np.cumsum(np.array(mot),0)*(W/w)
n=len(traj); k=np.arange(-int(3*sigma),int(3*sigma)+1); g=np.exp(-k**2/(2*sigma**2)); g/=g.sum()
pad=np.pad(traj,((len(k)//2,len(k)//2),(0,0)),mode="edge")
smooth=np.stack([np.convolve(pad[:,j],g,"valid") for j in range(2)],1)
corr=smooth-traj
m=np.abs(corr).max(0); z=max(1+2*m[0]/W,1+2*m[1]/H)*1.01; z=min(z,1.25)
print(f"frames={n} max corr={m.round(1)} zoom={z:.3f}",file=sys.stderr)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-",
    "-vf","unsharp=5:5:0.4","-c:v","libx264","-crf","15","-preset","medium","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
ys,xs=np.mgrid[0:H,0:W].astype(np.float32)
cx,cy=W/2,H/2
for i,f in enumerate(read(B,W,H)):
    if i>=n: break
    dx,dy=corr[i]
    # output pixel (x,y) samples source at center + (x-cx)/z - dx
    sx=np.clip(cx+(xs-cx)/z-dx,0,W-1.001); sy=np.clip(cy+(ys-cy)/z-dy,0,H-1.001)
    x0=sx.astype(np.int32); y0=sy.astype(np.int32); fx=(sx-x0)[...,None]; fy=(sy-y0)[...,None]
    f=f.astype(np.float32)
    o=(f[y0,x0]*(1-fx)+f[y0,x0+1]*fx)*(1-fy)+(f[y0+1,x0]*(1-fx)+f[y0+1,x0+1]*fx)*fy
    enc.stdin.write(np.clip(o+0.5,0,255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
