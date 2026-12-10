import re, hashlib, os, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art

ROOT = "/home/user/biographies/chen-chengfeng"
DIARY = ROOT + "/diary"

# ---------- assets: content-hashed copies ----------
def hashed(name, ext):
    src = f"{DIARY}/{name}.{ext}"
    data = open(src, "rb").read()
    h = hashlib.md5(data).hexdigest()[:12]
    for old in glob.glob(f"{DIARY}/{name}.*.{ext}"):
        os.remove(old)
    open(f"{DIARY}/{name}.{h}.{ext}", "wb").write(data)
    return f"{name}.{h}.{ext}"

CSS = hashed("diary", "css")
JS = hashed("leaf", "js")

# ---------- pronoun lens ----------
HER = {"我": "她", "你": "他", "我们": "他们"}   # 她写的正面：我=她，你=他
HIS = {"我": "他", "你": "她", "我们": "他们"}   # 他写的背面：我=他，你=她

def pr(text, m):
    return re.sub(r"〔(.+?)〕", lambda g: f'<span class="pr" data-s="{g.group(1)}" data-t="{m[g.group(1)]}">{g.group(1)}</span>', text)

def paras(lines, m):
    return "".join(f"<p>{pr(l, m)}</p>" for l in lines)

# ---------- leaves ----------
# date_html, title, time, front_kind, front[], back_kind, back[(type,text)], notes[(kind,label,text)]
L = []
def leaf(id, month, date, title, tc, fk, front, bk=None, back=None, notes=(), guess=False):
    L.append(dict(id=id, month=month, date=date, title=title, tc=tc, fk=fk, front=front, bk=bk, back=back or [], notes=list(notes), guess=guess))

GUESS = ("soft", "这一页的月份", "录音里，这一页念的是“十月”。可按她翻页的顺序，它该落在十一月。")

leaf("d0000", "0", "扉页", "写在第一页的话", "00:00:02", "转述",
     ["〔我〕很少在日记的第一页落笔，这一句，〔我〕想了很久。初二以前，〔我〕是个心很淡的人，什么都觉得可有可无，大概就像现在的〔你〕。后来遇见了闺蜜，是她一点一点教会〔我〕，怎样把一个人放在心上。",
      "这样的用心太费力气，所以只肯给很少的人：〔你〕，闺蜜，白一兰。本子〔我〕只写正面，背面空着，留给〔你〕。"],
     "原话", [("said", "我不用关心它的本意，只用关心它在我脑海里到底是什么感觉。"),
              ("text", "说的是那句“当时明月在”。前一天夜里，它忽然浮了上来。"),
              ("aside", "〔我〕想起〔你〕画过的那幅烟花，满天烟火，中间只剩下两个人。")],
     [("soft", "页角的数字", "每一页的角上，记着那晚的录音走到了第几分钟。两个半小时，从扉页一直翻到最后一页。")])

leaf("d0921", "9", "09 / 21", "戒指，与没说出口的话", "00:06:28", "转述",
     ["那天〔你〕在群里发了数字庭院的链接。〔我〕点进去，看见了其中一条。那时〔我〕刚从江西回来，戒指就在手边，可〔我〕知道，〔你〕心里还住着王雪。",
      "〔我〕想，说出口又能怎样呢。〔你〕点头也好，摇头也罢，底下藏着的都是同一句话：〔你〕不喜欢〔我〕。"],
     "原话", [("said", "现在对很多人，都已经淡了。")])

leaf("d1007", "10", "10 / 07", "高铁上的那封信", "00:10:03", "原话",
     ["信是用第二人称写的：<q>笔墨落于纸页，所有遥不可及的思念都借那封信奔赴到了你面前……羡慕那些文字，可以落在你的掌间。</q>最要紧的那一句，〔我〕藏在了最后。",
      "高铁上并排的两个座位，满车厢都是人，可那一刻，好像只剩下〔我们〕。信递出去的那天，〔我〕亲手戳破了自己最后一点幻想。"],
     "原话", [("said", "更多时候是空白，少部分时间在考虑怎么拒绝。"),
              ("text", "可回答的开头两个字，是“可以”，不是“不可以”。"),
              ("said", "因为没有经验。")],
     [("soft", "原句", "引号里，是那封信的原文。")])

leaf("d1008", "10", "10 / 08", "打印机，与“两个月”", "00:13:04", "转述",
     ["把打印机拿给〔你〕的那天，〔我〕一半欢喜，一半难过。欢喜的是，终于有了一起吃饭、一起出门的理由；难过的是，〔我〕知道自己在骗自己。",
      "走到 1 号楼之前，〔我〕一遍遍问自己：喜欢一个不喜欢自己的人，到底值不值得。可〔你〕一站到面前，这些问题就全散了。现在〔我〕很确定，〔我〕没有不甘心。争不到，只是自己还不够好。"],
     "转述", [("said", "两个月。"), ("text", "那天在 1 号楼前，许下的期限。")])

