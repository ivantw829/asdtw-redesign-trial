// 把本機安裝的 OFL 字型做成「只含標題用字」的 woff2 子集，放進 trial/fonts/，由本站自己提供（不連外）。
// 內文一律用系統字體；這些子集只用在標題、導覽與大字。
//
// 用法：先跑 python3 trial/tools/build.py（會把各版標題用到的字寫進 trial/fonts/chars/），再執行
//   NODE_PATH=<有 fontkit 的 node_modules> node trial/tools/fonts.cjs [字型代號…]
// 不依賴 fontTools：讀輪廓用 fontkit，寫 TrueType／WOFF2 由本檔自己完成（brotli 用 Node 內建的 zlib）。
//
// round：把凸角磨圓（單位為 1/1000 em）。思源黑體的筆畫端點寬約 80，兩角各磨 40 就變成圓頭，也就是圓體。
// stretch：把字拉高（路面標字從駕駛座看是斜的，所以漆在地上時會拉長）。
const fs = require("fs");
const path = require("path");
const os = require("os");
const zlib = require("zlib");
const fontkit = require("fontkit");

const DIR = path.join(__dirname, "..", "fonts");
const LIB = path.join(os.homedir(), "Library", "Fonts");
const NOTO = "Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'. Noto is a trademark of Google Inc.";
const FACES = {
  "house-round": { src: "NotoSansCJKtc-Medium.otf", name: "Asdtw Trial Round", weight: 500, round: 44, chars: ["house"], copyright: NOTO },
  "paper-bun": { src: "MantouSans-Regular.ttf", name: "Asdtw Trial Bun", weight: 900, chars: ["paper-display"], copyright: "Mant0u / The Dela Gothic Project (https://github.com/mant0u0/MantouSans)" },
  "paper-black": { src: "NotoSansCJKtc-Black.otf", name: "Asdtw Trial Black", weight: 900, chars: ["paper"], copyright: NOTO },
  "street-road": { src: "NotoSansCJKtc-Bold.otf", name: "Asdtw Trial Road", weight: 700, stretch: 1.5, chars: ["street-road"], copyright: NOTO },
  "street-sign": { src: "NotoSansCJKtc-Bold.otf", name: "Asdtw Trial Sign", weight: 700, chars: ["street"], copyright: NOTO },
};
const LICENSE = "This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org";

// ---------------------------------------------------------------- 輪廓
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const len = (v) => Math.hypot(v[0], v[1]);
const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
const same = (a, b) => Math.abs(a[0] - b[0]) < 0.01 && Math.abs(a[1] - b[1]) < 0.01;

function contours(glyph, k, sy = 1) {
  const out = []; let cur = null, pen = null, start = null;
  const pt = (x, y) => [x * k, y * k * sy];
  const close = () => { if (cur) { if (!same(pen, start)) cur.push({ p0: pen, p: start }); if (cur.length > 1) out.push(cur); } cur = null; };
  for (const { command, args: a } of glyph.path.commands) {
    if (command === "moveTo") { close(); cur = []; pen = start = pt(a[0], a[1]); continue; }
    if (command === "closePath") { close(); continue; }
    let s;
    if (command === "lineTo") s = { p0: pen, p: pt(a[0], a[1]) };
    if (command === "quadraticCurveTo") { const q = pt(a[0], a[1]), p = pt(a[2], a[3]); s = { p0: pen, c1: lerp(pen, q, 2 / 3), c2: lerp(p, q, 2 / 3), p, q }; }
    if (command === "bezierCurveTo") s = { p0: pen, c1: pt(a[0], a[1]), c2: pt(a[2], a[3]), p: pt(a[4], a[5]) };
    if (!same(s.p0, s.p) || s.c1) cur.push(s);
    pen = s.p;
  }
  close();
  return out;
}
const at = (s, t) => { if (!s.c1) return lerp(s.p0, s.p, t); const a = lerp(s.p0, s.c1, t), b = lerp(s.c1, s.c2, t), c = lerp(s.c2, s.p, t); return lerp(lerp(a, b, t), lerp(b, c, t), t); };
const split = (s, t) => {
  if (!s.c1) { const m = lerp(s.p0, s.p, t); return [{ p0: s.p0, p: m }, { p0: m, p: s.p }]; }
  const a = lerp(s.p0, s.c1, t), b = lerp(s.c1, s.c2, t), c = lerp(s.c2, s.p, t), d = lerp(a, b, t), e = lerp(b, c, t), m = lerp(d, e, t);
  return [{ p0: s.p0, c1: a, c2: d, p: m }, { p0: m, c1: e, c2: c, p: s.p }];
};
const segLen = (s) => { if (!s.c1) return len(sub(s.p, s.p0)); let L = 0, q = s.p0; for (let i = 1; i <= 16; i++) { const r = at(s, i / 16); L += len(sub(r, q)); q = r; } return L; };
const paramAt = (s, d) => { if (!s.c1) return d / segLen(s); let L = 0, q = s.p0; for (let i = 1; i <= 48; i++) { const r = at(s, i / 48), e = len(sub(r, q)); if (L + e >= d) return (i - 1 + (d - L) / e) / 48; L += e; q = r; } return 1; };
const tanIn = (s) => (s.c1 ? (!same(s.p, s.c2) ? sub(s.p, s.c2) : !same(s.p, s.c1) ? sub(s.p, s.c1) : sub(s.p, s.p0)) : sub(s.p, s.p0));
const tanOut = (s) => (s.c1 ? (!same(s.c1, s.p0) ? sub(s.c1, s.p0) : !same(s.c2, s.p0) ? sub(s.c2, s.p0) : sub(s.p, s.p0)) : sub(s.p, s.p0));

