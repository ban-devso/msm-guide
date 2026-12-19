import json, sys, urllib.request, urllib.parse, time, os
D = sys.argv[1]
d = json.load(open(os.path.join(D, "data.json")))
big, small = set(), set()
names = set()
for r in d.values():
    big.add(r["img"])
    small.add(r["img"][:-4] + " Portrait.png")
    for c in r["combos"]:
        names.update([c["a"], c["b"]])
    if r["zap"]:
        names.update(e for e, _ in r["zap"]["eggs"] if "Flex" not in e)
    names.update(r["likes"])
    for i in r["islands"] + r["soon"]:
        small.add(i + " Icon.png")
    for e in r["els"]:
        small.add(e + " Element.png")
    for m in (r["synth"] or []):
        small.add(m + " Meeb Portrait.png")
for n in names:
    small.add(n + " Portrait.png")
small |= {"Paironormal Carnival Icon (Major).png", "Coins.png", "Diamonds.png", "Relics.png",
          "Keys.png", "Shards.png", "Starpower.png", "Wildcards.png", "Prize Portrait.png"}
UA = {"User-Agent": "Mozilla/5.0 (guide-builder)"}
out = {}
def q(files, width):
    files = sorted(files)
    for i in range(0, len(files), 50):
        ch = files[i:i+50]
        data = urllib.parse.urlencode({"action": "query", "titles": "|".join("File:" + f for f in ch),
            "prop": "imageinfo", "iiprop": "url|size", "iiurlwidth": str(width),
            "format": "json", "formatversion": "2", "redirects": "1"}).encode()
        req = urllib.request.Request("https://mysingingmonsters.fandom.com/api.php", data=data, headers=UA)
        res = json.load(urllib.request.urlopen(req, timeout=60))["query"]
        norm = {n["to"]: n["from"] for n in res.get("normalized", [])}
        red = {r["to"]: r["from"] for r in res.get("redirects", [])}
        for p in res["pages"]:
            t = p["title"]; src = red.get(t, t); src = norm.get(src, src)
            if "imageinfo" in p:
                ii = p["imageinfo"][0]
                out[src[5:]] = ii.get("thumburl") or ii["url"]
        time.sleep(0.4)
q(big, 260); q(small, 100)
json.dump(out, open(os.path.join(D, "imgurls.json"), "w"), ensure_ascii=False, indent=0)
print(len(big), len(small), len(out))
miss = sorted((big | small) - set(out))
print(len(miss), miss[:80])