leaf("d1025", "10", "10 / 25", "生日，第一次牵手", "00:23:26", "转述",
     ["〔我〕周日向来不出校门，那是一周里唯一能喘口气的日子。可那天是生日，〔我〕想和〔你〕一起过。",
      "饭不好吃，咖啡不好喝，天也阴着，〔我〕一直觉得那天被〔我〕搞砸了。下了地铁，〔我们〕像两个挨得很近的陌生人。〔我〕鼓起勇气，牵住了〔你〕的手。"],
     "原话", [("said", "挺成功的。"), ("said", "当时没感觉。"),
              ("text", "吃饭之前，心一直隔着一点距离；看见那些建筑的时候，才真的开心起来。从前总是一个人在付出，需要回应的时候，身边空空的。那天，刚好有人带来了一点暖。"),
              ("aside", "原来是从一个动作，慢慢走进了心里。")])

leaf("d1028", "10", "10 / 28", "贝果", "00:29:54", "转述",
     ["〔我〕不爱吃零食，也很少尝新。只是不知道〔你〕喜欢什么，想着，也许是吃的吧。",
      "贝果也好，芦荟胶也好，都只是借口。有了借口，〔我〕就能心安理得地，多占用〔你〕一点时间。"],
     "原话", [("said", "现在也并没有找到感兴趣的事情。"), ("aside", "不许否定那时候的自己。")])

leaf("d1029", "10", "10 / 29", "充电宝，33 路", "00:33:52", "转述",
     ["那天没有见面，只在微信上说了话。记得住的只有两样：一个充电宝，一趟 33 路。",
      "那时〔我〕其实已经想开了，想慢慢来。可〔你〕说过“两个月”，〔我〕只好快一点。怕期限一到，一切就戛然而止，连再争取一次的机会都没有。"])

leaf("d1031", "10", "10 / 31", "终点线", "00:36:04", "转述",
     ["跑步那天，〔我〕站在终点等〔你〕。〔你〕冲过来的时候，人都有些恍惚了，〔我〕伸手扶住了〔你〕。",
      "其实〔我〕自己刚跑完八百米，累得快站不住，可不想让〔你〕看见。后来一个人走了三公里，才慢慢缓过来。"],
     "转述", [("said", "被扶住的时候，挺舒适的。")])

leaf("d1101", "11", "11 / 01 — 02", "《赤壁赋》，与一条路走到黑", "00:39:52", "转述",
     ["〔你〕说宿舍待不住，心里难受，〔我们〕就出去吃饭。〔我〕看得出来，〔你〕很难受，只是不知道该怎么面对。",
      "那天〔我〕疼得直不起腰，心里却拿定了主意：一条路走到黑，死缠烂打。两个月过完，就从头再追一遍。第二天清早六点醒来，〔我〕想起《赤壁赋》，忽然觉得，昨天的决定没有错。"],
     notes=[GUESS], guess=True)

leaf("d1103", "11", "11 / 03 — 04", "课表，与那场电影", "00:46:10", "转述",
     ["〔你〕把课表和考试时间发给了〔我〕。〔我〕偷偷把它当成一种许可：许〔我〕走进〔你〕的日子里。那时候，〔我们〕还只是很要好的朋友。",
      "看电影那天，〔我〕本来想写一句：吃什么不重要，重要的是坐在〔你〕身边。"],
     "原话", [("said", "有来有往才能谈。"), ("text", "其实也想看那部电影，只是觉得正片不如那几个片段好看。看着看着，睡着了。")],
     [GUESS], guess=True)

leaf("d1106", "11", "11 / 06", "那只伸过来的手", "00:50:24", "转述",
     ["电影里问：<q>如果你知道这段感情一定会结束，你还会不会选择认识那个人？</q>〔我〕的答案是：所有的相遇都是结果，不是开始。能见面的时候，就好好见面；能拥抱的时候，就别犹豫。",
      "就在那场电影里，〔你〕第一次主动伸出手来，牵住了〔我〕。〔我〕把这一天，记成了一块里程碑。"],
     "留白", [("more", '<a href="back/#b-film">这道题，他的回答写在十二月的背面 ↗</a>')],
     [GUESS], guess=True)

leaf("d1108", "11", "11 / 08", "办公室的沙发", "00:53:08", "转述",
     ["在办公室赶项目的时候，〔你〕在沙发上第一次靠过来，抱住了〔我〕。〔我〕猜，看完那场电影以后，〔你〕已经接受了。只是不知道，〔你〕是认定了这个怀抱是〔我〕，还是恰好〔我〕在身边。〔我〕悄悄给自己估了个数：有可能，但不到八成。",
      "第二天〔你〕先走，〔我〕去送。明明累极了，抱一下，就不累了。"],
     notes=[GUESS], guess=True)

