import os,sys,subprocess,shutil
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,"."); from stab import src_path
B="scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,setsar=1"
def jit(p): return float(subprocess.run(["python3","shake2.py",p],capture_output=True,text=True).stdout.split("mean=")[1].split()[0])
def go(s):
    n=s.replace(":","_"); st=f"stab/{n}.mp4"; raw=f"stab/raw/{n}.mp4"
    if s=="nwu:77447883":
        shutil.move(st,f"stab/old/{n}.mp4"); shutil.copy("stabtest/vcam15.mp4",st); return f"{s} -> vcam15"
    if not os.path.exists(raw):
        subprocess.run(["ffmpeg","-v","error","-y","-i",src_path(s),"-vf",B+",unsharp=5:5:0.4","-c:v","libx264","-crf","15","-preset","fast","-an",raw],check=True)
    a,b=jit(raw),jit(st)
    if b>a*1.1 and b-a>0.15:
        shutil.move(st,f"stab/old/{n}.mp4"); shutil.copy(raw,st); return f"{s:30s} raw={a:.2f} stab={b:.2f} -> RAW"
    return f"{s:30s} raw={a:.2f} stab={b:.2f} keep stab"
L=[l.strip() for l in open("stab_list.txt") if l.strip()]
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(go,L): print(r,flush=True)
