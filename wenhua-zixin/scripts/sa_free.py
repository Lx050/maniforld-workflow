import json,urllib.request,sys
def free(text,out):
    body={"model":"doubao-seed-audio-1-5-261128","content":[{"type":"text","text":text}],"output_format":"wav","audio_config":{"sample_rate":48000}}
    req=urllib.request.Request("https://ark.cn-beijing.volces.com/api/v3/contents/generations",data=json.dumps(body).encode(),method="POST",headers={"Content-Type":"application/json","Authorization":"Bearer proxy-injected"})
    try: j=json.loads(urllib.request.urlopen(req,timeout=900).read())
    except urllib.error.HTTPError as e: raise RuntimeError(e.read().decode()[:500])
    urllib.request.urlretrieve(j["content"]["audios"][0]["url"],out); return j.get("usage")
if __name__=="__main__": print(free(sys.argv[1],sys.argv[2]))
