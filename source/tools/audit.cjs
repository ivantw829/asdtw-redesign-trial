// 三個試作版本的無障礙檢測：axe-core 加上本站自己的規則。
// 用法：NODE_PATH=<有 playwright-core、axe-core 的 node_modules> node trial/tools/audit.cjs <版本> [頁面,頁面…|all|core] [模式,模式…]
// 先啟動 python3 authoring/serve.py 8767；PORT 可改埠號。只連本機，發現連外要求會列為錯誤。
const { chromium } = require("playwright-core");
const fs = require("fs"), path = require("path");
const AXE = fs.readFileSync(require.resolve("axe-core/axe.min.js"), "utf8");
const PORT = process.env.PORT || 8767, ROOT = path.join(__dirname, "..");
const [ver, pageArg = "core", modeArg = ""] = process.argv.slice(2);
const CORE = ["index", "about", "positions", "actions", "articles", "resources", "sponsor", "accessibility", "faq", "directory", "glossary", "migrant-fact-check", "collaborate",
  "anti-fraud", "finances", "sitemap", "articles/ailianshuo-05-welfare-and-pregnancy", "articles/election-2026-results", "articles/pride-avatar-frame", "articles/sponsor-perks"];
const all = () => ["index", ...fs.readdirSync(path.join(ROOT, ver)).filter((f) => f.endsWith(".html") && f !== "index.html").map((f) => f.slice(0, -5)),
  ...fs.readdirSync(path.join(ROOT, ver, "articles")).map((f) => "articles/" + f.slice(0, -5))];
const PAGES = ver === "compare" ? ["index"] : pageArg === "all" ? all() : pageArg === "core" ? CORE : pageArg.split(",");
const MODES = {
  light: { w: 1440, theme: "light" }, dark: { w: 1440, theme: "dark" }, high: { w: 1440, theme: "high" },
  sysdark: { w: 1024, scheme: "dark" }, syshigh: { w: 1024, contrast: "more" },
  phone: { w: 390, theme: "light" }, reflow: { w: 320, theme: "light" }, zoom: { w: 320, theme: "light", text: 4 }, big: { w: 1280, theme: "light", text: 4 }, spacing: { w: 390, theme: "light", spacing: true },
};
const modes = modeArg ? modeArg.split(",") : Object.keys(MODES);