// CFF 輪廓的墨在行進方向左側，左轉就是墨的凸角；只磨凸角，內角維持原樣，字才不會糊
function roundContour(segs, R) {
  const n = segs.length, L = segs.map(segLen), cut = [];
  for (let i = 0; i < n; i++) {
    const a = segs[i], b = segs[(i + 1) % n], u = tanIn(a), v = tanOut(b);
    const turn = Math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]);
    cut.push(turn > 0.35 ? Math.min(R, L[i] * 0.5, L[(i + 1) % n] * 0.5) : 0);
  }
  const out = [];
  for (let i = 0; i < n; i++) {
    let s = segs[i]; const head = cut[(i - 1 + n) % n], tail = cut[i];
    if (tail > 0.5) { const keep = L[i] - tail; s = keep < 0.5 ? null : split(s, paramAt(s, keep))[0]; }
    if (s && head > 0.5) s = L[i] - tail - head < 0.5 ? null : split(s, paramAt(s, head))[1];
    if (s) out.push(s);
    if (tail > 0.5) {
      const nx = segs[(i + 1) % n], P = segs[i].p, A = at(segs[i], paramAt(segs[i], Math.max(0, L[i] - tail))), B = at(nx, paramAt(nx, tail));
      out.push({ p0: A, c1: lerp(A, P, 0.6), c2: lerp(B, P, 0.6), p: B });
    }
  }
  for (let i = 0; i < out.length; i++) out[i].p0 = out[(i - 1 + out.length) % out.length].p;  // 接縫對齊
  return out;
}
// 三次曲線 → 二次曲線（TrueType），誤差超過 0.4 單位就再對半切
function quads(s, out) {
  if (!s.c1) { out.push([s.p, true]); return; }
  if (s.q) { out.push([s.q, false], [s.p, true]); return; }
  const e = [s.p[0] - 3 * s.c2[0] + 3 * s.c1[0] - s.p0[0], s.p[1] - 3 * s.c2[1] + 3 * s.c1[1] - s.p0[1]];
  if (len(e) * Math.sqrt(3) / 36 > 0.4) { for (const h of split(s, 0.5)) quads(h, out); return; }
  out.push([[(3 * (s.c1[0] + s.c2[0]) - s.p0[0] - s.p[0]) / 4, (3 * (s.c1[1] + s.c2[1]) - s.p0[1] - s.p[1]) / 4], false], [s.p, true]);
}

// ---------------------------------------------------------------- 二進位寫入
class W {
  constructor() { this.a = []; }
  u8(...v) { for (const x of v) this.a.push(x & 255); return this; }
  u16(...v) { for (const x of v) this.a.push((x >> 8) & 255, x & 255); return this; }
  u32(...v) { for (const x of v) this.a.push((x >>> 24) & 255, (x >>> 16) & 255, (x >>> 8) & 255, x & 255); return this; }
  tag(s) { return this.u8(...Buffer.from(s, "latin1")); }
  bytes(b) { for (const x of b) this.a.push(x); return this; }
  get length() { return this.a.length; }
  buf() { return Buffer.from(this.a); }
}

