/* 試作共用的互動：閱讀設定、選單開合、目錄跟著捲動、清單篩選。不連外、不追蹤。 */
(function () {
  "use strict";
  var root = document.documentElement;
  var $$ = function (sel, el) { return Array.prototype.slice.call((el || document).querySelectorAll(sel)); };

  // ---- 需要 JavaScript 的控制項才顯示
  $$("[data-js]").forEach(function (n) { n.hidden = false; });

  // ---- 閱讀設定
  $$("[data-pref], [data-pref-own]").forEach(function (input) {
    var own = input.hasAttribute("data-pref-own"), name = input.getAttribute(own ? "data-pref-own" : "data-pref");
    var now = window.TrialPrefs.get(name, own);
    if (now) input.checked = input.value === now;
    input.addEventListener("change", function () { if (input.checked) window.TrialPrefs.set(name, input.value, own); });
  });

  // ---- 選單：按鈕控制一塊區域；按 Esc 收起並把焦點還給按鈕
  $$("[data-toggle]").forEach(function (btn) {
    var box = document.getElementById(btn.getAttribute("aria-controls"));
    if (!box) return;
    btn.hidden = false;
    var set = function (open) { btn.setAttribute("aria-expanded", String(open)); box.toggleAttribute("data-open", open); };
    set(false);
    btn.addEventListener("click", function () { set(btn.getAttribute("aria-expanded") !== "true"); });
    box.addEventListener("keydown", function (ev) { if (ev.key === "Escape" && btn.getAttribute("aria-expanded") === "true") { set(false); btn.focus(); } });
    if (btn.hasAttribute("data-dismiss")) document.addEventListener("click", function (ev) { if (!box.contains(ev.target) && !btn.contains(ev.target)) set(false); });
  });
  $$("details[data-menu]").forEach(function (d) {
    d.addEventListener("keydown", function (ev) { if (ev.key === "Escape" && d.open) { d.open = false; d.querySelector("summary").focus(); } });
  });

  // ---- 目錄：標出讀到哪一節
  var links = $$("[data-toc] a[href^='#']"), byId = {};
  links.forEach(function (a) { byId[decodeURIComponent(a.hash.slice(1))] = a; });
  var heads = Object.keys(byId).map(function (id) { return document.getElementById(id); }).filter(Boolean);
  if (heads.length) {
    var tick = false, last = null;
    // 目錄比畫面長、自己會捲動時，讓目前這一節的連結留在看得見的地方；只捲目錄，不動頁面
    var reveal = function (a) {
      for (var n = a.parentElement; n && n !== document.body; n = n.parentElement) {
        if (n.scrollHeight <= n.clientHeight + 1 || !/auto|scroll/.test(getComputedStyle(n).overflowY)) continue;
        var r = a.getBoundingClientRect(), box = n.getBoundingClientRect(), room = r.height;   // 上下各留一項的空間
        if (r.bottom + room > box.bottom) n.scrollTop += r.bottom + room - box.bottom;
        else if (r.top - room < box.top) n.scrollTop -= box.top - (r.top - room);
        return;
      }
    };
    var mark = function () {
      tick = false;
      var line = window.innerHeight * 0.3, cur = null;
      var seen = heads.filter(function (h) { return !h.closest("[hidden]"); });   // 一次看一段時，其他段是收起來的
      seen.forEach(function (h) { if (h.getBoundingClientRect().top <= line) cur = h; });
      if (seen.length === 1 || window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) cur = seen[seen.length - 1];
      if (cur === last) return;
      last = cur;
      links.forEach(function (a) { a.removeAttribute("aria-current"); });
      if (cur) { byId[cur.id].setAttribute("aria-current", "true"); reveal(byId[cur.id]); document.dispatchEvent(new CustomEvent("trial:section", { detail: cur.id })); }
    };
    addEventListener("scroll", function () { if (!tick) { tick = true; requestAnimationFrame(mark); } }, { passive: true });
    addEventListener("resize", mark);
    mark();
  }

  // ---- 篩選：單選鈕的 name 對應項目的 data-<name>（可以有好幾個值，用空白分開）
  $$("form[data-filter]").forEach(function (form) {
    var list = document.querySelector(form.getAttribute("data-filter"));
    if (!list) return;
    form.hidden = false;
    var items = $$("[data-item]", list), groups = $$("[data-group]", list), status = form.querySelector("[role=status]");
    var names = $$("fieldset", form).map(function (f) { return f.querySelector("input").name; });
    var params = new URLSearchParams(location.search), booted = false;
    names.forEach(function (n) { var v = params.get(n); if (v) $$("input[name='" + n + "']", form).forEach(function (i) { i.checked = i.value === v; }); });

    function run() {
      var picked = {}, labels = [];
      names.forEach(function (n) {
        var i = form.querySelector("input[name='" + n + "']:checked");
        picked[n] = i ? i.value : "";
        if (picked[n]) labels.push(i.getAttribute("data-label") || i.parentNode.textContent.replace(/（\d+）\s*$/, "").trim());
      });
      var n = 0;
      items.forEach(function (it) {
        var ok = names.every(function (k) { return !picked[k] || (it.getAttribute("data-" + k) || "").split(" ").indexOf(picked[k]) >= 0; });
        it.hidden = !ok;
        if (ok) n++;
      });
      list.toggleAttribute("data-filtered", labels.length > 0);
      groups.forEach(function (g) { g.hidden = !$$("[data-item]", g).some(function (i) { return !i.hidden; }); });
      status.textContent = form.getAttribute(labels.length ? "data-status" : "data-status-all").replace("{t}", labels.join("、")).replace("{n}", n);
      if (booted) {
        var q = new URLSearchParams(location.search);
        names.forEach(function (k) { if (picked[k]) q.set(k, picked[k]); else q.delete(k); });
        history.replaceState(null, "", location.pathname + (q.toString() ? "?" + q : "") + location.hash);
      }
      booted = true;
    }
    form.addEventListener("change", run);
    form.addEventListener("submit", function (ev) { ev.preventDefault(); });
    run();
    // 從連結直接指到某一項時，確保它沒有被篩掉
    var show = function () {
      var t = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (!t || !list.contains(t) || !t.closest("[hidden]")) return;
      names.forEach(function (k) { $$("input[name='" + k + "']", form).forEach(function (i, x) { i.checked = x === 0; }); });
      run();
      t.scrollIntoView();
    };
    addEventListener("hashchange", show);
    show();
  });

  // ---- 檢視方式（例如書架／清單）
  $$("[data-view-for]").forEach(function (box) {
    var target = document.querySelector(box.getAttribute("data-view-for")), key = "view";
    box.hidden = false;
    var now = window.TrialPrefs.get(key, true);
    var sync = function (v) { if (v) target.setAttribute("data-view", v); };
    $$("input", box).forEach(function (i) {
      if (now) i.checked = i.value === now;
      i.addEventListener("change", function () { if (i.checked) { sync(i.value); window.TrialPrefs.set(key, i.value, true); } });
    });
    sync(now);
  });

  root.setAttribute("data-ready", "");
})();
