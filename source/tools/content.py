"""把現有網站的頁面讀成「內容模型」：標題、導言、章節、文章、行動、查核說法、頁尾連結。

三個試作版本都只拿這裡的內容去排版，文字一律照原頁，不在這裡增刪改寫。
"""
import json
import re
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

from dom import Node, parse

ROOT = Path(__file__).resolve().parents[2]
PAGES = ["about", "positions", "actions", "articles", "resources", "sponsor", "accessibility", "faq", "directory",
         "glossary", "migrant-fact-check", "collaborate", "anti-fraud", "finances", "sitemap"]
# 導覽：檔名、導覽文字（沿用現行網站）
NAV = [("index", "首頁"), ("about", "關於"), ("positions", "立場"), ("actions", "行動"), ("articles", "文章"),
       ("resources", "資源"), ("sponsor", "贊助"), ("accessibility", "聯絡")]
# 不在導覽裡的頁面，歸在哪一個導覽項目底下（決定房間、紙色與路牌）
PARENT = {"faq": "about", "glossary": "positions", "directory": "resources", "migrant-fact-check": "articles",
          "collaborate": "accessibility", "anti-fraud": "sponsor", "finances": "sponsor", "sitemap": "accessibility"}
CATEGORY_KEYS = {"社群公告": "announcements", "議題觀點": "perspectives", "技術教學": "tutorials", "行動記事": "action-reports"}
TOPICS = [("insurance", "勞保、健保與稅"), ("pregnancy", "懷孕、生育與健檢"), ("shelter", "安置中心與 NGO"), ("absconding", "失聯（逃逸）"),
          ("wages", "薪資、零付費與國際比較"), ("fund", "就業安定基金"), ("rights", "工會、集會與居留")]
VERDICTS = [("false", "錯誤"), ("partly", "部分正確"), ("misleading", "誤導或缺脈絡"), ("mostly", "大致正確"), ("unverified", "無法確認"), ("opinion", "意見")]
EXT = '<span class="visually-hidden">（另開新視窗）</span>'
DROP = [".eyebrow", ".article-share", ".comments", ".badge-pride", ".hero-art", "[data-article-filter]", "[data-directory-filter]",
        "[data-fact-filter]", "[data-actions-calendar]", ".claim-permalink", "[data-fact-filter-status]", "[data-fact-empty]"]


@dataclass
class Section:
    id: str
    title: str          # 標題的 HTML
    text: str           # 標題的純文字
    nodes: list = field(default_factory=list)
    cls: str = ""

    def html(self):
        return "".join(n.html() for n in self.nodes)


@dataclass
class Page:
    name: str           # 檔名（不含 .html），文章為 articles/<slug>
    title: str          # h1 純文字
    title_html: str
    lead: str = ""
    intro: list = field(default_factory=list)
    sections: list = field(default_factory=list)
    extra: dict = field(default_factory=dict)

    @property
    def nav(self):
        if self.name.startswith("articles/"):
            return "articles"
        return PARENT.get(self.name, self.name)

    @property
    def path(self):
        return "" if self.name == "index" else self.name


def _solo(m):
    """整段、整個清單項目或整格就只有一個連結時加上 .solo，樣式會把點擊範圍撐到 44px（WCAG 2.5.5）。"""
    def norm(t):
        return re.sub(r"\s", "", t)
    for a in m.qa("a"):
        if not a.get("href") or a.has("btn"):
            continue
        p = a.parent
        while p is not None and p.tag in ("strong", "em", "b", "span"):
            p = p.parent
        if p is not None and p.tag in ("p", "li", "dd", "td", "th", "h3", "h4", "figcaption"):
            own = "".join(c if isinstance(c, str) else "" if c.tag in ("ul", "ol") else c.text() for c in p.children)
            if norm(own) == norm(a.text()):
                a.set_class(*[c for c in a.classes if c != "solo"], "solo")


def _corner(m):
    """表格左上角空著的欄標題改成一般儲存格：空的 <th> 會讓報讀器唸出沒有內容的標題。"""
    for th in m.qa("th"):
        if th.get("scope") == "col" and not th.text().strip():
            th.tag = "td"
            th.attrs.pop("scope")


def _main(rel):
    m = parse((ROOT / rel).read_text(encoding="utf-8")).q("main")
    for sel in DROP:
        for n in m.qa(sel):
            n.remove()
    _solo(m)
    _corner(m)
    return m


def _flat(node):
    """拆掉只負責版面的外層（.prose、.section…），留下內容節點。"""
    for c in node.children:
        if isinstance(c, str):
            continue
        if (c.tag == "div" and c.has("prose", "section", "wrap")) or (c.tag == "section" and c.has("section")):
            yield from _flat(c)
        else:
            yield c


def _split(nodes):
    intro, secs = [], []
    for n in nodes:
        if n.tag == "h2":
            secs.append(Section(n.get("id") or f"sec-{len(secs) + 1}", n.inner().strip(), " ".join(n.text().split())))
        elif secs:
            secs[-1].nodes.append(n)
        else:
            intro.append(n)
    return intro, secs


