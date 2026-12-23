"""很小的 HTML 樹：把現有頁面讀進來、挑選節點、改寫後再輸出。只用標準函式庫。"""
from html import escape
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
# SVG 的屬性與標籤分大小寫，HTMLParser 會一律轉小寫，輸出時換回來
SVG_CASE = {"viewbox": "viewBox", "preserveaspectratio": "preserveAspectRatio", "textpath": "textPath", "clippath": "clipPath"}


class Node:
    def __init__(self, tag, attrs=(), children=None):
        self.tag, self.attrs, self.children, self.parent = tag, dict(attrs), [], None
        for c in children or []:
            self.append(c)

    # ---- 屬性
    def get(self, k, d=None):
        return self.attrs.get(k, d)

    @property
    def classes(self):
        return (self.attrs.get("class") or "").split()

    def has(self, *names):
        return any(n in self.classes for n in names)

    def set_class(self, *names):
        if names:
            self.attrs["class"] = " ".join(names)
        else:
            self.attrs.pop("class", None)

    # ---- 樹
    def append(self, c):
        if isinstance(c, Node):
            c.parent = self
        self.children.append(c)

    def replace(self, *new):
        p = self.parent
        i = next(k for k, c in enumerate(p.children) if c is self)
        for n in new:
            if isinstance(n, Node):
                n.parent = p
        p.children[i:i + 1] = list(new)

    def remove(self):
        self.replace()

    def walk(self):
        for c in list(self.children):
            if isinstance(c, Node):
                yield c
                yield from c.walk()

    @property
    def elements(self):
        return [c for c in self.children if isinstance(c, Node)]

    # ---- 選取：支援 tag、.class、#id、[attr]、[attr=值] 與空白（後代）
    def qa(self, sel):
        out, seen = [], set()
        for one in sel.split(","):
            steps = one.split()
            cur = [self]
            for st in steps:
                nxt = []
                for n in cur:
                    nxt += [d for d in n.walk() if _match(d, st)]
                cur = nxt
            for n in cur:
                if id(n) not in seen:
                    seen.add(id(n))
                    out.append(n)
        return out

    def q(self, sel):
        r = self.qa(sel)
        return r[0] if r else None

    def text(self, sr=False):
        """純文字；預設不含只給報讀器讀的文字。"""
        out = []
        for c in self.children:
            if isinstance(c, str):
                out.append(c)
            elif c.tag == "br":
                out.append(" ")
            elif sr or not c.has("visually-hidden"):
                out.append(c.text(sr))
        return "".join(out)

    def inner(self):
        return "".join(c.html() if isinstance(c, Node) else escape(c, quote=False) for c in self.children)

    def html(self):
        if self.tag == "#root":
            return self.inner()
        a = "".join(f" {SVG_CASE.get(k, k)}" if v is None else f' {SVG_CASE.get(k, k)}="{escape(v)}"' for k, v in self.attrs.items())
        t = SVG_CASE.get(self.tag, self.tag)
        return f"<{t}{a}>" if self.tag in VOID else f"<{t}{a}>{self.inner()}</{t}>"


def _match(n, st):
    i, tag = 0, ""
    while i < len(st) and st[i] not in ".#[":
        tag += st[i]
        i += 1
    if tag and tag != "*" and n.tag != tag:
        return False
    while i < len(st):
        j = i + 1
        if st[i] == "[":
            j = st.index("]", i) + 1
            k, _, v = st[i + 1:j - 1].partition("=")
            if k not in n.attrs or (v and n.attrs[k] != v.strip("\"'")):
                return False
        else:
            while j < len(st) and st[j] not in ".#[":
                j += 1
            name = st[i + 1:j]
            if (st[i] == "." and name not in n.classes) or (st[i] == "#" and n.attrs.get("id") != name):
                return False
        i = j
    return True


class _P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = self.cur = Node("#root")

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs)
        self.cur.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.append(Node(tag, attrs))

    def handle_endtag(self, tag):
        n = self.cur
        while n and n.tag != tag:
            n = n.parent
        if n and n.parent:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.append(data)


def parse(html):
    p = _P()
    p.feed(html)
    p.close()
    return p.root
