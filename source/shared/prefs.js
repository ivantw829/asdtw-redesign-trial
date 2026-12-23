/* 試作共用：在畫面出現之前套用讀者的閱讀設定。
 * 字級與配色三個版本共用；各版專屬的設定分開存。只存在這台裝置的 localStorage，不送出。
 */
(function () {
  "use strict";
  var KEY = "asdtw-trial", root = document.documentElement, ver = root.getAttribute("data-trial"), store = {};
  try { store = JSON.parse(localStorage.getItem(KEY)) || {}; } catch (err) { store = {}; }

  function apply(name, value) {
    if (!value || value === "system" || value === "default") root.removeAttribute("data-" + name);
    else root.setAttribute("data-" + name, value);
  }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (err) { /* 無痕模式存不了就只套用到這一頁 */ } }

  ["text", "theme"].forEach(function (n) { apply(n, store[n]); });
  var own = store[ver] || {};
  Object.keys(own).forEach(function (n) { apply(n, own[n]); });
  root.classList.add("js");

  window.TrialPrefs = {
    get: function (name, isOwn) { return isOwn ? (store[ver] || {})[name] : store[name]; },
    set: function (name, value, isOwn) {
      if (isOwn) { store[ver] = store[ver] || {}; store[ver][name] = value; } else store[name] = value;
      apply(name, value);
      save();
      document.dispatchEvent(new CustomEvent("trial:pref", { detail: { name: name, value: value } }));
    }
  };
})();
