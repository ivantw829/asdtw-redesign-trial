/* 「路上」專用：一次看一段。
 * 把長頁面依標題分段，一次只顯示一段，用「上一段／下一段」往前走。
 * 收起來的段落用 hidden="until-found"：瀏覽器的頁面搜尋仍找得到，找到時自動翻到那一段。
 * 沒有 JavaScript 時整頁照常顯示。設定只存在這台裝置。
 */
(function () {
  "use strict";
  var box = document.querySelector("[data-steps]");
  if (!box) return;
  var parts = Array.prototype.filter.call(box.children, function (n) { return n.classList.contains("part") && n.querySelector("h2"); });
  var intro = box.querySelector(".part-0"), toggle = document.querySelector("[data-step-toggle]");
  if (parts.length < 3) return;
  var on = false, at = 0;

  var nav = document.createElement("nav");
  nav.className = "stepper";
  nav.setAttribute("aria-label", "分段閱讀");
  nav.hidden = true;
  nav.innerHTML = '<p role="status"></p><button type="button" class="to-prev"><span></span></button><button type="button" class="to-next"><span></span></button>';
  box.appendChild(nav);
  var status = nav.firstChild, prev = nav.children[1], next = nav.children[2];
  var name = function (i) { return parts[i].querySelector("h2").textContent.trim(); };

  function show(i, focus) {
    at = i;
    parts.forEach(function (p, k) { if (k === i) p.removeAttribute("hidden"); else p.setAttribute("hidden", "until-found"); });
    if (intro) intro.hidden = i !== 0;
    prev.hidden = i === 0;
    next.hidden = i === parts.length - 1;
    if (i > 0) prev.firstChild.textContent = "上一段：" + name(i - 1);
    if (i < parts.length - 1) next.firstChild.textContent = "下一段：" + name(i + 1);
    status.textContent = "第 " + (i + 1) + " 段，共 " + parts.length + " 段";
    if (focus) {
      var h = parts[i].querySelector("h2");
      h.setAttribute("tabindex", "-1");
      h.focus({ preventScroll: true });
      h.scrollIntoView({ block: "start" });
    }
    dispatchEvent(new Event("resize"));   // 讓目錄重新標出目前這一段
  }

  function holding(id) {
    var t = id && document.getElementById(decodeURIComponent(id));
    for (var k = 0; k < parts.length; k++) if (t && parts[k].contains(t)) return k;
    return -1;
  }

  function set(v) {
    on = v;
    box.toggleAttribute("data-one", v);
    nav.hidden = !v;
    if (toggle) toggle.setAttribute("aria-pressed", String(v));
    if (v) {
      // 從目前讀到的地方開始，不要跳回第一段
      var k = holding(location.hash.slice(1)), line = innerHeight * 0.4;
      if (k < 0) parts.forEach(function (p, i) { if (p.getBoundingClientRect().top <= line) k = i; });
      show(Math.max(k, 0));
    } else {
      parts.forEach(function (p) { p.removeAttribute("hidden"); });
      if (intro) intro.hidden = false;
      dispatchEvent(new Event("resize"));
    }
  }

  prev.addEventListener("click", function () { show(at - 1, true); });
  next.addEventListener("click", function () { show(at + 1, true); });
  parts.forEach(function (p, k) { p.addEventListener("beforematch", function () { if (on) show(k); }); });

  function toHash() {
    var id = location.hash.slice(1), k = on ? holding(id) : -1;
    if (k < 0) return;
    show(k);
    document.getElementById(decodeURIComponent(id)).scrollIntoView();
  }
  addEventListener("hashchange", toHash);
  // 同一個錨點再點一次不會觸發 hashchange
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href^="#"]');
    if (on && a && a.hash === location.hash) toHash();
  });

  if (toggle) toggle.addEventListener("click", function () {
    var v = !on;
    window.TrialPrefs.set("step", v ? "one" : "all", true);
    document.querySelectorAll('[data-pref-own="step"]').forEach(function (i) { i.checked = i.value === (v ? "one" : "all"); });
  });
  document.addEventListener("trial:pref", function (ev) { if (ev.detail.name === "step") set(ev.detail.value === "one"); });
  if (window.TrialPrefs.get("step", true) === "one") { set(true); toHash(); }
})();
