class Clean(HTMLParser):
    """Keep only simple content tags; drop builder wrappers, scripts and buttons."""
    KEEP = {"p", "h2", "h3", "h4", "ul", "ol", "li", "strong", "b", "em", "i", "br"}
    def __init__(self):
        super().__init__(convert_charrefs=True); self.out = []; self.skip = 0
    def handle_starttag(self, t, a):
        a = dict(a)
        if t in ("script", "style", "noscript", "svg", "button", "form"): self.skip += 1; return
        if self.skip: return
        if t in self.KEEP: self.out.append(f"<{'strong' if t=='b' else 'em' if t=='i' else t}>")
        elif t == "img":
            src = a.get("data-src") or a.get("src") or ""
            if "/wp-content/uploads/" in src and "logo" not in src:
                self.out.append(f'<img src="{img(src)}" alt="{html.escape(a.get("alt",""))}" loading="lazy">')
    def handle_endtag(self, t):
        if t in ("script", "style", "noscript", "svg", "button", "form"): self.skip = max(0, self.skip-1); return
        if self.skip: return
        if t in self.KEEP and t != "br": self.out.append(f"</{'strong' if t=='b' else 'em' if t=='i' else t}>")
    def handle_data(self, d):
        if not self.skip: self.out.append(html.escape(d))

def article_body(path):
    s = open(path, encoding="utf-8").read()
    a = s.find("entry-content-wrapper"); a = s.find(">", a) + 1
    b = s.find("ПОПЕРЕДНЄ БРОНЮВАННЯ", a)
    if b < 0: b = s.find("id='footer'", a)
    c = Clean(); c.feed(s[a:b]); h = "".join(c.out)
    h = re.sub(r"<(p|li|h[234]|strong|em)>\s*</\1>", "", h)
    h = re.sub(r"<h2>.*?</h2>", "", h, count=1, flags=re.S)   # title becomes H1
    h = re.sub(r"\s+", " ", h)
    h = re.sub(r"<(p|li|h[234])>\s*", r"<\1>", h)
    for _ in range(3): h = re.sub(r"<(p|li|h[234]|strong|em|ul|ol)>\s*</\1>", "", h)
    return h.replace("</p>", "</p>\n").strip()

def meta(path, name):
    s = open(path, encoding="utf-8").read()
    m = re.search(rf'<meta (?:name|property)="{name}" content="([^"]*)"', s)
    return html.unescape(m.group(1)).replace("\ufeff", "").strip() if m else ""

