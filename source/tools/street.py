"""版本三「路上」：網站是一條街。導盲磚從目前這一頁的站牌轉個彎，沿著左側一路鋪到頁尾；每到一個標題就有一塊圓點磚。

導盲磚的規則照真的來：線條磚＝往前走，圓點磚＝停下來（轉彎、路口、終點）。
"""
import re

import base as B
import content as C
from base import e, vh

ID, NAME = "street", "路上"
FONTS = [("street-sign", "Asdtw Trial Sign", 700, "street"), ("street-road", "Asdtw Trial Road", 700, "street-road")]
DISPLAY = {"street": "h1:not(.paint),h2,.brand,.line a,.btn,summary,legend,.toc-title,.need,.date,.min,.stat-num,.fact-num,.note-title,.big,.tel,.cal caption,.claim h3,.verdict,.point h3,.stop h3,.nx,.kind,.finance-totals dd,button",
           "street-road": ".paint"}

LIGHT = dict(road="#2f3236", paint="#fbfaf6", paint2="#dcdcda", ground="#ecebe5", plate="#fbfaf6", ink="#1e2124", ink2="#3d4146", line="#c3c4bf", edge="#62676d",
             blue="#123e7c", onblue="#ffffff", link="#123e7c", yellow="#edb21e", bar="#f8cf63", groove="#c48d10", onyellow="#1e2124", tint="#fae7b0", focus="#1e2124", kerb="#d6d5ce",
             sbg="#ffffff", sred="#b3372b", sblue="#123e7c", sink="#1e2124", son="#ffffff")
DARK = dict(road="#15171a", paint="#f3f1ea", paint2="#cfcdc6", ground="#24272b", plate="#2f3338", ink="#f3f1ea", ink2="#d0cec7", line="#4d5258", edge="#a0a5ab",
            blue="#1b4a8c", onblue="#ffffff", link="#b4d3f8", yellow="#d9a323", bar="#e9bd55", groove="#a37512", onyellow="#15171a", tint="#423714", focus="#ffffff", kerb="#3a3e44",
            sbg="#f3f1ea", sred="#b3372b", sblue="#1b4a8c", sink="#1e2124", son="#ffffff")
HIGH = dict(road="#000000", paint="#ffffff", paint2="#ffffff", ground="#000000", plate="#000000", ink="#ffffff", ink2="#ffffff", line="#ffffff", edge="#ffffff",
            blue="#000000", onblue="#ffffff", link="#ffff00", yellow="#ffff00", bar="#ffff00", groove="#000000", onyellow="#000000", tint="#000000", focus="#ffff00", kerb="#ffffff",
            sbg="#000000", sred="#ffffff", sblue="#000000", sink="#ffffff", son="#ffffff")
TOKENS = dict(light=LIGHT, dark=DARK, high=HIGH)
TEXT_PAIRS = [("ink", ["ground", "plate", "tint"]), ("ink2", ["ground", "plate"]), ("link", ["ground", "plate", "tint"]), ("paint", ["road"]), ("paint2", ["road"]), ("onblue", ["blue"]), ("onyellow", ["yellow"])]
UI_PAIRS = [("edge", ["ground", "plate"]), ("focus", ["ground", "plate"]), ("yellow", ["road"]), ("sred", ["sbg"]), ("sink", ["sbg"]), ("son", ["sblue"])]

ARROW = '<svg class="arrow" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 12h15M12.5 5.5L19 12l-6.5 6.5"/></svg>'


# ---------------------------------------------------------------- 圖：人孔蓋、判定標誌
def manhole():
    """人孔蓋：同心圓與一圈短槽，中間是標誌（照既定的單色版，不改形）。"""
    import math
    slots = "".join('<path d="M{:.1f} {:.1f}L{:.1f} {:.1f}"/>'.format(*(200 + r * f(a) for r in (142, 176) for f in (math.cos, math.sin))) for a in (math.radians(i * 11.25) for i in range(32)))
    return (f'<svg class="manhole" viewBox="0 0 400 400" aria-hidden="true" focusable="false"><g class="iron"><circle cx="200" cy="200" r="194"/><circle cx="200" cy="200" r="122"/>{slots}</g>'
            f'<g transform="translate(200 200) scale(.2) translate(-512 -512)"><path class="logo" d="{B.MARK_PATH}"/><circle class="logo" cx="690.2" cy="356.9" r="58"/></g></svg>')


