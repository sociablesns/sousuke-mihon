#!/usr/bin/env python3
"""site.json から index.html（英語）と ja/index.html（日本語）を作る。v2（えんじ×クリーム）

使い方:  python3 build.py
Python の標準機能だけで動く（追加のインストールなし）。
tbc:true の項目は「まだお店に聞いていない枠」＝点線の枠で出る。
"""
import json
import re
import os
import urllib.parse
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, "site.json"), encoding="utf-8"))
S = D["shop"]
TATE = D["tate"]
LANGS = ["en", "ja"]
PATH = {"en": "", "ja": "ja/"}
ROOT = {"en": "", "ja": "../"}


def _ver(rel):
    """ファイルの中身から作る短い番号。中身が変わると番号も変わるので、スマホが古い見た目を使い続けない。"""
    import hashlib
    with open(os.path.join(HERE, rel), "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


CSS_V = _ver("assets/css/style.css")
JS_V = _ver("assets/js/main.js")


def e(s):
    return escape(str(s), quote=True)


def yen(n, lang):
    return f"{n:,}円" if lang == "ja" else f"¥{n:,}"


def maps_links():
    pid = S["place_id"]
    q = urllib.parse.quote(f'{S["name"]["ja"]} {S["branch"]["ja"]}')
    return {
        "place": f"https://www.google.com/maps/search/?api=1&query={q}&query_place_id={pid}",
        "dir": f"https://www.google.com/maps/dir/?api=1&destination={q}&destination_place_id={pid}",
        "embed": "https://maps.google.com/maps?q="
        + urllib.parse.quote(f'{S["name"]["ja"]} {S["branch"]["ja"]} {S["address"]["ja"]}')
        + "&z=17&output=embed",
        "reviews": f"https://search.google.com/local/reviews?placeid={pid}",
        "write": f"https://search.google.com/local/writereview?placeid={pid}",
    }


M = maps_links()
IG = f'https://www.instagram.com/{S["instagram"]}/'
ITEMS = {it["id"]: it for sec in D["menu"] for it in sec["items"]}

# ---------- 手描きの線画（自作のSVG。他サイトの素材は使っていない） ----------
SVG = {
    "tsubaki": '<svg class="mo mo--tsubaki" viewBox="0 0 92 92" aria-hidden="true"><path d="M46 46c-6-14 2-26 10-28 6 8 4 20-10 28z"/><path d="M46 46c8-12 22-12 28-6-4 10-16 14-28 6z"/><path d="M46 46c14 2 20 14 16 22-10 2-18-8-16-22z"/><path d="M46 46c2 14-8 22-16 20-2-10 6-18 16-20z"/><path d="M46 46c-12 6-24 0-26-8 8-6 20-4 26 8z"/><circle cx="46" cy="46" r="5"/><path d="M30 70c-6 6-10 12-12 20M22 78c-6-2-10 2-12 6"/></svg>',
    "ebi": '<svg class="mo mo--ebi" viewBox="0 0 96 64" aria-hidden="true"><path d="M18 40c4-18 22-30 44-28 14 2 24 10 26 20"/><path d="M18 40c6 10 20 14 34 12s26-8 30-18"/><path d="M30 22l4 26M42 15l2 36M54 13l0 38M66 15l-2 34M76 20l-4 26"/><path d="M18 40l-12-8 4 10-6 8 14-4"/><path d="M88 32c4-8 6-18 4-28M86 30c6-4 8-12 6-22"/><circle cx="80" cy="30" r="1.6"/></svg>',
    "kushi": '<svg class="mo mo--kushi" viewBox="0 0 96 64" aria-hidden="true"><path d="M4 56L92 8"/><rect x="20" y="34" width="16" height="14" rx="4" transform="rotate(-29 28 41)"/><rect x="40" y="23" width="16" height="14" rx="4" transform="rotate(-29 48 30)"/><rect x="60" y="12" width="16" height="14" rx="4" transform="rotate(-29 68 19)"/></svg>',
    "chochin": '<svg class="mo mo--chochin" viewBox="0 0 60 110" aria-hidden="true"><path d="M30 0v14"/><rect x="18" y="14" width="24" height="7" rx="2"/><ellipse cx="30" cy="55" rx="24" ry="34"/><path d="M8 40h44M6 52h48M6 64h48M9 76h42M14 31h32"/><rect x="18" y="88" width="24" height="7" rx="2"/><path d="M30 95v12"/></svg>',
    "fuji": '<svg class="mo mo--fuji" viewBox="0 0 84 120" aria-hidden="true"><path d="M10 0c6 20 14 30 30 34M40 34c-2 20 2 40 0 80"/><ellipse cx="40" cy="44" rx="10" ry="6"/><ellipse cx="34" cy="56" rx="9" ry="5.5"/><ellipse cx="45" cy="64" rx="8.5" ry="5"/><ellipse cx="37" cy="75" rx="7.5" ry="4.5"/><ellipse cx="43" cy="85" rx="6.5" ry="4"/><ellipse cx="39" cy="95" rx="5" ry="3.2"/><ellipse cx="41" cy="104" rx="3.5" ry="2.4"/><path d="M40 34c10-6 20-4 26 4-8 4-18 2-26-4z"/></svg>',
    "steam": '<svg class="steam" viewBox="0 0 120 70" aria-hidden="true"><path d="M40 68c-8-10 8-16 0-28s6-18 0-34"/><path d="M60 68c-8-10 8-16 0-28s6-18 0-34"/><path d="M80 68c-8-10 8-16 0-28s6-18 0-34"/></svg>',
}
def _stamp_edge(n=22, r_out=42, r_in=37.5, c=43):
    """はんこ型のギザギザ。中心(43,43)の円に沿って、外と内の点を交互に置く（手で打たないので必ず真ん中にそろう）。"""
    import math
    pts = []
    for i in range(n * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n - math.pi / 2
        pts.append(f"{c + r * math.cos(a):.2f} {c + r * math.sin(a):.2f}")
    return "M" + " L".join(pts) + "Z"


STAMP_EDGE = _stamp_edge()


def stamp(href, main, small, ext=False):
    tgt = ' target="_blank" rel="noopener"' if ext else ""
    return (f'<a class="stamp" href="{e(href)}"{tgt}><svg viewBox="0 0 86 86" aria-hidden="true">'
            f'<path d="{STAMP_EDGE}"/></svg><i class="stamp__ring"></i>'
            f'<span>{e(main)}<small>{e(small)}</small></span></a>')


def slot(t, text, inline=False, prefix=True):
    """まだ中身がない枠（点線）。"""
    tag = "span" if inline else "p"
    pre = e(t["slot_prefix"]) if prefix else ""
    return (f'<{tag} class="slot"><span class="slot__label">{e(t["slot_label"])}</span>'
            f'{pre}{e(text)}</{tag}><!-- 【要確認】 -->')


def tate(key):
    chars = "".join(f'<span style="--i:{i}">{e(c)}</span>' for i, c in enumerate(TATE[key]))
    return f'<p class="tate" aria-hidden="true" lang="ja">{chars}</p>'


def lines(text):
    """見出しの行。「\n」か「<br>」で区切った1行ずつを、なるべく途中で折れないかたまりにする。"""
    parts = re.split(r"<br>|\n", text)
    return "".join(f'<span class="ln">{p}</span>' for p in parts)


def head(key, title, lang, hid, sub=None):
    sub_html = f'<p class="sec-head__sub" lang="ja">{e(sub)}</p>' if (sub and lang == "en") else ""
    return (f'<div class="sec-head rv">{tate(key)}<div class="sec-head__txt">'
            f'<h2 class="h2" id="{hid}">{lines(title)}</h2>{sub_html}</div></div>')


def divider(kind, top, bottom):
    return f'<div class="dv dv--{kind}" style="--top:var(--{top});--bot:var(--{bottom})" aria-hidden="true"></div>'


def json_ld():
    url = D["base_url"]
    data = {
        "@context": "https://schema.org",
        "@type": "Restaurant",
        "name": S["schema_name"],
        "alternateName": f'{S["name"]["ja"]} {S["branch"]["ja"]}',
        "url": url,
        "image": [url + "assets/img/" + D["photos"]["hero"]["src"], url + "assets/img/combo.jpg"],
        "servesCuisine": S["cuisine"],
        "priceRange": S["price_range"],
        "menu": url + "#menu",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": S["address"]["street"],
            "addressLocality": S["address"]["locality"],
            "addressRegion": S["address"]["region"],
            "addressCountry": S["address"]["country"],
            "postalCode": S["address"].get("postal", ""),
        },
        "sameAs": [IG, M["place"]],
    }
    if S.get("phone"):
        data["telephone"] = S["phone"]
    h = S["hours"]
    if h.get("confirmed"):
        data["openingHoursSpecification"] = [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": h["open"], "closes": h["close"],
        }]
    return json.dumps(data, ensure_ascii=False, indent=2)


