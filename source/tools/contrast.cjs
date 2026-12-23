// 看實際像素的文字對比檢查：把文字變透明後截圖，逐字取它背後的顏色來算。
// axe 遇到漸層、圖片背景或重疊時只會回報「無法判斷」，這支補那個缺口。
// 用法：NODE_PATH=<有 playwright-core 的 node_modules> node trial/tools/contrast.cjs <版本> [頁面,…|all|core] [light,dark,high,phone,phonedark,phonehigh]
const { chromium } = require("playwright-core");
const fs = require("fs"), path = require("path");
const PORT = process.env.PORT || 8767, ROOT = path.join(__dirname, "..");
const [ver, pageArg = "core", modeArg = "light,dark,high,phone"] = process.argv.slice(2);
const list = (d) => fs.readdirSync(path.join(ROOT, ver, d)).filter((f) => f.endsWith(".html")).map((f) => (d ? d + "/" : "") + f.slice(0, -5));
const top = () => list(""), CORE = ver === "compare" ? [] : [...top(), "articles/ailianshuo-05-welfare-and-pregnancy", "articles/election-2026-results", "articles/pride-avatar-frame", "articles/sponsor-perks"];
const PAGES = ver === "compare" ? ["index"] : pageArg === "all" ? [...top(), ...list("articles")] : pageArg === "core" ? CORE : pageArg === "articles" ? list("articles") : pageArg.split(",");
const MODES = { light: [1440, "light"], dark: [1440, "dark"], high: [1440, "high"], phone: [390, "light"], phonedark: [390, "dark"], phonehigh: [390, "high"] };
const OWN = process.env.OWN ? JSON.parse(process.env.OWN) : {};   // 該版專屬設定，例如 OWN='{"paper":"blue"}'
const SCALE = +process.env.SCALE || 0.5, STEP = 12000, MENU = !!process.env.MENU;   // MENU=1：打開閱讀設定，只量面板裡的字

const collect = (only) => {
  const seen = new Map(), clipped = (n) => {   // 自己或外層縮成 1px 藏起來
    if (!n || n === document.body) return false;
    if (!seen.has(n)) seen.set(n, (n.getBoundingClientRect().width < 3 && getComputedStyle(n).overflowX !== "visible") || clipped(n.parentElement));
    return seen.get(n);
  };
  const wins = new Map(), window_ = (n) => {   // 這個元素外面有會捲動的框時，框露出來的範圍
    if (!n || n === document.body) return { left: 0, right: innerWidth, top: -Infinity, bottom: Infinity };
    if (!wins.has(n)) {
      const o = window_(n.parentElement), s = getComputedStyle(n), x = /auto|scroll/.test(s.overflowX) && n.scrollWidth > n.clientWidth + 1, y = /auto|scroll/.test(s.overflowY) && n.scrollHeight > n.clientHeight + 1;
      if (!x && !y) wins.set(n, o); else { const b = n.getBoundingClientRect(); wins.set(n, { left: x ? Math.max(o.left, b.left + n.clientLeft) : o.left, right: x ? Math.min(o.right, b.left + n.clientLeft + n.clientWidth) : o.right, top: y ? Math.max(o.top, b.top + n.clientTop) : o.top, bottom: y ? Math.min(o.bottom, b.top + n.clientTop + n.clientHeight) : o.bottom }); }
    }
    return wins.get(n);
  };
  const out = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (w.nextNode()) {
    const t = w.currentNode, n = t.parentElement;
    if (!t.data.trim() || n.closest(".visually-hidden, .trial, svg, script, noscript, .skip, .ak")) continue;
    // 收起來的 <details> 內容仍量得到位置，要用 checkVisibility 排除；只給報讀器讀的文字框只有 1px
    if (!n.checkVisibility({ visibilityProperty: true, opacityProperty: true }) || clipped(n)) continue;
    if (only && !n.closest(only)) continue;
    const s = getComputedStyle(n), r = document.createRange(); r.selectNodeContents(t);
    // 可捲動的表格、目錄：只看目前露出來的部分；上下被切掉一截的那一行不算，捲過去就是完整的
    const lim = window_(n);
    const rects = [...r.getClientRects()].filter((b) => b.top >= lim.top - 1 && b.bottom <= lim.bottom + 1).map((b) => { const l = Math.max(b.left, lim.left + 2), e = Math.min(b.right, lim.right - 2); return [l + scrollX, b.top + scrollY, e - l, b.height]; }).filter((b) => b[2] > 3 && b[3] > 3);
    if (!rects.length) continue;
    const px = parseFloat(s.fontSize), big = px >= 24 || (px >= 18.66 && +s.fontWeight >= 700);
    out.push({ c: s.webkitTextFillColor || s.color, rects, big, t: t.data.trim().slice(0, 24), sel: n.tagName.toLowerCase() + (n.className && n.className.baseVal === undefined ? "." + String(n.className).trim().split(/\s+/)[0] : "") });
  }
  return out;
};

