"""版本二「紙上」：像傳單、手舉牌和報紙。只有一種黑墨，印在不同顏色的紙上；標題直排，由右讀到左。"""
import re

import base as B
import content as C
from base import e, vh

ID, NAME = "paper", "紙上"
FONTS = [("paper-black", "Asdtw Trial Black", 900, "paper"), ("paper-bun", "Asdtw Trial Bun", 900, "paper-display")]
DISPLAY = {"paper": "h1,h2,.tabs a,.btn,summary,legend,.toc-title,.date,.stat-num,.fact-num,.note-title,.nx,.big,.tel,.strip a,.run,.cal caption,.claim h3,.stamp,.points h3,.row h3",
           "paper-display": ".slogan"}

# 每一頁一種紙色；字永遠是黑墨
PAPERS = dict(p_index="#f9c9cf", p_about="#fbd0a5", p_positions="#fbe89a", p_actions="#b9e2c2", p_articles="#b5d5f3", p_resources="#d3c2eb", p_sponsor="#dcc5a8", p_accessibility="#f7f7f5")
INK = "#141414"
LIGHT = dict(PAPERS, ink=INK, ink2="#303030", on=INK, edge=INK, fill2="#5a5a5a", focus=INK, white="#ffffff")
DARK = dict(PAPERS, ink="#f5f3ee", ink2="#d2cfc8", on=INK, edge="#a9a59c", fill2="#8d8a83", focus="#ffffff", night="#17171a", night2="#232327", white="#232327")
HIGH = {k: "#ffff00" for k in PAPERS} | dict(ink="#ffffff", ink2="#ffffff", on="#000000", edge="#ffffff", fill2="#ffffff", focus="#ffff00", night="#000000", night2="#000000", white="#000000")
TOKENS = dict(light=LIGHT, dark=DARK, high=HIGH)
_P = list(PAPERS)
TEXT_PAIRS = [("on", _P)]
UI_PAIRS = []


def extra_check():
    """淺色的字印在每一種紙上、深色的字印在夜紙上，都要 7:1。"""
    bad = [f"{f} on {p}" for f in ("ink", "ink2") for p in _P if B.contrast(LIGHT[f], LIGHT[p]) < 7]
    bad += [f"{t} {f} on {n}" for t, d in (("dark", DARK), ("high", HIGH)) for f in ("ink", "ink2", *_P) for n in ("night", "night2") if B.contrast(d[f], d[n]) < 7]
    bad += [f"edge/fill2 {p}" for p in _P if min(B.contrast(LIGHT["edge"], LIGHT[p]), B.contrast(LIGHT["fill2"], LIGHT[p])) < 3]
    if bad:
        raise SystemExit("紙上：對比不足 " + "、".join(bad))


extra_check()
SLOGAN = ["沒有我們", "的參與，", "不要替我們", "做決定"]


# ---------------------------------------------------------------- 外殼
def cover(page):
    own = (B.radios("dir", "標題方向", [("v", "直排"), ("h", "橫排")], "set-own", own=True)
           + B.radios("paper", "紙色", [("mix", "每頁不同"), ("white", "白"), ("yellow", "黃"), ("blue", "藍"), ("pink", "粉")], "set-own set-paper", own=True))
    li = ""
    for n, t in C.NAV:
        here = n == page.nav
        aria = ' aria-current="page"' if here and page.name == n else ' aria-current="true"' if here else ""
        li += f'<li class="tab-{n}"><a href="/{"" if n == "index" else n}"{aria}>{t}</a></li>'
    return f"""<header class="cover">{B.AK_U}
<a class="brand" href="/">{B.mark()}<span>福爾摩沙<br>自閉大公社</span></a>
<details class="settings" data-menu data-js hidden><summary>閱讀設定</summary><div class="set-box">{B.settings(own)}</div></details>
{B.languages(page)}
</header>
<nav class="tabs" aria-label="主要導覽"><ul>{li}</ul></nav>"""


def tail():
    f = C.footer()
    cols, strips = "", ""
    for i, (t, links) in enumerate(f["groups"]):
        lis = "".join(f'<li><a href="{h}"{C.ext_attrs(x)}>{e(n)}{C.EXT if x else ""}</a></li>' for h, n, x in links)
        if "平台" in t:
            strips = f'<div class="tear"><h2 id="ft{i}">{t}</h2><ul class="strip" aria-labelledby="ft{i}">{lis}</ul></div>'
        else:
            cols += f'<div><h2 id="ft{i}">{t}</h2><ul aria-labelledby="ft{i}">{lis}</ul></div>'
    return f"""<footer class="tail">{B.AK_Z}
<nav class="tail-links" aria-label="頁尾導覽">{cols}</nav>
<div class="colophon"><p>{f["tagline"]}</p><p>{f["license"]}</p></div>
{strips}
</footer>"""


