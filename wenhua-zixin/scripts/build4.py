"""v4: script lines, cloned voices, stabilized footage, camera moves, AE-style transitions, ASS titles, BGM ducking."""
import json, os, re, subprocess, sys, math
from concurrent.futures import ThreadPoolExecutor
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from lines4 import SYNC, VO, NARR
SEG = f"{D}/seg4"; AL = f"{D}/dub4/al"; OUT = f"{D}/out"
for p in (SEG, AL, OUT): os.makedirs(p, exist_ok=True)
W, H, FPS = 1920, 1080, 30
PUN = set("，。？！；：、‘’“”—…,.?!;:\"' 「」")
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30", "-an"]
FONT = os.environ.get("CJKFONT", "Noto Sans CJK SC")
SERIF = "Noto Serif CJK SC"
KWFONT = os.environ.get("KWFONT", "Ma Shan Zheng")
def run(cmd): subprocess.run(cmd, check=True)
def stab(s): return f"{D}/stab/{s.replace(':', '_')}.mp4"
_len = {}
def srclen(s):
    if s not in _len:
        f = stab(s)
        if not os.path.exists(f):
            from stab import src_path; f = src_path(s)
        _len[s] = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))
    return _len[s]
def han(s): return [c for c in s if c not in PUN]

# ---------------- voices ----------------
def chars(key):
    return [c for c in json.load(open(f"{D}/dub4/{key}.wav.json", encoding="utf8"))["chars"] if c["char"] not in PUN]

import align
def sync_audio(key):
    """aligned wav in clip time + subs (text, x0, x1) in clip time"""
    dur, who, lines = SYNC[key]; cs = chars(key); k = 0; parts = []; subs = []
    for a, b, text in lines:
        n = len(han(text)); seg = cs[k:k + n]; k += n
        s0, s1 = max(seg[0]["start"] - 0.05, 0), seg[-1]["end"] + 0.15
        parts.append((s0, s1 - s0, a)); subs.append((text.rstrip("，、；："), a, a + s1 - s0))
    wav = f"{AL}/{key}.wav"
    if not os.path.exists(wav):
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", f"{dur + 1:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        fc = []
        for i, (s0, ln, at) in enumerate(parts):
            cmd += ["-ss", f"{s0:.3f}", "-t", f"{ln:.3f}", "-i", f"{D}/dub4/{key}.wav"]
            ms = int(at * 1000)
            fc.append(f"[{i+1}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[p{i}]")
        fc.append("[0:a]" + "".join(f"[p{i}]" for i in range(len(parts))) + f"amix=inputs={len(parts)+1}:normalize=0:duration=first[a]")
        run(cmd + ["-filter_complex", ";".join(fc), "-map", "[a]", wav])
    return wav, subs

def free_audio(key):
    """VO / narration: trimmed wav, length, subtitle lines relative to start"""
    text = NARR[key] if key in NARR else VO[key][1]
    cs = chars(key); s0, s1 = max(cs[0]["start"] - 0.15, 0), cs[-1]["end"] + 0.25
    wav = f"{AL}/{key}.wav"; srcw = f"{D}/dub4/{key}.wav"
    if not os.path.exists(wav) or os.path.getmtime(srcw) > os.path.getmtime(wav):
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s0:.3f}", "-t", f"{s1-s0:.3f}", "-i", f"{D}/dub4/{key}.wav", "-ar", "48000", "-ac", "2", wav])
    text = text.replace("“", "「").replace("”", "」")
    parts = re.findall(r"[^，、；：。？！—]+(?:——|[，、；：。？！])?", text)
    lines = []
    for p in parts:
        if lines and len(han(lines[-1])) + len(han(p)) <= 16 and not lines[-1].endswith(("。", "？", "；", "：", "！")):
            lines[-1] += p
        else: lines.append(p)
    out, k = [], 0
    for ln in lines:
        n = len(han(ln))
        if n == 0: continue
        seg = cs[k:k + n]; k += n
        out.append([ln.rstrip("，、；"), seg[0]["start"] - s0, seg[-1]["end"] - s0 + 0.1])
    for i in range(len(out) - 1): out[i][2] = out[i + 1][1]
    return wav, s1 - s0, out, ("narr" if key in NARR else "talk")

