"""三版比較頁 trial/index.html：不屬於任何一版的設計，只用系統字體與黑白灰，讓三版自己說話。

截圖由 trial/tools/shots.cjs 產生（trial/shots/），改了版面後重跑一次。
"""
from types import SimpleNamespace

import base as B
from base import e, vh
from content import nobr_title

LIGHT = {"sheet": "#ffffff", "raise": "#f3f3f4", "ink": "#1c1c1e", "ink2": "#4a4a4d", "line": "#d2d2d5", "edge": "#6b6b70", "fill": "#1c1c1e", "on-fill": "#ffffff", "fill2": "#6b6b70", "focus": "#1c1c1e", "display": "var(--text-font)"}
DARK = {"sheet": "#1c1c1e", "raise": "#2a2a2d", "ink": "#f4f4f5", "ink2": "#cfcfd3", "line": "#4a4a4e", "edge": "#9a9aa0", "fill": "#f4f4f5", "on-fill": "#1c1c1e", "fill2": "#9a9aa0", "focus": "#f4f4f5", "display": "var(--text-font)"}
HIGH = {"sheet": "#000000", "raise": "#000000", "ink": "#ffffff", "ink2": "#ffffff", "line": "#ffffff", "edge": "#ffffff", "fill": "#ffff00", "on-fill": "#000000", "fill2": "#ffffff", "focus": "#ffff00", "display": "var(--text-font)"}
TOKENS = dict(light=LIGHT, dark=DARK, high=HIGH)
TEXT_PAIRS = [("ink", ["sheet", "raise"]), ("ink2", ["sheet", "raise"]), ("on-fill", ["fill"])]
UI_PAIRS = [("edge", ["sheet", "raise"]), ("focus", ["sheet", "raise"])]

# 每一版：一句話、構想、截圖說明（替代文字不超過 75 字）
VERS = {
    "house": dict(
        line="整個網站是一間屋子，導覽就是平面圖。",
        why="標誌的左圈關起來，右圈留了一個開口。這一版把它蓋成房子：有牆、有自己的房間，牆上也都留著門。平面圖上的珊瑚紅圓點是你，走到哪一頁就站在哪一間；行動紀錄不在屋裡，在外面的路上。",
        alts=dict(index="屋裡的首頁：左邊是平面圖導覽，中間的房間寫著站名，門口擺著各種顏色的鞋子，右邊是最新文章。",
                  articles="屋裡的文章頁：文章排成書架上的書，書背直排標題，厚薄代表閱讀時間，顏色代表分類。",
                  actions="屋裡的行動紀錄：背景是屋外的綠地，上方三張月曆，下方一條馬路沿路立著每一場行動的牌子。",
                  facts="屋裡的事實查核專區：像檔案櫃，每個主題是一格抽屜，抽屜裡的每則說法貼著判定標籤。",
                  phone="手機上的屋裡首頁：上方是標誌與選單按鈕，房間的門口站著紅色圓點，下方是站名大字與鞋子。", phone2="手機上的屋裡關於頁：粉紅色的房間裡有沙發與地毯，下方是內文。",
                  dark="深色的屋裡首頁：夜晚的房間，牆線是亮的，門口的鞋子還在。", high="高對比的屋裡首頁：黑底白牆，連結與按鈕是黃色。")),
    "paper": dict(
        line="整個網站是一疊色紙，打開第一張就是傳單。",
        why="社群會上街，這一版用的就是上街時手邊有的東西：色紙、大字、可以撕下來的聯絡條。每一頁是一張不同顏色的紙，右邊的標籤用來翻頁；首頁把主張放到最大，行動紀錄把日期印成海報。",
        alts=dict(index="紙上的首頁：粉紅色的紙，右半邊用很粗的字直排「沒有我們的參與，不要替我們做決定」，左下是站名與按鈕。",
                  articles="紙上的文章頁：藍色的紙，像報紙頭版，最新一篇的標題最大，其他文章分成三欄。",
                  actions="紙上的行動紀錄：每場行動是一張不同顏色的海報，日期的數字最大。",
                  facts="紙上的事實查核專區：每則說法左邊蓋著一個方形的判定章，右邊是說法與結論。",
                  phone="手機上的紙上首頁：上方兩排彩色標籤，下方是佔滿畫面的直排標語。", phone2="手機上的紙上關於頁：橘色的紙，標題直排在右邊，左邊是開頭一段與章節。",
                  dark="深色的紙上首頁：黑紙印粉紅色的字，右邊的標籤維持原來的顏色。", high="高對比的紙上首頁：黑紙白字，目前的標籤與按鈕是黃色。")),
    "street": dict(
        line="整個網站是一條路，跟著黃線走就不會迷路。",
        why="導盲磚、斑馬線、路牌和時刻表，都是讓人到得了的設計。黃線從目前這一站接到內容，一路標出每一節的起點；首頁先問你要去哪裡，文章可以照你有多少時間來挑，長的頁面可以一次只看一段。",
        alts=dict(index="路上的首頁：柏油路面上用拉長的白字寫著站名，左邊一條黃色導盲磚，右邊是六種顏色的斑馬線。",
                  articles="路上的文章頁：像時刻表，每一列最前面是閱讀要花的分鐘數，上方可以選「你有多少時間」。",
                  actions="路上的行動紀錄：每場行動前面是一面藍色的日期牌，右邊是當月的月曆。",
                  facts="路上的事實查核專區：判定畫成交通標誌的形狀，三角形是誤導，圓形打叉是錯誤。",
                  phone="手機上的路上首頁：上方是八站的路線圖，黃線從首頁這一站往下走。", phone2="手機上的路上關於頁：黃線從「關於」站轉進內容，下方是本頁章節的站牌。",
                  dark="深色的路上首頁：晚上的路面，黃線與斑馬線調暗。", high="高對比的路上首頁：黑底白字，黃線與目前這一站是純黃色。")),
}
SHOTS = [("index", "index", "1440-light", 1440, 900, "首頁"), ("articles", "articles", "1440-light", 1440, 900, "文章"), ("actions", "actions", "1440-light", 1440, 900, "行動紀錄"),
         ("facts", "migrant-fact-check", "1440-light", 1440, 900, "外籍移工事實查核專區"), ("phone", "index", "390-light", 390, 844, "首頁（手機）"), ("phone2", "about", "390-light", 390, 844, "關於與加入須知（手機）"),
         ("dark", "index", "1440-dark", 1440, 900, "首頁（深色）"), ("high", "index", "1440-high", 1440, 900, "首頁（高對比）")]
