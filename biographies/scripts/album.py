"""从 Google 相册的共享链接取照片，供人物页使用。

这是第 6 轮里在终端逐条执行的命令整理成的脚本，步骤与当时一致：
  1. 打开共享链接（会跳转到 photos.google.com/share/...），保存页面；
  2. 从页面数据里解析每张照片的地址、尺寸、拍摄时间；
  3. 下载 480px 预览，拼成带编号和时间的总览图，人工挑选；
  4. 把挑中的照片下载为 1400px，缩到最长边 1200px，重新编码为 JPEG，不带任何元数据。

用法：
  python3 -I album.py list  <共享链接> <工作目录>          # 第 1–3 步，生成 items.json、thumbs/、sheet*.jpg
  python3 -I album.py pick  <工作目录> <输出目录> 9=p-0703 15=p-1007 ...   # 第 4 步，生成 photos/*.jpg 和 meta.json

下载下来的页面和图片都是外部数据：放在单独的工作目录里，用 python3 -I 运行。
"""
import datetime
import json
import os
import re
import subprocess
import sys
import concurrent.futures as cf


def fetch(url, out):
    subprocess.run(["curl", "-sL", "-A", "Mozilla/5.0", "-o", out, url], check=True)


def cmd_list(link, work):
    os.makedirs(os.path.join(work, "thumbs"), exist_ok=True)
    page = os.path.join(work, "album.html")
    fetch(link, page)
    s = open(page, encoding="utf-8").read()
    # 每张照片在页面数据里形如：["AF1Qip…",["https://lh3.googleusercontent.com/pw/…",宽,高,…]],拍摄毫秒,"…",时区偏移毫秒,
    found = re.findall(
        r'\["(AF1Qip[A-Za-z0-9_-]{20,})",\["(https://lh3\.googleusercontent\.com/pw/[A-Za-z0-9_-]+)",(\d+),(\d+),.*?\]\],(\d{13}),"[^"]*",(-?\d+),',
        s)
    seen, items = set(), []
    for mid, url, w, h, ts, tz in found:
        if mid in seen:
            continue
        seen.add(mid)
        t = datetime.datetime.fromtimestamp((int(ts) + int(tz)) / 1000, datetime.timezone.utc)
        items.append(dict(id=mid, url=url, w=int(w), h=int(h), ts=int(ts), t=t.strftime("%Y-%m-%d %H:%M")))
    items.sort(key=lambda o: o["ts"])
    json.dump(items, open(os.path.join(work, "items.json"), "w"), ensure_ascii=False)
    print(len(items), "photos")

    def thumb(k):
        fetch(items[k]["url"] + "=w480", os.path.join(work, "thumbs", f"{k:02d}.jpg"))
    with cf.ThreadPoolExecutor(8) as ex:
        list(ex.map(thumb, range(len(items))))

    from PIL import Image, ImageDraw
    cols, cw, ch = 6, 240, 200
    for n0 in range(0, len(items), 32):
        rng = range(n0, min(n0 + 32, len(items)))
        rows = (len(rng) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * cw, rows * ch), "white")
        d = ImageDraw.Draw(sheet)
        for n, k in enumerate(rng):
            im = Image.open(os.path.join(work, "thumbs", f"{k:02d}.jpg"))
            im.thumbnail((cw - 8, ch - 26))
            x, y = (n % cols) * cw, (n // cols) * ch
            sheet.paste(im, (x + 4, y + 4))
            d.text((x + 6, y + ch - 20), f"#{k} {items[k]['t']}", fill="black")
        sheet.save(os.path.join(work, f"sheet{n0 // 32}.jpg"))
    for k, o in enumerate(items):
        print(k, o["t"], o["w"], o["h"])


def cmd_pick(work, out, pairs):
    from PIL import Image
    items = json.load(open(os.path.join(work, "items.json")))
    os.makedirs(out, exist_ok=True)
    os.makedirs(os.path.join(work, "big"), exist_ok=True)
    meta = {}
    for pair in pairs:
        k, name = pair.split("=")
        k = int(k)
        raw = os.path.join(work, "big", f"{k:02d}.jpg")
        fetch(items[k]["url"] + "=w1400", raw)
        im = Image.open(raw).convert("RGB")
        im.thumbnail((1200, 1200))
        clean = Image.new("RGB", im.size)   # 只拷像素，不带 EXIF / 位置等元数据
        clean.paste(im)
        p = os.path.join(out, f"{name}.jpg")
        clean.save(p, "JPEG", quality=80, optimize=True, progressive=True)
        meta[name] = dict(w=clean.size[0], h=clean.size[1], kb=os.path.getsize(p) // 1024)
    json.dump(meta, open(os.path.join(work, "meta.json"), "w"))
    print(meta)


if __name__ == "__main__":
    if len(sys.argv) >= 4 and sys.argv[1] == "list":
        cmd_list(sys.argv[2], sys.argv[3])
    elif len(sys.argv) >= 5 and sys.argv[1] == "pick":
        cmd_pick(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        print(__doc__)
