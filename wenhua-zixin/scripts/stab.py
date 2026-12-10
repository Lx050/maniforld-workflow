import subprocess, os, sys
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__))
def src_path(s):
    if s.startswith("nwu:"): return f"{D}/quark/nwu/mmexport17964{s[4:]}.mp4"
    if s.startswith("byc:"): return f"{D}/dl/v/{s[4:]}.mp4"
    if s.startswith("slb:"): return f"{D}/quark/slb/files/{s[4:]}.mp4"
    if s.startswith("new:"): return f"{D}/dl_new/{s[4:]}.mp4"
def safe(s): return s.replace(":", "_")
SELFIE = {"slb:VID_20261204_143821", "byc:16", "byc:06", "byc:17"}
def job(s):
    out = f"{D}/stab/{safe(s)}.mp4"
    if os.path.exists(out): return s + " cached"
    trf = f"{D}/stab/{safe(s)}.trf"
    base = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,setsar=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", src_path(s), "-vf",
                    f"{base},vidstabdetect=shakiness=7:accuracy=15:stepsize=6:result={trf}", "-f", "null", "-"], check=True)
    sm = 12 if s in SELFIE else (90 if s in ("nwu:77447883", "nwu:77470724") else 30)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-threads", "2", "-i", src_path(s), "-vf",
                    f"{base},vidstabtransform=input={trf}:smoothing={sm}:optzoom=1:zoomspeed=0.25:interpol=bicubic,unsharp=5:5:0.6",
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], check=True)
    os.rename(out + ".tmp.mp4", out)
    return s + " ok"
if __name__ == "__main__":
    srcs = [l.strip() for l in open(f"{D}/stab_list.txt") if l.strip()]
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(job, srcs): print(r, flush=True)
