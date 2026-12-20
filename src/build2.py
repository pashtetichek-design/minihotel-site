"""Build the static minihotel.com.ua site (v3: dark, strict design).

Usage: python build2.py SRC_HTML_DIR IMG_DIR OUT_DIR NEWS_JSON FONTS_DIR PHP_DIR
IMG_DIR holds the converted <name>.webp photos; thumbnails are made here.
"""
import html, json, os, re, shutil, sys
from html.parser import HTMLParser
from PIL import Image

SRC, IMG_SRC, OUT, NEWS_JSON, FONTS, PHP, JS, RAZD, LAPKI = sys.argv[1:10]
BASE = "https://minihotel.com.ua"
PHONE = "+380975741760"
PHONE_H = "+38 097 574 17 60"
PHONE_SHOP = "+380975741760"
PHONE_SHOP_H = "+38 097 574 17 60"
BOT = "https://t.me/MinihotelForPets_bot"
JAR = "https://send.monobank.ua/jar/8sPqTbUmbw"
INSTA = "https://www.instagram.com/mini.hotel_for_pets/"
FB = "https://www.facebook.com/profile.php?id=100090109066918"
VIBER = "viber://chat?number=%2B380975741760"
IMAGES = set()

def img(url):
    url = url.split("?")[0]
    orig = re.sub(r"-\d+x\d+(?=\.(jpe?g|png|webp)$)", "", url, flags=re.I)
    if orig.startswith("/"): orig = BASE + orig
    IMAGES.add(orig)
    return "/img/" + re.sub(r"\.(jpe?g|png|webp)$", ".webp", orig.rsplit("/", 1)[-1], flags=re.I)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "helpers.py"), encoding="utf-8").read())
JUNK = ("185982", "5968804", "inst-1", "png-clipart-instagram-instagram-1", "vigul")
_article_body = article_body
def article_body(path):
    h = _article_body(path)
    h = re.sub(r"(вул\.?|вулиця)\s*Хрещатик,?\s*\d+\s*,?\s*", "", h)
    h = re.sub(r"\+?3?8?\s?\(?0?50\)?[\s-]?214[\s-]?63[\s-]?37", "+38 097 574 17 60", h)
    h = re.sub(r'<img src="/img/(?:%s)\.webp"[^>]*>' % "|".join(re.escape(j) for j in JUNK), "", h)
    h = h.split("<h3>Сторінки</h3>")[0].strip()   # old WP sidebar/footer leaked into the Artur page
    return re.sub(r"<(p|li)>\s*</\1>", "", h)

P = "photo_2025-02-15_"
HERO = [P+"18-44-32", P+"19-01-50", P+"18-47-39", P+"18-57-08", P+"19-12-09", P+"18-55-50", P+"19-03-31",
        P+"19-27-00-1", "photo_2025-02-22_19-54-36", P+"19-00-52", P+"19-04-32", P+"18-45-45",
        "photo_2025-02-22_19-54-37", P+"19-38-54", "photo_2025-01-08_21-03-22", P+"19-09-42",
        "photo_2025-02-17_16-24-35", "photo_2025-02-26_09-05-49-2"]
NEWS_IMG = {"zoryanyj-orakul-goroskop-dlya-hvostykiv": P+"19-03-31", "speka-i-ulyublenci-7-pravyl-na-lito": P+"18-47-39",
            "mizhnarodnyj-den-kotiv-8-serpnya": P+"19-32-20", "novorichni-svyata-bez-stresu-dlya-hvostyka": "photo_2025-02-17_16-24-35",
            "z-rizdvom-hvostyky": "photo_2025-02-17_16-23-11"}
SKIP_GALLERY = {"photo_2025-02-15_19-25-37-1", "photo_2025-02-15_19-32-20-1"}  # duplicates

def thumb(name, w=560):
    """Small copy for grids and the hero mosaic."""
    src = os.path.join(IMG_SRC, name + ".webp")
    dst = os.path.join(OUT, "img", "s", name + ".webp")
    if not os.path.exists(dst):
        im = Image.open(src).convert("RGB"); im.thumbnail((w, w * 2))
        im.save(dst, "WEBP", quality=72, method=4)
    return f"/img/s/{name}.webp"