def price(it, t, lang):
    if it.get("price") is None:
        return f'<span class="price price--ask">{e(t["price_ask"])}</span><!-- 【要確認】値段 -->'
    return f'<span class="price">{e(yen(it["price"], lang))}</span>'


SHAPES = ["circle", "arch", "tilt"]


def signatures(lang, t, r):
    out = []
    for i, s in enumerate(t["sig"]):
        it = ITEMS[s["item"]]
        sub = it["ja"] if lang == "en" else it["en"]
        out.append(f'''
      <article class="sig sig--{SHAPES[i]} rv">
        <figure class="sig__photo"><img src="{r}assets/img/{e(it["img"])}" alt="{e(it[lang])}" width="750" height="1000" loading="lazy" decoding="async"></figure>
        <div class="hang" aria-hidden="true"><div><span lang="ja">{e(it["ja"])}</span><small>{it["price"]:,}円</small></div></div>
        <div class="sig__text">
          <h3 class="sig__name">{e(it[lang])}</h3>
          <p class="sig__sub" lang="{"ja" if lang == "en" else "en"}">{e(sub)}</p>
          <p class="sig__body">{e(s["body"])}</p>
          <p class="sig__price">{e(yen(it["price"], lang))}</p>
        </div>
      </article>''')
    return "".join(out)