SIGNS = {
    "false": '<circle class="s-bg" cx="32" cy="32" r="28"/><circle class="s-red" cx="32" cy="32" r="27"/><path class="s-ink" d="M22 22l20 20M42 22L22 42"/>',
    "partly": '<path class="s-bg" d="M32 3l29 29-29 29L3 32z"/><path class="s-half" d="M32 3L3 32l29 29z"/><path class="s-line" d="M32 5l27 27-27 27L5 32z"/>',
    "misleading": '<path class="s-bg" d="M32 6l29 50H3z"/><path class="s-red join" d="M32 9l25.5 44h-51z"/><path class="s-ink" d="M32 25v13M32 46v.4"/>',
    "mostly": '<circle class="s-blue" cx="32" cy="32" r="29"/><path class="s-on" d="M19 33l9 9 17-19"/>',
    "unverified": '<rect class="s-blue" x="4" y="4" width="56" height="56" rx="6"/><path class="s-on" d="M23 25a9 9 0 1118 0c0 7-9 7-9 14M32 47v.4"/>',
    "opinion": '<path class="s-bg" d="M4 9h56v38H34L22 58V47H4z"/><path class="s-line join" d="M5 10h54v36H34L23 56V46H5z"/><path class="s-ink thin" d="M16 23h32M16 33h22"/>',
}


def sign(v):
    return f'<svg class="sg" viewBox="0 0 64 64" aria-hidden="true" focusable="false">{SIGNS[v]}</svg>'


# ---------------------------------------------------------------- 外殼
def top(page):
    own = (B.radios("step", "一次看多少", [("all", "整頁"), ("one", "一次一段")], "set-own", own=True, note="有章節的頁面才會分段。")
           + B.radios("tiles", "地面花紋", [("on", "顯示"), ("off", "收起")], "set-own", own=True))
    li, at = "", 1
    for i, (n, t) in enumerate(C.NAV):
        here = n == page.nav
        at = i + 1 if here else at
        aria = ' aria-current="page"' if here and page.name == n else ' aria-current="true"' if here else ""
        li += f'<li{' class="here"' if here else ""}><a href="/{"" if n == "index" else n}"{aria}><span>{t}</span></a></li>'
    return f"""<header class="top">{B.AK_U}
<div class="bar"><a class="brand" href="/">{B.mark()}<span>福爾摩沙自閉大公社</span></a>
<details class="settings" data-menu data-js hidden><summary>閱讀設定</summary><div class="set-box">{B.settings(own)}</div></details>
{B.languages(page)}</div>
<nav class="line at-{at}" aria-label="主要導覽"><ul>{li}</ul></nav>
</header>"""


def end():
    f = C.footer()
    cols, plates = "", ""
    for i, (t, links) in enumerate(f["groups"]):
        lis = "".join(f'<li><a href="{h}"{C.ext_attrs(x)}>{e(n)}{C.EXT if x else ""}</a></li>' for h, n, x in links)
        if "平台" in t:
            plates = f'<div class="plates"><h2 id="ft{i}">{t}</h2><ul aria-labelledby="ft{i}">{lis}</ul></div>'
        else:
            cols += f'<div><h2 id="ft{i}">{t}</h2><ul aria-labelledby="ft{i}">{lis}</ul></div>'
    return f"""<footer class="end">{B.AK_Z}
<nav class="end-links" aria-label="頁尾導覽">{cols}</nav>
{plates}
<div class="colophon"><p>{f["tagline"]}</p><p>{f["license"]}</p></div>
{manhole()}
</footer>"""


def shell(page, main, scripts=(), kind=""):
    return f"""{B.head(ID, NAME, page, ["/trial/street/street.js", *scripts], ["street-sign-0.woff2", "street-road-0.woff2"])}
<body class="k-{kind or 'page'}">
{B.SKIP}
{B.trial_bar(ID, page)}
<div class="site">
<div class="street">
{top(page)}
<main id="main" tabindex="-1" class="way">{B.AK_C}
{main}
<i class="stop-tile" aria-hidden="true"></i>
</main>
{end()}
</div>
</div>
<span id="page-end" hidden></span>
</body>
</html>
"""


KERB = '<div class="kerb way" aria-hidden="true"></div>'


def road(inner, cls=""):
    return f'<div class="road way {cls}">{inner}</div>{KERB}'


# ---------------------------------------------------------------- 一般頁面
def side(page, title="本頁章節"):
    """路線圖式的目錄，加上「一次看一段」。"""
    if len(page.sections) < 2:
        return ""
    lis = "".join(f'<li><a href="#{s.id}">{e(s.text)}</a></li>' for s in page.sections)
    step = '<p class="step-on" data-js hidden><button type="button" data-step-toggle aria-pressed="false">一次看一段</button></p>' if len(page.sections) > 2 else ""
    return f'<div class="side"><nav class="toc" aria-labelledby="toc-t" data-toc><p class="toc-title" id="toc-t">{title}</p><ol>{lis}</ol></nav>{step}</div>'


