// 鍵盤走訪：從頭按 Tab 走到底，看每一站有沒有被擋住、焦點看不看得見、會不會卡住；再試幾個主要操作。
// 焦點樣式用像素比對：同一個元件有焦點與沒焦點的畫面，要有夠多像素的明暗差到 3:1。
// 用法：NODE_PATH=<有 playwright-core 的 node_modules> node trial/tools/keys.cjs <版本> [頁面,…] [寬,寬]
const { chromium } = require("playwright-core");
const PORT = process.env.PORT || 8767;
const [ver, pageArg = "index,about,articles,migrant-fact-check,actions,directory,articles/pride-avatar-frame", wArg = "1440,390"] = process.argv.slice(2);
const THEME = process.env.THEME || "light";

const diff = async ([a, b]) => {   // 兩張圖差了多少像素（明暗比 3:1 以上）
  const load = async (x) => { const im = new Image(); im.src = "data:image/png;base64," + x; await im.decode(); const c = new OffscreenCanvas(im.width, im.height), g = c.getContext("2d"); g.drawImage(im, 0, 0); return g.getImageData(0, 0, im.width, im.height).data; };
  const lin = (v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }, lum = (d, i) => 0.2126 * lin(d[i]) + 0.7152 * lin(d[i + 1]) + 0.0722 * lin(d[i + 2]);
  const [p, q] = [await load(a), await load(b)]; let n = 0;
  for (let i = 0; i < Math.min(p.length, q.length); i += 4) { const x = lum(p, i), y = lum(q, i); if ((Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05) >= 3) n++; }
  return n;
};

const where = async () => {
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));   // 等這一幀畫完再量
  const n = document.activeElement; if (!n || n === document.body || n === document.documentElement) return null;
  const hit = n.matches("input") && n.closest("label") ? n.closest("label") : n.matches("input[type=file]") && n.nextElementSibling && n.nextElementSibling.matches("label") ? n.nextElementSibling : n, rs = [...hit.getClientRects()].filter((r) => r.width > 1 && r.height > 1), r = rs[0] || hit.getBoundingClientRect(), b = hit.getBoundingClientRect();
  const x = r.left + r.width / 2, y = Math.min(Math.max(r.top + r.height / 2, 1), innerHeight - 1), top = document.elementFromPoint(x, y);
  const inside = r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth;
  const cls = (e) => (e && typeof e.className === "string" ? e.className.split(" ")[0] : ""), sec = n.closest("header, nav, footer, form, section, article, aside, main");
  n.__id = n.__id || (window.__n = (window.__n || 0) + 1);
  return { id: n.__id, name: (n.getAttribute("aria-label") || hit.textContent || "").trim().replace(/\s+/g, " ").slice(0, 26), kind: [n.tagName, cls(n), cls(n.parentElement), n.parentElement.tagName, sec && sec.tagName + cls(sec)].join("/"),
    inside, free: !top || hit.contains(top) || top.contains(hit) || (top.closest("label") === hit), box: [b.left, b.top, b.width, b.height] };
};

