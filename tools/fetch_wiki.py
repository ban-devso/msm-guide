import json, sys, urllib.request, urllib.parse, time, os
# аргументы: файл со списком страниц, выходной каталог
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
titles = [t.strip() for t in open(src) if t.strip()]
UA = {"User-Agent": "Mozilla/5.0 (guide-builder)"}
for i in range(0, len(titles), 50):
    chunk = titles[i:i+50]
    q = urllib.parse.urlencode({"action": "query", "prop": "revisions", "rvprop": "content",
        "rvslots": "main", "titles": "|".join(chunk), "redirects": "1",
        "format": "json", "formatversion": "2"})
    req = urllib.request.Request("https://mysingingmonsters.fandom.com/api.php?" + q, headers=UA)
    d = json.load(urllib.request.urlopen(req))
    redir = {r["from"]: r["to"] for r in d["query"].get("redirects", [])}
    for p in d["query"]["pages"]:
        if "revisions" not in p: continue
        txt = p["revisions"][0]["slots"]["main"]["content"]
        fn = p["title"].replace("/", "__") + ".wiki"
        open(os.path.join(out, fn), "w").write(txt)
    with open(os.path.join(out, "_redirects.json"), "a") as f:
        f.write(json.dumps(redir) + "\n")
    time.sleep(0.5)
print("ok", len(titles))
