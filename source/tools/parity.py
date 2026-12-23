"""內容比對：現行網站每一頁 <main> 裡的每段文字、每條連結、每張圖片，在三個試作版本的同一頁都要找得到。

用法：python3 trial/tools/parity.py
比對時忽略空白與分隔標點。刻意不同的地方列在 SKIP（整塊不比）與 KNOWN（個別文字），其他差異都會印出來。
"""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import content as C  # noqa: E402
from dom import parse  # noqa: E402

VERS = ("house", "paper", "street")
# 刻意不同、不比對的區塊：（頁面，None 為全部；選擇器；理由）
SKIP = [(None, sel, "試作不做的介面，或已改寫成各版自己的元件") for sel in C.DROP] + [
    (None, ".page-jumps", "頁首的跳轉清單：改用各節標題當目錄"),
    ("actions", ".timeline dt", "欄位名稱：地點改成只給報讀器讀，其餘看內容就懂"),
    ("articles", ".article-card-tags", "文章列表不放標籤，文章頁裡有"),
    ("index", ".article-list p", "首頁的最新文章：屋裡版只放標題，另外兩版有摘要"),
    ("index", ".article-list .muted", "首頁的最新文章：各版的日期、作者、時間分開排"),
    ("index", ".card-foot", "探索更多的卡片：連結改放在標題上（連結仍會比對）"),
]
# 刻意沒有的個別文字
KNOWN = {
    "探索更多": "屋裡版的首頁是一間間房間，不需要這個標題",
    "顯示全部": "月曆的按鈕：試作的月曆點了是跳到那一天，沒有篩選",
}
KNOWN_START = ("網路上關於移工的說法很多同一則謠言",)   # 文章列表裡專題的簡介：改成只放專題的連結


def norm(t):
    return re.sub(r"[\s　·，、：:；|｜-]+", "", t)


def full(n):
    return n if isinstance(n, str) else "" if n.tag in ("script", "style") else "".join(full(c) for c in n.children)


def texts(n):
    for c in n.children:
        if isinstance(c, str):
            t = norm(c)
            if len(t) > 1:
                yield n, t
        elif c.tag not in ("script", "style", "svg"):
            yield from texts(c)


def links(m):
    return {re.sub(r"^/trial/\w+", "", a.get("href")) or "/" for a in m.qa("a") if a.get("href")}


def imgs(m):
    return {i.get("src") for i in m.qa("img")}


def main():
    pages = ["index", *C.PAGES] + ["articles/" + a["slug"] for a in C.articles() if not a.get("externalUrl")]
    miss, n = defaultdict(lambda: defaultdict(list)), Counter()
    for name in pages:
        src = parse((C.ROOT / f"{name}.html").read_text(encoding="utf-8")).q("main")
        ls, gs = links(src), imgs(src)
        for page, sel, _ in SKIP:
            for x in src.qa(sel) if page in (None, name) else ():
                if sel in C.DROP:
                    ls -= {y for y in links(x)}
                x.remove()
        ls |= links(src)
        ts = [(p.tag, t) for p, t in texts(src)]
        n["文字"] += len(ts)
        n["連結"] += len(ls)
        n["圖片"] += len(gs)
        for v in VERS:
            m = parse((C.ROOT / "trial" / v / f"{name}.html").read_text(encoding="utf-8")).q("main")
            body = norm(full(m))
            for tag, t in ts:
                if t not in body and t not in KNOWN and not t.startswith(KNOWN_START):
                    miss[(f"文字 <{tag}>", t)][v].append(name)
            for x in ls - links(m):
                miss[("連結", x)][v].append(name)
            for x in gs - imgs(m):
                miss[("圖片", x)][v].append(name)
    for (k, t), d in sorted(miss.items()):
        print(f"✗ {k} {t[:80]}　←", "；".join(f"{v} {len(p)} 頁（{p[0]}）" for v, p in d.items()))
    print(f"{len(pages)} 頁：{n['文字']} 段文字、{n['連結']} 條連結、{n['圖片']} 張圖片，各比對 {len(VERS)} 版，{f'{len(miss)} 種找不到' if miss else '全部找得到'}")
    return bool(miss)


if __name__ == "__main__":
    sys.exit(main())