leaf("d1111", "11", "<del>10 / 10</del> <ins>11 / 11</ins>", "芦荟胶，宿舍楼下", "00:16:45", "转述",
     ["李梦生日那晚，十点多回来，〔你〕递给〔我〕一支芦荟胶。〔我〕拿“去接〔你〕”当借口。没有理由的靠近，〔你〕那时候，大概是抗拒的吧。",
      "也是那一晚，在宿舍楼下，〔我〕第一次抱了〔你〕。"],
     "转述", [("said", "或许当时已经不抵触了。"),
              ("text", "大一的时候，别人送的东西一概不收，拿人手短。后来，才慢慢收下了。"),
              ("said", "只是帮了一下。"), ("text", "从认识的人身边走过，对方什么也没问。")],
     [("own", "她自己改的", "本子上写的是 10 月 10 日，夹在 10 / 08 后面。翻到这里她才想起来，是 11 月 11 日那个晚上。")])

leaf("d1112", "11", "11 / 12", "告白，与初雪", "01:16:59", "转述",
     ["喜欢一个人，是会觉得亏欠的。所以〔我〕想要一点仪式感。〔我〕在等<del>一场初雪</del><ins>一段正式的告白</ins>。",
      "初雪没有等到，花先到了。告白，等到了今天这一页。"],
     notes=[("own", "她自己改的", "“等待一场初雪”是笔误。她想写的，是“一段正式的告白”。"), GUESS], guess=True)

leaf("d1117", "11", "11 / 17", "第三个愿望", "01:16:59", "转述",
     ["从 10 月 7 日那封信算起，已经四十天了。",
      "〔我〕许下第三个愿望：不要伤心，不要生病，不要有别的什么。"],
     notes=[GUESS], guess=True)

leaf("d1118", "11", "11 / 18", "酸奶给你", "01:25:34", "转述",
     ["吃完饭，〔你〕随口说了一句：“酸奶给你。”",
      "下意识说出口的话，才最真。"],
     notes=[GUESS], guess=True)

leaf("d1122", "11", "11 / 22", "黑客松的会", "01:25:34", "转述",
     ["在食堂，在 1 号楼前，〔你〕和别人聊工作，聊大人的事，〔我〕站在旁边，一句也插不上。",
      "后来，〔你〕叫〔我〕一起去开黑客松的会。那一刻〔我〕觉得，自己终于走进了〔你〕的世界。"],
     notes=[GUESS], guess=True)

leaf("d1124", "11", "11 / 24", "含蓄", "01:50:14", "转述",
     ["误会，常常是因为两个人都说得太含蓄。可含蓄，并不代表不珍惜，也不代表不坦诚。",
      "〔我们〕都盼着对方能猜中心思，可猜出来的，总和想的差那么一点。差得多了，就开始怀疑默契，怀疑感情。"],
     notes=[GUESS], guess=True)

leaf("d1126", "11", "11 / 26", "项链", "01:57:53", "转述",
     ["〔我〕大概永远学不会坦白地说出自己想要什么。伸手要东西会难为情，就装作不需要，却又盼着有人能看穿，把玫瑰小心翼翼地，送给那个下意识的人。",
      "〔我〕并不缺一条项链，只是想要一件〔你〕送的礼物。见面时的一杯奶茶，从口袋里摸出来的一把糖，一个主动的拥抱，一次主动的牵手，都算。"],
     notes=[GUESS], guess=True)

leaf("d1127", "11", "11 / 27", "那一天", "02:04:31", "转述",
     ["早八的马原课，〔我〕昏昏沉沉睡过了三节，头疼，眼前发蓝。十一点回到宿舍，越睡越难受，嗓子疼，屋子在眼前打转。下午四点爬下床，冲了一包感冒灵，等梦婷回来。烧得迷迷糊糊，一直做同一个梦，什么东西都在无限变大。终于绷不住，哭了，去挂了急诊，吊了两瓶盐水。",
      "那天觉得，身边一个人也没有。收到的回复都是句号，心一点一点凉下去。〔我〕想，这病大概是心里压出来的；又怪自己闹脾气，太矫情。那天〔你〕十点就睡了，〔我〕却想了一万种可能。"],
     "留白", [("more", '<a href="back/#b-1127">这一页的背面，他写在了十二月 ↗</a>')])

leaf("dlast", "11", "最后一页", "何止七次", "02:19:13", "原话",
     ["用第二人称写，是因为跳不出来，只能站在自己心里写；用第三人称写，是想逼自己退后一步，像个局外人那样看。",
      "结尾写的是：每天想〔你〕，何止七次。写到这里手抖了，总觉得结尾不够好。",
      "最后一句是：〔我〕喜欢〔你〕。"],
     "原话", [("said", "整个细胞都在为你欢呼。")],
     [("soft", "人称", "页面上方那个人称的开关，就是从这一页长出来的。")])