const settle = async () => {   // 等圖片、字型都載入，而且版面連續幾次量起來都一樣
  const wait = (ms) => new Promise((r) => setTimeout(r, ms));
  for (let last = "", same = 0, k = 0; k < 160 && same < 4; k++) {
    await wait(50);
    const ready = document.fonts.status === "loaded" && [...document.images].every((i) => i.complete), now = String(document.documentElement.scrollHeight);
    same = ready && now === last ? same + 1 : 0; last = now;
  }
};

const measure = async ([b64, items, scale, top, bottom]) => {   // 只算落在這一段截圖裡的文字
  const im = new Image(); im.src = "data:image/png;base64," + b64; await im.decode();
  const cv = new OffscreenCanvas(im.width, im.height), g = cv.getContext("2d", { willReadFrequently: true }); g.drawImage(im, 0, 0);
  const lin = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }, lum = (r, g, b) => 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
  const bad = {}; let n = 0, min = 99, minBig = 99;
  for (const it of items) {
    const m = it.c.match(/[\d.]+/g).map(Number), a = m.length > 3 ? m[3] : 1;
    for (const [x, y0, w, h] of it.rects) {
      if (y0 < top || y0 + h > bottom) continue;
      const y = y0 - top;
      const X = Math.max(0, Math.round((x + 1) * scale)), Y = Math.max(0, Math.round((y + h * 0.15) * scale)), W = Math.max(1, Math.round((w - 2) * scale)), H = Math.max(1, Math.round(h * 0.7 * scale));
      if (X + W > im.width || Y + H > im.height) continue;
      const d = g.getImageData(X, Y, W, H).data, seen = new Map(); for (let i = 0; i < d.length; i += 4) { const k = (d[i] << 16) | (d[i + 1] << 8) | d[i + 2]; seen.set(k, (seen.get(k) || 0) + 1); }
      n++;
      for (const [k, cnt] of seen) {
        if (cnt / (W * H) < 0.02) continue;   // 細線擦過不算
        const R = k >> 16, G = (k >> 8) & 255, B = k & 255, L2 = lum(R, G, B), L1 = lum(m[0] * a + R * (1 - a), m[1] * a + G * (1 - a), m[2] * a + B * (1 - a));
        const c = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
        if (it.big) minBig = Math.min(minBig, c); else min = Math.min(min, c);
        if (c < (it.big ? 4.5 : 7) - 0.005) { const key = `${it.sel}　字 ${it.c}　底 rgb(${R}, ${G}, ${B})`; bad[key] = bad[key] || [c, it.t, (cnt / (W * H) * 100).toFixed(0)]; }
      }
    }
  }
  return { bad, n, min, minBig };
};