ICON = {  # simple line icons, 24px grid
 "shield": '<path d="M12 3l7 3v6c0 4.5-3 7.5-7 9-4-1.5-7-4.5-7-9V6z"/>',
 "home": '<path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-6h4v6"/>',
 "paw": '<circle cx="7" cy="9" r="1.8"/><circle cx="12" cy="6.5" r="1.8"/><circle cx="17" cy="9" r="1.8"/><path d="M8 17c0-2.5 2-5 4-5s4 2.5 4 5c0 1.7-1.6 2.3-4 2.3S8 18.7 8 17z"/>',
 "heart": '<path d="M12 20s-7-4.4-7-10a4 4 0 017-2.6A4 4 0 0119 10c0 5.6-7 10-7 10z"/>',
 "sliders": '<path d="M5 6h14M5 12h14M5 18h14"/><circle cx="9" cy="6" r="2"/><circle cx="15" cy="12" r="2"/><circle cx="8" cy="18" r="2"/>',
 "phone": '<path d="M6 3h3l2 5-2.5 1.5a11 11 0 006 6L16 13l5 2v3a2 2 0 01-2 2A16 16 0 014 5a2 2 0 012-2z"/>',
 "pin": '<path d="M12 21s-6-5.5-6-11a6 6 0 0112 0c0 5.5-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/>',
 "chat": '<path d="M4 5h16v11H9l-5 4z"/>',
 "camera": '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
 "car": '<path d="M4 16v-4l2-5h12l2 5v4z"/><path d="M4 12h16"/><circle cx="8" cy="17" r="1.8"/><circle cx="16" cy="17" r="1.8"/>',
 "dog": '<path d="M5 9l2-4 3 3h4l3-3 2 4v5a7 7 0 01-14 0z"/><circle cx="9.5" cy="12" r=".8"/><circle cx="14.5" cy="12" r=".8"/><path d="M11 15.5h2l-1 1z"/>',
}
def icon(n): return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{ICON[n]}</svg>'

NAV = [("/#poslugy", "Послуги"), ("/#komanda", "Команда"), ("/kinology/", "Кінологи"),
       ("/nashi-ulublenci/", "Гості"), ("/new/", "Новини"), ("/bot/", "Гороскоп"), ("/#kontakty", "Контакти")]

