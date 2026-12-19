import re, sys
h = open(sys.argv[1]).read()
s = re.search(r'<aside.*?</aside>', h, re.S).group(0)
for m in re.finditer(r'data-source="([^"]+)"', s):
    ds = m.group(1)
    body = s[m.end():m.end()+1500]
    nxt = body.find('data-source=')
    body = body[:nxt if nxt > 0 else None]
    txt = re.sub(r'<br\s*/?>', ' / ', body)
    alts = re.findall(r'(?:alt|title)="([^"]+)"', body)
    txt = re.sub(r'<[^>]+>', ' ', txt); txt = re.sub(r'\s+', ' ', txt)
    print(f"{ds} :: {txt[:250]} || {sorted(set(alts))[:12]}")