(async () => {
  const b = await chromium.launch({ channel: "chrome" }), jobs = [], found = {}; let n = 0, min = 99, minBig = 99; const t0 = Date.now();
  for (const m of modeArg.split(",")) for (const p of PAGES) jobs.push([m, p]);
  const total = jobs.length;
  await Promise.all(Array.from({ length: +process.env.JOBS || 4 }, async () => {
    const hc = await b.newContext(), helper = await hc.newPage();
    while (jobs.length) {
      const [mode, page, scale = SCALE] = jobs.shift(), [w, theme] = MODES[mode];
      const ctx = await b.newContext({ viewport: { width: w, height: 900 }, deviceScaleFactor: scale, reducedMotion: "reduce", bypassCSP: true });
      await ctx.addInitScript(([d]) => localStorage.setItem("asdtw-trial", JSON.stringify(d)), [{ theme, [ver]: OWN }]);
      const p = await ctx.newPage();
      await p.goto(`http://localhost:${PORT}/trial/${ver === "compare" ? "" : ver + "/"}${page === "index" ? "" : page}`, { waitUntil: "load" });
      await p.evaluate(() => document.fonts.ready);
      await p.evaluate(() => { document.querySelectorAll("details:not([data-menu])").forEach((d) => { d.open = true; }); document.querySelectorAll("img[loading]").forEach((i) => { i.loading = "eager"; }); });
      if (MENU) await p.evaluate(() => document.querySelectorAll("details[data-menu]").forEach((d) => { d.open = true; }));
      await p.evaluate(settle);   // 展開後才用到的字型包、延後載入的圖片也要等
      if (process.env.BREAK) await p.addStyleTag({ content: process.env.BREAK });   // 自我測試：故意弄壞，看抓不抓得到
      const HIDE = "*, *::before, *::after { color: transparent !important; -webkit-text-fill-color: transparent !important; text-decoration-color: transparent !important; }";
      for (let tries = 1; ; tries++) {
        const only = MENU ? "details[data-menu]" : "", items = await p.evaluate(collect, only), where = (l) => JSON.stringify(l.map((i) => i.rects.map((b) => b.map(Math.round))));
        const hide = await p.addStyleTag({ content: HIDE }), H = await p.evaluate(() => document.documentElement.scrollHeight), parts = [];
        for (let top = 0; top < H; top += STEP - 200) {   // 太長的頁面一次截不完，分段截；段與段重疊 200px，跨在邊上的字不會漏
          const h = Math.min(STEP, H - top), shot = await p.screenshot({ fullPage: true, clip: { x: 0, y: top, width: w, height: h } });
          parts.push(await helper.evaluate(measure, [shot.toString("base64"), items, scale, top, top + h]));
          if (top + h >= H) break;
        }
        await hide.evaluate((n) => n.remove());
        if (where(items) !== where(await p.evaluate(collect, only))) {   // 截圖途中版面動了，位置對不上，不能算數
          if (tries < 4) { await p.evaluate(settle); continue; }
          found[`${page}　版面一直在動，量不準`] = { c: 0, t: "", share: 0, at: new Set([`${mode}/${page}`]) };
        }
        if (scale < 1 && parts.some((r) => Object.keys(r.bad).length)) { jobs.push([mode, page, 1]); break; }   // 縮小的截圖會把旁邊的細框糊進來：不足的頁面改用原尺寸重量，以那一次為準
        for (const r of parts) {
          n += r.n; min = Math.min(min, r.min); minBig = Math.min(minBig, r.minBig);
          for (const [k, [c, t, share]] of Object.entries(r.bad)) (found[k] = found[k] || { c, t, share, at: new Set() }).at.add(`${mode}/${page}`);
        }
        break;
      }
      await ctx.close();
    }
  }));
  await b.close();
  const ks = Object.entries(found).sort((a, z) => a[1].c - z[1].c);
  for (const [k, v] of ks.slice(0, +process.env.MAX || 30)) console.log(`✗ ${v.c.toFixed(2)}:1　${k}　占 ${v.share}%　「${v.t}」　← ${[...v.at].slice(0, 2).join("、")}${v.at.size > 2 ? ` 等 ${v.at.size} 處` : ""}`);
  console.log(`${ver}：${total} 頁次、${n} 段文字，一般文字最低 ${min.toFixed(2)}:1，大字最低 ${minBig.toFixed(2)}:1，${ks.length ? ks.length + " 種不足" : "全部達標"}，${((Date.now() - t0) / 1000).toFixed(0)} 秒`);
})();
