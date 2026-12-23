#!/usr/bin/env python3
"""把 asdtw-org 資料夾裡的 trial/（準備方式見 source/README.md）匯出成可獨立架設的網站。

用法：python3 tools/export.py <asdtw-org 的資料夾>
- 試作頁之間的連結與素材改成相對路徑，放在任何網址底下都能用。
- 沒有重做的頁面（英文版、日文版等）連回 https://asdtw.org。
- 只複製試作頁用得到的素材。
"""
import posixpath, re, shutil, sys
from pathlib import Path

SRC, OUT, LIVE = Path(sys.argv[1]).resolve(), Path(__file__).resolve().parent.parent, "https://asdtw.org"
DIRS = ["house", "paper", "street", "shared", "fonts", "shots"]
used = set()


def link(url, here):
    """here：這個檔案所在的資料夾（以網站根目錄為 /）"""
    if url.startswith("//"):
        return url
    path, tail = re.match(r"([^?#]*)(.*)", url, re.S).groups()
    if path == "/trial" or path.startswith("/trial/"):
        path = path[len("/trial"):] or "/"
    elif path.startswith("/assets/"):
        used.add(path)
    else:
        return LIVE + url
    rel = posixpath.relpath(path, here)
    if rel == "." and not path.endswith("/"):  # /house/articles 是頁面，不是同名資料夾
        rel = "../" + posixpath.basename(path)
    return ("./" if rel == "." else rel + ("/" if path.endswith("/") else "")) + tail


for d in DIRS:
    shutil.rmtree(OUT / d, ignore_errors=True)
    shutil.copytree(SRC / "trial" / d, OUT / d, ignore=shutil.ignore_patterns(".DS_Store"))
shutil.rmtree(OUT / "assets", ignore_errors=True)
for f in ("index.html", "compare.css"):
    shutil.copy(SRC / "trial" / f, OUT / f)

files = [OUT / "index.html", OUT / "compare.css"] + [p for d in DIRS for p in (OUT / d).rglob("*") if p.suffix in (".html", ".css")]
for p in files:
    here = "/" + p.relative_to(OUT).parent.as_posix().strip(".")
    s = p.read_text(encoding="utf-8")
    if p.suffix == ".html":
        s = re.sub(r'(<[a-zA-Z][^<>]*?\s(?:href|src))="(/[^"]*)"', lambda m: f'{m[1]}="{link(m[2], here)}"', s)
        s = re.sub(r'(<[a-zA-Z][^<>]*?\s(?:href|src))="(/[^"]*)"', lambda m: f'{m[1]}="{link(m[2], here)}"', s)
    s = re.sub(r'url\((["\']?)(/[^)"\']*)\1\)', lambda m: f"url({m[1]}{link(m[2], here)}{m[1]})", s)
    p.write_text(s, encoding="utf-8")

# 「屋裡」首頁把「探索更多」分到各個房間，沒有 #explore，改連到其中第一間
p = OUT / "house/sitemap.html"
s = p.read_text(encoding="utf-8")
p.write_text(s.replace("#explore", "#rm-about"), encoding="utf-8")

for a in sorted(used):
    (OUT / a[1:]).parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(SRC / a[1:], OUT / a[1:])

# 頭像框合成器的程式寫死了素材路徑；用到它的頁面都在 <版本>/articles/ 底下
js = OUT / "assets/js/avatar-frame.js"
if js.exists():
    s = js.read_text(encoding="utf-8")
    assert '"/assets/img/frames/' in s
    js.write_text(s.replace('"/assets/', '"../../assets/'), encoding="utf-8")
    shutil.copytree(SRC / "assets/img/frames", OUT / "assets/img/frames", dirs_exist_ok=True, ignore=shutil.ignore_patterns(".DS_Store"))

(OUT / ".nojekyll").touch()
print(f"{len(files)} 個 HTML／CSS，{len(used)} 個素材")
