import sys, wave, numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
for f in sys.argv[1:]:
    w=wave.open(f); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language="zh",initial_prompt="以下是普通话的句子，使用简体中文。")
    print("=="+f)
    for s in segs: print(f"[{s.start:5.1f}-{s.end:5.1f}] {s.text}")