# ---------- 照片：贴在页边的相片 ----------
import json as _json
PMETA = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "album", "meta.json")))
PHOTO = {
    "d0000": ("p-0703", "07 / 03 · 那时，还只叫学长", -3),
    "d1007": ("p-1007", "10 / 07 · 信递出去的那天下午", 2.5),
    "d1025": ("p-1025", "10 / 25 · 生日", -2),
    "d1031": ("p-1030", "10 / 30 · 两个人", 3),
    "d1106": ("p-1106", "11 / 06 · 看电影的那晚", -2.5),
    "d1111": ("p-1111", "11 / 11 · 落叶拼成的心", 2),
    "d1112": ("p-flowers", "11 / 29 · 初雪没等到，花到了", -3),
    "dlast": ("p-1129a", "11 / 29 · 翻日记的那天", 2.5),
    "b-film": ("p-shadows", "11 / 29 · 两道影子", -2.5),
    "b-seven": ("p-mugs", "10 / 30 · Bonne journée", 2),
}
def print_photo(name, cap, rot, prefix="", cls="print"):
    m = PMETA[name]
    src = f"{prefix}photos/{name}.jpg"
    return (f'<figure class="{cls}" style="--r:{rot}deg"><a href="{src}" data-photo>'
            f'<img src="{src}" width="{m["w"]}" height="{m["h"]}" loading="lazy" decoding="async" alt="{cap}"></a>'
            f'<figcaption>{cap}</figcaption></figure>')

def photo_for(id, prefix=""):
    if id not in PHOTO: return ""
    n, c, r = PHOTO[id]
    return print_photo(n, c, r, prefix)

def face_back_body(back, m):
    if not back:
        return '<span>这一页的背面，还空着。</span><span class="blank-line"></span><span class="blank-line"></span><span class="blank-line"></span>'
    out = []
    for kind, t in back:
        if kind == "said":
            out.append(f'<span class="said-line">{t}</span><br>')
        elif kind == "aside":
            out.append(f'<span class="aside">{pr(t, HER)}</span>')
        elif kind == "more":
            out.append(f'<span class="more">{t}</span><br>')
        else:
            out.append(f'<span>{t}</span><br>')
    return "".join(out)


def stamp(k):
    cls = " said" if k == "原话" else ""
    return f'<span class="stamp{cls}">{ {"原话": "原句", "转述": "大意"}.get(k, k) }</span>'


def render_leaf(x):
    bk = x["bk"] or "留白"
    dcls = "date guess" if x["guess"] else "date"
    datel = re.sub("<.*?>", "", x["date"]).strip()
    notes = "".join(
        f'<p class="note{" soft" if k == "soft" else ""}"><span class="meta">{lab}</span>{t}</p>' for k, lab, t in x["notes"])
    doodle = art.icon(art.ICON_FOR[x["id"]]) if x["id"] in art.ICON_FOR else ""
    return f'''<div class="row">
<article class="leaf" id="{x["id"]}" aria-labelledby="{x["id"]}-t">
<div class="leaf-inner">
<section class="face front paper" aria-label="{datel} 正面">
<header class="face-head"><span class="{dcls}">{x["date"]}</span><h3 id="{x["id"]}-t">{x["title"]}</h3>{stamp(x["fk"])}</header>
<div class="face-body">{paras(x["front"], HER)}</div>
<footer class="face-foot"><span class="tc">录音 {x["tc"]}</span></footer>
<button class="corner" type="button" data-flip hidden aria-label="掀开这一页，看背面"><svg viewBox="0 0 100 100" aria-hidden="true"><use href="#curl"/></svg><span class="corner-hint">掀开</span></button>
</section>
<section class="face back paper v" aria-label="{datel} 背面">
<header class="face-head">{stamp(bk)}<span class="meta side">背面 · 那一刻，<span class="pr" data-s="你" data-t="他">你</span>在想什么</span></header>
<div class="face-body">{face_back_body(x["back"], HER)}</div>
<footer class="face-foot"><span class="tc">录音 {x["tc"]}</span></footer>
<button class="corner" type="button" data-flip hidden aria-label="放下这一页，回到正面"><svg viewBox="0 0 100 100" aria-hidden="true"><use href="#curl"/></svg><span class="corner-hint">放下</span></button>
</section>
</div>
</article>
<aside class="margin">{photo_for(x["id"])}{doodle}<div>{notes}</div></aside>
</div>'''


