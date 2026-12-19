import re, html, sys
from html.parser import HTMLParser

class IB(HTMLParser):
    """Собирает поля portable infobox: data-source -> (текст, список alt/title картинок и ссылок)."""
    def __init__(s):
        super().__init__(); s.fields = {}; s.stack = []; s.cur = None; s.depth = 0
        s.images = []
    def handle_starttag(s, tag, a):
        a = dict(a)
        if s.cur is None and "data-source" in a and tag in ("div", "td", "figure", "h2"):
            s.cur = a["data-source"]; s.depth = 0; s.ctag = tag
            s.fields.setdefault(s.cur, {"text": "", "imgs": [], "links": []})
        if s.cur is not None:
            if tag == s.ctag: s.depth += 1
            f = s.fields[s.cur]
            if tag == "img":
                f["imgs"].append((a.get("alt", ""), a.get("data-image-name", "")))
            if tag == "a" and a.get("title"): f["links"].append(a["title"])
            if tag == "br": f["text"] += "\n"
            if tag == "label" or (tag == "h3"): s.skip = True
    def handle_endtag(s, tag):
        if s.cur is not None and tag == s.ctag:
            s.depth -= 1
            if s.depth == 0: s.cur = None
    def handle_data(s, d):
        if s.cur is not None: s.fields[s.cur]["text"] += d

def parse(path):
    h = open(path).read()
    p = IB(); p.feed(h)
    # подписи (h3 label) попадают в text — убираем их отдельно
    labels = dict(re.findall(r'data-source="([^"]+)"[^>]*>\s*<h3[^>]*>(.*?)</h3>', h, re.S))
    out = {}
    for k, v in p.fields.items():
        t = v["text"]
        if k in labels:
            lab = re.sub(r'<[^>]+>', '', labels[k]).strip()
            t = t.replace(lab, "", 1)
        v["text"] = re.sub(r'[ \t]+', ' ', html.unescape(t)).strip()
        out[k] = v
    return out

if __name__ == "__main__":
    for k, v in parse(sys.argv[1]).items():
        print(k, "::", repr(v["text"][:160]), v["imgs"][:8], v["links"][:6])
