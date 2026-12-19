import json, sys, urllib.request, urllib.parse, time, re, os
titles = [l.strip() for l in open(sys.argv[1]) if l.strip()]
out = {}
UA = {"User-Agent": "Mozilla/5.0 (guide-builder)"}
for i in range(0, len(titles), 40):
    chunk = titles[i:i+40]
    text = "".join(f'<div class="cmb" data-m="{t}">{{{{ComboLookup|{t}}}}}</div>'
                   f'<div class="bt" data-m="{t}">{{{{MonsterBreedingTime|{t}}}}}</div>' for t in chunk)
    data = urllib.parse.urlencode({"action": "parse", "contentmodel": "wikitext", "prop": "text",
        "format": "json", "formatversion": "2", "disablelimitreport": "1", "text": text}).encode()
    req = urllib.request.Request("https://mysingingmonsters.fandom.com/api.php", data=data, headers=UA)
    html = json.load(urllib.request.urlopen(req, timeout=120))["parse"]["text"]
    for kind, t in (("cmb", None), ("bt", None)):
        pass
    for m in re.finditer(r'<div class="(cmb|bt)" data-m="([^"]+)">(.*?)</div>(?=<div class="(?:cmb|bt)"|\s*</div>\s*$|$)', html, re.S):
        kind, t, body = m.groups()
        t = t.replace("&#39;", "'").replace("&amp;", "&")
        out.setdefault(t, {})[kind] = body
    print(i, flush=True); time.sleep(0.5)
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False)