def _clean_text(s):
    return " ".join(s.split())


def load(name):
    m = _main(f"{name}.html")
    wrap = m.q("div.wrap")
    if name.startswith("articles/"):
        return _article(name, m)
    head = wrap.q(".page-head")
    h1, lead = head.q("h1"), head.q("p.lead")
    page = Page(name, _clean_text(h1.text()), h1.inner().strip(), lead.inner().strip() if lead else "")
    upd = head.q(".fact-updated")
    if upd:
        page.extra["updated"] = upd.inner().strip()
    head.remove()
    page.extra["main"] = wrap
    page.intro, page.sections = _split(_flat(wrap))
    return page


# ---------------------------------------------------------------- 文章
def articles():
    data = json.loads((ROOT / "data/articles.json").read_text(encoding="utf-8"))
    live = [(a["date"], i, a) for i, a in enumerate(data) if not a.get("draft")]
    return [a for _, _, a in sorted(live, key=lambda x: (x[0], x[1]), reverse=True)]   # 由新到舊


def authors(a):
    v = a.get("author") or "福爾摩沙自閉大公社"
    return "、".join(v) if isinstance(v, list) else v


def zh_date(iso):
    y, m, d = iso.split("-")
    return f"{y} 年 {int(m)} 月 {int(d)} 日"


def _sources(box):
    """文章末的參考資料（在內文區塊之外）。原稿裡「- 」開頭的段落改成真正的清單，段落上方的分組名稱改成小標；文字不變。"""
    def dash(n):
        return n is not None and n.tag == "p" and n.text().lstrip().startswith("- ")
    kids = [c for c in box.children if not isinstance(c, str) and c.tag != "h2"]
    nodes, ul = [], None
    for n, nxt in zip(kids, kids[1:] + [None]):
        if dash(n):
            if ul is None:
                ul = Node("ul")
                nodes.append(ul)
            first = next(i for i, c in enumerate(n.children) if isinstance(c, str) and c.strip())
            n.children[first] = re.sub(r"^\s*- ", "", n.children[first])
            n.tag = "li"
            n.set_class()
            ul.append(n)
            continue
        ul = None
        if n.tag in ("ol", "ul") and not n.qa("li"):
            continue
        if dash(nxt):
            n.tag = "h3"
            n.set_class()
        nodes.append(n)
    return Section("sources-title", "參考資料", "參考資料", nodes, "sources")


def _article(name, m):
    slug = name.split("/")[1]
    art = m.q("article")
    h1, lead = art.q("h1"), art.q("p.lead")
    prose = art.q(".prose")
    for n in prose.qa("nav.toc"):
        n.remove()
    page = Page(name, _clean_text(h1.text()), h1.inner().strip(), lead.inner().strip() if lead else "")
    page.intro, page.sections = _split(_flat(prose))
    # 內文區塊以外的三種內容：社群貼文連結（放在最前面）、參考資料（當成最後一節）、相關行動（放在標題下的資訊列）
    if art.q(".card-links"):
        art.q(".card-links ul").set_class("card-links-list")
        page.intro.insert(0, art.q(".card-links"))
    if art.q(".article-sources"):
        page.sections.append(_sources(art.q(".article-sources")))
    act = art.q(".article-action")
    page.extra["action"] = act.inner().strip() if act else ""
    rel = m.q(".article-related")
    page.extra["related"] = []
    if rel:
        for li in rel.qa("li"):
            a = li.q("a")
            page.extra["related"].append((a.get("href"), a.inner().strip(), a.get("target") == "_blank", _clean_text((li.q(".muted") or Node("i")).text())))
    nav = m.q(".article-nav")
    for k in ("prev", "next"):
        a = nav.q(f".article-nav-{k} a") if nav else None
        page.extra[k] = (a.get("href"), a.q("strong").text() if a.q("strong") else None, a.html()) if a else None
    page.extra["slug"] = slug
    page.extra["avatar"] = bool(art.q("[data-avatar-frame]"))
    page.extra["copylinks"] = bool(art.q("[data-copy-links]"))
    return page


# ---------------------------------------------------------------- 首頁
def home():
    m = _main("index.html")
    hero = m.q(".hero-text")
    d = {"name": hero.q("h1").text(), "tagline": hero.q(".tagline").inner().replace("互助倡議社群", '<span class="ph">互助倡議社群</span>'), "lead": re.sub(r"<!--.*?-->", "", hero.q(".lead").inner())}
    d["who"] = m.q("section[aria-labelledby=who] p.lead").inner()
    d["points"] = []
    for s in m.qa(".principle"):
        h = s.q("h3")
        num, _, rest = h.text().partition("、")
        ps = [p for p in s.elements if p.tag == "p"]
        d["points"].append({"id": h.get("id"), "title": h.text(), "num": num, "rest": rest, "paras": [p.html() for p in ps]})
    d["explore"] = []
    for li in m.qa("section[aria-labelledby=explore] ul.cards > li") or m.q("section[aria-labelledby=explore] ul.cards").elements:
        a = li.q("a")
        d["explore"].append({"title": li.q("h3").text(), "text": li.elements[1].inner(), "href": a.get("href"), "label": a.text()})
    return d