ROWS = [
    ("導覽", "左邊的平面圖；手機上收在「選單」按鈕裡", "右邊的彩色標籤；手機上排成兩列", "上方的路線圖；手機上也是同一張"),
    ("首頁先看到", "站名、門口的鞋子、最新文章", "「沒有我們的參與，不要替我們做決定」", "站名、黃線、六色斑馬線"),
    ("文章列表", "書架，書背越厚要讀越久，也可以改成清單", "報紙頭版，最新一篇最大", "時刻表，先看要花幾分鐘"),
    ("行動紀錄", "沿著屋外的路，一場一場往回走", "一場一張海報，日期最大", "一場一面日期牌，旁邊是月曆"),
    ("這一版才有的設定", "家具圖案可以收起來", "標題可以改橫排，紙色可以固定成一種", "可以一次只看一段，地面花紋可以收起來"),
    ("標題字體", "圓體", "特粗黑體，標語用饅頭黑體", "粗黑體，路面標字拉長一半"),
    ("採用前要想清楚", "新增頁面時，要多畫一間房間的家具", "直排標題對有些人比較難讀；顏色也最強烈", "黃線借用導盲磚的樣子，最好先問過視障社員的意見"),
]


def shot(vid, vname, key, page, tag, w, h, label):
    v, f = VERS[vid], f"{vid}-{page}-{tag}.webp"
    if not (B.TRIAL / "shots" / f).is_file():
        print(f"比較頁缺截圖 {f}：請執行 node trial/tools/shots.cjs")
    alt = v["alts"][key]
    assert len(alt) <= 75, alt
    path = "" if page == "index" else page
    return (f'<figure class="s-{key}"><img src="/trial/shots/{f}" width="{w}" height="{h}" alt="{e(alt)}" loading="lazy" decoding="async">'
            f'<figcaption><a href="/trial/{vid}/{path}">{vh(vname + "的")}{label}</a></figcaption></figure>')


def render(checks, todo):
    page = SimpleNamespace(name="compare", path="", nav="compare", title="三個設計版本的比較", lead="同一份內容做成三種完全不同的網站，放在一起看。")
    head = B.head("compare", "比較", page).replace('href="/trial/compare/compare.css"', 'href="/trial/compare.css"')
    vers = ""
    for vid, name in B.VERSIONS:
        v = VERS[vid]
        pics = "".join(shot(vid, name, *s) for s in SHOTS)
        vers += f"""<section class="ver" aria-labelledby="v-{vid}">
<div class="about"><h2 id="v-{vid}">{name}</h2><p class="line">{nobr_title(v["line"])}</p><p>{v["why"]}</p><p><a class="btn" href="/trial/{vid}/">打開「{name}」</a></p></div>
<div class="pics">{pics}</div></section>
"""
    names = [n for _, n in B.VERSIONS]
    rows = "".join(f'<tr><th scope="row">{r[0]}</th>{"".join(f"<td>{c}</td>" for c in r[1:])}</tr>' for r in ROWS)
    return f"""{head}
<body>
{B.SKIP}{B.AK_U}{B.trial_bar("compare", page)}
<div class="site"><div class="board">
<main id="main" tabindex="-1">{B.AK_C}
<header class="top"><h1>三個設計版本的比較</h1><p class="lead">三版用同一份內容，版面、導覽和互動都重新設計。每版 62 頁，包括首頁、15 個主要頁面和 46 篇文章，都可以點進去看。</p></header>
<div class="prefs" role="group" aria-labelledby="pf" data-js hidden><h2 id="pf">換一種看法</h2><p>在這裡改配色或字級，三個版本會跟著改。</p><div class="sets">{B.settings()}</div></div>
{vers}<section class="more" aria-labelledby="tb"><h2 id="tb">並排比較</h2>
<div class="table-wrap" role="region" aria-labelledby="tb-c" tabindex="0"><table><caption id="tb-c">三個版本的做法與採用前要想清楚的事</caption>
<thead><tr><th scope="col">項目</th>{"".join(f'<th scope="col">{n}</th>' for n in names)}</tr></thead><tbody>{rows}</tbody></table></div></section>
<section class="more two" aria-labelledby="ck"><h2 id="ck">無障礙檢查</h2><div><h3>檢查過的</h3><ul>{"".join(f"<li>{x}</li>" for x in checks)}</ul></div><div><h3>還沒做的</h3><ul>{"".join(f"<li>{x}</li>" for x in todo)}</ul></div></section>
</main>
<footer>{B.AK_Z}<p>這些頁面是設計試作，不是福爾摩沙自閉大公社的正式網站，也沒有開放搜尋引擎收錄。</p></footer>
</div></div>
<span id="page-end" hidden></span>
</body>
</html>
"""
