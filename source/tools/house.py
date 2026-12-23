"""版本一「屋裡」：公社是一棟房子，網站就是它的平面圖。牆把空間圍起來，門一直開著。"""
import base as B
import content as C
from base import e, vh

ID, NAME = "house", "屋裡"
FONTS = [("house-round", "Asdtw Trial Round", 500, "house")]
DISPLAY = "h1,h2,.map a,.plate,.btn,.menu-btn,summary,legend,.say,.toc-title,.cal caption,.when,.book h3,.stat-num,.fact-num,.note-title,.drawer-label,.nx"
SCRIPTS = []

LIGHT = dict(ground="#cfdcd2", floor="#f6f9f4", wall="#17382f", ink="#14302a", ink2="#2b433c", draw="#7d968c", line="#c3d1c8", edge="#4f6b62", link="#07483c",
             coral="#e8695a", lamp="#f6d98a", focus="#07483c", fill="#17382f", onfill="#f6f9f4", fill2="#c0705a", street="#bccbc1",
             t_index="#f6f9f4", t_about="#f7e3da", t_positions="#f5edcc", t_articles="#dfeaf2", t_resources="#e7e2f1", t_sponsor="#dfebda", t_actions="#cfdcd2", t_accessibility="#e4eae5",
             u_index="#dde7df", u_about="#edc5b5", u_positions="#e5d18a", u_articles="#b3cfe2", u_resources="#c9bfe1", u_sponsor="#b7d1ae", u_actions="#bccbc1", u_accessibility="#bfd0c6")
DARK = dict(ground="#0a110f", floor="#141d1a", wall="#6d8f84", ink="#eaf1ed", ink2="#b9cac3", draw="#56736a", line="#33483f", edge="#83a196", link="#a4e3cf",
            coral="#f08a7c", lamp="#f6de9b", focus="#f6de9b", fill="#cfe5dc", onfill="#12201b", fill2="#e59a86", street="#1b2723",
            t_index="#141d1a", t_about="#2b201c", t_positions="#292512", t_articles="#17242d", t_resources="#231f31", t_sponsor="#1a271a", t_actions="#0a110f", t_accessibility="#17211d",
            u_index="#22312b", u_about="#5a3d32", u_positions="#554a20", u_articles="#2d475a", u_resources="#433b62", u_sponsor="#35502f", u_actions="#1b2723", u_accessibility="#2b3d36")
HIGH = {k: "#000000" for k in LIGHT} | dict(wall="#ffffff", ink="#ffffff", ink2="#ffffff", draw="#ffffff", line="#ffffff", edge="#ffffff", link="#ffff00", coral="#ffff00", lamp="#ffff00",
                                             focus="#ffff00", fill="#ffff00", onfill="#000000", fill2="#ffffff")
TOKENS = dict(light=LIGHT, dark=DARK, high=HIGH)
_T = [k for k in LIGHT if k.startswith("t_")]
TEXT_PAIRS = [("ink", ["ground", "floor", "street", *_T, *[k for k in LIGHT if k.startswith("u_")]]), ("ink2", ["ground", "floor", *_T]), ("link", ["ground", "floor", *_T]), ("onfill", ["fill"])]
UI_PAIRS = [("wall", ["ground", "floor", *_T]), ("edge", ["floor", *_T]), ("focus", ["ground", "floor", *_T]), ("fill", ["floor"]), ("fill2", ["floor"])]

# 平面圖上的順序（也是鍵盤的順序）：由左到右、由上到下
MAP = ["index", "articles", "positions", "about", "resources", "sponsor", "actions", "accessibility"]
LABEL = dict(C.NAV)
PASTEL = ["p1", "p2", "p3", "p4", "p5", "p6"]


# ---------------------------------------------------------------- 家具線稿（俯視圖）
def svg(cls, w, h, body):
    return f'<svg class="fur {cls}" viewBox="0 0 {w} {h}" aria-hidden="true" focusable="false">{body}</svg>'


def r(x, y, w, h, rx=6, c="s"):
    return f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'


def o(x, y, rad, c="s"):
    return f'<circle class="{c}" cx="{x}" cy="{y}" r="{rad}"/>'


def ln(d, c="n"):
    return f'<path class="{c}" d="{d}"/>'