function glyfOf(cs, clockwise) {
  const parts = [];
  for (const segs of cs) {
    const pts = []; segs.forEach((s) => quads(s, pts));
    let p = pts.map(([c, on]) => [Math.round(c[0]), Math.round(c[1]), on]);
    p = p.filter((q, i) => { const r = p[(i - 1 + p.length) % p.length]; return !(q[2] && r[2] && q[0] === r[0] && q[1] === r[1]); });
    if (p.length < 3) continue;
    if (clockwise) p.reverse();
    while (!p[0][2]) p.push(p.shift());
    parts.push(p);
  }
  if (!parts.length) return { data: Buffer.alloc(0), box: [0, 0, 0, 0], points: 0, contours: 0 };
  const all = parts.flat(), xs = all.map((q) => q[0]), ys = all.map((q) => q[1]);
  const box = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
  const w = new W().u16(parts.length, ...box); let end = -1;
  for (const p of parts) w.u16((end += p.length));
  w.u16(0);
  const flags = [], X = [], Y = []; let px = 0, py = 0;
  for (const [x, y, on] of all) {
    const dx = x - px, dy = y - py; let f = on ? 1 : 0;
    if (dx === 0) f |= 16; else if (Math.abs(dx) < 256) { f |= 2 | (dx > 0 ? 16 : 0); X.push(Math.abs(dx)); } else X.push((dx >> 8) & 255, dx & 255);
    if (dy === 0) f |= 32; else if (Math.abs(dy) < 256) { f |= 4 | (dy > 0 ? 32 : 0); Y.push(Math.abs(dy)); } else Y.push((dy >> 8) & 255, dy & 255);
    flags.push(f); px = x; py = y;
  }
  for (let i = 0; i < flags.length;) { let r = 0; while (i + r + 1 < flags.length && flags[i + r + 1] === flags[i] && r < 255) r++; if (r > 1) w.u8(flags[i] | 8, r); else { r = 0; w.u8(flags[i]); } i += r + 1; }
  w.bytes(X).bytes(Y); while (w.length % 4) w.u8(0);
  return { data: w.buf(), box, points: all.length, contours: parts.length };
}