(async () => {
  const b = await chromium.launch({ channel: "chrome" }), jobs = [], bad = {}, t0 = Date.now(); let stops = 0, kinds = 0;
  const add = (m, w) => { (bad[m] = bad[m] || new Set()).add(w); };
  for (const p of pageArg.split(",")) for (const w of wArg.split(",")) jobs.push([p, +w]);
  await Promise.all(Array.from({ length: +process.env.JOBS || 5 }, async () => {
    const helper = await (await b.newContext()).newPage();
    while (jobs.length) {
      const [page, w] = jobs.shift(), at = `${page}@${w}`;
      const ctx = await b.newContext({ viewport: { width: w, height: w < 600 ? 844 : 900 }, reducedMotion: "reduce", bypassCSP: true });
      await ctx.addInitScript((t) => { if (!localStorage.getItem("asdtw-trial")) localStorage.setItem("asdtw-trial", JSON.stringify({ theme: t })); }, THEME);
      const p = await ctx.newPage();
      await p.goto(`http://localhost:${PORT}/trial/${ver === "compare" ? "" : ver + "/"}${page === "index" ? "" : page}`, { waitUntil: "load" });
      await p.evaluate(() => document.fonts.ready);
      if (await p.evaluate(() => [...document.querySelectorAll("[tabindex]")].some((n) => +n.getAttribute("tabindex") > 0))) add("有 tabindex 大於 0", at);
      const seen = new Set(), done = new Set(); let first = null, step = 0;
      for (; step < 420; step++) {
        await p.keyboard.press("Tab");
        const f = await p.evaluate(where);
        if (!f) break;                       // 走出頁面，沒有卡住
        if (!first) { first = f; if (!/跳到/.test(f.name)) add("第一站不是「跳到主要內容」", at); }
        if (seen.has(f.id)) { add(`繞回原處：「${f.name}」`, at); break; }
        seen.add(f.id); stops++;
        if (!f.inside) add(`焦點跑出畫面：「${f.name}」`, at); else if (!f.free) add(`焦點被別的東西蓋住：「${f.name}」`, at);
        if (!done.has(f.kind) && f.inside) {
          done.add(f.kind); kinds++;
          const [x, y, bw, bh] = f.box, W = w, H = w < 600 ? 844 : 900, X = Math.max(0, x - 10), Y = Math.max(0, y - 10), clip = { x: X, y: Y, width: Math.min(W, x + bw + 10) - X, height: Math.min(H, y + bh + 10) - Y };
          if (clip.width > 2 && clip.height > 2) {
            const on = (await p.screenshot({ clip })).toString("base64");
            await p.evaluate(() => { window.__f = document.activeElement; window.__f.blur(); });
            const off = (await p.screenshot({ clip })).toString("base64");
            await p.evaluate(() => window.__f.focus({ preventScroll: true, focusVisible: true }));
            const n = await helper.evaluate(diff, [on, off]), need = Math.min(2 * (Math.min(bw, W) + Math.min(bh, H)) * 0.8, 400);
            if (n < need) add(`焦點樣式不夠明顯（變了 ${n} 像素，至少要 ${Math.round(need)}）：${f.kind}「${f.name}」`, at);
          }
        }
      }
      if (step >= 420) add("按了 420 次還沒走完", at);
      await ctx.close();
    }
  }));

  // 主要操作（比較頁沒有選單，走訪完就結束）
  if (ver === "compare") { await b.close(); console.log(`compare：走過 ${stops} 站，`, Object.entries(bad).map(([k, v]) => `✗ ${k} ← ${[...v].join("、")}`).join("\n") || "沒有發現問題"); return; }
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, reducedMotion: "reduce" }), p = await ctx.newPage(); p.setDefaultTimeout(8000); const go = (x) => p.goto(`http://localhost:${PORT}/trial/${ver}/${x}`, { waitUntil: "load" });
  const ok = (c, m) => { if (!c) add("操作：" + m, ver); }, root = (k) => p.evaluate((k) => document.documentElement.getAttribute(k), k);
  await go("about"); await p.keyboard.press("Tab"); await p.keyboard.press("Enter");
  ok(await p.evaluate(() => document.activeElement.id === "main"), "跳到主要內容後，焦點不在 main");
  await p.keyboard.press("Tab"); ok(await p.evaluate(() => document.getElementById("main").contains(document.activeElement)), "跳過之後下一站不在主要內容裡");
  await go(""); await p.focus("details[data-menu] > summary"); await p.keyboard.press("Enter");
  ok(await p.evaluate(() => document.querySelector("details[data-menu]").open), "Enter 打不開閱讀設定");
  await p.keyboard.press("Tab"); await p.keyboard.press("ArrowRight"); ok(await root("data-text"), "方向鍵改不了字級");
  await p.keyboard.press("Tab"); await p.keyboard.press("ArrowRight"); ok(await root("data-theme"), "方向鍵改不了配色");
  await p.keyboard.press("Escape"); ok(await p.evaluate(() => !document.querySelector("details[data-menu]").open && document.activeElement.tagName === "SUMMARY"), "Esc 沒有收起設定並把焦點還給按鈕");
  await p.reload(); ok((await root("data-text")) && (await root("data-theme")), "重新整理後設定沒有保留");
  await p.evaluate(() => localStorage.clear());
  await go("articles"); await p.focus("form[data-filter] input:checked"); const all = await p.textContent("form[data-filter] [role=status]");
  await p.keyboard.press("ArrowRight"); await p.waitForTimeout(80); const some = await p.textContent("form[data-filter] [role=status]");
  ok(all !== some && /\d/.test(some), "方向鍵篩選後沒有更新篇數"); ok(await p.evaluate(() => document.activeElement.matches("form[data-filter] input")), "篩選後焦點跑掉");
  const shown = await p.evaluate(() => [...document.querySelectorAll("[data-item]")].filter((n) => !n.hidden).length), said = +some.match(/(\d+)\s*篇/)?.[1];
  ok(shown === said, `篩選說有 ${said} 篇，實際顯示 ${shown} 篇`);
  if (ver === "street") {
    await go("resources"); await p.focus("[data-step-toggle]"); await p.keyboard.press("Enter");
    const vis = () => p.evaluate(() => [...document.querySelectorAll("[data-steps] > .part h2")].filter((h) => h.checkVisibility()).map((h) => h.textContent.trim()));
    ok((await vis()).length === 1, "一次看一段時，畫面上不是剛好一段"); const one = (await vis())[0];
    await p.focus(".to-next"); await p.keyboard.press("Enter");
    ok((await vis())[0] !== one && (await p.evaluate(() => document.activeElement.tagName === "H2")), "按下一段後，焦點沒有到新段落的標題");
    const last = await p.evaluate(() => [...document.querySelectorAll("[data-steps] > .part h2")].pop().id); await p.evaluate((h) => { location.hash = h; }, last); await p.waitForTimeout(150);
    ok((await vis()).length === 1 && (await p.evaluate((h) => document.getElementById(h).checkVisibility(), last)), "用網址指到收起的段落時沒有翻過去");
    await go("about"); ok((await vis()).length === 1, "換頁後「一次一段」沒有延續");
    await p.focus("[data-step-toggle]"); await p.keyboard.press("Space"); ok((await vis()).length > 1, "關掉分段後沒有回到整頁");
  }
  await b.close();
  const ks = Object.keys(bad).sort(); for (const k of ks) { const v = [...bad[k]]; console.log(`✗ ${k}　← ${v.slice(0, 3).join("、")}${v.length > 3 ? ` 等 ${v.length} 處` : ""}`); }
  console.log(`${ver}：走過 ${stops} 站，比對 ${kinds} 種元件的焦點樣式，${ks.length ? ks.length + " 種問題" : "沒有發現問題"}，${((Date.now() - t0) / 1000).toFixed(0)} 秒`);
})();
