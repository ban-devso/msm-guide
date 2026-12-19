import re, sys
for f in sys.argv[2:]:
    t = open(f).read()
    # убираем шаблоны верхнего уровня и вики-разметку
    for _ in range(6): t = re.sub(r'\{\{[^{}]*\}\}', '', t)
    t = re.sub(r'\{\|.*?\|\}', '', t, flags=re.S)
    t = re.sub(r'<gallery.*?</gallery>', '', t, flags=re.S)
    t = re.sub(r'\[\[(?:File|Image):[^\]]*\]\]', '', t)
    t = re.sub(r'\[\[[^\]|]*\|([^\]]*)\]\]', r'\1', t)
    t = re.sub(r'\[\[([^\]]*)\]\]', r'\1', t)
    t = re.sub(r"'''?|<[^>]+>", '', t)
    t = re.sub(r'\n{2,}', '\n', t).strip()
    print("#####", f); print(t[:int(sys.argv[1])])