# ---------------- timeline ----------------
class TL:
    def __init__(s): s.segs = []; s.voice = []; s.sfx = []; s.subs = []; s.ov = []; s.music = []
    def end(s):
        if not s.segs: return 0.0
        g = s.segs[-1]; return g["t0"] + g["dur"]
    def add(s, seg, tr=("cut", 0)):
        # start = previous start + previous dur - previous out-transition
        if s.segs:
            p = s.segs[-1]; seg["t0"] = p["t0"] + p["dur"] - p["tr"][1]
        else: seg["t0"] = 0.0
        seg["tr"] = tr; s.segs.append(seg); return seg

def shot_seg(c, dur):
    s = dict(c); s["type"] = "clip"; s["dur"] = dur
    span = dur * s.get("speed", 1.0); L = srclen(s["src"])
    if s["a"] + span > L - 0.05:
        s["a"] = max(0.0, L - 0.05 - span)
        if s["a"] + span > L - 0.05: s["speed"] = (L - 0.1 - s["a"]) / dur  # slow down to fit
    return s

def overlays_for(tl, seg):
    t0, d = seg["t0"], seg["dur"]
    prev = [x for x in tl.segs if x["t0"] < t0 - 1e-6]; ind = prev[-1]["tr"][1] if prev else 0
    if seg.get("chapter"): tl.ov.append(("chapter", t0 + ind + 0.2, t0 + ind + max(min(d, 4.2), 3.6), seg["chapter"]))
    if seg.get("title"): tl.ov.append(("title", t0 + 0.6, t0 + d - 0.2, seg["title"]))
    od = seg.get("tr", ("cut", 0))[1]
    if seg.get("kw"): tl.ov.append(("kw", t0 + max(d - od - 3.0, 0.3), t0 + d - od - 0.05, (seg["kw"], seg.get("kwy", 540))))
    if seg.get("card"): tl.ov.append(("card", t0 + 0.3, t0 + d - 0.2, seg["card"]))
    if seg.get("tag"): tl.ov.append(("tag", t0 + ind + 0.3, t0 + max(min(d, 4.0), ind + 3.0), seg["tag"]))
    if seg.get("sfx") == "chalk": tl.sfx.append(("chalk_open", seg["a"], d, t0, -24))
    if seg.get("sfx") == "shutter": tl.sfx.append(("shutter", 0, 0.6, t0, -20))

