import sys, os, json, base64, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, ".")
from lines4 import REF, DESC
D = os.path.dirname(os.path.abspath(__file__))
src = open("gen4.py").read(); exec(src[src.index("def b64"):src.index("def job")])
L = {
 "A1_问号": (12.0, "过去，我们总觉得文化自信离自己很远，似乎只停留在课本概念和宏大叙事里；直到准备这次实践作业，我们在黑板上写下了这个问号。", "平静、真诚地回忆，语气舒缓，带一点思考"),
 "A2_校史墙": (11.6, "站在西北大学“国立西北联合大学”的校史墙前，触摸百年学脉的厚重与坚守，我们决定兵分两路，走出校园，去寻找新时代的答案。", "庄重而坚定，后半句逐渐有力"),
 "A3_抛问": (4.7, "“文化自信从何而来，文化自信又是什么？”", "认真地发问，带着好奇"),
}
def job(k):
    dur, t, tone = L[k]
    text = f"总时长约{dur:.1f}秒，安静环境，无背景音乐，无音效。使用参考音频1的音色，{DESC['A']}，{tone}。\n[0.0s:{dur-0.2:.1f}s]“{t}”"
    d, s = call(text, "A", f"vo_A/{k}.wav")
    return f"{k} {d:.1f}s (目标 {dur}s) {s}"
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(job, L): print(r, flush=True)
