import sys,re,wave,glob,os,difflib,numpy as np
sys.path.insert(0,".")
import lines4
from pypinyin import lazy_pinyin
from faster_whisper import WhisperModel
txt={}
for k,v in lines4.SYNC.items(): txt[k]="".join(t for _,_,t in v[2])
for k,v in lines4.VO.items(): txt[k]=v[1]
for k,v in lines4.NARR.items(): txt[k]=v if isinstance(v,str) else v[0]
keys=sys.argv[1:] or sorted(txt)
m=WhisperModel("medium",device="cpu",compute_type="int8")
def clean(s): return re.sub(r"[^一-鿿0-9A-Za-z]","",s)
for k in keys:
    f=f"dub4/{k}.wav"
    if not os.path.exists(f): continue
    w=wave.open(f); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    if w.getnchannels()==2: a=a.reshape(-1,2).mean(1)
    sr=w.getframerate()
    if sr!=16000: a=np.interp(np.arange(0,len(a),sr/16000),np.arange(len(a)),a).astype(np.float32)
    segs,_=m.transcribe(a,language="zh",initial_prompt="以下是普通话的句子，使用简体中文。",beam_size=5)
    hyp="".join(s.text for s in segs)
    r,h=clean(txt[k]),clean(hyp)
    pr,ph=lazy_pinyin(r),lazy_pinyin(h)
    sm=difflib.SequenceMatcher(a=pr,b=ph); bad=[]
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if op!="equal": bad.append(f"{op}:「{r[i1:i2]}」→「{h[j1:j2]}」")
    print(f"{k:8s} {sm.ratio():.2f} {'OK' if not bad else ' | '.join(bad)}",flush=True)
    if bad: print(f"         ASR: {hyp}",flush=True)