def shoes(x, y, rot, col, band=True):
    one = '<path class="{c}" d="M-15 -9C-17 -25 -2 -27 -2.5 -9C-3 1 -5 4 -5 13C-5 24 -14.5 24 -14.5 13C-14.5 4 -14 1 -15 -9Z"/>'
    strap = '<path class="n" d="M-15.4 -12L-2.6 -12M-15 -2L-3.2 -2"/>' if band else '<path class="n" d="M-12 -20C-10 -8 -7 -8 -5 -20"/>'
    half = one.format(c=col) + strap
    return f'<g transform="translate({x} {y}) rotate({rot})">{half}<g transform="scale(-1 1)">{half}</g></g>'


def draw_index():
    ps = [(40, 46, 4, "p1", 1), (92, 40, -7, "p5", 1), (150, 50, 3, "p3", 0), (206, 42, 10, "p4", 1), (262, 52, -4, "p6", 0),
          (62, 116, -12, "p2", 1), (122, 122, 6, "p6", 1), (184, 114, -3, "p1", 0), (240, 122, 18, "p5", 1)]
    return svg("f-shoes", 300, 160, "".join(shoes(*p[:4], band=p[4]) for p in ps))


def draw_about():
    return svg("f-sofa", 340, 210,
               r(60, 84, 236, 118, 8, "g") + ln("M60 96h-8M60 112h-8M60 128h-8M60 144h-8M60 160h-8M60 176h-8M60 192h-8M296 96h8M296 112h8M296 128h8M296 144h8M296 160h8M296 176h8M296 192h8")
               + r(76, 8, 204, 30, 12) + r(70, 8, 28, 84, 12) + r(258, 8, 28, 84, 12) + r(101, 40, 50, 48, 8) + r(153, 40, 50, 48, 8) + r(205, 40, 50, 48, 8)
               + o(178, 142, 28) + o(168, 136, 6, "g") + o(188, 146, 6, "g")
               + o(126, 62, 15, "p5") + o(230, 62, 15, "p1") + o(98, 150, 15, "p3") + o(256, 164, 15, "p4") + o(20, 190, 15, "p6"))


def draw_positions():
    chairs = "".join(r(x, y, 40, 26, 8, "g") for x in (40, 118, 196, 274) for y in (16, 150))
    plates = "".join(o(x + 20, y, 15, "g") + o(x + 20, y, 9, "n") for x in (40, 118, 196, 274) for y in (72, 120))
    return svg("f-table", 354, 192, chairs + r(16, 40, 322, 112, 10) + plates
               + o(60, 24, 13, "p1") + o(216, 24, 13, "p4") + o(138, 168, 13, "p5") + o(294, 168, 13, "p3"))


def draw_articles():
    x, out = 14, ""
    for i, (w, h) in enumerate([(20, 84), (26, 96), (16, 78), (30, 90), (18, 98), (22, 82), (14, 94), (28, 88), (20, 98), (24, 80), (16, 92), (30, 96)]):
        out += r(x, 112 - h, w, h, 2, PASTEL[i * 5 % 6]) + ln(f"M{x + 4} {124 - h}h{w - 8}")
        x += w + 1
    return svg("f-books", 340, 200, out + ln("M6 113h328", "k") + r(60, 142, 104, 50, 4, "g") + ln("M112 142v50M70 154h32M70 164h32M70 174h22M122 154h32M122 164h32M122 174h26") + ln("M196 186l44-34", "k") + o(284, 168, 18, "g") + ln("M302 160c12 0 12 16 0 16"))


def draw_resources():
    grid = "".join(f"M118 {y}h140" for y in (106, 128, 150, 172)) + "".join(f"M{x} 84v110" for x in (141, 164, 188, 211, 235))
    return svg("f-bed", 340, 210, r(112, 10, 152, 192, 10, "g") + r(136, 20, 104, 40, 12) + o(188, 48, 15, "p5") + r(118, 72, 140, 124, 8) + ln(grid)
               + ln("M36 164c0-34 44-34 44 0", "k") + r(28, 158, 16, 28, 7) + r(72, 158, 16, 28, 7) + r(286, 20, 40, 40, 6, "g") + o(306, 40, 11))


def draw_sponsor():
    def hob(x, y):
        return o(x, y, 15, "g") + ln(f"M{x - 8} {y}h16M{x} {y - 8}v16")
    return svg("f-kitchen", 340, 190, r(10, 12, 320, 76, 6, "g") + r(24, 24, 72, 52, 8) + ln("M60 24v20", "k") + o(60, 54, 4, "n")
               + r(112, 28, 58, 42, 4) + o(132, 50, 9, "p4") + o(152, 47, 7, "p1") + o(218, 50, 27) + o(218, 50, 20, "n") + ln("M184 50h6M246 50h6", "k") + hob(288, 32) + hob(288, 68)
               + o(62, 134, 15, "p3") + o(126, 146, 15, "p6") + o(208, 132, 15, "p2") + o(272, 148, 15, "p5"))