def build(items, name, limit=None):
    tl = TL()
    for it in items:
        kind = it[0]; tr = it[-1] if isinstance(it[-1], tuple) else ("cut", 0)
        if kind == "music":
            tl.music.append((it[1], tl.end() - (tl.segs[-1]["tr"][1] if tl.segs else 0))); continue
        if kind == "snap":
            s = dict(it[1]); s["type"] = "snap"; s["sfx"] = "shutter"; tl.add(s, tr); overlays_for(tl, s); continue
        if kind == "shot":
            s = shot_seg(it[1], it[1]["dur"]); tl.add(s, tr); overlays_for(tl, s)
        elif kind in ("sync", "sync2", "tri"):
            o = dict(it[1]); keys = o.pop("keys", None) or [o.pop("key")]
            nosub = o.pop("nosub", False)
            cover = o.pop("cover", []); a, dur = o["a"], o["dur"]
            # pieces
            pieces, x = [], a
            for c0, c1, cs in cover:
                if c0 > x - a: pieces.append(("clip", x, c0 - (x - a)))
                pieces.append(("cover", cs, c1 - c0)); x = a + c1
            if a + dur > x: pieces.append(("clip", x, a + dur - x))
            first = None
            for j, p in enumerate(pieces):
                last = j == len(pieces) - 1
                if p[0] == "clip":
                    s = dict(o); s["type"] = "tri" if kind == "tri" else "clip"; s["a"] = p[1]; s["dur"] = p[2]
                    for k in ("kw", "kwy", "tag", "chapter"): s.pop(k, None)
                else:
                    s = shot_seg(p[1], p[2])
                s = tl.add(s, tr if last else ("cut", 0))
                if first is None: first = s
            g0 = first["t0"]
            for key in keys:
                al = align.aligned(key, run)
                if al: wav, subs, vend = al; vdur = max(dur, vend + 0.3)   # never cut a sentence short
                else: wav, subs = sync_audio(key); vdur = dur
                tl.voice.append((wav, 0.0, vdur, g0))
                for text, x0, x1 in subs:
                    if not nosub and text: tl.subs.append((text, g0 + max(x0, 0), g0 + min(x1, vdur), "talk"))
            span = dict(tr=tl.segs[-1]["tr"], t0=g0, dur=tl.segs[-1]["t0"] + tl.segs[-1]["dur"] - g0, **{k: o[k] for k in ("kw", "kwy", "tag", "chapter") if k in o})
            overlays_for(tl, span)
        elif kind == "run":
            keys, shots = it[1], it[2]
            clips = [free_audio(k) for k in keys]; gap = 0.35
            L = sum(c[1] for c in clips) + gap * (len(clips) - 1)
            in_d = tl.segs[-1]["tr"][1] if tl.segs else 0
            n = len(shots); itr = ("dissolve", 0.45) if n < 6 else None
            inner = [shots[i].get("tr") or itr or (("zoom", 0.35) if i % 2 == 0 else ("dissolve", 0.35)) for i in range(n - 1)]
            lead = max(0.45, in_d + 0.1)
            T = lead + L + 0.5 + tr[1]
            P = sum(s["dur"] for s in shots); ov = sum(x[1] for x in inner)
            need = T + ov
            tot = max(need, min(P, need + 1.0), 2.0 * n + ov)
            g0 = None
            for i, c in enumerate(shots):
                d = tot * c["dur"] / P
                s = shot_seg(c, d); s = tl.add(s, inner[i] if i < n - 1 else tr); overlays_for(tl, s)
                if g0 is None: g0 = s["t0"]
            t = g0 + lead
            for wav, Lk, lines, style in clips:
                tl.voice.append((wav, 0, Lk, t))
                for text, x0, x1 in lines: tl.subs.append((text, t + x0, t + x1, style))
                t += Lk + gap
        elif kind == "dot":
            o = dict(it[1]); pre = o.get("pre"); P = 0.0
            if pre: P = pre["approach"][1] - pre["approach"][0] + (pre["lift"][1] - pre["lift"][0]) / pre["lift_speed"] + (pre["lift"][1] - pre["lift"][0]) / pre["slam_speed"]
            s = dict(type="dot", src=o["src"], a=o["a"], slow=o["slow"], hold=o["hold"], pre=pre, P=P,
                     dur=P + o["dur"] * o["slow"] + o["hold"])
            s = tl.add(s, tr); hit = s["t0"] + P
            tl.sfx.append(("tap", 0, 1.5, hit - 0.02, -17)); tl.sfx.append(("hit", 0, 4.0, hit - 0.02, -20))
            tl.ov.append(("final", hit + 1.0, s["t0"] + s["dur"] - tr[1] - 0.1, o["title"]))
            tl.hit_at = hit
            if tl.music and tl.music[-1][0] == "m7_tail": tl.music[-1] = ("m7_tail", hit - 0.05)
        elif kind == "card":
            s = tl.add(dict(type="card", dur=it[1]), tr); tl.ov.append(("credits", s["t0"] + 0.3, s["t0"] + s["dur"] - 0.2, (it[2], it[3])))
        if limit and tl.end() > limit: break
    for s in tl.segs:
        if s["tr"][0] in ("whip", "zoom"):
            tl.sfx.append(("whoosh", 0, 0.96, s["t0"] + s["dur"] - s["tr"][1] - 0.25, -20 if s["tr"][0] == "whip" else -26))
    tl.total = tl.end()
    return tl

# ---------------- picture ----------------
def ease(N): return f"(0.5-0.5*cos(PI*min(on/{max(N-1,1)},1)))"

def move_vf(move, d, base_zoom=1.0):
    N = int(round(d * FPS)); e = ease(N)
    if move == "in": z = f"{base_zoom}+0.07*{e}"; x = "iw/2-(iw/zoom/2)"
    elif move == "out": z = f"{base_zoom}+0.07*(1-{e})"; x = "iw/2-(iw/zoom/2)"
    elif move == "left": z = f"{base_zoom}+0.09"; x = f"(iw-iw/zoom)*(1-{e})"
    elif move == "right": z = f"{base_zoom}+0.09"; x = f"(iw-iw/zoom)*{e}"
    else: z = f"{base_zoom}+0.025*{e}"; x = "iw/2-(iw/zoom/2)"
    return (f"scale=3840:2160:flags=bicubic,zoompan=z='{z}':x='{x}':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}")