def menu(lang, t, r):
    tabs, panels = [], []
    for k, sec in enumerate(D["menu"]):
        sel = "true" if k == 0 else "false"
        tabs.append(f'<button type="button" role="tab" id="tab-{sec["id"]}" aria-controls="m-{sec["id"]}" aria-selected="{sel}">{e(sec["name"][lang])}</button>')
        rows = []
        for it in sec["items"]:
            sub = f'<span class="item__sub" lang="ja">{e(it["ja"])}</span>' if lang == "en" else ""
            thumb = (f'<img class="item__img" src="{r}assets/img/thumb/{e(it["img"])}" alt="" width="52" height="52" loading="lazy" decoding="async">'
                     if it.get("img") else '<span class="item__img item__img--none" aria-hidden="true"></span>')
            rows.append(f'''
            <li class="item">{thumb}<span class="item__names"><span class="item__name">{e(it[lang])}</span>{sub}</span><span class="item__dots" aria-hidden="true"></span>{price(it, t, lang)}</li>''')
        kobe = ""
        if sec.get("kobe_note") and S.get("kobe_beef_certified"):
            kobe = (f'<div class="kobe"><span class="hanko" aria-hidden="true" lang="ja">神戸<br>ビーフ</span>'
                    f'<p><b>{e(t["kobe_badge"])}</b><br>{e(t["kobe_note"])}</p></div>')
        panels.append(f'''
        <section class="menu-panel" id="m-{sec["id"]}" role="tabpanel" aria-labelledby="tab-{sec["id"]}">
          <h3 class="menu-panel__title">{e(sec["name"][lang])}</h3>{kobe}
          <ul class="items">{"".join(rows)}
          </ul>
        </section>''')
    return (f'<div class="tabs" role="tablist" aria-label="{e(t["menu_title"])}" hidden>{"".join(tabs)}</div>'
            f'<div class="board">{"".join(panels)}\n      </div>')


def news(lang, t):
    rows = []
    for n in t["news"]:
        date = f'<time>{e(n["date"])}</time>' if n.get("date") else '<time aria-hidden="true">—</time>'
        body = slot(t, n["text"]) if n.get("tbc") else e(n["text"])
        rows.append(f"<li>{date}<div>{body}</div></li>")
    return "".join(rows)


