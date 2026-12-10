import sys,re,subprocess,difflib,numpy as np
sys.argv=[sys.argv[0]]; sys.path.insert(0,".")
from build4 import build
from cut4 import ITEMS
import lines4
from pypinyin import lazy_pinyin
from faster_whisper import WhisperModel
tl=build(ITEMS,"x")
txt={}
for k,v in lines4.SYNC.items(): txt[k]="".join(t for _,_,t in v[2])
for k,v in lines4.VO.items(): txt[k]=v[1]
for k,v in lines4.NARR.items(): txt[k]=v
T=tl.total
cmd=["ffmpeg","-v","error","-y","-f","lavfi","-t",f"{T:.3f}","-i","anullsrc=r=16000:cl=mono"]; fc=[]; n=1
for wav,a,d,at in tl.voice:
    cmd+=["-ss",f"{a:.3f}","-t",f"{d:.3f}","-i",wav]; ms=int(at*1000)
    fc.append(f"[{n}:a]aresample=16000,aformat=channel_layouts=mono,adelay={ms}[v{n}]"); n+=1
fc.append("[0:a]"+"".join(f"[v{i}]" for i in range(1,n))+f"amix=inputs={n}:normalize=0:duration=first[a]")
subprocess.run(cmd+["-filter_complex",";".join(fc),"-map","[a]","voice_only.wav"],check=True)
b=subprocess.run(["ffmpeg","-v","error","-i","voice_only.wav","-f","s16le","-"],capture_output=True).stdout
x=np.frombuffer(b,np.int16).astype(np.float32)/32768
m=WhisperModel("medium",device="cpu",compute_type="int8")
def clean(s): return re.sub(r"[^一-鿿0-9A-Za-z]","",s)
V=sorted(tl.voice,key=lambda v:v[3])
for i,(wav,a,d,at) in enumerate(V):
    k=wav.split("/")[-1][:-4]
    if k not in txt: continue
    nxt=V[i+1][3] if i+1<len(V) else T
    end=min(at+d,T)  # what the film actually plays for this line
    seg=x[int(at*16000):int(end*16000)]
    hyp="".join(s.text for s in m.transcribe(seg,language="zh",initial_prompt="以下是普通话的句子，使用简体中文。",beam_size=5)[0])
    r,h=clean(txt[k]),clean(hyp)
    if k in ("disc_a","disc_d"): r=clean("".join(t for _,_,t in lines4.SYNC["disc_a"][2]+lines4.SYNC["disc_d"][2]))
    sm=difflib.SequenceMatcher(a=lazy_pinyin(r),b=lazy_pinyin(h))
    tail_ok = lazy_pinyin(r)[-3:]==lazy_pinyin(h)[-3:]
    bad=[f"{op}:「{r[i1:i2]}」→「{h[j1:j2]}」" for op,i1,i2,j1,j2 in sm.get_opcodes() if op!="equal"]
    print(f"{at:6.1f}s {k:8s} {sm.ratio():.2f} {'结尾完整' if tail_ok else '结尾缺失!'} {' | '.join(bad)[:120] if bad else ''}",flush=True)