def draw_actions():
    pts = [(22, 40), (58, 24), (64, 60), (100, 42), (134, 22), (140, 62), (176, 40), (214, 58), (210, 20), (250, 38), (288, 24), (290, 60)]
    return svg("f-crowd", 320, 84, "".join(o(x, y, 13, PASTEL[i % 6]) for i, (x, y) in enumerate(pts)))


def draw_accessibility():
    return svg("f-mail", 340, 190, r(70, 30, 150, 96, 6, "g") + ln("M70 36l75 52 75-52M70 122l54-46M220 122l-54-46") + r(196, 92, 92, 62, 5) + ln("M196 97l46 32 46-32") + o(40, 150, 15, "p2"))


def draw_drawers():
    out = ""
    for row in range(2):
        for col in range(4):
            x, y = 14 + col * 80, 12 + row * 62
            op = 8 if (row, col) == (1, 1) else 0
            out += r(x, y + op, 72, 54, 4, "s" if not op else "p3") + r(x + 16, y + 10 + op, 40, 14, 2, "g") + ln(f"M{x + 28} {y + 38 + op}h16", "k")
    return svg("f-drawers", 340, 150, out)


DRAW = {"index": draw_index, "about": draw_about, "positions": draw_positions, "articles": draw_articles, "resources": draw_resources,
        "sponsor": draw_sponsor, "actions": draw_actions, "accessibility": draw_accessibility, "migrant-fact-check": draw_drawers}


# ---------------------------------------------------------------- 外殼
def porch(page):
    cur = page.nav
    li = ""
    for n in MAP:
        here = n == cur
        aria = ' aria-current="page"' if here and page.name == n else ' aria-current="true"' if here else ""
        me = '<span class="me" aria-hidden="true"></span>' if here else ""
        li += f'<li class="m-{n}"><a href="/{"" if n == "index" else n}"{aria}>{LABEL[n]}{me}</a></li>'
    own = B.radios("decor", "家具圖案", [("default", "顯示"), ("off", "收起")], "set-own", own=True)
    return f"""<header class="porch">{B.AK_U}
<a class="plate" href="/">{B.mark()}<span>福爾摩沙<br>自閉大公社</span></a>
<button class="menu-btn" type="button" data-toggle aria-controls="porch-menu" aria-expanded="false" hidden>選單</button>
<div class="porch-menu" id="porch-menu">
<nav aria-label="主要導覽"><ul class="map">{li}</ul></nav>
<details class="settings" data-menu data-js hidden><summary>閱讀設定</summary><div class="set-box">{B.settings(own)}</div></details>
{B.languages(page)}
</div>{B.AK_C}
</header>"""


def footer():
    f = C.footer()
    cols = ""
    for i, (t, links) in enumerate(f["groups"]):
        lis = "".join(f'<li><a href="{h}"{C.ext_attrs(x)}>{e(n)}{C.EXT if x else ""}</a></li>' for h, n, x in links)
        cols += f'<div><h2 id="ft{i}">{t}</h2><ul aria-labelledby="ft{i}">{lis}</ul></div>'
    return f"""<footer class="yard">{B.AK_Z}
<nav class="yard-links" aria-label="頁尾導覽">{cols}</nav>
<div class="yard-end">{B.mark()}<div><p>{f["tagline"]}</p><p>{f["license"]}</p></div></div>
</footer>"""


def shell(page, main, scripts=(), kind=""):
    font = [f"{FONTS[0][0]}-0.woff2"]
    return f"""{B.head(ID, NAME, page, scripts, font)}
<body class="k-{kind or 'room'}">
{B.SKIP}
{B.trial_bar(ID, page)}
<div class="site">
<div class="lot">
{porch(page)}
<div class="house">
<main id="main" tabindex="-1">
{main}
</main>
</div>
</div>
{footer()}
</div>
<span id="page-end" hidden></span>
</body>
</html>
"""