def kodawari(lang, t):
    out = []
    for k in t["kodawari"]:
        body = slot(t, k["text"]) if k.get("tbc") else f'<p>{e(k["text"])}</p>'
        out.append(f'<article class="kd rv">{SVG[k["icon"]]}<h3 class="kd__title">{e(k["title"])}</h3>{body}</article>')
    return "".join(out)


def faq(lang, t):
    out = []
    for f in t["faq"]:
        a = f'<p>{e(f["a"])}</p>' if f.get("a") else ""
        s = slot(t, f["slot"]) if f.get("slot") else ""
        q_mark, a_mark = ("問", "答") if lang == "ja" else ("Q", "A")
        out.append(f'''
        <details class="qa rv"><summary><span class="qa__mark" aria-hidden="true">{q_mark}</span>{e(f["q"])}</summary>
          <div class="qa__a"><span class="qa__mark qa__mark--a" aria-hidden="true">{a_mark}</span><div>{a}{s}</div></div></details>''')
    return "".join(out)


def branches(lang, t):
    out = []
    for b in t["branches"]:
        if b.get("here"):
            body = (f'<p class="br__here">{e(t["here_label"])}</p>'
                    f'<p>{e(S["address"][lang])}</p>')
        else:
            body = slot(t, b["slot"], prefix=False) + "<!-- 【要確認】店名・住所・営業時間 -->"
        out.append(f'<article class="br rv"><div class="br__noren"><h3>{e(b["name"])}</h3></div><div class="br__body">{body}</div></article>')
    return "".join(out)


def gallery(lang, r):
    return "".join(
        f'<figure class="pol pol--{i}" data-parallax="{(i - 1) * 0.06:.2f}"><img src="{r}assets/img/{e(g["src"])}" alt="{e(g["alt"][lang])}" width="{g["w"]}" height="{g["h"]}" loading="lazy" decoding="async"></figure>'
        for i, g in enumerate(D["gallery"]))