def body(page):
    intro = "".join(n.html() for n in page.intro)
    return (f'<div class="part part-0">{intro}</div>' if intro else "") + B.sections_html(page)


def tel(html):
    """求助專線：號碼放大成緊急電話的牌子，文字順序不變。"""
    return re.sub(r"<h3>([^<]*?)\s*(\d{4})</h3>", r'<h3 class="call"><span>\1</span> <span class="tel">\2</span></h3>', html)


def page_(page):
    lead = f'<p class="lead">{page.lead}</p>' if page.lead else ""
    s = side(page)
    pre = B.directory_filter("chips") if page.name == "directory" else ""
    did = ' id="directory"' if pre else ""
    b = tel(body(page)) if page.name == "resources" else body(page)
    steps = " data-steps" if "data-step-toggle" in s else ""
    return shell(page, road(f'<h1 class="paint">{page.title_html}</h1>{lead}') + f'<div class="walk{"" if s else " no-side"}">{s}<div class="prose"{did}{steps}>{pre}{b}</div></div>')


# ---------------------------------------------------------------- 首頁
# 依「你想做什麼」分流；右邊是目的地原本的頁名
WAYS = [("想加入社群", "關於與加入須知", "/about"), ("現在很難受，想找人談", "緊急心理支持與文字協談", "/resources#crisis"), ("想知道我們做過什麼", "行動紀錄", "/actions"),
        ("想讀文章", "文章", "/articles"), ("想查證移工的說法", "外籍移工事實查核專區", "/migrant-fact-check"), ("想採訪、研究或合作", "合作、採訪與研究須知", "/collaborate"),
        ("想贊助", "贊助我們", "/sponsor"), ("網站看不清楚或用不順", "無障礙與聯絡", "/accessibility")]


def home(page):
    h, acts, arts = C.home(), C.actions(), C.articles()
    ways = "".join(f'<li><a href="{u}"><span class="need">{a}</span> <span class="to">{b}</span>{ARROW}</a></li>' for a, b, u in WAYS)
    points = "".join(f'<section class="point"><h3 id="{p["id"]}">{p["title"]}</h3>{"".join(p["paras"])}</section>' for p in h["points"])
    stops = "".join(f'<li><p class="date" aria-hidden="true">{a["m"]}/{a["d"]}</p><h3><a href="/actions#{a["id"]}">{a["title"]}</a></h3><p class="meta">{B.items(day(a), a["tag"])}</p></li>' for a in acts[:3])
    more = "".join(f'<li><h3><a href="{x["href"]}">{x["title"]}</a></h3><p>{x["text"]}</p></li>' for x in h["explore"])
    hero = f"""<div class="hello"><h1 class="paint"><span class="four">福爾摩沙</span><br>自閉大公社</h1><p class="tagline">{h["tagline"]}</p><p class="lead">{h["lead"]}</p>
<p class="cta"><a class="btn btn-go" href="https://discord.gg/NV6Y4vcUNt" target="_blank" rel="noopener">加入 Discord 社群{C.EXT}</a> <a class="under" href="/about">先看加入須知</a></p></div>
<div class="zebra" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i><i></i></div>"""
    main = road(hero, "hero") + f"""<section class="stay" aria-labelledby="ways"><div class="board"><h2 id="ways">你要去哪裡？</h2><ul class="ways">{ways}</ul></div></section>
<section class="stay" aria-labelledby="who"><h2 id="who">我們是誰</h2><p class="big">{h["who"].replace("互助倡議社群", '<span class="ph">互助倡議社群</span>')}</p><div class="points">{points}</div>
<p class="go"><a href="/positions">我們的立場</a> <a href="/about">閱讀完整的關於與加入須知</a></p></section>
<section class="stay" aria-labelledby="recent"><h2 id="recent">最近的行動</h2><ul class="stops-h">{stops}</ul><p class="go"><a href="/actions">查看全部行動紀錄</a></p></section>
<section class="stay" aria-labelledby="latest-articles"><h2 id="latest-articles">最新文章</h2>{timetable(arts[:3], "h3")}<p class="go"><a href="/articles">查看全部文章</a></p></section>
<section class="stay" aria-labelledby="explore"><h2 id="explore">探索更多</h2><ul class="index">{more}</ul></section>"""
    return shell(page, main, kind="home")