def shell(page, main, scripts=(), kind=""):
    preload = ["paper-black-0.woff2"] + (["paper-bun-0.woff2"] if page.name == "index" else [])
    return f"""{B.head(ID, NAME, page, scripts, preload)}
<body class="k-{kind or 'page'}">
{B.SKIP}
{B.trial_bar(ID, page)}
<div class="site">
<div class="desk">
{cover(page)}
<main id="main" tabindex="-1">{B.AK_C}
{main}
</main>
{tail()}
</div>
</div>
<span id="page-end" hidden></span>
</body>
</html>
"""


# ---------------------------------------------------------------- 一般頁面
def slab(s):
    return f"<span>{s.title}</span>"


def toc(page, title="本頁章節"):
    if len(page.sections) < 2:
        return ""
    lis = "".join(f'<li><a href="#{s.id}">{e(s.text)}</a></li>' for s in page.sections)
    return f'<nav class="toc" aria-labelledby="toc-t" data-toc><p class="toc-title" id="toc-t">{title}</p><ol>{lis}</ol></nav>'


def title(page):
    """直排的大標題；字數太多時用小一級的字。"""
    n = len(re.sub(r"\s", "", page.title))
    return f'<h1 class="run{" long" if n > 8 else ""}">{C.tcy(page.title) if page.title_html == e(page.title) else page.title_html}</h1>'


def body(page):
    intro = "".join(n.html() for n in page.intro)
    return (f'<div class="part part-0">{intro}</div>' if intro else "") + B.sections_html(page, heading=slab)


def tel(html):
    """求助專線：把標題最後的號碼放大，順序不變。"""
    return re.sub(r"<h3>([^<]*?)\s*(\d{4})</h3>", r'<h3 class="call"><span>\1</span> <span class="tel">\2</span></h3>', html)


def page_(page):
    lead = f'<p class="lead">{page.lead}</p>' if page.lead else ""
    t = toc(page)
    pre = B.directory_filter("chips") if page.name == "directory" else ""
    did = ' id="directory"' if pre else ""
    b = tel(body(page)) if page.name == "resources" else body(page)
    return shell(page, f'<div class="leaf{"" if t else " no-toc"}">{title(page)}{lead}{t}<div class="prose"{did}>{pre}{b}</div></div>')


# ---------------------------------------------------------------- 首頁
def home(page):
    h, acts, arts = C.home(), C.actions(), C.articles()
    slogan = "".join(f"<span>{x}</span>" for x in SLOGAN)
    points = "".join(f'<section class="point"><h3 id="{p["id"]}">{p["title"]}</h3>{"".join(p["paras"])}</section>' for p in h["points"])
    days = "".join(f'<li><p class="date" aria-hidden="true">{a["m"]}<i>.</i>{a["d"]}</p><h3><a href="/actions#{a["id"]}">{a["title"]}</a></h3><p class="meta">{B.items(day(a), a["tag"])}</p></li>' for a in acts[:3])
    top, rest = arts[0], arts[1:3]
    news = (f'<li class="first"><h3>{B.article_link(top)}</h3><p>{e(top["summary"])}</p><p class="meta">{B.article_meta(top)}</p></li>'
            + "".join(f'<li><h3>{B.article_link(a)}</h3><p>{e(a["summary"])}</p><p class="meta">{B.article_meta(a)}</p></li>' for a in rest))
    more = "".join(f'<li><h3><a href="{x["href"]}">{x["title"]}</a></h3><p>{x["text"]}</p></li>' for x in h["explore"])
    main = f"""<div class="poster">
<p class="slogan">{slogan}</p>
<div class="who"><h1>福爾摩沙<br>自閉大公社</h1><p class="tagline">{h["tagline"]}</p><p class="lead">{h["lead"]}</p>
<p class="cta"><a class="btn" href="https://discord.gg/NV6Y4vcUNt" target="_blank" rel="noopener">加入 Discord 社群{C.EXT}</a> <a class="under" href="/about">先看加入須知</a></p></div>
</div>
<section class="band b-positions" aria-labelledby="who"><h2 id="who"><span>我們是誰</span></h2><p class="big">{h["who"]}</p>
<div class="points">{points}</div>
<p class="go"><a href="/positions">我們的立場</a> <a href="/about">閱讀完整的關於與加入須知</a></p></section>
<section class="band b-actions" aria-labelledby="recent"><h2 id="recent"><span>最近的行動</span></h2><ul class="days">{days}</ul><p class="go"><a href="/actions">查看全部行動紀錄</a></p></section>
<section class="band b-articles" aria-labelledby="latest-articles"><h2 id="latest-articles"><span>最新文章</span></h2><ul class="news">{news}</ul><p class="go"><a href="/articles">查看全部文章</a></p></section>
<section class="band b-resources" aria-labelledby="explore"><h2 id="explore"><span>探索更多</span></h2><ul class="index">{more}</ul></section>"""
    return shell(page, main, kind="home")