def display_chars():
    """見出しの書体（Zen Antique）は使う文字だけ読み込む。"""
    chars = set("0123456789,.¥円·◆—-'&!?:()★ ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
    chars |= set("".join(TATE.values()))
    chars |= set("お品書き道案内名物えび串黒毛和牛神戸牛毎日問答ビーフ〜")
    for lang in LANGS:
        t = D["text"][lang]
        for k in ["headline", "sig_title", "menu_title", "about_quote", "visit_title", "ig_title", "reviews_title",
                  "news_title", "kodawari_title", "faq_title", "branches_title", "btn_menu", "btn_dir"]:
            chars |= set(t[k].replace("<br>", "").replace("\n", ""))
        for k in t["kodawari"]:
            chars |= set(k["title"])
        for b in t["branches"]:
            chars |= set(b["name"])
        for sec in D["menu"]:
            chars |= set(sec["name"][lang])
    for it in ITEMS.values():
        chars |= set(it["ja"]) | set(it["en"])
    chars |= set(S["name"]["en"] + S["name"]["ja"] + S["branch"]["en"] + S["branch"]["ja"])
    return urllib.parse.quote("".join(sorted(chars)))


def ticker(t, lang):
    words = ["えび串", "SHRIMP", "黒毛和牛", "WAGYU", "神戸牛", "KOBE BEEF", "毎日 10:00〜" if lang == "ja" else "OPEN DAILY 10:00", "そうすけ"]
    one = "".join(f'{e(w)}<em>◆</em>' for w in words)
    return f'<div class="ticker" aria-hidden="true"><div class="ticker__in">{one}{one}</div></div>'


def page(lang):
    t = D["text"][lang]
    r = ROOT[lang]
    url = D["base_url"] + PATH[lang]
    h = S["hours"]
    hero = D["photos"]["hero"]
    vp = D["visit_photo"]
    robots = '<meta name="robots" content="noindex,nofollow">' if D.get("sample") else ""
    sample_bar = (f'<div class="sample" role="note">{e(t["sample_bar"])}</div>' if D.get("sample") else "")
    lp, rp = ("（", "）") if lang == "ja" else ("(", ")")
    hours_note = "" if h.get("confirmed") else f' <span class="tbc">{lp}{e(t["hours_tbc"])}{rp}</span><!-- 【要確認】営業時間 -->'
    facts = "".join(f'<li class="rv" style="--i:{i}"><span>{e(x).replace(chr(10), "<br>")}</span></li>' for i, x in enumerate(t["facts"]))
    cur_en = 'aria-current="page"' if lang == "en" else ""
    cur_ja = 'aria-current="page"' if lang == "ja" else ""
    home = r if r else "./"
    jp_hint = (f'<a class="jp-hint" href="{r}ja/" hidden data-jp-hint lang="ja">{e(t["jp_hint"])} →</a>' if lang == "en" else "")
    tag_price = yen(ITEMS["shrimp"]["price"], "ja")
    if lang == "ja":
        st_menu, st_dir = stamp("#menu", "お品書き", "MENU"), stamp(M["dir"], "道案内", "MAP", ext=True)
    else:
        st_menu, st_dir = stamp("#menu", "Menu", "お品書き"), stamp(M["dir"], "Directions", "道案内", ext=True)
    h1 = "<br>".join(f'<span style="--i:{i}">{x}</span>' for i, x in enumerate(t["headline"].split("<br>")))
    ja = D["text"]["ja"]  # 英語ページに小さく添える日本語の見出し

    return f'''<!DOCTYPE html>
<html lang="{lang}" data-open="{h["open"]}" data-close="{h["close"]}" data-hours-confirmed="{str(h.get("confirmed", False)).lower()}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["description"])}">
{robots}
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{D["base_url"]}">
<link rel="alternate" hreflang="ja" href="{D["base_url"]}ja/">
<link rel="alternate" hreflang="x-default" href="{D["base_url"]}">
<meta name="theme-color" content="#7a1c18">
<meta property="og:type" content="restaurant">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["description"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{D["base_url"]}assets/img/{D["photos"]["og"]}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{"en_US" if lang == "en" else "ja_JP"}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{r}favicon.png" sizes="64x64">
<link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="preload" as="image" href="{r}assets/img/{hero["src"]}" fetchpriority="high">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Antique&text={display_chars()}&display=swap">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Zen+Kaku+Gothic+New:wght@500;700&display=swap">
<link rel="stylesheet" href="{r}assets/css/style.css?v={CSS_V}">
<script>(function(d){{d.className+=" js";try{{if(!sessionStorage.getItem("seen")&&!matchMedia("(prefers-reduced-motion: reduce)").matches){{d.className+=" intro";sessionStorage.setItem("seen","1")}}}}catch(e){{}}}})(document.documentElement)</script>
<script type="application/ld+json">
{json_ld()}
</script>
</head>
<body>
<div class="paper" aria-hidden="true"></div>
<div class="loader" data-loader aria-hidden="true"><div class="loader__half"></div><div class="loader__half"></div>
  <p class="loader__name" lang="ja"><span>そ</span><span>う</span><span>す</span><span>け</span></p></div>
{sample_bar}
<header class="top">
  <a class="brand" href="{home}"><span lang="ja">{e(S["name"]["ja"])}</span><small>{e(S["name"]["en"].upper())} · {e(S["branch"]["en"].upper())}</small></a>
  <nav class="lang" aria-label="Language">
    <a href="{home}" lang="en" {cur_en} data-lang-link="en">EN</a>
    <a href="{r}ja/" lang="ja" {cur_ja} data-lang-link="ja">日本語</a>
  </nav>
</header>
{jp_hint}

<main>
  <section class="hero" aria-labelledby="hero-title">
    <div class="hero__art">
      <div class="arch">
        {SVG["steam"]}
        <div class="arch__frame"></div>
        <div class="arch__img"><img src="{r}assets/img/{hero["src"]}" alt="{e(ITEMS["shrimp"][lang])} — {e(S["name"][lang])}" width="{hero["w"]}" height="{hero["h"]}" fetchpriority="high" decoding="async"></div>
        <p class="tag" lang="ja" aria-hidden="true"><span>名物えび串</span><b>{e(tag_price)}</b></p>
      </div>
      {SVG["tsubaki"]}
    </div>
    <div class="hero__copy">
      <p class="eyebrow">{e(t["eyebrow"])}</p>
      <h1 class="hero__title" id="hero-title">{h1}</h1>
      <p class="hero__lead">{e(t["lead"])}</p>
      <p class="status" data-status hidden
         data-t-open="{e(t["open_now"])}" data-t-closed="{e(t["closed_now"])}"
         data-t-until="{e(t["until"])}" data-t-opens="{e(t["opens_at"])}"><i></i><span data-status-text></span>{hours_note}</p>
      <div class="stamps">{st_menu}{st_dir}</div>
    </div>
  </section>
  {ticker(t, lang)}

  <section class="sec sec--cream news" aria-labelledby="news-title">
    <div class="wrap">
      <div class="board-news rv">
        <h2 class="news__title" id="news-title"><span lang="ja">お知らせ</span>{"" if lang == "ja" else "<small>" + e(t["news_title"]) + "</small>"}</h2>
        <ul class="news__list">{news(lang, t)}</ul>
      </div>
    </div>
  </section>

  <section class="sec sec--cream sigs" aria-labelledby="sig-title">
    <div class="wrap">
      {head("sig", e(t["sig_title"]), lang, "sig-title", ja["sig_title"])}
      {SVG["ebi"]}
      <div class="sigs__list">{signatures(lang, t, r)}
      </div>
    </div>
  </section>

  {divider("tear", "cream", "washi")}
  <section class="sec sec--washi menu" id="menu" aria-labelledby="menu-title">
    <div class="wrap">
      {head("menu", e(t["menu_title"]), lang, "menu-title", ja["menu_title"])}
      <p class="note">{e(t["menu_note"])}</p><!-- 【要確認】値段は店内掲示（2026年11月の撮影）から。税込かどうかも確認 -->
      {menu(lang, t, r)}
    </div>
  </section>

  {divider("wave", "washi", "enji")}
  <section class="sec sec--enji kodawari" aria-labelledby="kd-title">
    <div class="wrap">
      {head("kodawari", e(t["kodawari_title"]), lang, "kd-title", ja["kodawari_title"])}
      <p class="lead rv">{e(t["kodawari_lead"])}</p>
      <div class="kd__grid">{kodawari(lang, t)}
        <figure class="grill rv">{SVG["kushi"]}{slot(t, t["grill_slot"])}</figure>
      </div>
    </div>
  </section>

  {divider("noren", "enji", "cream")}
  <section class="sec sec--cream about" aria-labelledby="about-title">
    <div class="wrap about__grid">
      <div class="about__text">
        {head("about", t["about_quote"], lang, "about-title", ja["about_quote"].replace("<br>", ""))}
        <p class="rv">{e(t["about_body"])}</p>
        <ul class="facts">{facts}</ul>
      </div>
      <div class="about__photos">{gallery(lang, r)}</div>
    </div>
  </section>

  {divider("wave", "cream", "enji")}
  <section class="sec sec--enji visit" id="visit" aria-labelledby="visit-title">
    <div class="wrap">
      <div class="visit__head">{head("visit", e(t["visit_title"]), lang, "visit-title", ja["visit_title"])}{SVG["chochin"]}</div>
      <div class="visit__grid">
        <div class="ticket rv">
          <ul class="route">
            <li><b>{e(t["visit_walk"])}</b></li><!-- 【要確認】徒歩7分 -->
            <li>{e(t["visit_stop"])}</li>
          </ul>
          <dl class="dl">
            <div><dt>{e(t["visit_hours_label"])}</dt><dd>{e(t["visit_hours"])}{hours_note}</dd></div>
            <div><dt>{e(t["budget_label"])}</dt><dd>{e(t["budget"])}</dd></div>
            <div><dt>{e(t["pay_label"])}</dt><dd>{slot(t, t["pay_slot"], inline=True, prefix=False)}</dd></div>
            <div><dt>{e(t["visit_address_label"])}</dt><dd><a href="{e(M["place"])}" target="_blank" rel="noopener">{e(S["address"][lang])}</a></dd></div>
          </dl>
          <div class="btns">
            <a class="kifuda" href="{e(M["dir"])}" target="_blank" rel="noopener">{e(t["btn_dir"])}</a>
            <a class="kifuda kifuda--wood" href="{e(M["place"])}" target="_blank" rel="noopener">{e(t["btn_maps"])}</a>
          </div>
        </div>
        <div class="visit__map rv">
          <iframe src="{e(M["embed"])}" title="Google Maps — {e(S["schema_name"])}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
          <img src="{r}assets/img/{e(vp["src"])}" alt="{e(vp["alt"][lang])}" width="{vp["w"]}" height="{vp["h"]}" loading="lazy" decoding="async">
        </div>
      </div>
    </div>
  </section>

  {divider("tear", "enji", "washi")}
  <section class="sec sec--washi faq" aria-labelledby="faq-title">
    <div class="wrap wrap--narrow">
      {head("faq", e(t["faq_title"]), lang, "faq-title", ja["faq_title"])}
      <div class="qa__list">{faq(lang, t)}
      </div>
    </div>
  </section>

  <section class="sec sec--cream branches" aria-labelledby="br-title">
    <div class="wrap">
      {head("branches", e(t["branches_title"]), lang, "br-title", ja["branches_title"])}
      <p class="lead rv">{e(t["branches_lead"])}</p><!-- 【要確認】ほかの店を案内してよいか -->
      <div class="br__list">{branches(lang, t)}</div>
    </div>
  </section>

  {divider("noren-up", "cream", "enji")}
  <section class="sec sec--enji social" aria-labelledby="social-title">
    <div class="wrap social__grid">
      <div class="rating rv">
        {tate("social")}
        <div>
          <h2 class="rating__n" id="social-title">★ {e(S["rating"]["value"])}<small>{e(t["reviews_title"])}</small></h2>
          <p>{e(t["reviews_body"])}</p>
          <div class="btns">
            <a class="kifuda kifuda--cream" href="{e(M["reviews"])}" target="_blank" rel="noopener">{e(t["btn_reviews"])}</a>
            <a class="kifuda kifuda--line" href="{e(M["write"])}" target="_blank" rel="noopener">{e(t["btn_write"])}</a>
          </div>
        </div>
      </div>
      <div class="ig rv">
        {SVG["fuji"]}
        <p class="ig__title">{lines(e(t["ig_title"]))}</p>
        <p class="ig__handle">@{e(S["instagram"])}</p>
        <a class="kifuda kifuda--cream" href="{IG}" target="_blank" rel="noopener">{e(t["btn_ig"])}</a>
      </div>
    </div>
  </section>
</main>

<footer class="foot">
  <p class="foot__name"><span lang="ja">{e(S["name"]["ja"])} {e(S["branch"]["ja"])}</span><small>{e(S["name"]["en"].upper())} · {e(S["branch"]["en"])}</small></p>
  <p>{e(S["address"][lang])}<br>{e(t["visit_hours"])}</p>
  <p><a href="{IG}" target="_blank" rel="noopener">Instagram @{e(S["instagram"])}</a></p>
  <p class="foot__made">{e(t["footer_made"])} <a href="https://www.instagram.com/{D["made_by"]["instagram"]}/" target="_blank" rel="noopener">{e(D["made_by"]["name"])}</a>{"（見本）" if D.get("sample") and lang == "ja" else (" (sample)" if D.get("sample") else "")}</p>
</footer>

<nav class="bar" aria-label="Quick links">
  <a href="#menu">{e(t["bar_menu"])}</a>
  <a href="{e(M["dir"])}" target="_blank" rel="noopener">{e(t["bar_map"])}</a>
  <a href="{IG}" target="_blank" rel="noopener">{e(t["bar_ig"])}</a>
</nav>
<script src="{r}assets/js/main.js?v={JS_V}" defer></script>
</body>
</html>
'''


def main():
    for lang in LANGS:
        out = os.path.join(HERE, PATH[lang], "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            f.write(page(lang))
        print("wrote", os.path.relpath(out, HERE))


if __name__ == "__main__":
    main()
