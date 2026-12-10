import sys,os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sa_free import free
C={
"m6_end":(86,"0到55秒是温暖轻柔的钢琴与弦乐，像朋友围坐聊天；从第55秒开始逐渐加入低音鼓点、弦乐和竹笛，层层推进、情绪不断升高、充满希望与力量；在第85秒推到最高点，最后干脆利落地收住"),
"m7_tail":(16,"开头一个宏大有力的管弦乐和弦重音，随后是温暖、明亮、开阔的弦乐与古筝余韵，缓缓淡出，像电影片尾"),
"m1_class":(45,"轻柔的钢琴与古筝，单音点缀，安静、带一点疑问和悬念感，像课堂里一个问题被提出，节奏舒缓"),
"m2_museum":(90,"庄重大气的中国风管弦乐，编钟、低音弦乐与古筝，厚重的历史感，缓慢推进、逐渐开阔"),
"m3_campus":(90,"温暖抒情的弦乐与竹笛，怀旧、深情，适合讲述校史与先辈坚守的故事，中段情绪逐步上扬"),
"m4_city":(130,"明快灵动的现代国风，琵琶、竹笛、轻快鼓点与弦乐，夜晚灯火繁华、热闹而不吵，节奏轻快"),
"m5_library":(45,"安静的钢琴与大提琴，留白多，沉思、读书的氛围"),
}
def go(k):
    out=f"bgm/{k}.wav"
    if os.path.exists(out): return k+" cached"
    d,desc=C[k]
    return k+" "+str(free(f"生成一段时长{d}秒的纯器乐背景音乐，全程无人声、无旁白、无歌词。{desc}。开头渐入。",out))
with ThreadPoolExecutor(5) as ex:
    for r in ex.map(go,C): print(r,flush=True)