function build(face, chars) {
  const font = fontkit.openSync(path.join(LIB, face.src)), k = 1000 / font.unitsPerEm, ps = !!font["CFF "];
  const cps = [...new Set([...chars].map((c) => c.codePointAt(0)))].filter((c) => c >= 32 && c < 0x10000 && font.hasGlyphForCodePoint(c)).sort((a, b) => a - b);
  const make = (g) => { let cs = contours(g, k, face.stretch); if (face.round) cs = cs.map((c) => roundContour(c, face.round)); return { ...glyfOf(cs, ps), adv: Math.round(g.advanceWidth * k) }; };
  const notdef = [[[80, -80], [920, -80], [920, 840], [80, 840]], [[140, 780], [860, 780], [860, -20], [140, -20]]].map((q) => q.map((p, i) => ({ p0: p, p: q[(i + 1) % 4] })));
  const glyphs = [{ ...glyfOf(notdef, false), adv: 1000 }], cmap = new Map(), vert = [];
  for (const cp of cps) { cmap.set(cp, glyphs.length); glyphs.push(make(font.glyphForCodePoint(cp))); }
  for (const cp of cps) {   // 直排用的標點（vert）
    if (cp < 0x2010) continue;
    const base = font.glyphForCodePoint(cp).id; let alt;
    try { alt = font.layout(String.fromCodePoint(cp), ["vert"], "hani").glyphs[0]; } catch (e) { alt = null; }
    if (alt && alt.id !== base) { vert.push([cmap.get(cp), glyphs.length]); glyphs.push(make(alt)); }
  }
  const asc = Math.round(880 * (face.stretch || 1)), desc = -Math.round(120 * (face.stretch || 1));
  const N = glyphs.length, bx = glyphs.filter((g) => g.contours).map((g) => g.box);
  const box = [0, 1, 2, 3].map((i) => (i < 2 ? Math.min : Math.max)(...bx.map((b) => b[i])));
  const T = {};
  T.glyf = Buffer.concat(glyphs.map((g) => g.data)); let off = 0;
  { const w = new W(); for (const g of glyphs) { w.u32(off); off += g.data.length; } w.u32(off); T.loca = w.buf(); }
  { const w = new W(); for (const g of glyphs) w.u16(g.adv, g.box[0]); T.hmtx = w.buf(); }
  { const w = new W(); for (const g of glyphs) w.u16(1000, 880 - g.box[3]); T.vmtx = w.buf(); }
  const maxAdv = Math.max(...glyphs.map((g) => g.adv));
  T.hhea = new W().u32(0x10000).u16(asc, desc, 0, maxAdv, box[0], 0, box[2], 1, 0, 0, 0, 0, 0, 0, 0, N).buf();
  T.vhea = new W().u32(0x11000).u16(500, -500, 0, 1000, 0, 0, 1000, 0, 1, 0, 0, 0, 0, 0, 0, N).buf();
  T.maxp = new W().u32(0x10000).u16(N, Math.max(...glyphs.map((g) => g.points)), Math.max(...glyphs.map((g) => g.contours)), 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0).buf();
  { // cmap format 4
    const seg = []; for (const cp of cps) { const l = seg[seg.length - 1]; if (l && l[1] === cp - 1) l[1] = cp; else seg.push([cp, cp]); } seg.push([0xffff, 0xffff]);
    const n = seg.length, sr = 2 * 2 ** Math.floor(Math.log2(n)), body = new W().u16(4, 16 + 8 * n, 0, n * 2, sr, Math.log2(sr / 2), n * 2 - sr);
    seg.forEach((s) => body.u16(s[1])); body.u16(0); seg.forEach((s) => body.u16(s[0]));
    seg.forEach((s) => body.u16(s[0] === 0xffff ? 1 : (cmap.get(s[0]) - s[0]) & 0xffff)); seg.forEach(() => body.u16(0));
    T.cmap = new W().u16(0, 2).u16(0, 3).u32(20).u16(3, 1).u32(20).bytes(body.buf()).buf();
  }
  const bold = face.weight >= 700;
  T["OS/2"] = new W().u16(4, Math.round(glyphs.reduce((a, g) => a + g.adv, 0) / N), face.weight, 5, 0, 650, 600, 0, 75, 650, 600, 0, 350, 50, 325, 0).u8(...Array(10).fill(0))
    .u32(1, 0x28000000 | 0x00030000, 0, 0).tag("ASDT").u16(bold ? 0x20 : 0x40, cps[0], cps[cps.length - 1], asc, desc, 0, Math.max(1160, asc), Math.max(288, -desc)).u32(0x00100001, 0).u16(543, 733, 0, 32, 2).buf();
  T.head = new W().u32(0x10000, 0x10000, 0, 0x5f0f3cf5).u16(0x080b, 1000).u32(0, 3870000000 >>> 0, 0, 3870000000 >>> 0).u16(...box, bold ? 1 : 0, 8, 2, 1, 0).buf();
  { const rec = [[0, face.copyright], [1, face.name], [2, bold ? "Bold" : "Regular"], [3, `${face.name} trial subset`], [4, face.name], [5, "Version 0.1"], [6, face.name.replace(/ /g, "")], [13, LICENSE], [14, "https://openfontlicense.org"]];
    const w = new W().u16(0, rec.length, 6 + 12 * rec.length), st = []; let o = 0;
    for (const [id, s] of rec) { const b = Buffer.from(s, "utf16le").swap16(); w.u16(3, 1, 0x409, id, b.length, o); st.push(b); o += b.length; } T.name = w.bytes(Buffer.concat(st)).buf(); }
  T.post = new W().u32(0x30000, 0).u16(-125, 50).u32(0, 0, 0, 0, 0).buf();
  T.gasp = new W().u16(1, 1, 0xffff, 0x000f).buf();
  if (vert.length) {
    vert.sort((a, b) => a[0] - b[0]);
    const scripts = ["DFLT", "hani", "kana", "latn"], sl = new W().u16(scripts.length); scripts.forEach((s, i) => sl.tag(s).u16(2 + 6 * scripts.length + i * 14));
    scripts.forEach(() => sl.u16(4, 0).u16(0, 0xffff, 2, 0, 1));
    const fl = new W().u16(2).tag("vert").u16(14).tag("vrt2").u16(20).u16(0, 1, 0).u16(0, 1, 0);
    const cov = 6 + 2 * vert.length, st = new W().u16(2, cov, vert.length, ...vert.map((v) => v[1])).u16(1, vert.length, ...vert.map((v) => v[0]));
    const ll = new W().u16(1, 4).u16(1, 0, 1, 8).bytes(st.buf());
    T.GSUB = new W().u16(1, 0, 10, 10 + sl.length, 10 + sl.length + fl.length).bytes(sl.buf()).bytes(fl.buf()).bytes(ll.buf()).buf();
  }
  return { tables: T, count: cps.length, vert: vert.length };
}