# ---------------------------------------------------------------- 行動
def actions():
    m = _main("actions.html")
    out = []
    for li in m.q("ol.timeline").elements:
        a = {"id": li.get("id"), "tag": li.q(".tag").text(), "title": li.q("h3").inner(), "text": li.q("h3").text(), "links": [], "place": "", "desc": ""}
        cur = ""
        for n in li.q("dl").elements:
            if n.tag == "dt":
                cur = n.text().strip()
            elif cur == "時間":
                a["when"] = n.inner().strip()
                a["times"] = [t.get("datetime")[:10] for t in n.qa("time")]
            elif cur == "地點":
                a["place"] = n.inner().strip()
            elif cur == "說明":
                a["desc"] = n.inner().strip()
            elif cur == "相關連結":
                a["links"].append(n.inner().strip())
        y, mo, d = a["times"][0].split("-")
        a["y"], a["m"], a["d"] = int(y), int(mo), int(d)
        out.append(a)
    return out


# ---------------------------------------------------------------- 查核專區
def facts():
    m = _main("migrant-fact-check.html")
    strip = [{"href": li.q("a").get("href"), "q": li.q(".fact-q").text(), "num": li.q(".fact-num").text(), "text": li.elements[2].inner()} for li in m.q(".fact-strip").elements]
    claims = []
    for c in m.qa(".claim-card"):
        h = c.q("h3")
        for n in h.qa(".claim-label"):
            n.remove()
        ans = c.q(".claim-answer")
        for n in ans.qa(".claim-label"):
            n.remove()
        for s in c.qa(".claim-more summary"):
            s.children = [Node("span", {}, [x]) if isinstance(x, str) else x for x in s.children]
        claims.append({"id": c.get("id"), "topic": c.get("data-topic"), "verdict": c.get("data-verdict"), "short": c.get("data-title"),
                       "title": h.inner().strip(), "text": _clean_text(h.text()), "answer": ans.inner().strip(), "body": c.q(".claim-body").inner().strip()})
    ov = m.q("[data-fact-overview]")
    return {"title": ov.q("h2").text(), "text": ov.q("p").inner(), "items": strip}, claims


# ---------------------------------------------------------------- 名錄的篩選選項
def directory_options():
    f = parse((ROOT / "directory.html").read_text(encoding="utf-8")).q("[data-directory-filter]")
    return {"legend": f.q("legend").text(), "status": f.get("data-status"), "status_all": f.get("data-status-all"),
            "options": [(b.get("data-trait") or "", b.text(), b.get("data-label")) for b in f.qa("button")]}


# ---------------------------------------------------------------- 頁尾
def footer():
    f = parse((ROOT / "authoring/partials/zh/footer.html").read_text(encoding="utf-8")).q("footer")
    groups = [(c.q(".footer-heading").text(), [(a.get("href"), a.text().strip(), a.get("target") == "_blank") for a in c.qa("a")]) for c in f.qa(".footer-col")]
    tagline = "　".join(f'<span class="ph">{t}</span>' for t in f.q(".footer-tagline").text().split("　"))   # 日期不要從中間斷開
    return {"tagline": tagline, "groups": groups, "license": f.q(".license").inner()}


# ---------------------------------------------------------------- 小工具
def ext_attrs(ext):
    return ' target="_blank" rel="noopener"' if ext else ""


def tcy(s):
    """直排時把一到兩位的數字橫放（縱中橫）；輸入純文字，輸出 HTML。"""
    return re.sub(r"(?<![0-9A-Za-z])(\d{1,2})(?![0-9A-Za-z%.,])", r'<span class="tcy">\1</span>', escape(s, quote=False))


# 標題裡不要從中間斷開的詞（瀏覽器不認得中文的詞，會在任何兩個字之間換行）
WORDS = re.compile("以色列|巴勒斯坦|加薩|台聯黨|周倪安|愛聯說|羅廷瑋|洪申翰|邱和順|賴永承|福爾摩沙|大公社|亞斯伯格症|自閉症|自閉|神經多樣|多元性別|身分組|"
                   "精神病理學|精神分析|精神疾病|精神病|女性主義|社會安全網|心理醫生|看守所|總統府|縣市長|候選人|選罷法|移工|雇主|看護|仲介|集會|遊行|查核|指南|"
                   "紀錄片|病名|九合一|開票|抽獎|頭像框|須知|霸凌|人格|尊嚴|特質|歷程|偏見|對話|主體|參與者|標章|標題|法律|提醒|路線|權益")


def nobr_title(s):
    """長標題只在標點後面換行比較好讀：把片段包起來，窄的時候仍可斷，但不拆開專有名詞。"""
    def keep(t):
        return WORDS.sub(r'<span class="nb">\g<0></span>', escape(t, quote=False))
    parts = re.findall(r"[^，、：？！。；]+[，、：？！。；」』）》〉]*", s)
    if len(parts) < 2 or max(map(len, parts)) > 18:
        return keep(s)
    return "".join(f'<span class="ph">{keep(p)}</span>' for p in parts)
