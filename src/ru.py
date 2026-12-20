"""Make the Russian copy of the built site under OUT/ru/.
usage: python3 -I ru.py OUT UA_STRINGS_JSON
Takes every Ukrainian page, swaps article bodies for the Russian versions, translates the UI strings,
points internal links at /ru/ and marks the language switch."""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ru_ui import RU_UI, RU_EXTRA
from ru_posts import RU_POSTS

OUT, UA = sys.argv[1], sys.argv[2]
EMO = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]\uFE0F?\\s?")
if len(sys.argv) > 3:   # weekly news carry their own Russian version
    for n in json.load(open(sys.argv[3], encoding="utf-8")):
        if n.get("ru"):
            RU_POSTS[n["slug"]] = (EMO.sub("", n["ru"]["title"]).strip(), n["ru"]["desc"], EMO.sub("", n["ru"]["body"]))
BASE = "https://minihotel.com.ua"
ua = json.load(open(UA, encoding="utf-8"))
assert len(ua) == len(RU_UI), (len(ua), len(RU_UI))

T = {k: v for k, v in zip(ua, RU_UI) if v and v != k}
T.update(RU_EXTRA)

def short(s, n):  # cut at a word boundary like the card teasers
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(",.:;—-") + "…"

pages = []
for root, _, files in os.walk(OUT):
    if os.path.relpath(root, OUT).split(os.sep)[0] == "ru": continue
    for f in files:
        if f.endswith(".html"): pages.append(os.path.relpath(os.path.join(root, f), OUT))

def meta_desc(s): return html.unescape(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))

# post titles/descriptions as the Ukrainian build printed them
for rel in pages:
    slug = os.path.dirname(rel).replace(os.sep, "/")
    if slug not in RU_POSTS: continue
    s = open(os.path.join(OUT, rel), encoding="utf-8").read()
    t_ru, d_ru, _ = RU_POSTS[slug]
    if t_ru:
        t_ua = html.unescape(re.search(r"<h1>(.*?)</h1>", s, re.S).group(1))
        T[t_ua] = t_ru
    d_ua = meta_desc(s)
    T[d_ua] = d_ru
    T[d_ua[:150] + "…"] = short(d_ru, 150)

keys = sorted(set(T) | {html.escape(k) for k in T}, key=len, reverse=True)
TT = dict(T); TT.update({html.escape(k): html.escape(v) for k, v in T.items()})
rx = re.compile(r"(?<![\w'’])(" + "|".join(re.escape(k) for k in keys) + r")(?![\w])")

def path_of(rel):
    if rel == "404.html": return "/404.html", "/"
    d = os.path.dirname(rel).replace(os.sep, "/")
    p = "/" if not d else f"/{d}/"
    return p, p

for rel in pages:
    s = open(os.path.join(OUT, rel), encoding="utf-8").read()
    slug = os.path.dirname(rel).replace(os.sep, "/")
    if slug in RU_POSTS:
        body = RU_POSTS[slug][2]
        s, n = re.subn(r'(<article class="post-body">(?:<time>[^<]*</time>)?<h1>.*?</h1>).*?(<p><a class="btn" href="#book">)',
                       lambda m: m.group(1) + body + m.group(2), s, count=1, flags=re.S)
        assert n == 1, slug
    s = rx.sub(lambda m: TT[m.group(1)], s)
    p, lp = path_of(rel)
    s = re.sub(r'href="/(?!(?:img|fonts|js|ru)/|style\.css|send\.php)', 'href="/ru/', s)
    s = s.replace('<html lang="uk">', '<html lang="ru">').replace('content="uk_UA"', 'content="ru_UA"')
    s = re.sub(r'(<link rel="canonical" href="|<meta property="og:url" content=")' + re.escape(BASE) + r"/", r"\1" + BASE + "/ru/", s)
    s = re.sub(r"<script data-langredir>.*?</script>", "", s)
    s = re.sub(r'<div class="lang">.*?</div>',
               f'<div class="lang"><a href="{lp}" data-lang="uk" lang="uk" hreflang="uk">УК</a><a href="/ru{lp}" data-lang="ru" lang="ru" aria-current="true">РУ</a></div>', s, count=1)
    dst = os.path.join(OUT, "ru", rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w", encoding="utf-8").write(s)

# sitemap with both languages
sm = os.path.join(OUT, "sitemap.xml"); x = open(sm).read()
locs = re.findall(r"<loc>(.*?)</loc>", x)
x = x.replace("</urlset>", "".join(f"<url><loc>{l.replace(BASE, BASE + '/ru', 1)}</loc></url>\n" for l in locs) + "</urlset>")
open(sm, "w").write(x)

# report leftovers: Ukrainian-only letters in visible text of /ru pages
bad = 0
for rel in pages:
    s = open(os.path.join(OUT, "ru", rel), encoding="utf-8").read()
    txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)
    txt = re.sub(r'<[^>]+?(?:alt|title|content|placeholder|aria-label)="([^"]*)"[^>]*>', r" \1 ", txt)
    txt = html.unescape(re.sub(r"<[^>]+>", " ", txt))
    for m in re.finditer(r"[^.!?\n]*[іїєґІЇЄҐ][^.!?\n]*", txt):
        frag = m.group(0).strip()
        if frag in ("УК",): continue
        bad += 1; print("LEFT", rel, "|", frag[:140])
print("ru pages:", len(pages), "leftovers:", bad)
if bad: sys.exit(1)