def day(a):
    """「2026 年 12 月 20 日（日）10:00」只留日期。"""
    w = a["when"]
    i = w.find("）")
    s = w[:i + 1] if i > 0 else w
    return s + "</time>" * (s.count("<time") - s.count("</time>"))


# ---------------------------------------------------------------- 文章列表：報紙頭版
def news(page):
    arts = C.articles()
    counts = {}
    for a in arts:
        counts[a["category"]] = counts.get(a["category"], 0) + 1
    opts = [("", f"全部（{len(arts)}）")] + [(k, f"{c}（{counts[c]}）") for c, k in C.CATEGORY_KEYS.items() if c in counts]
    f = B.filter_form("flt", "#paper", [("category", "分類", opts)], "目前顯示「{t}」，共 {n} 篇。", "目前顯示全部文章，共 {n} 篇。", "chips")
    lis = ""
    for i, a in enumerate(arts):
        cls = "n-lead" if i == 0 else "n-second" if i < 4 else "n-brief"
        lis += (f'<li class="{cls}" data-item data-category="{C.CATEGORY_KEYS[a["category"]]}"><h2>{B.article_link(a, C.nobr_title(a["title"]) if i == 0 else None)}</h2>'
                f'<p class="sum">{e(a["summary"])}</p><p class="meta">{B.article_meta(a)}</p></li>')
    t = C.load("migrant-fact-check")
    topic = f'<p class="topic"><span>專題</span> <a href="/migrant-fact-check">{t.title}</a></p>'
    main = f'<div class="leaf wide">{title(page)}<p class="lead">{page.lead}</p><div class="prose">{f}{topic}<ul class="front" id="paper">{lis}</ul><p class="go"><a href="/feed.xml">以 Atom 訂閱源追蹤新文章</a></p></div></div>'
    return shell(page, main, kind="news")


# ---------------------------------------------------------------- 文章
def article(page, a):
    cat, key = a["category"], C.CATEGORY_KEYS[a["category"]]
    upd = f'更新於 <time datetime="{a["updated"]}">{C.zh_date(a["updated"])}</time>' if a.get("updated") else ""
    tags = "、".join(e(t) for t in a.get("tags", []))
    meta = B.items(f'<time datetime="{a["date"]}">{C.zh_date(a["date"])}</time>', "作者：" + e(C.authors(a)), f'閱讀約 {a["readingTime"]} 分鐘', upd, f"標籤：{tags}" if tags else "")
    act = f'<p class="meta act">{page.extra["action"]}</p>' if page.extra["action"] else ""
    t = toc(page, "本文目錄")
    rel = ""
    if page.extra["related"]:
        lis = "".join(f'<li><a href="{h}"{C.ext_attrs(x)}>{t_}</a><p class="meta">{e(mt)}</p></li>' for h, t_, x, mt in page.extra["related"])
        rel = f'<section class="part related"><h2 id="related"><span>相關文章</span></h2><ul class="index">{lis}</ul></section>'
    h1 = C.nobr_title(page.title) if page.title_html == e(page.title) else page.title_html
    main = f"""<article class="leaf story{"" if t else " no-toc"}"><p class="run cat">{vh("分類：")}<a href="/articles?category={key}">{cat}</a></p><div class="head"><h1>{h1}</h1>{f'<p class="lead">{page.lead}</p>' if page.lead else ""}<p class="meta">{meta}</p>{act}</div>{t}<div class="prose">{body(page)}{rel}{near(page)}</div></article>"""
    scr = (["/assets/js/avatar-frame.js"] if page.extra["avatar"] else []) + (["/assets/js/share.js"] if page.extra["copylinks"] else [])
    return shell(page, main, scr, "story")


def near(page):
    out, by = "", {a["slug"]: a for a in C.articles()}
    for k, label in (("prev", "上一篇"), ("next", "下一篇")):
        x = page.extra.get(k)
        if x:
            a = by.get(x[0].rsplit("/", 1)[1])
            t = a["title"] if a else C._clean_text(C.parse(x[2]).text()).replace(label, "").lstrip("：: ")
            ext = (a or {}).get("externalUrl") or not x[0].startswith("/")
            out += f'<li><a href="{x[0]}"{C.ext_attrs(ext)}><span class="nx">{label}</span><span>{e(t)}</span>{C.EXT if ext else ""}</a></li>'
    return f'<nav class="near" aria-label="上一篇與下一篇"><ul>{out}</ul><p class="go"><a href="/articles">回到文章列表</a></p></nav>'


