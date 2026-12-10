import sys,subprocess,numpy as np,json
sys.path.insert(0,".")
from stab import src_path
from cut4 import ITEMS
from faster_whisper import WhisperModel
m=WhisperModel("medium",device="cpu",compute_type="int8")
res={}
for it in ITEMS:
    if it[0] not in ("sync","sync2","tri"): continue
    o=it[1]; keys=o.get("keys") or [o["key"]]; a,dur=o["a"],o["dur"]
    b=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(dur),"-i",src_path(o["src"]),"-af","highpass=f=120,afftdn=nf=-30,loudnorm","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    x=np.frombuffer(b,np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(x,language="zh",initial_prompt="以下是普通话的句子，使用简体中文。",word_timestamps=True,vad_filter=False)
    W=[]
    for s in segs:
        for w in s.words: W.append((round(w.start,2),round(w.end,2),w.word))
    k="+".join(keys); res[k]=dict(src=o["src"],a=a,dur=dur,words=W)
    print(f"== {k} [{a}+{dur}]  ", " ".join(f"{w}({s:.1f})" for s,e,w in W),flush=True)
json.dump(res,open("orig_words.json","w"),ensure_ascii=False,indent=0)