MONTHS = [("0", "扉页", "m0", ""), ("9", "九月", "m9", "2026 · SEPTEMBER"), ("10", "十月", "m10", "2026 · OCTOBER"), ("11", "十一月", "m11", "2026 · NOVEMBER")]
cnt = {m: sum(1 for x in L if x["month"] == m) for m, *_ in MONTHS}


def month_grid(prefix_front, prefix_back, here=None, blank_who="他的背面"):
    cells = []
    for m, gap, who in (("9", 16, "她写了 1 页"), ("10", 9, f"她写了 {cnt['10']} 页"), ("11", 5, f"她写了 {cnt['11']} 页")):
        cls = ' class="here"' if here == m else ""
        cells.append(f'<li{cls}><a class="paper" href="{prefix_front}#m{m}" style="--gap:{gap}px"><span class="m">{m}<small>月</small></span><span class="lines"></span><span class="who">{who}</span></a></li>')
    for m in ("12", "1"):
        cls = "blank here" if here == m else "blank"
        cells.append(f'<li class="{cls}"><a class="paper v" href="{prefix_back}#m{m}"><span class="m">{m}<small>月</small></span><span class="lines"></span><span class="who">{blank_who}</span></a></li>')
    return '<ol class="months" aria-label="按月份翻">' + "".join(cells) + "</ol>"


TOOLBAR = '''<div class="toolbar" hidden>
<span class="bookmark" aria-live="polite"><i aria-hidden="true"></i><b data-here>扉页</b></span>
<div class="seg" role="group" aria-label="选择人称"><button type="button" data-person="2" aria-pressed="true">第二人称 · {a}</button><button type="button" data-person="3" aria-pressed="false">第三人称 · {b}</button></div>
{extra}
</div>'''

HEAD = '''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,noarchive">
<meta name="theme-color" content="#203955">
<meta name="description" content="{desc}">
<title>{title}</title>
<link rel="stylesheet" href="{css}">
<script src="{js}" defer></script>
</head>
<body>
'''

# ---------- diary page ----------
body = []
body.append(HEAD.format(desc="她的日记只写正面。九月到十一月，一页一页，掀开页角，是他在同一时刻说过的话。", title="正面与背面｜陈成凤的日记", css=CSS, js=JS))
body.append(art.sprite())
body.append('<main class="wrap">\n<a class="back-link" href="../">↩ 回到《陈到功成》</a>')
body.append('<header class="hero">' + art.diary_sprig("ds"))
body.append('<span class="kicker">下卷 · 她记 / 一本只写正面的日记</span>')
body.append('<h1 class="title">正面<span>与</span>背面' + art.seal("正面", "sz") + '</h1>')
body.append('<p class="sub">2026 年 11 月 29 日的夜里，她把日记一页一页翻给他听。两个半小时，从九月走到十一月。本子她只写正面，背面留给他：九月、十月、十一月已经写完，留给他的，是十二月和一月。</p>')
body.append('<p class="sub">每一页的正面，是她的字；掀开页角，背面是同一时刻，他说过的话。他没说出口的地方，背面就空着。</p></header>')
body.append(TOOLBAR.format(a="我与你", b="她与他", extra='<button class="tool" type="button" data-flip-all aria-pressed="false">把每一页都翻过来</button>'))
body.append('<div class="stage">')
body.append(month_grid("", "back/"))

for m, name, mid, eng in MONTHS:
    xs = [x for x in L if x["month"] == m]
    big = f'<span class="bignum" aria-hidden="true">{m}</span>' if m != "0" else ""
    head = f'<div class="part-head">{big}<h2>{name}</h2><span class="meta">{eng + " · " if eng else ""}{len(xs)} 叶</span></div>'
    body.append(f'<section class="part" id="{mid}" aria-label="{name}">{head}')
    body.extend(render_leaf(x) for x in xs)
    body.append("</section>")

