import sys,os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sa_free import free
C={"chalk":"音效：粉笔在黑板上连续书写汉字的沙沙声、笔画摩擦声，安静教室，时长8秒，无人声，无音乐",
   "tap":"音效：粉笔在黑板上重重地点下一个点，短促有力的一声“嗒”，带一点教室混响，时长2秒，无人声，无音乐",
   "whoosh":"音效：电影转场用的快速呼啸声 whoosh，从左到右快速掠过，干净短促，时长1秒，无人声，无音乐",
   "hit":"音效：电影预告片式低沉有力的大鼓重击 hit，伴随长长的混响尾音，时长4秒，无人声，无旋律"}
def go(k):
    out=f"sfx/{k}.wav"
    if os.path.exists(out): return k+" cached"
    return k+" "+str(free(C[k],out))
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(go,C): print(r,flush=True)
