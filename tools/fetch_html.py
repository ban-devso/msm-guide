import json, sys, urllib.request, urllib.parse, time, os
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (guide-builder)"}
for t in [l.strip() for l in open(src) if l.strip()]:
    fn = os.path.join(out, t.replace("/", "__") + ".html")
    if os.path.exists(fn): continue
    q = urllib.parse.urlencode({"action": "parse", "page": t, "prop": "text",
        "redirects": "1", "format": "json", "formatversion": "2"})
    for attempt in range(3):
        try:
            req = urllib.request.Request("https://mysingingmonsters.fandom.com/api.php?" + q, headers=UA)
            d = json.load(urllib.request.urlopen(req, timeout=60))
            open(fn, "w").write(d["parse"]["text"]); break
        except Exception as e:
            print("err", t, e, flush=True); time.sleep(3)
    time.sleep(0.3)
print("done")
