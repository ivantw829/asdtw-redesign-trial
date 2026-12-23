"""三個版本共用、但不影響外觀的部分：<head>、試作切換列、定位點、閱讀設定的標記、CSS 展開、連結改寫、對比計算。"""
import re
from html import escape
from pathlib import Path

import content as C

TRIAL = C.ROOT / "trial"
SITE = "福爾摩沙自閉大公社"
VERSIONS = [("house", "屋裡"), ("paper", "紙上"), ("street", "路上")]
VH = '<span class="visually-hidden">{}</span>'


def vh(s):
    return VH.format(s)


def e(s):
    return escape(s, quote=False)


# ---------------------------------------------------------------- 連結改寫
_KEEP = re.compile(r"^/(assets|en|ja|data|trial|feed\.xml)(/|$)")


def localize(html, vid):
    """站內連結改指到同一個試作版本；說法專屬頁改成專區頁的錨點。live: 開頭的連結保留指向現行網站。"""
    def sub(m):
        url = m.group(2)
        if url.startswith("live:"):
            return f'{m.group(1)}"{url[5:]}"'
        if _KEEP.match(url):
            return m.group(0)
        if url.startswith("/fact-check/"):
            return f'{m.group(1)}"/trial/{vid}/migrant-fact-check#{url[12:]}"'
        return f'{m.group(1)}"/trial/{vid}{url}"'
    return re.sub(r'(\bhref=)"((?:live:)?/[^"]*)"', sub, html)


# ---------------------------------------------------------------- <head> 與共用列
def head(vid, vname, page, scripts=(), preload=()):
    title = SITE if page.name == "index" else f"{page.title}｜{SITE}"
    desc = C._clean_text(re.sub(r"<[^>]+>", "", page.lead or ""))[:150]
    pre = "".join(f'\n<link rel="preload" href="/trial/fonts/{f}" as="font" type="font/woff2" crossorigin>' for f in preload)
    js = "".join(f'\n<script src="{s}" defer></script>' for s in ["/trial/shared/ui.js", *scripts])
    return f"""<!DOCTYPE html>
<html lang="zh-Hant-TW" data-trial="{vid}" data-page="{page.nav}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}（設計試作：{vname}）</title>
<meta name="description" content="{escape(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">{pre}
<link rel="stylesheet" href="/trial/shared/core.css">
<link rel="stylesheet" href="/trial/{vid}/{vid}.css">
<link rel="expect" href="#page-end" blocking="render">
<script src="/trial/shared/prefs.js"></script>{js}
</head>"""


SKIP = '<a class="skip" href="#main">跳到主要內容</a>'


def accesskey(k, name):
    return (f'<a class="ak" href="#accesskey-{k.lower()}" id="accesskey-{k.lower()}" accesskey="{k}" title="{name}">'
            f'<span aria-hidden="true">:::</span><span class="visually-hidden">{name}</span></a>')


AK_U, AK_C, AK_Z = accesskey("U", "上方功能區塊"), accesskey("C", "中央內容區塊"), accesskey("Z", "下方功能區塊")


def trial_bar(vid, page):
    path = page.path
    items = []
    for i, name in VERSIONS:
        cur = ' aria-current="page"' if i == vid else ""
        items.append(f'<li><a href="/trial/{i}/{path}"{cur}>{name}</a></li>')
    items.append(f'<li><a href="live:/{path}">現行網站{vh("的同一頁")}</a></li>')
    items.append(f'<li><a href="/trial/"{" aria-current=" + chr(34) + "page" + chr(34) if vid == "compare" else ""}>三版比較</a></li>')
    return (f'<section class="trial" aria-label="設計試作"><p>設計試作，非正式網站</p><nav aria-label="切換設計版本"><ul>{"".join(items)}</ul></nav></section>')


# ---------------------------------------------------------------- 閱讀設定（原生單選鈕，外觀各版自己畫）
TEXTS = [("1", "標準"), ("2", "大"), ("3", "特大"), ("4", "最大")]
THEMES = [("system", "跟隨系統"), ("light", "淺色"), ("dark", "深色"), ("high", "高對比")]


def radios(name, legend, options, cls="", own=False, note=""):
    """own=True 表示這是該版本專屬的設定（分版本儲存）。"""
    o = "".join(f'<label class="opt opt-{v}"><input type="radio" name="{name}" value="{v}"{" checked" if i == 0 else ""} data-pref{"-own" if own else ""}="{name}"><span>{t}</span></label>'
                for i, (v, t) in enumerate(options))
    n = f'<p class="set-note">{note}</p>' if note else ""
    return f'<fieldset class="set {cls}"><legend>{legend}</legend><div class="opts">{o}</div>{n}</fieldset>'


def settings(extra=""):
    return radios("text", "字級", TEXTS, "set-text") + radios("theme", "配色", THEMES, "set-theme") + extra