# gauges
body.append('''<section class="part" id="scale" aria-labelledby="h-scale"><div class="part-head"><h2 id="h-scale">刻度</h2><span class="meta">她习惯用数字，称一称心意</span></div>
<div class="row"><div class="gauges">
<a class="gauge" href="#d1008"><span class="meta">10 / 08 · 打印机</span><span class="num">50<small>/ 50</small></span><span class="bar" role="img" aria-label="一半开心，一半不开心"><i></i><i></i></span><p>一半是欢喜，一半是难过。</p></a>
<a class="gauge" href="#d1108"><span class="meta">11 / 08 · 沙发</span><span class="num">&lt; 80<small>%</small></span><span class="ruler" role="img" aria-label="接近八成但不到"><span class="mk" style="left:77%"><span>不到 80</span></span></span><p>可能是接受了，但不到八成。</p></a>
<div class="gauge tiny"><span class="meta">喜欢的标准</span><span class="num">0.000001</span><span class="ruler" role="img" aria-label="一个几乎看不见的刻度"><span class="mk" style="left:50.3%;width:1px"><span>多这一点就算</span></span></span><p>只要<span class="pr" data-s="你" data-t="他">你</span>喜欢<span class="pr" data-s="我" data-t="她">我</span>比喜欢别人多这么一点点，就算是喜欢<span class="pr" data-s="我" data-t="她">我</span>了。哪怕同时喜欢着一百个人。</p></div>
<div class="gauge tally-g"><span class="meta">最后一页 · 何止七次</span><span class="num"><b data-tally-n>7</b><small>次，何止</small></span><button class="tally" type="button" data-tally aria-label="再添一笔，现在是七次">''' + art.tally_svg(7) + '''</button><p data-tally-p>她数的是“正”字。七次，是一个“正”，再添两笔。轻轻点一下，替她再添一笔。</p></div>
<div class="gauge wide"><span class="meta">“两个月” · 10 / 08 — 12 / 08</span><span class="num">61<small>天</small></span><span class="ruler" role="img" aria-label="从十月八日到十二月八日的两个月，第四十天和录音那天已标出"><span class="mk start" style="left:0"><span>10 / 08 说出期限</span></span><span class="mk" style="left:65.6%"><span>40 天 · 第三个愿望</span></span><span class="mk" style="left:85.2%"><span>11 / 29 录音</span></span><span class="mk end" style="left:calc(100% - 2px)"><span>12 / 08</span></span></span><p>那时<span class="pr" data-s="我" data-t="她">我</span>想慢一点，可这两个月让<span class="pr" data-s="我" data-t="她">我</span>不得不快。</p></div>
</div><aside><p class="note soft"><span class="meta">记着</span>这里只收她亲口说过的数字。不替她算，也不替她改。</p></aside></div></section>''')

# Q&A
body.append('''<section class="part" id="qa" aria-labelledby="h-qa"><div class="part-head"><h2 id="h-qa">同题两答</h2><span class="meta">同一个问题，两个人各写一半</span></div>
<div class="row"><div>
<div class="qa"><p class="qa-q paper">如果你知道这段感情一定会结束，你还会不会选择认识那个人？</p><div class="qa-a"><div class="her paper"><span class="who">她 · 11 / 06 看完电影</span><p>所有相遇都是结果，而不是起点。能见面的时候就好好见面，能拥抱的时候就不要犹豫，能相爱的时候就用力去爱。</p></div><div class="his paper v"><span class="who">他 · 写在背面</span><p>会。</p><a href="back/#b-film">读背面 ↗</a></div></div></div>
<div class="qa"><p class="qa-q paper">毕业以后，怎么走？</p><div class="qa-a"><div class="her paper"><span class="who">她 · 录音 01:12:30</span><p>大二大三修完所有课，大四留一年空窗，直接就业。不想让你选择时有顾虑，也不想自己没得选。</p></div><div class="his paper v"><span class="who">他 · 录音 01:12:30 · 转述</span><p>先工作几年，再读研。保研上不了，必须考，想先缓一缓。大概率会这样。</p></div></div></div>
<div class="qa"><p class="qa-q paper">喜欢一个不喜欢自己的人，是否明智？</p><div class="qa-a"><div class="her paper"><span class="who">她 · 10 / 08</span><p>你站到面前的时候，这些都不重要了。</p></div><div class="his paper v"><span class="who">他 · 还空着</span><div class="ruled-blank" role="img" aria-label="空白答案栏"></div></div></div></div>
</div><aside><p class="note soft"><span class="meta">留白</span>他的那一栏，在写下之前，会一直是空着的横线。</p></aside></div></section>''')

# object index
OBJ = [("戒指", "d0921", "09 / 21"), ("信", "d1007", "10 / 07"), ("打印机", "d1008", "10 / 08"), ("贝果", "d1028", "10 / 28"),
       ("充电宝，33 路", "d1029", "10 / 29"), ("课表与考试时间", "d1103", "11 / 03"), ("芦荟胶", "d1111", "11 / 11"), ("花", "d1112", "11 / 12"),
       ("酸奶", "d1118", "11 / 18"), ("黑客松的会", "d1122", "11 / 22"), ("项链", "d1126", "11 / 26"), ("感冒灵，两瓶盐水", "d1127", "11 / 27")]