def page(path, title, desc, body, og_image="/img/logoic.webp", schema=None, current=None):
    canon = BASE + path
    lp = "/" if path == "/404/" else path
    alt = (f'<link rel="alternate" hreflang="uk" href="{BASE}{lp}"><link rel="alternate" hreflang="ru" href="{BASE}/ru{lp}">'
           f'<link rel="alternate" hreflang="x-default" href="{BASE}{lp}">')
    redir = "" if path == "/404/" else '<script data-langredir>try{if(localStorage.getItem("lang")==="ru"&&location.pathname.indexOf("/ru/")!==0)location.replace("/ru"+location.pathname+location.search+location.hash)}catch(e){}</script>'
    langsw = f'<div class="lang"><a href="{lp}" data-lang="uk" lang="uk" aria-current="true">УК</a><a href="/ru{lp}" data-lang="ru" lang="ru" hreflang="ru">РУ</a></div>'
    _parts = body.split('<div class="divider"')
    body = _parts[0] + "".join(('<div class="divider alt"' if i % 2 else '<div class="divider"') + part for i, part in enumerate(_parts[1:]))
    nav = "".join(f'<a href="{h}"{" aria-current=page" if h == current else ""}>{t}</a>' for h, t in NAV)
    ld = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>' if schema else ""
    doc = f"""<!DOCTYPE html>
<html lang="uk"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
{alt}
{redir}
<meta name="theme-color" content="#14181d">
<meta property="og:type" content="website"><meta property="og:locale" content="uk_UA">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{BASE}{og_image}">
<link rel="icon" href="/img/logoic.webp">
<link rel="preload" href="/fonts/mr-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/cg-cyrillic.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css?v={ASSET_V}">
<script>document.documentElement.classList.add("js");setTimeout(function(){{if(!window.__fx)document.documentElement.classList.remove("js")}},3500)</script>
{ld}
<script async src="https://www.googletagmanager.com/gtag/js?id=GT-5DH4K2QQ"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','GT-5DH4K2QQ');</script>
</head><body>
<header class="top"><div class="wrap bar">
<a class="brand" href="/"><img src="/img/logoic.webp" alt="" width="40" height="40"><span>Міні Отель для тварин</span></a>
<input type="checkbox" id="menu" hidden><label for="menu" class="burger" aria-label="Меню"><span></span></label>
<nav class="nav">{nav}</nav>
{langsw}
<a class="hcall" href="tel:{PHONE}">{PHONE_H}</a>
</div></header>
<main>{body}</main>
<footer class="foot"><div class="cat-box" aria-hidden="true"><svg class="cat-peek" viewBox="0 0 110 72">
<path class="ctail" d="M94 72C104 54 108 40 98 26" stroke="#3f4757" stroke-width="7" fill="none" stroke-linecap="round"/>
<path d="M22 34L27 6L44 24Z" fill="#3f4757"/><path d="M66 24L83 6L88 34Z" fill="#3f4757"/>
<path d="M27 26L29 13L37 23Z" fill="#f4a0a0"/><path d="M73 23L81 13L83 26Z" fill="#f4a0a0"/>
<ellipse cx="55" cy="46" rx="33" ry="25" fill="#3f4757"/>
<g class="eye"><ellipse cx="43" cy="43" rx="5.5" ry="6.5" fill="#f4b860"/><ellipse cx="43" cy="43" rx="1.6" ry="5" fill="#1b1b1b"/></g>
<g class="eye"><ellipse cx="67" cy="43" rx="5.5" ry="6.5" fill="#f4b860"/><ellipse cx="67" cy="43" rx="1.6" ry="5" fill="#1b1b1b"/></g>
<path d="M52 53h6l-3 3z" fill="#f4a0a0"/>
<path d="M30 54l14 1M30 59l14-2M80 54l-14 1M80 59l-14-2" stroke="#9aa3b2" stroke-width="1" stroke-linecap="round"/>
<ellipse cx="36" cy="70" rx="10" ry="6" fill="#4b5465"/><ellipse cx="74" cy="70" rx="10" ry="6" fill="#4b5465"/>
</svg></div><div class="wrap fgrid">
<div><a class="brand" href="/"><img src="/img/logoic.webp" alt="" width="40" height="40"><span>Міні Отель для тварин</span></a>
<p>Перетримка собак і котів, вигул, зоотаксі та кінолог у Черкасах.</p></div>
<div><h3>Контакти</h3><p><a href="tel:{PHONE}">{PHONE_H}</a><br>Готель і зоомагазин<br>Черкаси</p></div>
<div><h3>Ми в мережі</h3><p><a href="{VIBER}">Viber</a><br><a href="{INSTA}" target="_blank" rel="noopener">Instagram</a><br><a href="{FB}" target="_blank" rel="noopener">Facebook</a></p></div>
<div><h3>Для гостей</h3><p><a href="#book" data-book>Попереднє бронювання</a><br><a href="/bot/">Гороскоп для улюбленця</a><br><a href="/dopomoga/">Допомогти тваринам</a></p></div>
</div><div class="wrap copy"><span>© 2016–2026 Міні Отель для тварин</span><div class="counter">{COUNTER}</div></div></footer>
<dialog id="book" aria-labelledby="bookt"><form id="bookf" novalidate>
<button class="x" type="button" aria-label="Закрити">×</button>
<h2 id="bookt">Попереднє бронювання</h2><p class="muted">Залиште телефон, і ми передзвонимо, щоб узгодити деталі.</p>
<label>Ваше ім'я<input name="name" required maxlength="80" autocomplete="name"></label>
<label>Телефон<input name="phone" required type="tel" maxlength="20" placeholder="+380" autocomplete="tel"></label>
<label>Послуга<select name="service"><option>Перетримка</option><option>Вигул</option><option>Зоотаксі</option><option>Кінолог</option></select></label>
<label>Улюбленець<input name="pet" maxlength="120" placeholder="Порода, вік, кличка"></label>
<div class="two"><label>Заїзд<input name="date_from" type="date"></label><label>Виїзд<input name="date_to" type="date"></label></div>
<label>Коментар<textarea name="message" rows="2" maxlength="1000"></textarea></label>
<input name="website" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<button class="btn" type="submit">Надіслати заявку</button>
<p class="fmsg" role="status"></p></form></dialog>
<div class="progress" aria-hidden="true"></div>
<div id="dog" aria-hidden="true" title="Гав!"><div class="bark" hidden></div><div class="dog-j"><svg class="dog-svg" viewBox="0 0 124 84">
<g id="d-bl" class="leg"><rect x="27" y="42" width="9" height="32" rx="4.5" fill="#c4813f"/><ellipse cx="32" cy="74" rx="6.5" ry="3.6" fill="#c4813f"/></g>
<g id="d-fr" class="leg"><rect x="76" y="42" width="9" height="32" rx="4.5" fill="#c4813f"/><ellipse cx="81" cy="74" rx="6.5" ry="3.6" fill="#c4813f"/></g>
<g id="d-body">
<g id="d-tail"><path d="M25 36C13 31 8 20 13 9" stroke="#eaa55a" stroke-width="7" fill="none" stroke-linecap="round"/></g>
<ellipse cx="55" cy="40" rx="34" ry="15.5" fill="#f2b56b"/>
<ellipse cx="74" cy="45" rx="13" ry="9" fill="#f8cf98"/>
<circle cx="94" cy="25" r="14.5" fill="#f2b56b"/>
<ellipse cx="106" cy="31" rx="11" ry="7.5" fill="#f8cf98"/>
<circle cx="116" cy="28.5" r="3.4" fill="#2b2420"/>
<circle cx="97" cy="21" r="2.4" fill="#2b2420"/><circle cx="97.8" cy="20.2" r=".8" fill="#fff"/>
<path d="M104 36q4 6 9 1" stroke="#2b2420" stroke-width="1.6" fill="none" stroke-linecap="round"/>
<path d="M107 38q1.5 6 5 1.5z" fill="#ff8a8a"/>
<rect x="80" y="33" width="7" height="17" rx="3" fill="#6fd0c3" transform="rotate(-20 83 41)"/><circle cx="84" cy="50" r="2.6" fill="#ffd08c"/>
<g id="d-ear"><path d="M88 12C80 13 77 28 83 36C90 32 92 21 88 12Z" fill="#c4813f"/></g>
</g>
<g id="d-br" class="leg"><rect x="33" y="42" width="10" height="32" rx="5" fill="#f2b56b"/><ellipse cx="39" cy="74" rx="7" ry="3.8" fill="#f2b56b"/></g>
<g id="d-fl" class="leg"><rect x="82" y="42" width="10" height="32" rx="5" fill="#f2b56b"/><ellipse cx="88" cy="74" rx="7" ry="3.8" fill="#f2b56b"/></g>
</svg></div></div>
<a class="fab" href="tel:{PHONE}" aria-label="Подзвонити">{icon("phone")}</a>
<script src="/js/site.js?v={ASSET_V}" defer></script>
</body></html>"""
    d = os.path.join(OUT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(doc)

import hashlib as _h
# cache-busting: browsers/Cloudflare keep style.css and site.js for days, so changing them must change the URL
ASSET_V = _h.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.css"), "rb").read() + open(JS, "rb").read()).hexdigest()[:8]

COUNTER = """<!-- MyCounter v.2.0 -->
<script type="text/javascript"><!--
my_id = 176803;
my_width = 88;
my_height = 31;
my_alt = "MyCounter - счётчик и статистика";
//--></script>
<script type="text/javascript"
  src="https://get.mycounter.ua/counter2.0.js">
</script><noscript>
<a target="_blank" href="https://mycounter.ua/"><img
src="https://get.mycounter.ua/counter.php?id=176803"
title="MyCounter - счётчик и статистика"
alt="MyCounter - счётчик и статистика"
width="88" height="31" border="0" /></a></noscript>
<!--/ MyCounter -->"""

FEATURES = [
 ("Гороскоп на сьогодні", "Зранку ми дізнаємось, чи сьогодні день гризти капці, чи краще поспати на підвіконні."),
 ("На завтра і на тиждень", "Для тих із нас, хто любить усе планувати. Особливо смаколики."),
 ("Сонник улюбленця", "Людина розповідає, як ми сопіли і смикали лапами, а Оракул пояснює, що нам снилося: білки, сосиски чи пилосос."),
 ("Історія снів", "Оракул пам'ятає всі наші сни, їх можна перечитати або подивитися тиждень снів."),
 ("Гороскоп щовечора", "Після підписки гороскоп на завтра сам приходить у Telegram о 19:00."),
 ("Вітання з днем народження", "У наше свято Оракул вітає нас зранку. Тож хай людина вкаже дату народження."),
 ("Поділитися з друзями", "Гороскоп можна надіслати друзям, щоб їхні хвостики теж знали, що обіцяють зірки."),
 ("Пригостити хвостика", "Під кожним гороскопом є кнопка, щоб нагодувати тих із нас, хто ще шукає дім."),
]

import random as _r
_r.seed(7)
STARS = "".join(f'<i style="left:{_r.uniform(2,98):.1f}%;top:{_r.uniform(4,96):.1f}%;transform:scale({_r.uniform(.5,1.3):.2f})"></i>' for _ in range(46))
DIV = '<div class="divider" aria-hidden="true"><img src="/img/razd.webp" alt="" width="400" height="60" loading="lazy"></div>'

def bot_section(full=False, tag="site_home"):
    items = FEATURES if full else FEATURES[:4]
    feats = "".join(f'<li><h3>{t}</h3><p>{d}</p></li>' for t, d in items)
    head = "h1" if full else "h2"
    more = "" if full else '<a class="link" href="/bot/">Усе, що вміє Оракул</a>'
    return f"""<section class="oracle{' page-top' if full else ''}"><div class="sky" aria-hidden="true">{STARS}</div><div class="o-moon" aria-hidden="true"></div><div class="wrap">
<div class="o-head rv"><{head}>Зоряний Оракул</{head}>
<p class="lead">Гав, мяу і привіт! Це пишемо ми, хвостики. Ми попросили зірки складати нам гороскопи, і вони погодились. Тепер у Telegram живе наш Оракул.</p></div>
<ul class="o-list rv" data-stagger>{feats}</ul>
<div class="o-cta rv"><a class="btn" href="{BOT}?start={tag}" target="_blank" rel="noopener">Відкрити Оракула в Telegram</a>{more}</div>
<p class="o-note">Безкоштовно. Зірки пишуть для котів, собак, папуг, рибок, хом'ячків, черепах і навіть тарганів. Гороскоп створений для гарного настрою, а з питаннями здоров'я звертайтеся до ветеринара.</p>
</div></section>"""

def help_section(full=False):
    extra = '<p>Кожна гривня з банки йде на корм, ліки та лежанки для тварин. Про те, кому вже допомогли, розповідаємо в Instagram і в Telegram-боті.</p>' if full else ""
    head = "h1" if full else "h2"
    return f"""<section class="help{' page-top' if full else ''}"><div class="wrap help-grid">
<div class="rv"><{head}>Допомогти тваринам, які шукають дім</{head}>
<p class="lead">Збираємо на корм, ліки та теплі лежанки для хвостиків, яким зараз потрібна допомога.</p>{extra}
<a class="btn" href="{JAR}" target="_blank" rel="noopener">Підтримати через monobank</a></div>
<ul class="tiers rv" data-stagger><li><b>100 грн</b><span>смачна вечеря для хвостика</span></li>
<li><b>200 грн</b><span>вітаміни або обробка від паразитів</span></li>
<li><b>500 грн</b><span>тепла лежанка на зиму</span></li></ul>
</div></section>"""

def build():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "img", "s"))
    for f in os.listdir(IMG_SRC):
        if f.endswith(".webp"): shutil.copy(os.path.join(IMG_SRC, f), os.path.join(OUT, "img", f))
    shutil.copytree(FONTS, os.path.join(OUT, "fonts"), ignore=shutil.ignore_patterns("g.css", "fonts.css"))
    css = open(os.path.join(FONTS, "fonts.css")).read() + "\n" + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "style.css")).read()
    open(os.path.join(OUT, "style.css"), "w").write(css)
    os.makedirs(os.path.join(OUT, "js")); shutil.copy(JS, os.path.join(OUT, "js", "site.js"))
    shutil.copy(RAZD, os.path.join(OUT, "img", "razd.webp"))
    shutil.copy(LAPKI, os.path.join(OUT, "img", "lapki.webp"))
    for fn in ("send.php", "config.example.php", ".htaccess"):
        shutil.copy(os.path.join(PHP, fn), os.path.join(OUT, fn))

    gal_src = open(os.path.join(SRC, "nashi-ulublenci.html"), encoding="utf-8").read()
    gal = sorted({re.sub(r"-\d+x\d+(?=\.jpe?g)", "", u).rsplit("/", 1)[-1].rsplit(".", 1)[0]
                  for u in re.findall(r"https://minihotel\.com\.ua/wp-content/uploads/[^'\" ]*?photo_[^'\" ]*?\.jpe?g", gal_src)})
    gal = [g for g in gal if g not in SKIP_GALLERY and os.path.exists(os.path.join(IMG_SRC, g + ".webp"))]

    news = json.load(open(NEWS_JSON, encoding="utf-8"))
    old = [("peretrimka", "16.02.2025"), ("evropeysiy-den-kotiv", "17.02.2025"),
           ("yak-minimizuvaty-stres-ulyublenczya-koly-zalyshayete-jogo-v-goteli-dlya-tvaryn", "19.02.2025"),
           ("poslugy-yaki-vy-mozhete-otrymaty-u-mini-hotel-for-pets", "22.02.2025"),
           ("vygul-turbota-pro-komfort-ta-zdorovya-vashogo-ulyublenczya", "26.02.2025"),
           ("vsesvitnij-den-kishok-svyato-puhnastyh-ulyublencziv", "01.03.2025")]
    posts = []
    for slug, date in old:
        f = os.path.join(SRC, slug + ".html"); s = open(f, encoding="utf-8").read()
        t = html.unescape(re.search(r"<title>(.*?)</title>", s, re.S).group(1)).split(" - Міні Отель")[0].strip()
        im = img(meta(f, "og:image")).rsplit("/", 1)[-1][:-5]
        posts.append({"slug": slug, "date": date, "title": t, "desc": meta(f, "description"), "img": im, "body": article_body(f)})
    EMO = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]\uFE0F?\\s?")
    for n in news:
        n = dict(n, title=EMO.sub("", n["title"]).strip(), body=EMO.sub("", n["body"]))
        posts.append({"slug": n["slug"], "date": n["date"], "title": n["title"], "desc": n["desc"], "img": n.get("img") or NEWS_IMG[n["slug"]], "body": n["body"]})
    posts.sort(key=lambda p: p["date"].split(".")[::-1], reverse=True)
    for p in posts:
        p["thumb"] = thumb(p["img"]) if os.path.exists(os.path.join(IMG_SRC, p["img"] + ".webp")) else thumb("pere3")

    biz = {"@context": "https://schema.org", "@type": "LocalBusiness", "name": "Міні Отель для тварин", "url": BASE + "/",
           "telephone": PHONE, "image": BASE + "/img/logoic.webp",
           "address": {"@type": "PostalAddress", "addressLocality": "Черкаси", "addressCountry": "UA"},
           "sameAs": [INSTA, FB]}

    # hero mosaic: three columns, each list doubled for a seamless loop
    cols = [HERO[0::3], HERO[1::3], HERO[2::3]]
    mosaic = "".join('<div class="col">' + "".join(f'<img src="{thumb(n)}" alt="" {"" if i < 2 and c == 0 else "loading=lazy"}>' for i, n in enumerate(col + col)) + "</div>"
                     for c, col in enumerate(cols))

    def svc(id_, name, photo, lead, groups, extra=""):
        gl = "".join(f'<div><h4>{h}</h4><ul>{"".join(f"<li>{x}</li>" for x in items)}</ul></div>' for h, items in groups)
        return f"""<article class="svc rv" id="{id_}"><div class="svc-img"><img src="{thumb(photo, 900)}" alt="{name}" loading="lazy"></div>
<div class="svc-body"><h3>{name}</h3><p class="lead">{lead}</p>{extra}<div class="svc-cols">{gl}</div>
<a class="btn ghost" href="#book">Забронювати</a></div></article>"""

    prices = """<table class="price"><caption>Вартість перетримки за добу</caption>
<tr><th scope="row">Собаки великих порід</th><td>900 грн</td></tr><tr><th scope="row">Собаки середніх порід</th><td>800 грн</td></tr>
<tr><th scope="row">Собаки малих порід</th><td>700 грн</td></tr><tr><th scope="row">Коти</th><td>600 грн</td></tr></table>
<p class="small">Готель може відмовити в наданні послуг, завчасно повідомивши про своє рішення.</p>"""

    services = (
      svc("peretrimka", "Перетримка", "pere3", "Тимчасовий дім для собак і котів усіх розмірів і порід, поки ви у від'їзді або зайняті справами.",
          [("Проживання", ["Індивідуальне або спільне", "Кімнати з ліжечками, мисками та іграшками"]),
           ("Годування", ["Регулярно, за раціоном тварини", "Можна привезти свій корм"]),
           ("Прогулянки", ["Щоденно, на території готелю або у відведених місцях", "Активності для підтримки форми"]),
           ("Здоров'я і звіти", ["Контроль стану, ліки за потреби", "Фото й відео, відеозв'язок з улюбленцем"])], prices)
      + svc("vigul", "Вигул", P+"18-59-14", "Прогулянки по 30, 45 або 90 хвилин, наодинці або в компанії.",
          [("Формат", ["Індивідуальний, для тих, хто не любить компанію", "Груповий, для товариських собак", "Ігри та тренування за бажанням"]),
           ("Безпека", ["Лише на повідку або в безпечній зоні", "Індивідуальна амуніція", "Перевірені місця для прогулянок"]),
           ("Вимоги", ["Собака здорова, з усіма щепленнями", "Агресивні собаки гуляють індивідуально і в наморднику"]),
           ("Звіти", ["Фото та відео з прогулянки"])])
      + svc("zootaxi", "Зоотаксі", "zoot11", "Перевезення від дверей до дверей, у тому числі до ветеринара.",
          [("Транспорт", ["Авто пристосоване для тварин", "Контроль температури в салоні", "Обробка салону після кожної поїздки"]),
           ("Водій", ["Вміє заспокоїти тварину", "Враховує поведінку і стан здоров'я"]),
           ("Маршрут", ["Узгоджений заздалегідь", "Без запізнень"]),
           ("Додатково", ["Супровід і очікування у ветеринара", "Можна їхати разом з власником", "Хворих тварин веземо за домовленістю"])])
      + svc("kinolog", "Послуги кінолога", "kinol", "Допомагаємо собакам будь-якого віку стати слухняними й врівноваженими.",
          [("Консультації", ["Аналіз поведінки", "Вибір породи під ваш спосіб життя", "Адаптація до нового місця"]),
           ("Дресирування", ["Базові команди: сидіти, лежати, до мене, поруч", "Підготовка до змагань і виставок", "Службові собаки для охорони і пошуку"]),
           ("Корекція і соціалізація", ["Агресія, страхи, гіперактивність, гавкіт", "Спокій серед людей, тварин і міського шуму"]),
           ("Спецпрограми", ["Реабілітація після травм і стресу", "Підготовка до каністерапії", "Навчання власника"])],
          '<p><a class="link" href="/kinology/">Наші кінологи</a></p>')
    )

    why = [("shield", "Безпека та догляд", "Годування, вигул, гігієна і постійний нагляд, щоб ніхто не загубився."),
           ("home", "Комфортні умови", "Просторі кімнати, ігрові зони, ліжечка, контроль температури й вологості."),
           ("paw", "Соціалізація", "Ігри та спілкування з іншими тваринами, якщо ви не проти."),
           ("heart", "Здоров'я", "Вчасно даємо ліки і помічаємо перші ознаки нездужання."),
           ("sliders", "Індивідуальний підхід", "Враховуємо характер, звички і харчування. Привозьте звичні речі.")]
    why_html = "".join(f'<li>{icon(i)}<h3>{t}</h3><p>{d}</p></li>' for i, t, d in why)

    latest = "".join(f'<a class="post" href="/{p["slug"]}/"><img src="{p["thumb"]}" alt="" loading="lazy"><time>{p["date"]}</time><h3>{html.escape(p["title"])}</h3></a>' for p in posts[:3])
    guests = "".join(f'<img src="{thumb(g)}" alt="Гість Міні Отелю" loading="lazy">' for g in gal[:10])

    home = f"""
<section class="hero"><div class="wrap hero-grid">
<div class="hero-text">
<img class="hero-paws" src="/img/lapki.webp" alt="" width="1000" height="100">
<h1>Міні Отель для тварин</h1>
<p class="lead">Перетримка собак і котів у Черкасах. Без вольєрів, з прогулянками, турботою та щоденними фотозвітами.</p>
<div class="actions"><a class="btn" href="#book">Забронювати</a><a class="btn ghost" href="tel:{PHONE}">{PHONE_H}</a></div>
<ul class="hero-facts"><li>{icon("home")}Без кліток</li><li>{icon("camera")}Фото й відео щодня</li><li>{icon("car")}Зоотаксі</li><li>{icon("dog")}Кінолог</li></ul>
</div>
<div class="mosaic" aria-hidden="true">{mosaic}</div>
</div></section>
<section class="intro"><div class="wrap narrow rv"><h2>Як удома, тільки з новими друзями</h2>
<p>Ми створили міні-готель, щоб ваші улюбленці отримували комфорт, безпеку і турботу, поки ви зайняті справами або подорожуєте. Наш персонал має великий досвід роботи з тваринами і щиро любить свою справу. Ми прагнемо, щоб кожен гість відчував тепло, а власники були спокійні.</p></div></section>
{DIV}
<section class="why"><div class="wrap"><ul class="why-list rv" data-stagger>{why_html}</ul></div></section>
{DIV}
<section id="poslugy" class="services"><div class="wrap"><h2 class="rv">Послуги</h2>{services}</div></section>
{DIV}
<section id="yak" class="steps-s"><div class="wrap"><h2 class="rv">Як ми працюємо</h2><ol class="steps rv" data-stagger>
<li><h3>Заявка</h3><p>Телефонуєте або залишаєте заявку на сайті, розповідаєте про улюбленця і дати. Святкові дати краще бронювати заздалегідь.</p></li>
<li><h3>Заїзд</h3><p>Привозите хвостика самі або замовляєте наше зоотаксі. Беріть звичний корм та улюблену іграшку.</p></li>
<li><h3>Звіти</h3><p>Щодня надсилаємо фото й відео, за бажанням влаштовуємо відеозв'язок.</p></li>
<li><h3>Повернення</h3><p>Забираєте улюбленця нагуляним, доглянутим і спокійним.</p></li>
</ol><div class="actions"><a class="btn" href="#book">Залишити заявку</a><a class="btn ghost" href="{VIBER}">Написати у Viber</a></div></div></section>
{DIV}
<section id="komanda" class="team-s"><div class="wrap"><h2 class="rv">Команда</h2>
<div class="person rv"><img src="{thumb('inna1', 700)}" alt="Інна" loading="lazy"><div><h3>Інна</h3><p class="role">Власниця готелю</p>
<p>Розуміє потреби чотирилапих і вміє працювати з різними тваринами. Кожен гість має свій характер, тому Інна створює умови під кожного: від індивідуальних прогулянок до спеціального харчування. Займається зоопсихологією, може надати першу допомогу і заспокоїти тварину, яка сумує за господарем.</p>
<p>Створює ігрові зони, організовує фотосесії і святкові програми. Завжди готова вислухати, заспокоїти і надіслати власникам звіт про їхнього улюбленця.</p></div></div>
<div class="person rv"><img src="{thumb('nastya1', 700)}" alt="Анастасія" loading="lazy"><div><h3>Анастасія</h3><p class="role">Заступниця</p>
<p>Організовує щоденне життя готелю: планує розклад і стежить за дотриманням усіх стандартів безпеки та комфорту. Розуміє психологію тварин і швидко підлаштовується під потреби кожного гостя.</p>
<p>Розвиває ігрові програми, планує активності і завжди на зв'язку з власниками, щоб розповісти, як почувається їхній улюбленець.</p></div></div>
</div></section>
{DIV}
<section class="guests"><div class="wrap"><div class="row-head rv"><h2>Наші гості</h2><a class="link" href="/nashi-ulublenci/">Усі фото</a></div>
<div class="g-grid rv" data-stagger>{guests}</div></div></section>
{bot_section()}
{help_section()}
{DIV}
<section class="news-s"><div class="wrap"><div class="row-head rv"><h2>Новини та поради</h2><a class="link" href="/new/">Усі новини</a></div><div class="posts rv" data-stagger>{latest}</div></div></section>
{DIV}
<section id="kontakty" class="contacts"><div class="wrap c-grid">
<div class="rv"><h2>Контакти</h2>
<ul class="c-list"><li>{icon("phone")}<div><a href="tel:{PHONE}">{PHONE_H}</a><span>Готель, бронювання та зоомагазин</span></div></li>
<li>{icon("pin")}<div><b class="city">Черкаси</b><span>Точну адресу повідомимо під час бронювання</span></div></li>
<li>{icon("chat")}<div><a href="{VIBER}">Viber</a>, <a href="{INSTA}" target="_blank" rel="noopener">Instagram</a>, <a href="{FB}" target="_blank" rel="noopener">Facebook</a><span>Пишіть у зручний месенджер</span></div></li></ul></div>
<div class="c-book rv"><h3>Попереднє бронювання</h3><p>Залиште заявку, і ми передзвонимо, щоб узгодити дати та деталі.</p><a class="btn" href="#book">Залишити заявку</a></div>
</div></section>"""
    page("/", "Міні Отель для тварин — перетримка собак і котів у Черкасах",
         "Перетримка собак і котів без вольєрів у Черкасах. Вигул, зоотаксі, кінолог, щоденні фото- та відеозвіти.", home, schema=biz)

    # kinology
    kin = f"""<section class="page-top"><div class="wrap narrow"><h1>Кінологи</h1>
<p class="lead">Кінологія — це гармонійний союз людини і собаки, що формується під час навчання і триває все життя. Допомагаємо собакам будь-якого віку та породи стати слухняними й врівноваженими.</p></div></section>
<section><div class="wrap"><div class="person rv"><img src="{thumb('img_2022', 700)}" alt="Артур Беженар" loading="lazy"><div><h3>Артур Беженар</h3><p class="role">Інструктор-кінолог, 6 років досвіду</p><p><a class="link" href="/portfolio-item/artur-bezhenar/">Детальніше про Артура</a></p></div></div>
<div class="person rv"><img src="{thumb('kinol', 700)}" alt="Назар Соколенко" loading="lazy"><div><h3>Назар Соколенко</h3><p class="role">Кінолог-інструктор Національної гвардії</p><p><a class="link" href="/portfolio-item/nazar-sokolenko/">Детальніше про Назара</a></p></div></div>
<div class="actions"><a class="btn" href="#book">Записатися на заняття</a></div></div></section>"""
    page("/kinology/", "Кінологи — дресирування собак у Черкасах | Міні Отель для тварин", meta(os.path.join(SRC, "kinology.html"), "description"), kin, current="/kinology/")
    a = os.path.join(SRC, "portfolio-item_artur-bezhenar.html")
    page("/portfolio-item/artur-bezhenar/", "Артур Беженар — інструктор-кінолог | Міні Отель для тварин", meta(a, "description"),
         f'<section class="page-top"><div class="wrap"><article class="post-body"><h1>Артур Беженар</h1>{article_body(a)}<p><a class="btn" href="#book">Записатися</a></p></article></div></section>', current="/kinology/")
    page("/portfolio-item/nazar-sokolenko/", "Назар Соколенко — кінолог-інструктор | Міні Отель для тварин", "Назар Соколенко — кінолог-інструктор Національної гвардії.",
         f'<section class="page-top"><div class="wrap"><article class="post-body"><h1>Назар Соколенко</h1><p class="lead">Кінолог-інструктор Національної гвардії.</p><img src="{thumb("kinol", 900)}" alt="Назар Соколенко"><p><a class="btn" href="#book">Записатися на заняття</a></p></article></div></section>', current="/kinology/")

    allg = "".join(f'<img src="{thumb(g)}" alt="Гість Міні Отелю" loading="lazy">' for g in gal)
    page("/nashi-ulublenci/", "Наші гості — фото | Міні Отель для тварин", "Фото гостей Міні Отелю для тварин у Черкасах.",
         f'<section class="page-top"><div class="wrap"><h1>Наші гості</h1><div class="g-grid all">{allg}</div></div></section>', current="/nashi-ulublenci/")

    cards = "".join(f'<a class="post" href="/{p["slug"]}/"><img src="{p["thumb"]}" alt="" loading="lazy"><time>{p["date"]}</time><h3>{html.escape(p["title"])}</h3><p>{html.escape(p["desc"][:150])}…</p></a>' for p in posts)
    page("/new/", "Новини та поради | Міні Отель для тварин", "Новини Міні Отелю для тварин і поради для власників собак і котів.",
         f'<section class="page-top"><div class="wrap"><h1>Новини та поради</h1><div class="posts">{cards}</div></div></section>', current="/new/")
    for p in posts:
        page(f"/{p['slug']}/", f"{p['title']} | Міні Отель для тварин", p["desc"][:300],
             f'<section class="page-top"><div class="wrap"><article class="post-body"><time>{p["date"]}</time><h1>{html.escape(p["title"])}</h1>{p["body"]}<p><a class="btn" href="#book">Забронювати перетримку</a></p></article></div></section>{bot_section(tag="site_article")}',
             og_image=p["thumb"], current="/new/", schema={"@context": "https://schema.org", "@type": "Article", "headline": p["title"],
             "datePublished": "-".join(p["date"].split(".")[::-1]), "publisher": {"@type": "Organization", "name": "Міні Отель для тварин"}})

    page("/bot/", "Зоряний Оракул — гороскоп для улюбленців у Telegram | Міні Отель для тварин",
         "Безкоштовний Telegram-бот з гороскопами для котів, собак та інших улюбленців, сонник і вітання з днем народження.",
         bot_section(full=True, tag="site_botpage") + """<section><div class="wrap"><h2>Як почати</h2><ol class="steps three">
<li><h3>Відкрийте бота</h3><p>Натисніть кнопку «Відкрити Оракула в Telegram».</p></li>
<li><h3>Розкажіть про нас</h3><p>Хто ми, як нас звати, хлопчик чи дівчинка і коли народились.</p></li>
<li><h3>Оберіть гороскоп</h3><p>На сьогодні, на завтра чи на тиждень. Зірки вже пишуть.</p></li></ol></div></section>""", current="/bot/")
    page("/dopomoga/", "Допомогти тваринам | Міні Отель для тварин", "Підтримайте корм, ліки та теплі лежанки для тварин, які шукають дім.", help_section(full=True))

    page("/404/", "Сторінку не знайдено | Міні Отель для тварин", "Сторінку не знайдено.",
         '<section class="page-top"><div class="wrap narrow"><h1>Сторінку не знайдено</h1><p class="lead">Можливо, її перенесли. Почніть з головної.</p><a class="btn" href="/">На головну</a></div></section>')
    shutil.move(os.path.join(OUT, "404", "index.html"), os.path.join(OUT, "404.html")); os.rmdir(os.path.join(OUT, "404"))
    urls = ["/", "/kinology/", "/portfolio-item/artur-bezhenar/", "/portfolio-item/nazar-sokolenko/", "/nashi-ulublenci/", "/new/", "/bot/", "/dopomoga/"] + [f"/{p['slug']}/" for p in posts]
    open(os.path.join(OUT, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    # drop icons/cartoons the new design does not use
    for junk in JUNK:
        p = os.path.join(OUT, "img", junk + ".webp")
        if os.path.exists(p): os.remove(p)
    print("pages:", len(urls))

build()
