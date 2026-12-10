import json,os,sys,time,urllib.request,urllib.parse
BASE="https://<你的临时worker>.workers.dev"; KEY=open(sys.argv[2]).read().strip()
F=sys.argv[1]; OBJ=sys.argv[3]; PART=90*1024*1024
def req(path,method,data=None,q=None,ctype=None):
    url=BASE+path+"?"+urllib.parse.urlencode(q)
    h={"x-upload-key":KEY,"User-Agent":"curl/8.5.0"}
    if ctype: h["Content-Type"]=ctype
    for t in range(5):
        try:
            r=urllib.request.Request(url,data=data,method=method,headers=h)
            return json.loads(urllib.request.urlopen(r,timeout=900).read())
        except Exception as e:
            print("  retry",t+1,path,e,flush=True); time.sleep(5*(t+1))
    raise SystemExit("failed "+path)
up=req("/create","POST",b"",{"key":OBJ})["uploadId"]; print("uploadId ok",flush=True)
size=os.path.getsize(F); parts=[]; n=1
with open(F,"rb") as f:
    while True:
        chunk=f.read(PART)
        if not chunk: break
        t0=time.time(); p=req("/part","PUT",chunk,{"key":OBJ,"uploadId":up,"part":n},"application/octet-stream")
        parts.append({"partNumber":p["partNumber"],"etag":p["etag"]})
        print(f"part {n} done {f.tell()/size*100:.0f}%  {len(chunk)/1e6/(time.time()-t0):.1f} MB/s",flush=True); n+=1
r=req("/complete","POST",json.dumps(parts).encode(),{"key":OBJ,"uploadId":up},"application/json")
print("complete",r,"local size",size,flush=True)