items = "".join(f'<li><a href="#{i}">{art.icon(art.ICON_FOR[i], "ico")}{n}<span class="dots"></span><span class="pg">{p}</span></a></li>' for n, i, p in OBJ)
items += '<li class="soft"><a href="#d1126">一杯奶茶，一把糖<span class="dots"></span><span class="pg">见“项链”</span></a></li><li class="soft"><a href="#d1126">主动抱一下<span class="dots"></span><span class="pg">见“项链”</span></a></li>'
body.append(f'''<section class="part" id="things" aria-labelledby="h-things"><div class="part-head"><h2 id="h-things">小物件</h2><span class="meta">那些借口，和它们的日子</span></div>
<div class="row"><div><ol class="index paper">{items}</ol><p class="index-foot">贝果和芦荟胶，都是借口，好让<span class="pr" data-s="我" data-t="她">我</span>心安理得地浪费<span class="pr" data-s="你" data-t="他">你</span>的时间。</p></div>
<aside><p class="note soft"><span class="meta">为什么是它们</span>日记里的每一次见面，都系在一样小东西上。</p></aside></div></section>''')

# sayings & todo
SAY = ["我不用关心它的本意，只用关心它在我脑海里到底是什么感觉。", "所有相遇都是结果，而不是起点。能拥抱的时候，就不要犹豫。",
       "相爱本身就是结果。如果白头偕老叫结果，也总会有一个人先离开。", "并不是所有人都值得你给高期待的善意。",
       "误会常常因为双方表达得太过隐晦，但隐晦并不意味着不珍贵、不坦诚。", "成为厉害的人，意味着有更多选择。",
       "只要我喜欢你比喜欢其他人多哪怕 0.000001，那就是喜欢我。", "每天想你，何止七次。"]
body.append('<section class="part" id="sayings" aria-labelledby="h-say"><div class="part-head"><h2 id="h-say">记下的句子</h2><span class="meta">她说过的话，一字未改</span></div><div class="row"><div class="sayings">'
            + "".join(f"<blockquote>{s}</blockquote>" for s in SAY) + '</div><aside></aside></div></section>')
body.append('''<section class="part" id="todo" aria-labelledby="h-todo"><div class="part-head"><h2 id="h-todo">还没做完的事</h2><span class="meta">写在纸上的约定</span></div>
<div class="row"><ul class="todo"><li>周一，11 月 30 日，去抽血，做动态心电图。校医开的单，别忘了。</li><li>日记本的背面，留给他写十二月和一月：同一个时间，同一个情景下，他心里在想什么。<a href="back/">去背面 ↗</a></li></ul><aside></aside></div></section>''')
body.append('<div class="ending">' + print_photo("p-1129b", "11 / 29 · 那晚", -2, cls="print big") + '<div class="big">最后一句是，<span class="pr" data-s="我" data-t="她">我</span>喜欢<span class="pr" data-s="你" data-t="他">你</span>。</div><div class="small">背面：整个细胞都在为你欢呼</div><a href="back/">翻到背面 · 十二月与一月 ↗</a></div></div>')
body.append("</main>\n</body>\n</html>\n")
open(DIARY + "/index.html", "w").write("\n".join(body))

# ---------- back page ----------
B = []
def bleaf(id, month, date, title, lines, kind="p"):
    B.append(dict(id=id, month=month, date=date, title=title, lines=lines, kind=kind))

bleaf("b-first", "12", "11 / 30", "写在背面的第一页", [
    "〔我〕向来话少。跟〔我〕姐报行程，只用两个字：坐上了，到了，快了。",
    "那晚〔你〕一页页念给〔我〕听，问〔我〕那时候在想什么，〔我〕总说：没感觉，忘了，或许吧。其实不是没感觉，是那些感觉太满了，〔我〕还没学会把它们写成字。",
    "所以背面，从今天开始写。今天〔你〕去抽血，别怕。抽完了，第一个告诉〔我〕。"])
bleaf("b-1127", "12", "11 / 27 的背面", "句号", [
    "那天〔我〕十点就睡了。〔你〕烧得迷迷糊糊，想了一万种可能，而真相是最笨的那一种：〔我〕只是睡着了。",
    "〔你〕说，那天收到的都是句号。在〔我〕这里，句号只是“收到”；落到〔你〕那里，却成了“没有一个人”。",
    "五月〔你〕问〔我〕程序报错，〔我〕让〔你〕直接打电话说。这句话，〔我〕该先对自己说一遍：以后〔你〕说难受，〔我〕不打字，〔我〕打给〔你〕。"])
bleaf("b-moon", "12", "扉页的背面", "当时明月在", [
    "〔我〕说过，那句诗不必管它的本意，只管它落在〔我〕心里是什么样子。",
    "如今再想起“当时明月在”，心里浮出来的，是十月七日的高铁：并排的两个座位，〔你〕的信，在〔我〕手里。",
    "〔我〕用旧句子，一向要改一个字。那就改成：当时明月在，今照彩云归。"])
bleaf("b-film", "12", "11 / 06 的背面", "如果知道一定会结束", [
    "会。",
    "〔你〕说，所有的相遇都是结果，不是开始。那〔我〕替〔你〕补上后半句：结果，也可以继续往下写。就写在这里，写在背面。"])