GRADE = "eq=contrast=1.05:saturation=1.10:gamma=0.98,vignette=angle=PI/5.5"

def speed_vf(sp):
    if abs(sp - 1) < 1e-3: return []
    if sp < 1:  # optical-flow slow motion (frame interpolation)
        return [f"minterpolate=fps={FPS/sp:.3f}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1", f"setpts=PTS/{sp:.4f}", f"fps={FPS}"]
    return [f"setpts=PTS/{sp:.4f}", f"fps={FPS}"]

def render(i, s):
    out = f"{SEG}/s{i:03d}.mp4"; d = s["dur"]
    key = json.dumps({k: s.get(k) for k in ("type", "src", "a", "dur", "speed", "move", "cols", "slow", "hold", "crop", "pre")}, sort_keys=True)
    if os.path.exists(out) and os.path.exists(out + ".k") and open(out + ".k").read() == key: return out
    if s["type"] == "snap":
        N = int(round(d * FPS)) + 2
        cr = ""
        if s.get("crop"):
            cx, cy, z = s["crop"]; cw, ch = int(1920 / z) // 2 * 2, int(1080 / z) // 2 * 2
            cr = f"crop={cw}:{ch}:{min(max(int(cx*1920-cw/2),0),1920-cw)}:{min(max(int(cy*1080-ch/2),0),1080-ch)},scale=1920:1080,"
        fc = (f"[0:v]trim=end_frame=1,{cr}{GRADE},loop=loop={N}:size=1:start=0,setpts=N/{FPS}/TB,split[a][b];"
              f"[a]boxblur=40:2,eq=brightness=-0.18:saturation=0.6[bg];"
              f"[b]scale=1400:788,pad=1444:832:22:22:color=0xF4F1EA,format=rgba,"
              f"rotate=a='-0.05+0.03*min(t/{d:.2f},1)':c=none:ow=rotw(0.06):oh=roth(0.06)[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2-10:format=auto,format=yuv420p,eq=brightness=0.45:enable='lt(n,2)',trim=duration={d:.3f}[v]")
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['a']:.3f}", "-i", stab(s["src"]), "-filter_complex", fc, "-map", "[v]", "-t", f"{d:.3f}"] + ENC + [out])
    elif s["type"] == "card":
        run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x0d1b2a:s={W}x{H}:r={FPS}:d={d:.3f}",
             "-vf", "vignette=angle=PI/4", "-t", f"{d:.3f}"] + ENC + [out])
    elif s["type"] == "tri":
        ins, fc = [], []
        for j, (src, ss, cx, zoom) in enumerate(s["cols"]):
            ins += ["-ss", f"{ss + (s['a'] if src == s['src'] else 0):.3f}", "-i", stab(src)]
            crop = f"crop=640:1080:{int(cx*1920-320)}:0" if zoom == 1.0 else f"crop=427:720:{int(cx*1920-213)}:87,scale=640:1080"
            fc.append(f"[{j}:v]{crop},setsar=1,trim=duration={d:.3f},setpts=PTS-STARTPTS[c{j}]")
        fc.append(f"[c0][c1][c2]hstack=3,{move_vf('in', d)},drawbox=x=638:y=0:w=4:h=ih:color=white@0.9:t=fill,"
                  f"drawbox=x=1278:y=0:w=4:h=ih:color=white@0.9:t=fill,{GRADE}[v]")
        run(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[v]", "-t", f"{d:.3f}"] + ENC + [out])
    elif s["type"] == "dot":
        sl = s["slow"]; P = s.get("P", 0.0); dd = d - P; N = int(round(dd * FPS))
        # impact: punch-in that settles fast, then a slow push; 2-frame flash
        z = f"1+0.14*pow(max(0,1-on/9),2)+0.06*(0.5-0.5*cos(PI*min(on/{N},1)))"
        vf = [f"minterpolate=fps={FPS*sl}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1", f"setpts=PTS*{sl}", f"fps={FPS}",
              f"tpad=stop_mode=clone:stop_duration={s['hold']}", "scale=3840:2160",
              f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}",
              "eq=brightness=0.28:contrast=1.15:enable='lt(n,2)'", GRADE]
        if not P:
            run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['a']:.3f}", "-i", stab(s["src"]), "-vf", ",".join(vf), "-t", f"{d:.3f}"] + ENC + [out])
        else:
            pr = s["pre"]; src = stab(pr["src"]); a0, a1 = pr["approach"]; l0, l1 = pr["lift"]
            fc = (f"[0:v]trim={a0}:{a1},setpts=PTS-STARTPTS,{move_vf('in', a1 - a0, 1.05)},{GRADE}[pa];"
                  f"[0:v]trim={l0}:{l1},setpts=PTS-STARTPTS,minterpolate=fps={FPS/pr['lift_speed']:.0f}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
                  f"setpts=PTS/{pr['lift_speed']},fps={FPS},scale=2112:1188,crop=1920:1080,{GRADE}[pl];"
                  f"[0:v]trim={l0}:{l1},setpts=PTS-STARTPTS,reverse,setpts=PTS/{pr['slam_speed']},fps={FPS},scale=2112:1188,crop=1920:1080,"
                  f"tmix=frames=3,{GRADE}[ps];"
                  f"[1:v]trim=start={s['a']},setpts=PTS-STARTPTS,{','.join(vf)},trim=duration={dd:.3f}[pd];"
                  f"[pa][pl][ps][pd]concat=n=4:v=1:a=0,setsar=1[v]")
            run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", stab(s["src"]), "-filter_complex", fc, "-map", "[v]", "-t", f"{d:.3f}"] + ENC + [out])
    else:
        sp = s.get("speed", 1.0); span = d * sp + 0.2
        cr = []
        if s.get("crop"):
            cx, cy, z = s["crop"]; cw, ch = int(1920 / z) // 2 * 2, int(1080 / z) // 2 * 2
            x = min(max(int(cx * 1920 - cw / 2), 0), 1920 - cw); y = min(max(int(cy * 1080 - ch / 2), 0), 1080 - ch)
            cr = [f"crop={cw}:{ch}:{x}:{y}", "scale=1920:1080:flags=lanczos"]
        vf = cr + speed_vf(sp) + [f"tpad=stop_mode=clone:stop_duration=1", move_vf(s.get("move", "in"), d), GRADE]
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['a']:.3f}", "-t", f"{span:.3f}", "-i", stab(s["src"]),
             "-vf", ",".join(vf), "-t", f"{d:.3f}"] + ENC + [out])
    open(out + ".k", "w").write(key)
    return out

