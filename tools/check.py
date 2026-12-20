"""Safety checks on the built site. Exit 1 if anything is wrong; nothing is published then."""
import os, re, sys, html
OUT = sys.argv[1]
PHONE = "380975741760"
PRICES = {"100", "200", "500", "600", "700", "800", "900"}        # donations + room prices per night
errors = []
for root, _, files in os.walk(OUT):
    for f in files:
        if not f.endswith(".html"): continue
        p = os.path.join(root, f); rel = os.path.relpath(p, OUT)
        s = open(p, encoding="utf-8").read()
        text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", " ", s, flags=re.S)))
        for m in re.findall(r"\+?38[\s(]*0\d{2}[)\s-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}|\b0\d{2}[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2}\b", s):
            d = re.sub(r"\D", "", m)
            if not (d == PHONE or d == PHONE[2:]): errors.append(f"{rel}: unknown phone {m}")
        if re.search(r"Хрещатик|Крещатик|streetAddress|\b(?:вул|ул|пр|просп)\.\s*[А-ЯІЇЄҐ]|\b(?:вулиц[яіею]|улиц[аеуы]|проспект)\s+[А-ЯІЇЄҐ]", text):
            errors.append(f"{rel}: street address")
        for amt in re.findall(r"(\d[\d\s]*)\s*(?:грн|гривен|гривень|UAH)", text):
            a = re.sub(r"\s", "", amt)
            if a not in PRICES: errors.append(f"{rel}: unexpected amount {a} грн")
        if rel != "404.html" and not rel.startswith("ru" + os.sep + "404") and 'hreflang="ru"' not in s:
            errors.append(f"{rel}: no hreflang")
for e in errors: print("CHECK FAILED:", e)
print("check:", "ok" if not errors else f"{len(errors)} problem(s)")
sys.exit(1 if errors else 0)
