#!/usr/bin/env python3
"""產生三個設計試作版本：把現有頁面的內容倒進全新的版型，輸出到 trial/house、trial/paper、trial/street。

用法：python3 trial/tools/build.py [house] [paper] [street] [compare]（不寫就全部；compare 是三版比較頁 trial/index.html）
只讀取現有網站的頁面與資料，不會修改 trial/ 以外的任何檔案。
"""
import collections
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import base as B
import content as C
from dom import parse

FONT_DIR = B.TRIAL / "fonts"
ASCII = "".join(chr(c) for c in range(32, 127)) + "，。、；：！？「」『』（）〈〉《》【】—…～・·／％＋－"
CHUNK = 220


def font_chunks(html_by_name, selector, name):
    """收集各頁用到標題字體的字：第一包是首頁與外殼（每頁都要），其餘依出現頁數分包，瀏覽器只下載用得到的。"""
    freq, base = collections.Counter(), set(ASCII)
    for page, html in html_by_name.items():
        chars = {c for n in parse(html).qa(selector) for c in n.text()} - {" ", "\n", "\t", "　"}
        chars = {c for c in chars if ord(c) < 0x10000}
        if page == "index":
            base |= chars
        freq.update(chars)
    rest = sorted((c for c in freq if c not in base), key=lambda c: (-freq[c], c))
    chunks = ["".join(sorted(base))] + ["".join(sorted(rest[i:i + CHUNK])) for i in range(0, len(rest), CHUNK)]
    (FONT_DIR / "chars").mkdir(parents=True, exist_ok=True)
    f = FONT_DIR / "chars" / f"{name}.txt"
    text = "\n".join(chunks) + "\n"
    changed = not f.is_file() or f.read_text(encoding="utf-8") != text
    f.write_text(text, encoding="utf-8")
    return chunks, changed


def urange(chars):
    cps, out = sorted(map(ord, chars)), []
    for c in cps:
        if out and out[-1][1] == c - 1:
            out[-1][1] = c
        else:
            out.append([c, c])
    return ", ".join(f"U+{a:X}" if a == b else f"U+{a:X}-{b:X}" for a, b in out)


def build(vid):
    V = importlib.import_module(vid)
    B.check_tokens(vid, V.TOKENS, V.TEXT_PAIRS, V.UI_PAIRS)
    out_dir = B.TRIAL / vid
    (out_dir / "articles").mkdir(parents=True, exist_ok=True)
    arts = {a["slug"]: a for a in C.articles() if not a.get("externalUrl")}
    pages, stale = {}, []
    pages["index"] = V.render(C.Page("index", B.SITE, B.SITE, C.home()["lead"]))
    for n in C.PAGES:
        pages[n] = V.render(C.load(n))
    for slug, a in arts.items():
        pages[f"articles/{slug}"] = V.article(C.load(f"articles/{slug}"), a)
    css = ""
    for fid, family, weight, name in V.FONTS:
        sel = V.DISPLAY if isinstance(V.DISPLAY, str) else V.DISPLAY[name]
        chunks, changed = font_chunks(pages, sel, name)
        if changed or not all((FONT_DIR / f"{fid}-{i}.woff2").is_file() for i in range(len(chunks))):
            stale.append(fid)
        for i, c in enumerate(chunks):
            css += f'@font-face {{ font-family: "{family}"; src: url("/trial/fonts/{fid}-{i}.woff2") format("woff2"); font-weight: {weight}; font-display: swap; unicode-range: {urange(c)}; }}\n'
    src = (B.TRIAL / "tools" / f"{vid}.css").read_text(encoding="utf-8")
    (out_dir / f"{vid}.css").write_text(f"/* 由 trial/tools/build.py 從 trial/tools/{vid}.css 產生，不要手改 */\n{css}{B.expand_css(src, V.TOKENS)}", encoding="utf-8")
    js = B.TRIAL / "tools" / f"{vid}.js"
    if js.is_file():
        (out_dir / f"{vid}.js").write_text(js.read_text(encoding="utf-8"), encoding="utf-8")
    for name, html in pages.items():
        (out_dir / f"{name}.html").write_text(B.localize(html, vid), encoding="utf-8")
    print(f"{vid}：{len(pages)} 頁" + (f"；標題用字有變，請重產字型：{' '.join(stale)}" if stale else ""))
    return stale


CHECKED = [
    "內容：每一頁的文字、連結和圖片，都和現行網站比對過，沒有漏掉。",
    "axe-core 與本站自訂規則：每版 62 頁，各用 10 種情況檢查，包括淺色、深色、高對比、最大字級、手機、320 像素寬和放寬文字間距。",
    "實際畫面的文字對比：一般文字至少 7:1，大字至少 4.5:1。",
    "只用鍵盤操作：選單、閱讀設定、篩選和各版專屬設定。",
    "用 Chrome 模擬 Windows 的對比佈景主題（強制色彩），也看過關掉 JavaScript 的情況。",
    "Safari 的引擎（WebKit）：每一頁都開過，桌機與手機寬度都沒有橫向捲動。",
]
TODO = [
    "還沒有用螢幕閱讀器實際聽過，也還沒有請社員試用。",
    "還沒有在 Firefox 和實體手機上看過。",
    "英文版、日文版和 404 頁沒有重做，語言連結會回到現行網站。",
    "文章頁沒有放留言區。",
    "無障礙說明頁裡描述配色的文字，還是現行網站的內容。",
    "頁尾沒有放無障礙標章，因為標章是頒給現行網站的。",
]


def build_compare():
    import compare as K
    B.check_tokens("compare", K.TOKENS, K.TEXT_PAIRS, K.UI_PAIRS)
    src = (B.TRIAL / "tools" / "compare.css").read_text(encoding="utf-8")
    (B.TRIAL / "compare.css").write_text("/* 由 trial/tools/build.py 從 trial/tools/compare.css 產生，不要手改 */\n" + B.expand_css(src, K.TOKENS), encoding="utf-8")
    html = K.render(CHECKED, TODO)
    (B.TRIAL / "index.html").write_text(html.replace('href="live:', 'href="'), encoding="utf-8")
    print("比較頁：trial/index.html")


if __name__ == "__main__":
    want = sys.argv[1:] or [*(v for v, _ in B.VERSIONS), "compare"]
    for v in want:
        build_compare() if v == "compare" else build(v)