# ---------------------------------------------------------------- 房間（一般頁面）
def toc(page, title="本頁章節"):
    if len(page.sections) < 2:
        return ""
    lis = "".join(f'<li><a href="#{s.id}">{e(s.text)}</a></li>' for s in page.sections)
    return f'<nav class="toc" aria-labelledby="toc-t" data-toc><p class="toc-title" id="toc-t">{title}</p><ol>{lis}</ol></nav>'


def head(page, before="", after="", drawing=None):
    d = drawing if drawing is not None else (DRAW.get(page.name) or DRAW[page.nav])()
    lead = f'<p class="lead">{page.lead}</p>' if page.lead else ""
    title = C.nobr_title(page.title) if page.name.startswith("articles/") and page.title_html == e(page.title) else page.title_html
    return f'<div class="room-head"><div class="room-title">{before}<h1>{title}</h1>{lead}{after}</div>{d}</div>'


def body(page):
    intro = "".join(n.html() for n in page.intro)
    return (f'<div class="part part-0">{intro}</div>' if intro else "") + B.sections_html(page)


def room(page):
    t = toc(page)
    pre = B.directory_filter("tabs") if page.name == "directory" else ""
    did = ' id="directory"' if pre else ""
    return shell(page, f'<div class="room">{head(page)}<div class="room-body{" has-toc" if t else ""}">{t}<div class="prose"{did}>{pre}{body(page)}</div></div></div>')


# ---------------------------------------------------------------- 首頁：整張平面圖
def home(page):
    h, acts, arts = C.home(), C.actions(), C.articles()
    ex = {x["href"]: x for x in h["explore"]}

    def more(href, tag="h2", hid=""):
        x = ex[href]
        return f'<{tag}{f' id="{hid}"' if hid else ""}>{x["title"]}</{tag}><p>{x["text"]}</p><p class="go"><a href="{href}">{x["label"]}</a></p>'
    latest = "".join(f'<li><h3>{B.article_link(a)}</h3><p class="meta">{B.article_meta(a)}</p></li>' for a in arts[:3])
    seats = "".join(f'<section class="seat" aria-labelledby="{p["id"]}"><span class="dish" aria-hidden="true">{p["num"]}</span><h3 id="{p["id"]}"><span class="no">{p["num"]}、</span>{p["rest"]}</h3>{"".join(p["paras"])}</section>' for p in h["points"])
    street = "".join(f'<li><p class="when">{a["when"].split("）")[0]}）{"</time>" if "</time>" not in a["when"].split("）")[0] else ""}</p><h3><a href="/actions#{a["id"]}">{a["title"]}</a></h3><p class="meta">{a["tag"]}</p></li>' for a in acts[:3])
    main = f"""<div class="plan">
<section class="rm rm-index" aria-labelledby="top">
<span class="front" aria-hidden="true"><span class="guest"></span></span>
<h1 id="top">福爾摩沙<br>自閉大公社</h1>
<p class="say">{h["tagline"]}</p>
<p class="lead">{h["lead"]}</p>
<p class="cta"><a class="btn btn-door" href="https://discord.gg/NV6Y4vcUNt" target="_blank" rel="noopener">加入 Discord 社群{C.EXT}</a> <a class="btn" href="/about">先看加入須知</a></p>
{draw_index()}
</section>
<section class="rm rm-articles" aria-labelledby="latest-articles">
<h2 id="latest-articles">最新文章</h2>
<ul class="fresh">{latest}</ul>
<p class="go"><a href="/articles">查看全部文章</a></p>
</section>
<section class="rm rm-positions" aria-labelledby="who">
<div class="who"><h2 id="who">我們是誰</h2><p class="say">{h["who"]}</p></div>
<div class="seats4">{seats}</div>
<div class="after"><p class="go"><a href="/positions">我們的立場</a></p><p class="go"><a href="/about">閱讀完整的關於與加入須知</a></p><div class="aside">{more("/glossary", "h3")}</div></div>
</section>
<section class="rm rm-about" aria-labelledby="rm-about">{more("/faq", hid="rm-about")}{draw_about()}</section>
<section class="rm rm-resources" aria-labelledby="rm-resources">{more("/resources", hid="rm-resources")}{draw_resources()}{more("/directory", "h3")}</section>
<section class="rm rm-sponsor" aria-labelledby="rm-sponsor">{more("/sponsor", hid="rm-sponsor")}{draw_sponsor()}</section>
</div>
<section class="road" aria-labelledby="recent">
<h2 id="recent">最近的行動</h2>
{draw_actions()}
<ul>{street}</ul>
<p class="go"><a href="/actions">查看全部行動紀錄</a></p>
</section>"""
    return shell(page, main, kind="home")


