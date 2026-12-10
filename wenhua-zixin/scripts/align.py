"""Lip-sync realignment: warp each dubbed sync line onto the speaker's real speech phrases (window-relative time)."""
import os, json, re, subprocess
D = os.path.dirname(os.path.abspath(__file__))
from lines4 import SYNC
OW = json.load(open(f"{D}/orig_words.json"))
AL2 = f"{D}/dub4/al2"; os.makedirs(AL2, exist_ok=True)
def han(s): return re.findall(r"[一-鿿0-9A-Za-z]", s)
OV = json.load(open(f"{D}/orig_vad.json"))
def orig_phrases(key):
    ph = [list(p) + [0] for p in OV.get(key, [])]
    if len(ph) < 1: return None
    # merge fragments < 0.35s into the nearer neighbour
    changed = True
    while changed and len(ph) > 1:
        changed = False
        for k, p in enumerate(ph):
            if p[1] - p[0] < 0.35:
                gl = p[0] - ph[k-1][1] if k > 0 else 9; gr = ph[k+1][0] - p[1] if k + 1 < len(ph) else 9
                if min(gl, gr) > 0.6: del ph[k]
                elif gl <= gr: ph[k-1][1] = p[1]; del ph[k]
                else: ph[k+1][0] = p[0]; del ph[k]
                changed = True; break
    return ph
def plan(key):
    import math
    dur, who, lines = SYNC[key]
    cs = [c for c in json.load(open(f"{D}/dub4/{key}.wav.json"))["chars"] if han(c["char"])]
    text = "".join(t for _, _, t in lines)
    brk = set(); n = 0
    for ch in text:
        if han(ch): n += 1
        elif n and ch in "，。；！？、,.;!?": brk.add(n)
    N = min(len(cs), n); brk = sorted(b for b in brk if 0 < b < N) + [N]
    ph = orig_phrases(key)
    if not ph: return None
    M = len(ph)
    def natural(i0, i1): return cs[i1 - 1]["end"] - cs[i0]["start"] + 0.09
    INF = 1e9; best = {(0, 0): (0.0, None)}
    cuts = [0] + brk
    # state: (chars used c, phrases used j)
    for j in range(M):
        for c in cuts:
            if (c, j) not in best: continue
            base = best[(c, j)][0]
            # skip phrase j (mouth moves with no dub) -> penalty
            k2 = (c, j + 1); v = base + 1.2
            if v < best.get(k2, (INF,))[0]: best[k2] = (v, (c, j, None))
            for c2 in brk:
                if c2 <= c: continue
                for j2 in range(j + 1, M + 1):
                    span = ph[j2 - 1][1] - ph[j][0] + 0.06
                    L = natural(c, c2); t = L / span
                    cost = math.log(t) ** 2 * 6 + 0.35 * (j2 - j - 1) + (2.0 * (abs(math.log(t)) - math.log(1.25)) if abs(math.log(t)) > math.log(1.15) else 0)
                    v = base + cost
                    if v < best.get((c2, j2), (INF,))[0]: best[(c2, j2)] = (v, (c, j, (c, c2, j, j2)))
    if (N, M) not in best: return None
    out = []; st = (N, M)
    while st != (0, 0):
        v, back = best[st]
        c, j, seg = back
        if seg:
            c0, c1, j0, j1 = seg
            a0 = (cs[c0 - 1]["end"] + cs[c0]["start"]) / 2 if c0 > 0 else max(cs[0]["start"] - 0.15, 0)
            a0 = min(a0, cs[c0]["start"] - 0.03)
            a1 = (cs[c1 - 1]["end"] + cs[c1]["start"]) / 2 if c1 < len(cs) else cs[c1 - 1]["end"] + 0.35
            a1 = max(a1, cs[c1 - 1]["end"] + 0.06); L = a1 - a0
            span = ph[j1 - 1][1] - ph[j0][0] + 0.06
            tempo = min(max(L / span, 0.88), 1.15)
            out.append(dict(src0=a0, src_len=L, at=max(ph[j0][0] - 0.03, 0), tempo=tempo, text=text, i0=c0, i1=c1))
        st = (c, j)
    out = out[::-1]
    # never overlap, never cut: each piece starts after the previous one has finished
    for k in range(1, len(out)):
        pe = out[k-1]["at"] + out[k-1]["src_len"] / out[k-1]["tempo"]
        out[k]["at"] = max(out[k]["at"], pe + 0.12)
    return out, dur
def sub_text(text, i0, i1):
    # characters i0..i1 (han-indexed) with their punctuation, for the subtitle
    n = 0; buf = ""
    for ch in text:
        h = bool(han(ch))
        if h:
            if i0 <= n < i1: buf += ch
            n += 1
        elif i0 < n <= i1 and buf: buf += ch
    return buf.strip("，、；：。！？ ")
def aligned(key, run):
    r = plan(key)
    if r is None: return None
    P, dur = r
    wav = f"{AL2}/{key}.wav"
    if not os.path.exists(wav):
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", f"{dur + 4.0:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]; fc = []
        for i, p in enumerate(P):
            cmd += ["-ss", f"{p['src0']:.3f}", "-t", f"{p['src_len']:.3f}", "-i", f"{D}/dub4/{key}.wav"]
            ms = int(p["at"] * 1000)
            fc.append(f"[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,atempo={p['tempo']:.4f},afade=in:d=0.02,afade=out:st={max(p['src_len']/p['tempo']-0.04,0):.3f}:d=0.04,adelay={ms}|{ms}[p{i}]")
        fc.append("[0:a]" + "".join(f"[p{i}]" for i in range(len(P))) + f"amix=inputs={len(P)+1}:normalize=0:duration=first[a]")
        run(cmd + ["-filter_complex", ";".join(fc), "-map", "[a]", wav])
    subs = [(sub_text(p["text"], p["i0"], p["i1"]), p["at"], p["at"] + p["src_len"] / p["tempo"]) for p in P]
    end = max(e for _, _, e in subs)
    return wav, subs, end
if __name__ == "__main__":
    import sys
    for k in sys.argv[1:] or list(SYNC):
        r = plan(k)
        if not r: print(k, "no orig phrases -> keep old"); continue
        P, dur = r
        print(k, " | ".join(f"{p['at']:.1f}s x{p['tempo']:.2f} 「{sub_text(p['text'],p['i0'],p['i1'])}」" for p in P))