bleaf("b-tiny", "12", "刻度的背面", "0.000001", [
    "〔你〕说，只要〔我〕喜欢〔你〕比喜欢别人多 0.000001，就算数。",
    "〔我〕学智科。训练模型的时候，损失的变化小于 0.000001，就可以停下来了，这叫收敛。",
    "所以别再算了。〔我〕早就收敛了，收敛在〔你〕这里。"])
bleaf("b-seven", "12", "最后一页的背面", "何止七次", [
    "〔你〕写，每天想〔我〕，何止七次。",
    "今年七月，〔我〕开始做一个叫“凝结核”的工程，把一万四千条聊天记录，一条一条翻出来看。",
    "可想〔你〕的那些时候，一条记录也没有留下。它们都没有发出去，只在心里，来来回回。"])
bleaf("b-two", "1", "10 / 08 的背面", "两个月", [
    "十月，〔我〕说过“两个月”。掐着指头算，是十二月八日。",
    "那天以后的日子，〔我〕不想再倒数了。",
    "〔我〕答应事情，一向只写两个字。字越少，越作数：驷马。"])
bleaf("b-jan", "1", "一月", "一月想和你做的事", [
    "周日〔你〕不出校门，那〔我〕就走进校门来找〔你〕。",
    "一顿铜锅涮肉，热气扑在脸上。",
    "充电宝放进袋子里，这一回，不会再忘。",
    "下次跑步，换〔我〕站在终点等〔你〕。",
    "毕业以后去哪里，做决定之前，先让〔你〕知道。"], kind="ul")
BICON = {"b-first": "pen", "b-1127": "drip", "b-moon": "moon", "b-film": "ticket", "b-tiny": "wish", "b-seven": "tally", "b-two": "calendar", "b-jan": "flag"}

def render_bleaf(x):
    if x["kind"] == "ul":
        inner = "<ul>" + "".join(f"<li>{pr(l, HIS)}</li>" for l in x["lines"]) + "</ul>"
    else:
        inner = paras(x["lines"], HIS)
    return f'''<div class="row">
<article class="verso-only" id="{x["id"]}" aria-labelledby="{x["id"]}-t">
<section class="face paper v">
<header class="face-head"><span class="date">{x["date"]}</span><h3 id="{x["id"]}-t">{x["title"]}</h3></header>
<div class="face-body">{inner}</div>
<footer class="face-foot"><span class="tc">写于 2026 / 11 / 30</span></footer>
</section>
</article>
<aside class="margin">{photo_for(x["id"], "../")}{art.icon(BICON[x["id"]])}</aside>
</div>'''

b = []
b.append(HEAD.format(desc="日记本的背面：十二月和一月，他写给她的话。", title="背面｜十二月与一月", css="../" + CSS, js="../" + JS))
b.append(art.sprite())
b.append('<main class="wrap">\n<a class="back-link" href="../">↩ 回到正面</a>')
b.append('<header class="hero">' + art.diary_sprig("bs", True))
b.append('<span class="kicker">背面 · 他写 / 十二月与一月</span>')
b.append('<h1 class="title">十二月<span>与</span>一月' + art.seal("背面", "sb") + '</h1>')
b.append(f'<p class="sub">{pr("〔你〕说本子只写正面，背面留给〔我〕。九月、十月、十一月是〔你〕的，十二月和一月，是〔我〕的。〔我〕一向话少，这一回，试着写长一点。", HIS)}</p></header>')
b.append(TOOLBAR.format(a="我与你", b="他与她", extra=""))
b.append('<div class="stage">')
b.append(month_grid("../", "", blank_who="他写的"))
for m, name, eng in (("12", "十二月", "2026 · DECEMBER"), ("1", "一月", "2027 · JANUARY")):
    xs = [x for x in B if x["month"] == m]
    b.append(f'<section class="part" id="m{m}" aria-label="{name}"><div class="part-head"><span class="bignum" aria-hidden="true">{m}</span><h2>{name}</h2><span class="meta">{eng} · {len(xs)} 页</span></div>')
    b.extend(render_bleaf(x) for x in xs)
    b.append("</section>")
b.append(f'<div class="ending">' + print_photo("p-frame", "10 / 30 · 被你框进了取景框", 2, prefix="../", cls="print big") + f'<div class="big">{pr("〔你〕的最后一句是“我喜欢你”。", HIS)}</div><div class="big">{pr("〔我〕也喜欢〔你〕。", HIS)}</div><div class="small">背面，未完待续</div><a href="../">回到正面 ↗</a></div></div>')
b.append("</main>\n</body>\n</html>\n")
os.makedirs(DIARY + "/back", exist_ok=True)
open(DIARY + "/back/index.html", "w").write("\n".join(b))
print(CSS, JS, len(L), "leaves", len(B), "back pages")