# ---------------------------------------------------------------- 文章列表：書架
def shelf(page):
    arts = C.articles()
    counts = {}
    for a in arts:
        counts[a["category"]] = counts.get(a["category"], 0) + 1
    opts = [("", f"全部（{len(arts)}）")] + [(k, f"{c}（{counts[c]}）") for c, k in C.CATEGORY_KEYS.items() if c in counts]
    months = {}
    for a in arts:
        months.setdefault(a["date"][:7], []).append(a)
    rows = ""
    for ym, items in months.items():
        y, m = ym.split("-")
        lis = ""
        for a in items:
            t = a["readingTime"]
            size = 1 + sum(t > x for x in (3, 7, 12, 18))
            link = B.article_link(a, f'<span class="bt">{C.tcy(a["title"])}</span>')
            lis += (f'<li class="book c-{C.CATEGORY_KEYS[a["category"]]} t{size}" data-item data-category="{C.CATEGORY_KEYS[a["category"]]}"><h3>{link}</h3>'
                    f'<p class="thick" aria-hidden="true">{t}<span>分</span></p><p class="meta">{B.article_meta(a)}</p><p class="sum">{e(a["summary"])}</p></li>')
        rows += f'<section class="row" data-group><h2 id="m-{ym}">{y} 年 {int(m)} 月</h2><ul class="shelf">{lis}</ul></section>'
    f = B.filter_form("flt", "#books", [("category", "分類", opts)], "目前顯示「{t}」，共 {n} 篇。", "目前顯示全部文章，共 {n} 篇。", "tabs")
    view = f'<div class="viewer" data-view-for="#books" hidden>{B.radios("view", "排列方式", [("shelf", "書架"), ("list", "清單")], "set-view", own=True)}</div>'
    topic = C.load("migrant-fact-check")
    side = f'<div class="topic"><p class="topic-k">專題</p><p class="topic-t"><a href="/migrant-fact-check">{topic.title}</a></p></div>'
    note = '<p class="legend">書背的厚度代表閱讀時間，底下的數字是分鐘數；顏色代表分類。</p>'
    main = f'<div class="room">{head(page)}<div class="room-body wide"><div class="shelf-top">{f}{view}</div>{note}{side}<div id="books" class="books">{rows}</div><p class="go"><a href="/feed.xml">以 Atom 訂閱源追蹤新文章</a></p></div></div>'
    return shell(page, main, kind="shelf")


# ---------------------------------------------------------------- 文章
def article(page, a):
    cat, key = a["category"], C.CATEGORY_KEYS[a["category"]]
    tags = "、".join(e(t) for t in a.get("tags", []))
    upd = f'更新於 <time datetime="{a["updated"]}">{C.zh_date(a["updated"])}</time>' if a.get("updated") else ""
    before = f'<p class="cat">{vh("分類：")}<a href="/articles?category={key}">{cat}</a><span class="tags">{vh("標籤：")}{tags}</span></p>'
    after = '<p class="meta">' + B.items(f'<time datetime="{a["date"]}">{C.zh_date(a["date"])}</time>', "作者：" + e(C.authors(a)), f'閱讀約 {a["readingTime"]} 分鐘', upd) + "</p>"
    if page.extra["action"]:
        after += f'<p class="meta act">{page.extra["action"]}</p>'
    t = toc(page, "本文目錄")
    rel = ""
    if page.extra["related"]:
        lis = "".join(f'<li><a href="{h}"{C.ext_attrs(x)}>{t_}</a><span class="meta">{e(mt)}</span></li>' for h, t_, x, mt in page.extra["related"])
        rel = f'<section class="part related"><h2 id="related">相關文章</h2><ul class="fresh">{lis}</ul></section>'
    main = f"""<article class="room">{head(page, before, after, draw_articles())}<div class="room-body{" has-toc" if t else ""}">{t}<div class="prose">{body(page)}{rel}{neighbours(page)}</div></div></article>"""
    scr = (["/assets/js/avatar-frame.js"] if page.extra["avatar"] else []) + (["/assets/js/share.js"] if page.extra["copylinks"] else [])
    return shell(page, main, scr, "article")


