import json, sys, urllib.request, urllib.parse, time, re, os
from concurrent.futures import ThreadPoolExecutor
titles = [l.strip() for l in open(sys.argv[1]) if l.strip()]
outdir = sys.argv[2]; os.makedirs(outdir, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (guide-builder)"}
def ib(txt):
    i = txt.find("{{Infobox Monster")
    if i < 0: return None
    depth = 0; j = i
    while j < len(txt):
        if txt.startswith("{{", j): depth += 1; j += 2; continue
        if txt.startswith("}}", j):
            depth -= 1; j += 2
            if depth == 0: return txt[i:j]
            continue
        j += 1
    return None
def work(t):
    fn = os.path.join(outdir, t.replace("/", "__") + ".html")
    if os.path.exists(fn): return
    src = open(os.path.join("pages", t.replace("/", "__") + ".wiki")).read()
    box = ib(src)
    if not box: return
    data = urllib.parse.urlencode({"action": "parse", "title": t, "contentmodel": "wikitext",
        "prop": "text", "format": "json", "formatversion": "2", "disablelimitreport": "1",
        "text": box}).encode()
    for a in range(3):
        try:
            req = urllib.request.Request("https://mysingingmonsters.fandom.com/api.php", data=data, headers=UA)
            open(fn, "w").write(json.load(urllib.request.urlopen(req, timeout=60))["parse"]["text"]); time.sleep(2.5); return
        except Exception as e:
            print("err", t, e, flush=True); time.sleep(20)
with ThreadPoolExecutor(1) as ex: list(ex.map(work, titles))
print("done", len(os.listdir(outdir)))
