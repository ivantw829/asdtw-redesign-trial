// 產生比較頁用的截圖 trial/shots/*.webp。
// 用法：先開預覽伺服器（python3 authoring/serve.py 8767），再執行
//   NODE_PATH=<有 playwright-core 的 node_modules> node trial/tools/shots.cjs [house|paper|street…]
const { chromium } = require("playwright-core");
const fs = require("fs"), path = require("path");
const OUT = path.join(__dirname, "..", "shots"), BASE = process.env.BASE || "http://localhost:8767";
// 頁面、寬、高、配色、（選填）捲到哪個元素、（選填）元素離頂端多遠
const LIST = [["index", 1440, 900, "light"], ["articles", 1440, 900, "light"], ["actions", 1440, 900, "light"], ["migrant-fact-check", 1440, 900, "light", ".claim", 330],
  ["index", 390, 844, "light"], ["about", 390, 844, "light"], ["index", 1440, 900, "dark"], ["index", 1440, 900, "high"]];
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ channel: "chrome" }), jobs = [], conv = await (await b.newContext()).newPage(); let total = 0;
  for (const v of process.argv.slice(2).length ? process.argv.slice(2) : ["house", "paper", "street"]) for (const s of LIST) jobs.push([v, ...s]);
  await Promise.all(Array.from({ length: 4 }, async () => {
    for (let j; (j = jobs.shift());) {
      const [v, pg, w, h, theme, sel, gap] = j;
      const c = await b.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: w < 500 ? 1.5 : 1, reducedMotion: "reduce" });
      await c.addInitScript((t) => localStorage.setItem("asdtw-trial", JSON.stringify({ theme: t })), theme);
      const p = await c.newPage();
      await p.goto(`${BASE}/trial/${v}/${pg === "index" ? "" : pg}`);
      await p.addStyleTag({ content: ".trial { display: none !important; }" });   // 截圖不含試作切換列
      await p.evaluate(() => document.fonts.ready);
      if (sel && gap) await p.evaluate(([s, g]) => scrollTo(0, document.querySelector(s).getBoundingClientRect().top + scrollY - g), [sel, gap]);
      await p.waitForTimeout(250);
      const png = (await p.screenshot()).toString("base64"); await c.close();
      const webp = await conv.evaluate(async (d) => {
        const im = new Image(); im.src = "data:image/png;base64," + d; await im.decode();
        const cv = document.createElement("canvas"); cv.width = im.width; cv.height = im.height; cv.getContext("2d").drawImage(im, 0, 0);
        return cv.toDataURL("image/webp", 0.86).split(",")[1];
      }, png);
      const buf = Buffer.from(webp, "base64"); total += buf.length;
      fs.writeFileSync(path.join(OUT, `${v}-${pg}-${w}-${theme}.webp`), buf);
    }
  }));
  await b.close(); console.log(`截圖共 ${Math.round(total / 1024)} KB`);
})();