def day(a):
    """「2026 年 12 月 20 日（日）10:00」只留日期。"""
    w = a["when"]
    i = w.find("）")
    s = w[:i + 1] if i > 0 else w
    return s + "</time>" * (s.count("<time") - s.count("</time>"))


# ---------------------------------------------------------------- 文章列表：站牌上的時刻表
def slot(m):
    return "s" if m <= 3 else "m" if m <= 9 else "l"


def timetable(arts, tag="h2", attrs="", item=False):
    lis = ""
    for a in arts:
        d = f' data-item data-category="{C.CATEGORY_KEYS[a["category"]]}" data-time="{slot(a["readingTime"])}"' if item else ""
        meta = B.items(f'<time datetime="{a["date"]}">{C.zh_date(a["date"])}</time>', e(C.authors(a)), a["category"], e(a.get("externalSite") or ""))
        lis += (f'<li{d}><{tag}>{B.article_link(a)}</{tag}><p class="min">{vh("閱讀約 ")}<b>{a["readingTime"]}</b> 分鐘</p><p class="sum">{e(a["summary"])}</p><p class="meta">{meta}</p></li>')
    return f'<ul class="times"{attrs}>{lis}</ul>'


def times(page):
    arts = C.articles()
    cat, tm = {}, {}
    for a in arts:
        cat[a["category"]] = cat.get(a["category"], 0) + 1
        tm[slot(a["readingTime"])] = tm.get(slot(a["readingTime"]), 0) + 1
    f = B.filter_form("flt", "#times", [("time", "你有多少時間？", [("", f"都可以（{len(arts)}）"), ("s", f'3 分鐘以內（{tm["s"]}）'), ("m", f'4 到 9 分鐘（{tm["m"]}）'), ("l", f'10 分鐘以上（{tm["l"]}）')]),
                                         ("category", "分類", [("", f"全部（{len(arts)}）")] + [(k, f"{c}（{cat[c]}）") for c, k in C.CATEGORY_KEYS.items() if c in cat])],
                      "目前顯示「{t}」，共 {n} 篇。", "目前顯示全部文章，共 {n} 篇。", "chips")
    t = C.load("migrant-fact-check")
    topic = f'<p class="topic"><span class="kind">專題</span> <a href="/migrant-fact-check">{t.title}</a></p>'
    main = road(f'<h1 class="paint">{page.title_html}</h1><p class="lead">{page.lead}</p>') + f'<div class="walk wide no-side"><div class="prose">{f}{topic}{timetable(arts, "h2", ' id="times"', True)}<p class="go"><a href="/feed.xml">以 Atom 訂閱源追蹤新文章</a></p></div></div>'
    return shell(page, main, kind="times")


# ---------------------------------------------------------------- 文章
def article(page, a):
    cat, key = a["category"], C.CATEGORY_KEYS[a["category"]]
    upd = f'更新於 <time datetime="{a["updated"]}">{C.zh_date(a["updated"])}</time>' if a.get("updated") else ""
    tags = "、".join(e(t) for t in a.get("tags", []))
    meta = B.items(f'<time datetime="{a["date"]}">{C.zh_date(a["date"])}</time>', "作者：" + e(C.authors(a)), f'閱讀約 {a["readingTime"]} 分鐘', upd, f"標籤：{tags}" if tags else "")
    rel = ""
    if page.extra["related"]:
        lis = "".join(f'<li><h3><a href="{h}"{C.ext_attrs(x)}>{t_}</a></h3><p class="meta">{e(mt)}</p></li>' for h, t_, x, mt in page.extra["related"])
        rel = f'<section class="after"><h2 id="related">相關文章</h2><ul class="index">{lis}</ul></section>'
    h1 = C.nobr_title(page.title) if page.title_html == e(page.title) else page.title_html
    s = side(page, "本文目錄")
    steps = " data-steps" if "data-step-toggle" in s else ""
    act = f'<p class="meta act">{page.extra["action"]}</p>' if page.extra["action"] else ""
    head = f'<p class="kind-row">{vh("分類：")}<a class="kind" href="/articles?category={key}">{cat}</a></p><h1>{h1}</h1>{f'<p class="lead">{page.lead}</p>' if page.lead else ""}<p class="meta">{meta}</p>{act}'
    main = f"""<article>{road(head, "head")}<div class="walk{"" if s else " no-side"}">{s}<div class="prose"{steps}>{body(page)}</div><div class="tail">{rel}{near(page)}</div></div></article>"""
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
            out += f'<li class="{k}"><a href="{x[0]}"{C.ext_attrs(ext)}>{ARROW}<span class="nx">{label}</span> <span>{e(t)}</span>{C.EXT if ext else ""}</a></li>'
    return f'<nav class="near" aria-label="上一篇與下一篇"><ul>{out}</ul><p class="go"><a href="/articles">回到文章列表</a></p></nav>'


