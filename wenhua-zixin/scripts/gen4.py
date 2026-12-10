import sys, os, json, base64, urllib.request
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from lines4 import REF, DESC, NARR_DESC, SYNC, VO, NARR
OUT = f"{D}/dub4"
def b64(p): return "data:audio/wav;base64," + base64.b64encode(open(f"{D}/{p}", "rb").read()).decode()
def call(text, who, out):
    content = [{"type": "text", "text": text},
               {"type": "audio_url", "audio_url": {"url": b64(REF[who])}, "role": "reference_audio"}]
    body = {"model": "doubao-seed-audio-1-5-261128", "content": content, "output_format": "wav",
            "audio_config": {"sample_rate": 48000}, "include": ["subtitles.jsonl"]}
    req = urllib.request.Request("https://ark.cn-beijing.volces.com/api/v3/contents/generations",
        data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json", "Authorization": "Bearer proxy-injected"})
    for t in range(3):
        try:
            j = json.loads(urllib.request.urlopen(req, timeout=900).read()); break
        except urllib.error.HTTPError as e:
            err = e.read().decode()[:300]
    else: raise RuntimeError(err)
    urllib.request.urlretrieve(j["content"]["audios"][0]["url"], out)
    chars = []
    for s in j["content"].get("subtitles", []):
        if s["format"] == "jsonl":
            chars = [json.loads(l) for l in urllib.request.urlopen(s["url"]).read().decode().splitlines() if l.strip()]
    json.dump({"usage": j.get("usage"), "chars": chars}, open(out + ".json", "w"), ensure_ascii=False)
    return j.get("usage", {}).get("duration_ms", 0) / 1000, "".join(c["char"] for c in chars)
def job(k):
    out = f"{OUT}/{k}.wav"
    if os.path.exists(out + ".json"): return f"{k} cached"
    if k in SYNC:
        dur, who, lines = SYNC[k]
        text = (f"总时长{dur:.1f}秒，安静环境，无背景音乐，无音效。使用参考音频1的音色，{DESC[who]}。\n" +
                "\n".join(f"[{a:.1f}s:{b:.1f}s]“{t}”" for a, b, t in lines))
    elif k in VO:
        who, t, tone = VO[k]
        text = f"安静环境，无背景音乐，无音效。使用参考音频1的音色，{DESC[who]}，{tone}。\n“{t}”"
    else:
        who = "B"; text = f"安静环境，无背景音乐，无音效。{NARR_DESC}。\n“{NARR[k]}”"
    d, s = call(text, who, out)
    return f"{k} {d:.1f}s {s}"
keys = sys.argv[1:] or (list(SYNC) + list(VO) + list(NARR))
with ThreadPoolExecutor(5) as ex:
    for r in ex.map(job, keys): print(r, flush=True)