def neighbours(page):
    out = ""
    by = {a["slug"]: a for a in C.articles()}
    for k, label in (("prev", "上一篇"), ("next", "下一篇")):
        x = page.extra.get(k)
        if x:
            slug = x[0].rsplit("/", 1)[1]
            title = by[slug]["title"] if slug in by else C._clean_text(C.parse(x[2]).text()).replace(label, "").lstrip("：: ")
            ext = by.get(slug, {}).get("externalUrl") or not x[0].startswith("/")
            out += f'<li class="{k}"><a href="{x[0]}"{C.ext_attrs(ext)}><span class="nx">{label}</span><span>{e(title)}</span>{C.EXT if ext else ""}</a></li>'
    return f'<nav class="near" aria-label="上一篇與下一篇"><ul>{out}</ul><p class="go"><a href="/articles">回到文章列表</a></p></nav>'


# ---------------------------------------------------------------- 行動：門外的路與牆上的月曆
def actions(page):
    acts = C.actions()
    lis = ""
    for i, a in enumerate(acts):
        links = "".join(f"<li>{x}</li>" for x in a["links"])
        crowd = svg("f-few", 64, 64, "".join(o(x, y, 11, PASTEL[(i * 2 + k) % 6]) for k, (x, y) in enumerate([(20, 16), (44, 30), (22, 46)][:1 + i % 3])))
        lis += f"""<li id="{a["id"]}">{crowd}<div class="sign"><p class="when">{a["when"]}</p><h2>{a["title"]}</h2><p class="cat"><span>{a["tag"]}</span></p>
{f'<p class="place">{vh("地點：")}{a["place"]}</p>' if a["place"] else ""}<p>{a["desc"]}</p>{f'<ul class="plain" aria-label="相關連結">{links}</ul>' if links else ""}</div></li>"""
    main = f'<div class="outside">{head(page)}{B.calendars(acts)}<p class="meta count">共 {len(acts)} 場</p><ol class="walk">{lis}</ol></div>'
    return shell(page, main, kind="outside")


# ---------------------------------------------------------------- 查核：抽屜
def facts(page):
    strip, claims = C.facts()
    names, vn = dict(C.TOPICS), dict(C.VERDICTS)
    tc = {k: sum(c["topic"] == k for c in claims) for k, _ in C.TOPICS}
    vc = {k: sum(c["verdict"] == k for c in claims) for k, _ in C.VERDICTS}
    f = B.filter_form("flt", "#claims", [("topic", "主題", [("", f"全部（{len(claims)}）")] + [(k, f"{n}（{tc[k]}）") for k, n in C.TOPICS]),
                                          ("verdict", "判定", [("", "全部判定")] + [(k, f"{n}（{vc[k]}）") for k, n in C.VERDICTS])],
                      "目前顯示：{t}，共 {n} 條。", "目前顯示全部說法，共 {n} 條。", "side")
    top = "".join(f'<li><p class="fact-q"><a href="{s["href"]}">{e(s["q"])}</a></p><p class="fact-num">{e(s["num"])}</p><p>{s["text"]}</p></li>' for s in strip["items"])
    out = ""
    for k, n in C.TOPICS:
        cards = "".join(f"""<article class="claim" id="{c["id"]}" data-item data-topic="{k}" data-verdict="{c["verdict"]}" aria-labelledby="{c["id"]}-t"><h3 id="{c["id"]}-t">{c["title"]}</h3>
<p class="verdict v-{c["verdict"]}">{B.verdict_icon(c["verdict"])}{vh("判定：")}{vn[c["verdict"]]}</p><p class="answer">{c["answer"]}</p>
<details><summary>完整說明與來源{vh("：" + e(c["text"].strip("「」")))}</summary><div class="inside">{c["body"]}</div></details></article>""" for c in claims if c["topic"] == k)
        out += f'<section class="drawer" data-group><h2 id="{k}"><span class="drawer-label">{n}</span></h2>{cards}</section>'
    rest = B.verdict_legend(B.sections_html(page))
    main = f"""<div class="room">{head(page, after=f'<p class="meta">{page.extra["updated"]}</p>')}<div class="room-body wide">
<section class="part"><h2 id="key-numbers">{strip["title"]}</h2><p>{strip["text"]}</p><ul class="keys">{top}</ul></section>
<div class="cabinet">{B.topic_jumps(page)}{f}<div id="claims">{out}</div></div><div class="prose">{rest}</div></div></div>"""
    return shell(page, main, kind="facts")


CUSTOM = {"index": home, "articles": shelf, "actions": actions, "migrant-fact-check": facts}


def render(page):
    return CUSTOM.get(page.name, room)(page)
