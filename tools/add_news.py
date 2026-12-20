"""Add one weekly news item (Ukrainian + Russian) and rebuild the site.
usage: python3 -I tools/add_news.py item.json
item.json: {"slug": "latin-slug", "date": "dd.mm.yyyy", "img": "<name in inputs/img without .webp>",
            "title": "...", "desc": "...", "body": "<p>...</p>",
            "ru": {"title": "...", "desc": "...", "body": "<p>...</p>"}}
If anything fails, news.json is restored and the site is rebuilt from the previous state."""
import json, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEWS = os.path.join(ROOT, "news", "news.json")
item = json.load(open(sys.argv[1], encoding="utf-8"))

def fail(msg): print("REFUSED:", msg); sys.exit(1)
for k in ("slug", "date", "img", "title", "desc", "body", "ru"):
    if not item.get(k): fail(f"missing {k}")
for k in ("title", "desc", "body"):
    if not item["ru"].get(k): fail(f"missing ru.{k}")
if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", item["slug"]): fail("slug must be latin-lowercase-with-dashes")
if not re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", item["date"]): fail("date must be dd.mm.yyyy")
if not os.path.exists(os.path.join(ROOT, "inputs", "img", item["img"] + ".webp")): fail("img not found in inputs/img")
if re.search(r"[іїєґІЇЄҐ]", item["ru"]["title"] + item["ru"]["desc"] + item["ru"]["body"]): fail("Ukrainian letters in the Russian text")
if re.search(r"<script|<iframe|on\w+=|javascript:", item["body"] + item["ru"]["body"], re.I): fail("scripts are not allowed in news")
for href in re.findall(r'href="([^"]+)"', item["body"] + item["ru"]["body"]):
    if not re.match(r"(https://t\.me/MinihotelForPets_bot|https://send\.monobank\.ua/jar/8sPqTbUmbw|tel:\+380975741760|/|https://www\.instagram\.com/mini\.hotel_for_pets/)", href):
        fail(f"link not allowed: {href}")
old = open(NEWS, encoding="utf-8").read()
news = json.loads(old)
if any(n["slug"] == item["slug"] for n in news): fail("slug already exists")
existing = {os.path.basename(p) for p in os.listdir(os.path.join(ROOT, "inputs", "html"))}
if item["slug"] + ".html" in existing: fail("slug clashes with an old page")
news.append(item)
open(NEWS, "w", encoding="utf-8").write(json.dumps(news, ensure_ascii=False, indent=1))
r = subprocess.run([os.path.join(ROOT, "build.sh")])
if r.returncode:
    open(NEWS, "w", encoding="utf-8").write(old)
    subprocess.run([os.path.join(ROOT, "build.sh")])
    fail("build or safety check failed; news not added")
print("added:", item["slug"])