const own = (spacing) => {   // 在頁面裡執行的本站規則；spacing 模式只看文字間距放寬後有沒有溢出或被裁掉
  const out = [], vis = (n) => { const r = n.getBoundingClientRect(), s = getComputedStyle(n); return r.width > 1 && r.height > 1 && s.visibility !== "hidden" && s.display !== "none"; };
  const name = (n) => (n.getAttribute("aria-label") || n.textContent || n.className || n.tagName).trim().replace(/\s+/g, " ").slice(0, 40);
  const over = document.documentElement.scrollWidth - document.documentElement.clientWidth;
  if (over > 0) {
    const w = document.documentElement.clientWidth, bad = [...document.body.querySelectorAll("*")].filter((n) => vis(n) && !n.closest(".table-wrap, [data-scroll]") && Math.max(n.getBoundingClientRect().right, n.getBoundingClientRect().left + n.scrollWidth) > w + 1).reverse();
    out.push(`水平溢出 ${over}px：${bad.slice(0, 3).map((n) => n.tagName.toLowerCase() + "." + n.className + "「" + name(n) + "」").join("；")}`);
  }
  const h1 = document.querySelectorAll("h1").length; if (h1 !== 1) out.push(`h1 有 ${h1} 個`);
  let prev = 0; for (const h of document.querySelectorAll("h1,h2,h3,h4,h5,h6")) { const l = +h.tagName[1]; if (l > prev + 1) out.push(`標題跳級：${h.tagName}「${name(h)}」`); prev = l; }
  for (const k of ["U", "C", "Z"]) if (document.querySelectorAll(`[accesskey="${k}"]`).length !== 1) out.push(`accesskey ${k} 不是剛好一個`);
  const first = document.querySelector("a[href], button, input, summary"); if (!first.classList.contains("skip")) out.push("第一個可聚焦元素不是跳到主要內容");
  if (document.querySelector("[style], style:not([data-audit]), script:not([src]):not([type='application/ld+json'])")) out.push("有行內 style 或 script");
  const ids = {}; for (const n of document.querySelectorAll("[id]")) { if (ids[n.id]) out.push("id 重複：" + n.id); ids[n.id] = 1; }
  for (const a of document.querySelectorAll('a[href^="#"]')) if (a.hash.length > 1 && !document.getElementById(decodeURIComponent(a.hash.slice(1)))) out.push("頁內連結指不到：" + a.hash);
  // 點擊範圍至少 44px（句子裡的連結不算；單選鈕看整個標籤）
  if (!spacing) for (const n of document.querySelectorAll("a[href], button, summary, label.opt, input:not([type=radio])")) {
    if (!vis(n) || n.closest(".trial") || n.matches(".skip, .ak, .visually-hidden")) continue;
    if (n.tagName === "A") {
      const p = n.closest("p, li, dd, td, figcaption, blockquote, h3, caption, summary");
      if (p) { const c = p.cloneNode(true); c.querySelectorAll(".visually-hidden").forEach((x) => x.remove()); const t = n.cloneNode(true); t.querySelectorAll(".visually-hidden").forEach((x) => x.remove()); if (c.textContent.replace(/\s/g, "").length > t.textContent.replace(/\s/g, "").length + 1) continue; }
    }
    const r = n.getBoundingClientRect(); let w = r.width, h = r.height;
    for (const ps of ["::before", "::after"]) { const s = getComputedStyle(n, ps); if (s.content !== "none" && s.position === "absolute") { w = Math.max(w, parseFloat(s.width) || 0); h = Math.max(h, parseFloat(s.height) || 0); } }
    if (h < 43.5 || w < 43.5) out.push(`點擊範圍 ${Math.round(w)}×${Math.round(h)}：${n.tagName.toLowerCase()}「${name(n)}」`);
  }
  // 內容比自己的容器寬，壓到旁邊的東西（整頁沒溢出也算）。浮在上面的面板，以及用負邊距刻意延伸出去的區塊不算
  const meant = (k, n) => { for (let x = k; x && x !== n; x = x.parentElement) { const c = getComputedStyle(x); if (["absolute", "fixed"].includes(c.position) || parseFloat(c.marginRight) < -4) return true; } return false; };
  for (const n of document.querySelectorAll(".site *")) {
    if (!n.clientWidth || n.scrollWidth - n.clientWidth < 5 || !vis(n) || n.closest(".visually-hidden, .table-wrap, .cals, svg")) continue;
    const s = getComputedStyle(n); if (s.overflowX !== "visible" || s.display.startsWith("inline")) continue;
    const right = n.getBoundingClientRect().right + 4, all = [...n.querySelectorAll("*")];
    const kid = all.find((k) => vis(k) && !k.closest("svg, .visually-hidden, .table-wrap, .cals") && k.getBoundingClientRect().right > right && !meant(k, n));
    if (kid && !all.some((k) => k !== kid && k.contains(kid) && k.scrollWidth - k.clientWidth >= 5)) out.push(`超出容器 ${n.scrollWidth - n.clientWidth}px：${n.tagName.toLowerCase()}.${String(n.className).split(" ")[0]} 裡的 ${kid.tagName.toLowerCase()}.${String(kid.className).split(" ")[0]}「${name(kid).slice(0, 16)}」`);
  }
  // 文字被裁掉：固定高度又藏住溢出的內容
  for (const n of document.body.querySelectorAll("*")) { if (!vis(n) || n.closest(".visually-hidden, .table-wrap, svg, [data-scroll]")) continue; const s = getComputedStyle(n); if (/(hidden|clip)/.test(s.overflowX + s.overflowY) && s.position !== "absolute" && (n.scrollHeight > n.clientHeight + 4 || n.scrollWidth > n.clientWidth + 4)) out.push(`內容被裁掉：${n.tagName.toLowerCase()}.${n.className}`); }
  return [...new Set(out)];
};

