// そうすけ 見本サイト v2：動き（読み込み・出てくる動き・メニューのタブ・写真の奥行き）と、営業中の表示・言語の記憶
(function () {
  var root = document.documentElement;
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  // 0) 読み込みの演出：タップで飛ばせる。1.1秒で自動で消える（CSSでも消える）
  var loader = document.querySelector("[data-loader]");
  if (loader) {
    var hide = function () { loader.classList.add("is-gone"); };
    loader.addEventListener("click", hide);
    setTimeout(hide, 1200);
  }

  // 1) 画面に入ったら出てくる
  var rv = document.querySelectorAll(".rv");
  if ("IntersectionObserver" in window && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.12 });
    rv.forEach(function (el) { io.observe(el); });
  } else {
    rv.forEach(function (el) { el.classList.add("is-in"); });
  }

  // 2) メニューのタブ（JSが動かない時は全部並んで見える）
  var tabs = document.querySelector(".tabs");
  var board = document.querySelector(".board");
  if (tabs && board) {
    var btns = [].slice.call(tabs.querySelectorAll("[role=tab]"));
    var show = function (b, focus) {
      btns.forEach(function (x) {
        var on = x === b;
        x.setAttribute("aria-selected", on);
        x.tabIndex = on ? 0 : -1;
        document.getElementById(x.getAttribute("aria-controls")).classList.toggle("is-on", on);
      });
      if (focus) b.focus();
    };
    tabs.hidden = false;
    board.classList.add("has-tabs");
    board.querySelectorAll(".menu-panel__title").forEach(function (h) { h.hidden = true; });
    btns.forEach(function (b, i) {
      b.addEventListener("click", function () { show(b); });
      b.addEventListener("keydown", function (ev) {
        var d = ev.key === "ArrowRight" ? 1 : ev.key === "ArrowLeft" ? -1 : 0;
        if (d) { ev.preventDefault(); show(btns[(i + d + btns.length) % btns.length], true); }
      });
    });
    show(btns[0]);
  }

  // 3) 店内の写真に少し奥行き（スクロールでずれる）
  var pols = [].slice.call(document.querySelectorAll("[data-parallax]"));
  if (pols.length && !reduce) {
    var ticking = false;
    var move = function () {
      var vh = innerHeight;
      pols.forEach(function (p) {
        var r = p.getBoundingClientRect();
        if (r.bottom < 0 || r.top > vh) return;
        var k = parseFloat(p.dataset.parallax);
        p.style.transform = "translateY(" + ((r.top + r.height / 2 - vh / 2) * k).toFixed(1) + "px)";
      });
      ticking = false;
    };
    addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(move); } }, { passive: true });
    move();
  }

  // 4) 営業中かどうか（日本時間で計算）
  var el = document.querySelector("[data-status]");
  if (el) {
    var open = root.dataset.open, close = root.dataset.close;
    try {
      var parts = new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Tokyo", hour: "2-digit", minute: "2-digit", hour12: false })
        .formatToParts(new Date());
      var hh = +parts.find(function (p) { return p.type === "hour"; }).value % 24;
      var mm = +parts.find(function (p) { return p.type === "minute"; }).value;
      var now = hh * 60 + mm;
      var toMin = function (s) { var a = s.split(":"); return +a[0] * 60 + +a[1]; };
      var isOpen = now >= toMin(open) && now < toMin(close);
      var ja = root.lang === "ja";
      var text = isOpen
        ? el.dataset.tOpen + (ja ? "（" + close + "まで）" : " · " + el.dataset.tUntil + " " + close)
        : el.dataset.tClosed + (ja ? "（" + open + "から）" : " · " + el.dataset.tOpens + " " + open);
      el.querySelector("[data-status-text]").textContent = text;
      if (!isOpen) el.classList.add("is-closed");
      el.hidden = false;
    } catch (e) { /* 表示しないだけ */ }
  }

  // 5) 言語：選んだ言語を覚える／?lang=ja で日本語ページへ
  var KEY = "lang";
  var params = new URLSearchParams(location.search);
  var want = params.get("lang");
  var here = root.lang;
  var jaL = document.querySelector('[data-lang-link="ja"]');
  var enL = document.querySelector('[data-lang-link="en"]');
  if (want && want !== here) {
    try { localStorage.setItem(KEY, want); } catch (e) {}
    var target = want === "ja" ? jaL : enL;
    if (target) { location.replace(target.href); return; }
  }
  [jaL, enL].forEach(function (a) {
    if (!a) return;
    a.addEventListener("click", function () { try { localStorage.setItem(KEY, a.dataset.langLink); } catch (e) {} });
  });

  // 6) 英語ページをブラウザが日本語の人が開いたら、「日本語で見る」を小さく出す
  var hint = document.querySelector("[data-jp-hint]");
  if (hint) {
    var saved = null;
    try { saved = localStorage.getItem(KEY); } catch (e) {}
    var lang = (navigator.language || "").toLowerCase();
    if (!saved && lang.indexOf("ja") === 0) hint.hidden = false;
  }
})();