# ---------------------------------------------------------------- 行動：一個月一段路，一場行動一站
def route(page):
    acts, months = C.actions(), []
    for a in acts:
        k = (a["y"], a["m"])
        if not months or months[-1][0] != k:
            months.append((k, []))
        months[-1][1].append(a)
    out = ""
    for (y, m), xs in months:
        lis = ""
        for a in xs:
            links = "".join(f"<li>{x}</li>" for x in a["links"])
            two = f'<i>–</i>{a["times"][-1][8:].lstrip("0")}' if len(a["times"]) > 1 and a["times"][-1] != a["times"][0] else ""
            lis += f"""<li id="{a["id"]}" class="stop"><p class="date" aria-hidden="true">{a["m"]}/{a["d"]}{two}</p><h3>{a["title"]}</h3>
<p class="meta">{a["when"]}</p><p class="what">{B.items(f'<span class="kind">{a["tag"]}</span>', (vh("地點：") + a["place"]) if a["place"] else "")}</p><p>{a["desc"]}</p>{f'<ul class="plain" aria-label="相關連結">{links}</ul>' if links else ""}</li>"""
        out += f'<section class="month"><h2 id="m-{y}-{m}">{y} 年 {m} 月{f"<span> {len(xs)} 場</span>"}</h2>{B.calendars(xs)}<ol class="stops">{lis}</ol></section>'
    main = road(f'<h1 class="paint">{page.title_html}</h1><p class="lead">{page.lead}</p><p class="meta">共 {len(acts)} 場</p>') + f'<div class="walk wide no-side"><div class="prose">{out}</div></div>'
    return shell(page, main, kind="route")


# ---------------------------------------------------------------- 查核：每個判定是一種交通標誌的形狀，旁邊一定有字
def facts(page):
    strip, claims = C.facts()
    vn = dict(C.VERDICTS)
    tc = {k: sum(c["topic"] == k for c in claims) for k, _ in C.TOPICS}
    vc = {k: sum(c["verdict"] == k for c in claims) for k, _ in C.VERDICTS}
    f = B.filter_form("flt", "#claims", [("verdict", "判定", [("", f"全部判定（{len(claims)}）", "全部判定")] + [(k, f"{sign(k)}{n}（{vc[k]}）", n) for k, n in C.VERDICTS]),
                                          ("topic", "主題", [("", f"全部主題（{len(claims)}）")] + [(k, f"{n}（{tc[k]}）") for k, n in C.TOPICS])],
                      "目前顯示：{t}，共 {n} 條。", "目前顯示全部說法，共 {n} 條。", "chips")
    keys = "".join(f'<li><p class="fact-q"><a href="{s["href"]}">{e(s["q"])}</a></p><p class="fact-num">{e(s["num"])}</p><p>{s["text"]}</p></li>' for s in strip["items"])
    out = ""
    for k, n in C.TOPICS:
        cards = "".join(f"""<article class="claim" id="{c["id"]}" data-item data-topic="{k}" data-verdict="{c["verdict"]}" aria-labelledby="{c["id"]}-t"><h3 id="{c["id"]}-t">{c["title"]}</h3>
<p class="verdict">{sign(c["verdict"])}<span>{vh("判定：")}{vn[c["verdict"]]}</span></p><p class="answer">{c["answer"]}</p>
<details><summary>完整說明與來源{vh("：" + e(c["text"].strip("「」")))}</summary><div class="inside">{c["body"]}</div></details></article>""" for c in claims if c["topic"] == k)
        out += f'<section class="pile" data-group><h2 id="{k}">{n}</h2><div class="claims">{cards}</div></section>'
    rest = B.verdict_legend(B.sections_html(page))
    for k, _ in C.VERDICTS:
        rest = rest.replace(B.verdict_icon(k), sign(k))
    main = road(f'<h1 class="paint">{page.title_html}</h1><p class="lead">{page.lead}</p><p class="meta">{page.extra["updated"]}</p>') + f"""<div class="walk wide no-side"><div class="prose">
<section class="part"><h2 id="key-numbers">{strip["title"]}</h2><p>{strip["text"]}</p><ul class="keys">{keys}</ul></section>
{B.topic_jumps(page)}{f}<div id="claims">{out}</div><div class="notes">{rest}</div></div></div>"""
    return shell(page, main, kind="facts")


CUSTOM = {"index": home, "articles": times, "actions": route, "migrant-fact-check": facts}


def render(page):
    return CUSTOM.get(page.name, page_)(page)