(async () => {
  const b = await chromium.launch({ channel: "chrome" });
  const jobs = []; for (const m of modes) for (const p of PAGES) jobs.push([m, p]);
  const found = {}, add = (msg, where) => { (found[msg] = found[msg] || new Set()).add(where); };
  let done = 0; const t0 = Date.now();
  const worker = async () => {
    while (jobs.length) {
      const [mode, page] = jobs.shift(), o = MODES[mode];
      const ctx = await b.newContext({ viewport: { width: o.w, height: 900 }, colorScheme: o.scheme || "light", contrast: o.contrast, reducedMotion: "reduce", bypassCSP: true });
      await ctx.addInitScript(([t, x]) => { const d = {}; if (t) d.theme = t; if (x) d.text = String(x); localStorage.setItem("asdtw-trial", JSON.stringify(d)); }, [o.theme, o.text]);
      const p = await ctx.newPage(), where = `${mode}/${page}`;
      p.on("request", (r) => { const u = new URL(r.url()); if (!/^(localhost|127\.0\.0\.1)$/.test(u.hostname) && u.protocol.startsWith("http")) add("連到外部：" + u.hostname, where); });
      p.on("response", (r) => { if (r.status() >= 400) add(`${r.status()}：${new URL(r.url()).pathname}`, where); });
      p.on("pageerror", (e) => add("程式錯誤：" + e, where));
      await p.goto(`http://localhost:${PORT}/trial/${ver === "compare" ? "" : ver + "/"}${page === "index" ? "" : page}`, { waitUntil: "load" });
      await p.evaluate(() => document.fonts.ready);
      await p.evaluate(() => document.querySelectorAll("details").forEach((d) => { d.open = true; }));
      if (o.spacing) await p.evaluate((css) => { const t = document.createElement("style"); t.setAttribute("data-audit", ""); t.textContent = css; document.head.append(t); }, "* { line-height: 1.5 !important; letter-spacing: 0.12em !important; word-spacing: 0.16em !important; } p { margin-bottom: 2em !important; }");
      for (const m of await p.evaluate(own, !!o.spacing)) add(m, where);
      if (!["reflow", "spacing"].includes(mode)) {
        await p.evaluate(AXE);
        const res = await p.evaluate(() => axe.run(document, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa", "best-practice"] }, rules: { "color-contrast-enhanced": { enabled: true }, "target-size": { enabled: true } }, resultTypes: ["violations"] }));
        for (const v of res.violations) for (const n of v.nodes.slice(0, 40)) add(`axe ${v.id}：${n.target.join(" ").slice(0, 90)}${/contrast/.test(v.id) ? "　" + ((n.any[0] || {}).data ? `${n.any[0].data.fgColor} / ${n.any[0].data.bgColor} = ${n.any[0].data.contrastRatio}` : "") : ""}`, where);
      }
      done++;
      await ctx.close();
    }
  };
  await Promise.all(Array.from({ length: +process.env.JOBS || 6 }, worker));
  await b.close();
  const keys = Object.keys(found).sort();
  for (const k of keys.slice(0, +process.env.MAX || 60)) { const w = [...found[k]]; console.log(`✗ ${k}　← ${w.slice(0, 3).join("、")}${w.length > 3 ? ` 等 ${w.length} 處` : ""}`); }
  console.log(`${ver}：${done} 次檢測（${PAGES.length} 頁 × ${modes.length} 種模式），${keys.length ? keys.length + " 種問題" : "沒有發現問題"}，${((Date.now() - t0) / 1000).toFixed(0)} 秒`);
  process.exit(keys.length ? 1 : 0);
})();