def languages(page):
    """英文、日文這次沒有做新版，連到現行網站對應的頁面。"""
    p = page.path if not page.name.startswith("articles/") else "articles"
    return (f'<ul class="langs" aria-label="語言"><li><a href="live:/en/{p}" lang="en" hreflang="en">English</a></li>'
            f'<li><a href="live:/ja/{p}" lang="ja" hreflang="ja">日本語</a></li></ul>')


# ---------------------------------------------------------------- 標誌（單色，向量路徑取自 favicon.svg，不重畫）
_fav = (C.ROOT / "assets/img/favicon.svg").read_text(encoding="utf-8")
MARK_PATH = re.search(r'<path[^>]* d="([^"]+)"', _fav).group(1)


def mark(cls="mark", crop=True):
    box = "110 291 804 442" if crop else "0 0 1024 1024"
    return f'<svg class="{cls}" viewBox="{box}" aria-hidden="true" focusable="false"><path fill="currentColor" d="{MARK_PATH}"/><circle fill="currentColor" cx="690.2" cy="356.9" r="58"/></svg>'


ICON = '<img class="appicon" src="/assets/img/favicon.svg" width="44" height="44" alt="">'


# ---------------------------------------------------------------- 篩選（原生單選鈕，JS 才顯示）
def filter_form(fid, target, groups, status, status_all, cls=""):
    """groups: [(名稱, 圖例, [(值, 文字)])]；target 是清單的選擇器。"""
    fs = ""
    for name, legend, opts in groups:
        o = "".join(f'<label class="opt opt-{v[0] or "all"}"><input type="radio" name="{name}" value="{v[0]}"{" checked" if i == 0 else ""}{f' data-label="{v[2]}"' if len(v) > 2 else ""}><span>{v[1]}</span></label>' for i, v in enumerate(opts))
        fs += f'<fieldset class="filter-group"><legend>{legend}</legend><div class="opts">{o}</div></fieldset>'
    return (f'<form class="filter {cls}" id="{fid}" data-filter="{target}" data-status="{status}" data-status-all="{status_all}" hidden>{fs}'
            f'<p class="filter-status" role="status" aria-live="polite"></p></form>')


def topic_jumps(page):
    """查核頁沒有 JavaScript 時的主題跳轉清單（有 JS 時由篩選取代，見 core.css 的 .js [data-nojs]）。"""
    lis = "".join(f'<li><a href="#{k}">{n}</a></li>' for k, n in C.TOPICS) + "".join(f'<li><a href="#{s.id}">{e(s.text)}</a></li>' for s in page.sections)
    return f'<nav class="jumps" aria-label="本頁章節" data-nojs><ul class="jump-list">{lis}</ul></nav>'


def items(*parts):
    """日期、作者、閱讀時間這類並排的小資訊：每項一個 span，窄畫面時整項換行。"""
    return " ".join(f'<span class="mi">{x}</span>' for x in parts if x)


def article_meta(a, cat=True):
    return items(f'<time datetime="{a["date"]}">{C.zh_date(a["date"])}</time>', e(C.authors(a)), f'閱讀約 {a["readingTime"]} 分鐘', a["category"] if cat else "", e(a.get("externalSite") or ""))


def article_link(a, title=None):
    t = title or e(a["title"])
    if a.get("externalUrl"):
        return f'<a href="{a["externalUrl"]}" target="_blank" rel="noopener">{t}{C.EXT}</a>'
    return f'<a href="/articles/{a["slug"]}">{t}</a>'


def directory_filter(cls=""):
    """名錄頁的特質篩選；選項與狀態文字照現行頁面。"""
    d = C.directory_options()
    return filter_form("flt", "#directory", [("traits", d["legend"], d["options"])], d["status"], d["status_all"], cls)


def sections_html(page, cls="part", tag="h2", heading=None):
    """把各章節排成 <section>；名錄卡片補上篩選要用的標記。"""
    out = ""
    for s in page.sections:
        h = s.html().replace('class="profile-card" data-traits', 'class="profile-card" data-item data-traits')
        g = " data-group" if "data-item" in h else ""
        t = heading(s) if heading else s.title
        out += f'<section class="{cls}{" " + s.cls if s.cls else ""}"{g}><{tag} id="{s.id}">{t}</{tag}>{h}</section>'
    return out


# ---------------------------------------------------------------- 月曆與判定圖示
def calendars(acts):
    """每個月一張表，有行動的日子連到下面那一筆。"""
    import calendar as cal
    days = {}
    for a in acts:
        for t in a["times"]:
            days.setdefault(t, a)
    out = ""
    for y, m in sorted({(int(t[:4]), int(t[5:7])) for t in days}, reverse=True):
        rows = ""
        for w in cal.Calendar(6).monthdayscalendar(y, m):
            tds = ""
            for d in w:
                k = f"{y}-{m:02d}-{d:02d}"
                if not d:
                    tds += "<td></td>"
                elif k in days:
                    tds += f'<td class="on"><a href="#{days[k]["id"]}">{d}{vh(f"日：{days[k]["text"]}")}</a></td>'
                else:
                    tds += f"<td>{d}</td>"
            rows += f"<tr>{tds}</tr>"
        ths = "".join(f'<th scope="col">{x}</th>' for x in "日一二三四五六")
        out += f'<table class="cal"><caption>{y} 年 {m} 月</caption><thead><tr>{ths}</tr></thead><tbody>{rows}</tbody></table>'
    return f'<div class="cals">{out}</div>'


