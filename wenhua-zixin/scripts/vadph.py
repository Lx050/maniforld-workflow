import sys,subprocess,json,numpy as np
sys.path.insert(0,".")
from stab import src_path
OW=json.load(open("orig_words.json"))
SR=16000;HOP=160  # 10ms
def phrases(src,a,dur,minpause=0.18):
    b=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(dur),"-i",src_path(src),"-af","highpass=f=200,lowpass=f=3000,afftdn=nf=-30","-ac","1","-ar",str(SR),"-f","s16le","-"],capture_output=True).stdout
    x=np.frombuffer(b,np.int16).astype(np.float32)/32768
    e=np.array([np.sqrt((x[i:i+HOP]**2).mean()) for i in range(0,len(x)-HOP,HOP)])+1e-7
    db=20*np.log10(e); db=np.convolve(db,np.ones(5)/5,"same")
    fl=np.percentile(db,10); pk=np.percentile(db,95); th=fl+0.35*(pk-fl)
    m=db>th; n=len(m); out=[]; i=0
    while i<n:
        if not m[i]: i+=1; continue
        j=i
        while j<n and m[j]: j+=1
        out.append([i*0.01,j*0.01]); i=j
    # merge pauses shorter than minpause, drop blips < 0.12s
    mg=[]
    for s,e2 in out:
        if mg and s-mg[-1][1]<minpause: mg[-1][1]=e2
        else: mg.append([s,e2])
    return [p for p in mg if p[1]-p[0]>=0.12]
if __name__=="__main__":
    res={}
    for k,v in OW.items():
        if "+" in k: continue
        ph=phrases(v["src"],v["a"],v["dur"]); res[k]=ph
        print(f"{k:7s}", " ".join(f"[{s:.2f}-{e:.2f}]" for s,e in ph))
    json.dump(res,open("orig_vad.json","w"))