def piece_cmds(tl):
    """body pieces + transition pieces"""
    segs = tl.segs; jobs = []; files = []
    for i, s in enumerate(segs):
        in_d = segs[i - 1]["tr"][1] if i else 0; out_d = s["tr"][1]
        body = f"{SEG}/b{i:03d}.mp4"
        jobs.append(["ffmpeg", "-v", "error", "-y", "-ss", f"{in_d:.3f}", "-i", f"{SEG}/s{i:03d}.mp4", "-t", f"{s['dur']-in_d-out_d:.3f}"] + ENC + [body])
        files.append(body)
        if out_d > 0 and i + 1 < len(segs):
            t = f"{SEG}/t{i:03d}.mp4"; typ = s["tr"][0]; dd = out_d
            A = ["-ss", f"{s['dur']-dd:.3f}", "-i", f"{SEG}/s{i:03d}.mp4", "-t", f"{dd:.3f}", "-i", f"{SEG}/s{i+1:03d}.mp4"]
            if typ == "dissolve": fc = f"[0:v][1:v]xfade=transition=fade:duration={dd}:offset=0[v]"
            elif typ == "fadeblack": fc = f"[0:v][1:v]xfade=transition=fadeblack:duration={dd}:offset=0[v]"
            elif typ == "whip": fc = f"[0:v][1:v]xfade=transition=slideleft:duration={dd}:offset=0,tmix=frames=5,rgbashift=rh=-12:bh=12[v]"
            elif typ == "flash": fc = f"[0:v][1:v]xfade=transition=fadewhite:duration={dd}:offset=0[v]"
            elif typ == "leak":
                h = dd / 2
                fc = (f"[0:v][1:v]xfade=transition=fade:duration={dd}:offset=0,format=gbrp[x];"
                      f"gradients=s={W}x{H}:r={FPS}:d={dd}:c0=0xFFB050:c1=0xFF5A1E:c2=0x000000:c3=0x000000:nb_colors=4:type=radial:speed=0.12:seed={i}:"
                      f"x0=1500:y0=200:x1=300:y1=900,gblur=sigma=60,fade=t=in:st=0:d={h:.3f},fade=t=out:st={h:.3f}:d={h:.3f},format=gbrp[l];"
                      f"[x][l]blend=all_mode=screen,format=yuv420p,trim=duration={dd}[v]")
            elif typ == "zoom":
                N = int(round(dd * FPS)); e = f"(on/{N})*(on/{N})"; e2 = f"(1-(1-on/{N})*(1-on/{N}))"
                fc = (f"[0:v]trim=duration={dd},zoompan=z='1+0.6*{e}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}[a];"
                      f"[1:v]trim=duration={dd},zoompan=z='1.35-0.35*{e2}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}[b];"
                      f"[a][b]xfade=transition=fade:duration={dd}:offset=0,tmix=frames=4[v]")
            jobs.append(["ffmpeg", "-v", "error", "-y"] + A + ["-filter_complex", fc, "-map", "[v]", "-t", f"{dd:.3f}"] + ENC + [t])
            files.append(t)
    return jobs, files