VICON = {"false": "M5 5l14 14M19 5L5 19", "partly": "M12 3a9 9 0 000 18z", "misleading": "M12 4l9 16H3zM12 10v5M12 17.4v.2", "mostly": "M4 13l5 5L20 6",
         "unverified": "M8 9a4 4 0 118 0c0 3-4 3-4 6M12 18.6v.2", "opinion": "M4 5h16v11h-8l-5 4v-4H4z"}


def verdict_icon(v):
    fill = " solid" if v == "partly" else ""
    ring = '<circle cx="12" cy="12" r="9"/>' if v == "partly" else ""
    return f'<svg class="vi{fill}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{ring}<path d="{VICON[v]}"/></svg>'


def verdict_legend(html):
    """查核頁「判定說明」裡的標籤，換成同一組圖示。"""
    html = html.replace('<span class="verdict-icon" aria-hidden="true"></span>', "").replace('class="verdict verdict-', 'class="verdict v-')
    for k, _ in C.VERDICTS:
        html = html.replace(f'<span class="verdict v-{k}">', f'<span class="verdict v-{k}">{verdict_icon(k)}')
    return html


# ---------------------------------------------------------------- CSS：色票與配色專用規則展開成「按鈕版＋系統版」
def _blocks(css, start):
    """回傳從 start（指向 '{' 之後）到對應 '}' 的內容與結束位置。"""
    depth, i = 1, start
    while depth:
        c = css[i]
        depth += (c == "{") - (c == "}")
        i += 1
    return css[start:i - 1], i


def _prefix(css, pre):
    """把一段規則的每個選擇器前面加上 pre（:root 換成 pre 本身）；支援一層 @container／@media。"""
    out, i = "", 0
    while True:
        j = css.find("{", i)
        if j < 0:
            return out + css[i:]
        sel, (body, k) = css[i:j], _blocks(css, j + 1)
        if sel.strip().startswith("@"):
            out += f"{sel}{{{_prefix(body, pre)}}}"
        else:
            lead = re.match(r"\s*", sel).group(0)
            parts = [s.strip() for s in re.split(r",(?![^(]*\))", sel.strip())]
            out += lead + ", ".join(pre + s[5:] if s.startswith(":root") else f"{pre} {s}" for s in parts) + f" {{{body}}}"
        i = k


def expand_css(src, tokens):
    """src 裡可以寫 @theme dark { … }／@theme high { … }；tokens = {light, dark, high}。"""
    def decl(d):
        return " ".join(f"--{k}: {v};" for k, v in d.items())
    src = re.sub(r"minmax\((\d[\d.]*rem),", r"minmax(min(100%, \1),", src)   # 放大字級時欄寬不超過容器
    css = f":root {{ color-scheme: light; {decl(tokens['light'])} }}\n"
    rules = {"dark": "", "high": ""}
    out, i = "", 0
    for m in re.finditer(r"@theme (dark|high) \{", src):
        if m.start() < i:
            continue
        body, end = _blocks(src, m.end())
        out += src[i:m.start()]
        rules[m.group(1)] += body
        i = end
    out += src[i:]
    for t, q in (("dark", "(prefers-color-scheme: dark)"), ("high", "(prefers-contrast: more)")):
        d = f"color-scheme: dark; {decl(tokens[t])}"
        css += f"@media {q} {{ :root:not([data-theme]) {{ {d} }} }}\n"
    for t in ("dark", "high"):
        css += f':root[data-theme="{t}"] {{ color-scheme: dark; {decl(tokens[t])} }}\n'
    tail = ""
    for t, q in (("dark", "(prefers-color-scheme: dark)"), ("high", "(prefers-contrast: more)")):
        if rules[t].strip():
            tail += f"@media {q} {{{_prefix(rules[t], ':root:not([data-theme])')}}}\n"
            tail += _prefix(rules[t], f':root[data-theme="{t}"]') + "\n"
    return css + out + tail


# ---------------------------------------------------------------- 對比
def _lum(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    x, y = sorted((_lum(a), _lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def check_tokens(vid, tokens, text_pairs, ui_pairs):
    """文字 7:1、元件 3:1，不到就中止產生。"""
    bad = []
    for theme, t in tokens.items():
        for pairs, need in ((text_pairs, 7), (ui_pairs, 3)):
            for fg, bgs in pairs:
                for bg in bgs:
                    r = contrast(t[fg], t[bg])
                    if r < need:
                        bad.append(f"{vid}/{theme}: --{fg} {t[fg]} 在 --{bg} {t[bg]} 只有 {r:.2f}:1（要 {need}:1）")
    if bad:
        raise SystemExit("色票對比不足：\n  " + "\n  ".join(bad))