// ---------------------------------------------------------------- SFNT 校驗和 → WOFF2（glyf／loca 用 null transform）
const KNOWN = ["cmap", "head", "hhea", "hmtx", "maxp", "name", "OS/2", "post", "cvt ", "fpgm", "glyf", "loca", "prep", "CFF ", "VORG", "EBDT", "EBLC", "gasp", "hdmx", "kern", "LTSH", "PCLT", "VDMX", "vhea", "vmtx", "BASE", "GDEF", "GPOS", "GSUB"];
const sum = (b) => { let s = 0; const p = Buffer.concat([b, Buffer.alloc((4 - (b.length % 4)) % 4)]); for (let i = 0; i < p.length; i += 4) s = (s + p.readUInt32BE(i)) >>> 0; return s; };
const b128 = (n) => { const o = [n & 127]; while ((n >>>= 7)) o.unshift((n & 127) | 128); return o; };
function woff2(T) {
  const tags = Object.keys(T).sort(), n = tags.length, sr = 16 * 2 ** Math.floor(Math.log2(n));
  const dir = new W().u32(0x10000).u16(n, sr, Math.log2(sr / 16), n * 16 - sr); let o = 12 + 16 * n;
  for (const t of tags) { dir.tag(t).u32(sum(T[t]), o, T[t].length); o += Math.ceil(T[t].length / 4) * 4; }
  const total = [dir.buf(), ...tags.map((t) => T[t])].reduce((s, b) => (s + sum(b)) >>> 0, 0);
  T.head.writeUInt32BE((0xb1b0afba - total) >>> 0, 8);
  const d = new W(); for (const t of tags) { const i = KNOWN.indexOf(t); d.u8((i < 0 ? 63 : i) | (t === "glyf" || t === "loca" ? 0xc0 : 0)); if (i < 0) d.tag(t); d.bytes(b128(T[t].length)); }
  const raw = Buffer.concat(tags.map((t) => T[t]));
  const br = zlib.brotliCompressSync(raw, { params: { [zlib.constants.BROTLI_PARAM_MODE]: zlib.constants.BROTLI_MODE_FONT, [zlib.constants.BROTLI_PARAM_QUALITY]: 11, [zlib.constants.BROTLI_PARAM_SIZE_HINT]: raw.length } });
  const size = Math.ceil((48 + d.length + br.length) / 4) * 4;
  const h = new W().tag("wOF2").u32(0x10000, size).u16(n, 0).u32(o, br.length).u16(0, 1).u32(0, 0, 0, 0, 0);
  return Buffer.concat([h.buf(), d.buf(), br, Buffer.alloc(size - 48 - d.length - br.length)]);
}

if (require.main === module) {
  const want = process.argv.slice(2);
  for (const [id, face] of Object.entries(FACES)) {
    if (want.length && !want.includes(id)) continue;
    const lines = fs.readFileSync(path.join(DIR, "chars", `${face.chars[0]}.txt`), "utf8").split("\n").filter(Boolean);   // 一行一包
    fs.readdirSync(DIR).filter((f) => new RegExp(`^${id}(-\\d+)?\\.woff2$`).test(f)).forEach((f) => fs.unlinkSync(path.join(DIR, f)));
    let kb = 0;
    lines.forEach((chars, i) => {
      const out = woff2(build(face, chars).tables);
      fs.writeFileSync(path.join(DIR, `${id}-${i}.woff2`), out);
      kb += out.length / 1024;
    });
    console.log(`${id}　${lines.length} 包，共 ${[...lines.join("")].length} 字，${kb.toFixed(0)} KB`);
  }
}
module.exports = { build, woff2, FACES };