# ---------------- ASS overlays ----------------
def ass_t(x): h = int(x // 3600); m = int(x % 3600 // 60); s = x % 60; return f"{h}:{m:02d}:{s:05.2f}"
def write_ass(tl, path):
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Talk,{FONT},54,&H00FFFFFF,&H00FFFFFF,&H00101010,&H96000000,0,0,0,0,100,100,1,0,1,2.6,1.5,2,80,80,64,1
Style: Narr,{FONT},54,&H00B4E6F7,&H00FFFFFF,&H00101010,&H96000000,0,0,0,0,100,100,1,0,1,2.6,1.5,2,80,80,64,1
Style: Tag,{FONT},34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,2,0,3,10,0,7,70,70,56,1
Style: Chapter,{SERIF},92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,10,0,1,3,4,5,80,80,80,1
Style: Title,{SERIF},100,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,8,0,1,3,5,5,80,80,80,1
Style: KW,{KWFONT},150,&H0078D8F8,&H00FFFFFF,&H00141414,&H64000000,0,0,0,0,100,100,6,0,1,4,5,5,80,80,80,1
Style: Card,{KWFONT},68,&H00202020,&H00FFFFFF,&H0078D8F8,&H0078D8F8,0,0,0,0,100,100,4,0,3,18,0,9,70,70,70,1
Style: Band,{FONT},10,&H8C000000,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Cred,{SERIF},44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,0,0,8,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    def E(layer, a, b, style, text): ev.append(f"Dialogue: {layer},{ass_t(a)},{ass_t(b)},{style},,0,0,0,,{text}")
    for text, a, b, kind in sorted(tl.subs, key=lambda x: x[1]):
        E(1, a, b, "Narr" if kind == "narr" else "Talk", "{\\fad(120,120)}" + text)
    for kind, a, b, text in tl.ov:
        if kind == "tag":
            E(2, a, b, "Tag", "{\\fad(300,300)\\move(40,56,70,56,0,500)}" + text)
        elif kind == "chapter":
            no, _, place = text.partition(" · ")
            E(3, a, b, "Band", "{\\fad(350,350)\\an7\\pos(0,380)\\1c&H000000&\\1a&H50&\\bord0\\shad0\\blur30\\p1}m 0 0 l 1920 0 l 1920 400 l 0 400{\\p0}")
            E(4, a, b, "Chapter", "{\\fad(300,350)\\pos(960,450)\\fs44\\fsp30\\c&H0078D8F8&\\t(0,700,\\fsp14)}" + no)
            # per-character staggered reveal
            chars = "".join("{\\alpha&HFF&\\blur10\\t(%d,%d,\\alpha&H00&\\blur0)}%s" % (150 + 70 * k, 450 + 70 * k, c) for k, c in enumerate(place))
            E(4, a, b, "Chapter", "{\\fad(0,350)\\fs108\\move(960,585,960,565,0,900)}" + chars)
            # gold underline sweeping out from the centre
            E(4, a, b, "Band", "{\\fad(0,350)\\an5\\pos(960,650)\\1c&H78D8F8&\\1a&H00&\\bord0\\shad0\\fscx0\\t(300,1100,\\fscx100)\\p1}m 0 0 l 520 0 l 520 3 l 0 3{\\p0}")
            # route map: 5 stations, current one lit, path grows to it
            names = ["陕历博", "西北大学", "大雁塔", "不夜城", "图书馆"]
            idx = {"第一站": 0, "第二站": 1, "第三站": 2, "第四站": 3, "第五站": 4}.get(no, 5)
            xs = [660 + 150 * j for j in range(5)]; y = 715
            E(4, a, b, "Band", "{\\fad(400,350)\\an7\\pos(%d,%d)\\1c&HFFFFFF&\\1a&HA0&\\bord0\\shad0\\p1}m 0 0 l 600 0 l 600 2 l 0 2{\\p0}" % (xs[0], y - 1))
            last = min(idx, 4)
            if last > 0:
                x0 = xs[max(last - 1, 0)]
                E(5, a, b, "Band", "{\\fad(0,350)\\an7\\pos(%d,%d)\\1c&H78D8F8&\\1a&H00&\\bord0\\shad0\\clip(%d,0,%d,1080)\\t(500,1500,\\clip(%d,0,%d,1080))\\p1}m 0 0 l %d 0 l %d 4 l 0 4{\\p0}"
                  % (xs[0], y - 2, xs[0], x0, xs[0], xs[last], xs[last] - xs[0], xs[last] - xs[0]))
            for j, xx in enumerate(xs):
                lit = j <= idx
                col = "&H78D8F8&" if lit else "&HFFFFFF&"; al = "&H00&" if lit else "&H90&"
                delay = 1500 if j == idx else 400
                r = 11 if j == idx else 7
                k = round(r * 0.55)
                circ = f"m 0 {-r} b {k} {-r} {r} {-k} {r} 0 b {r} {k} {k} {r} 0 {r} b {-k} {r} {-r} {k} {-r} 0 b {-r} {-k} {-k} {-r} 0 {-r}"
                E(6, a, b, "Band", "{\\fad(%d,350)\\an7\\pos(%d,%d)\\1c%s\\1a%s\\bord0\\shad0\\p1}" % (delay, xx, y, col, al) + circ + "{\\p0}")
                E(6, a, b, "Cred", "{\\fad(%d,350)\\an8\\pos(%d,%d)\\fs26\\c%s\\alpha%s}" % (delay, xx, y + 20, col, "&H00&" if lit else "&H70&") + names[j])
        elif kind == "title":
            E(4, a, b, "Title", "{\\fad(500,400)\\fscx115\\fscy115\\t(0,1800,\\fscx100\\fscy100)\\blur8\\t(0,600,\\blur0)}" + text)
        elif kind == "kw":
            text, ky = text
            E(3, a, b, "Band", "{\\fad(300,300)\\an7\\pos(0,%d)\\1c&H000000&\\1a&H58&\\bord0\\shad0\\blur30\\p1}m 0 0 l 1920 0 l 1920 220 l 0 220{\\p0}" % (ky - 110))
            E(4, a, b, "KW", "{\\fad(250,350)\\pos(960,%d)\\fscx140\\fscy140\\blur10\\t(0,450,0.6,\\fscx100\\fscy100\\blur0)}" % ky + text)
        elif kind == "card":
            E(4, a, b, "Card", "{\\fad(200,250)\\move(2100,90,1850,90,0,450)}" + text)
        elif kind == "final":
            E(4, a, b, "Title", "{\\fad(700,500)\\pos(960,930)\\fs76\\fsp14\\c&H0078D8F8&\\blur8\\t(0,700,\\blur0)}" + "我们，找到了答案。")
        elif kind == "credits":
            title, lines = text
            E(4, a, b, "Cred", "{\\fad(500,500)\\pos(960,250)\\fs66\\c&H0078D8F8&}" + title)
            for j, ln in enumerate(lines):
                E(4, a + 0.2 * j, b, "Cred", "{\\fad(500,500)\\pos(960,%d)}" % (380 + 90 * j) + ln)
    open(path, "w", encoding="utf8").write(hdr + "\n".join(ev) + "\n")

# ---------------- audio ----------------
def mix_audio(tl, path):
    T = tl.total
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-t", f"{T:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    fc = []; vi = []; n = 1
    for wav, a, d, at in tl.voice:
        cmd += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", wav]; ms = int(at * 1000)
        fc.append(f"[{n}:a]loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[v{n}]"); vi.append(f"[v{n}]"); n += 1
    fc.append("[0:a]" + "".join(vi) + f"amix=inputs={len(vi)+1}:normalize=0:duration=first,asplit=2[voice][sc]")
    # music: each cue from its start to the next cue (+1.5s crossfade), looped if short
    mi = []
    cues = tl.music + [(None, T)]
    for j in range(len(cues) - 1):
        cue, g0 = cues[j]; g1 = min(cues[j + 1][1] + 1.5, T); L = g1 - g0
        cl = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{D}/bgm/{cue}.wav"]))
        cmd += (["-stream_loop", "-1"] if L > cl + 3 else []) + ["-i", f"{D}/bgm/{cue}.wav"]; ms = int(g0 * 1000)
        fo = 2.5 if j == len(cues) - 2 else 1.5
        fc.append(f"[{n}:a]apad,atrim=0:{L:.3f},asetpts=PTS-STARTPTS,loudnorm=I=-21:TP=-3,aresample=48000,aformat=channel_layouts=stereo,"
                  f"afade=in:st=0:d=1.5,afade=out:st={max(L-fo,0):.3f}:d={fo},adelay={ms}|{ms}[m{n}]"); mi.append(f"[m{n}]"); n += 1
    fc.append("[0:a]" + "".join(mi) + f"amix=inputs={len(mi)+1}:normalize=0:duration=first[mus]")
    fc.append("[mus][sc]sidechaincompress=threshold=0.015:ratio=5:attack=30:release=500:makeup=1[duck]")
    si = []
    for name, a, d, at, gain in tl.sfx:
        cmd += ["-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", f"{D}/sfx/{name}.wav"]; ms = int(max(at, 0) * 1000)
        fc.append(f"[{n}:a]loudnorm=I={gain}:TP=-1,aresample=48000,aformat=channel_layouts=stereo,afade=out:st={max(d-0.3,0):.3f}:d=0.3,adelay={ms}|{ms}[x{n}]")
        si.append(f"[x{n}]"); n += 1
    fc.append("[voice][duck]" + "".join(si) + f"amix=inputs={len(si)+2}:normalize=0:duration=first,alimiter=limit=0.9[a]")
    run(cmd + ["-filter_complex", ";".join(fc), "-map", "[a]", "-ar", "48000", path])

def finish(tl, name, jobs=3):
    with ThreadPoolExecutor(jobs) as ex: list(ex.map(lambda x: render(*x), enumerate(tl.segs)))
    pj, files = piece_cmds(tl)
    with ThreadPoolExecutor(jobs) as ex: list(ex.map(run, pj))
    lst = f"{SEG}/{name}.txt"; open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    ass = f"{SEG}/{name}.ass"; write_ass(tl, ass)
    wav = f"{SEG}/{name}.wav"; mix_audio(tl, wav)
    out = f"{OUT}/{name}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-vf", f"noise=c0s=5:c0f=t,ass={ass}", "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])
    def ts(x): return f"{int(x//3600):02d}:{int(x%3600//60):02d}:{x%60:06.3f}".replace(".", ",")
    with open(f"{OUT}/{name}.srt", "w", encoding="utf8") as f:
        for i, (text, a, b, _) in enumerate(sorted(tl.subs, key=lambda x: x[1])): f.write(f"{i+1}\n{ts(a)} --> {ts(b)}\n{text}\n\n")
    print(f"-> {out}  {tl.total:.1f}s  {len(tl.segs)} segs")