# ---------------------------------------------------------------- 行動：一整面色紙
def spans(acts):
    """三欄的色紙牆：每列輪流放兩張、三張；一列兩張時，字多的那張佔兩欄。最後一列一定補滿。"""
    out, pat, i = [], (2, 3, 2), 0
    while i < len(acts):
        left = len(acts) - i
        k = left if left < 3 else 2 if left == 4 else pat[len(out) % 3]
        row = acts[i:i + k]
        size = [len(re.sub(r"<[^>]+>", "", a["desc"])) + 60 * len(a["links"]) for a in row]
        out.append([3] if k == 1 else [1, 1, 1] if k == 3 else [2, 1] if size[0] >= size[1] else [1, 2])
        i += k
    return [w for r in out for w in r]


def wall(page):
    acts, lis = C.actions(), ""
    order = ["positions", "index", "articles", "about", "resources", "accessibility"]
    for i, (a, w) in enumerate(zip(acts, spans(acts))):
        links = "".join(f"<li>{x}</li>" for x in a["links"])
        two = f'<i>–</i>{a["times"][-1][8:].lstrip("0")}' if len(a["times"]) > 1 and a["times"][-1] != a["times"][0] else ""
        lis += f"""<li id="{a["id"]}" class="sheet w{w} b-{order[i % 6]}"><p class="date" aria-hidden="true">{a["m"]}<i>.</i>{a["d"]}{two}</p><h2>{a["title"]}</h2>
<p class="meta">{a["when"]}</p><p class="tagline">{a["tag"]}</p>{f'<p class="place">{vh("地點：")}{a["place"]}</p>' if a["place"] else ""}<p>{a["desc"]}</p>{f'<ul class="plain" aria-label="相關連結">{links}</ul>' if links else ""}</li>"""
    main = f'<div class="leaf wide">{title(page)}<p class="lead">{page.lead}</p><div class="prose">{B.calendars(acts)}<p class="meta count">共 {len(acts)} 場</p></div></div><ol class="wall">{lis}</ol>'
    return shell(page, main, kind="wall")


# ---------------------------------------------------------------- 查核：蓋章
def facts(page):
    strip, claims = C.facts()
    vn = dict(C.VERDICTS)
    tc = {k: sum(c["topic"] == k for c in claims) for k, _ in C.TOPICS}
    vc = {k: sum(c["verdict"] == k for c in claims) for k, _ in C.VERDICTS}
    f = B.filter_form("flt", "#claims", [("topic", "主題", [("", f"全部（{len(claims)}）")] + [(k, f"{n}（{tc[k]}）") for k, n in C.TOPICS]),
                                          ("verdict", "判定", [("", "全部判定")] + [(k, f"{n}（{vc[k]}）") for k, n in C.VERDICTS])],
                      "目前顯示：{t}，共 {n} 條。", "目前顯示全部說法，共 {n} 條。", "chips")
    keys = "".join(f'<li><p class="fact-q"><a href="{s["href"]}">{e(s["q"])}</a></p><p class="fact-num">{e(s["num"])}</p><p>{s["text"]}</p></li>' for s in strip["items"])
    out = ""
    for k, n in C.TOPICS:
        cards = "".join(f"""<article class="claim" id="{c["id"]}" data-item data-topic="{k}" data-verdict="{c["verdict"]}" aria-labelledby="{c["id"]}-t"><h3 id="{c["id"]}-t">{c["title"]}</h3>
<p class="stamp v-{c["verdict"]}">{B.verdict_icon(c["verdict"])}<span>{vh("判定：")}{vn[c["verdict"]]}</span></p><p class="answer">{c["answer"]}</p>
<details><summary>完整說明與來源{vh("：" + e(c["text"].strip("「」")))}</summary><div class="inside">{c["body"]}</div></details></article>""" for c in claims if c["topic"] == k)
        out += f'<section class="pile" data-group><h2 id="{k}"><span>{n}</span></h2>{cards}</section>'
    rest = B.verdict_legend(B.sections_html(page, heading=slab))
    main = f"""<div class="leaf wide">{title(page)}<div class="lead"><p>{page.lead}</p><p class="meta">{page.extra["updated"]}</p></div>
<div class="prose"><section class="part"><h2 id="key-numbers"><span>{strip["title"]}</span></h2><p>{strip["text"]}</p><ul class="keys">{keys}</ul></section>
{B.topic_jumps(page)}{f}<div id="claims">{out}</div><div class="notes">{rest}</div></div></div>"""
    return shell(page, main, kind="facts")


CUSTOM = {"index": home, "articles": news, "actions": wall, "migrant-fact-check": facts}


def render(page):
    return CUSTOM.get(page.name, page_)(page)
