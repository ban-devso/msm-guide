"""Собирает data.json из разметки вики, отрисованных инфобоксов и справочников."""
import json, os, re, sys, html as H
sys.path.insert(0, os.path.dirname(__file__))
from parse_ib import parse as parse_ib
from names_ru import NAMES_RU

D = sys.argv[1]
P = lambda *a: os.path.join(D, *a)

titles = [t.strip() for t in open(P("page_titles.txt")) if t.strip()]
titles = [t for t in titles if t not in ("Dipsters",)]
rendered = json.load(open(P("rendered.json")))


def infobox_src(txt):
    m = re.search(r"\{\{\s*[Ii]nfobox[ _]Monster", txt)
    if not m:
        return ""
    i = m.start()
    depth, j = 0, i
    while j < len(txt):
        if txt.startswith("{{", j):
            depth += 1; j += 2; continue
        if txt.startswith("}}", j):
            depth -= 1; j += 2
            if depth == 0:
                return txt[i:j]
            continue
        j += 1
    return txt[i:]


def fields(box):
    """Разбивает инфобокс на поля верхнего уровня."""
    body = re.sub(r"^\{\{\s*[Ii]nfobox[ _]Monster", "", box)[:-2]
    out, depth, cur, buf = {}, 0, None, ""
    i = 0
    while i < len(body):
        c2 = body[i:i + 2]
        if c2 in ("{{", "[["):
            depth += 1; buf += c2; i += 2; continue
        if c2 in ("}}", "]]"):
            depth -= 1; buf += c2; i += 2; continue
        if body[i] == "|" and depth == 0:
            if cur is not None:
                out[cur] = buf.strip()
            m = re.match(r"\|([^=|]*)=", body[i:])
            if m:
                cur = m.group(1).strip(); i += m.end(); buf = ""; continue
            cur = None; buf = ""; i += 1; continue
        buf += body[i]; i += 1
    if cur is not None:
        out[cur] = buf.strip()
    return out


def clean(v):
    v = re.sub(r"<!--.*?-->", "", v, flags=re.S)
    v = re.sub(r"<br\s*/?>", "\n", v)
    v = re.sub(r"\{\{(?:Coins|Diamonds|Keys|keys|Relics|Shards|Starpower|Wildcards|medals|Medals)\}\}", "", v)
    v = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", v)
    v = re.sub(r"\[\[([^\]]*)\]\]", r"\1", v)
    v = re.sub(r"'''?", "", v)
    v = re.sub(r"<[^>]+>", "", v)
    return H.unescape(v).strip()


def num(s):
    m = re.search(r"\d[\d,]*", s)
    return int(m.group(0).replace(",", "")) if m else None


# ---- справочник яиц для пробуждения
zap = {}
section = ""
for line in open(P("tpl", "ZappingLookup.wiki")):
    m = re.match(r"<!--(.*?)-->", line.strip())
    if m:
        section = m.group(1); continue
    m = re.match(r"\|([^=]+?)\s*=\s*\{\{EggList\|break_rate=\{\{\{break_rate\|\}\}\}\|([^}]*)\}\}(.*)", line.strip())
    if m:
        parts = m.group(2).split("|")
        eggs = [(parts[k], int(parts[k + 1])) for k in range(0, len(parts) - 1, 2)]
        # «гибкие» яйца: любой редкий монстр нужной стихии
        for fl, cnt in re.findall(r"\{\{Egg\|([^|}]*Flex)\|(\d+)", m.group(3)):
            eggs.append((fl, int(cnt)))
        zap[m.group(1).strip()] = {"section": section, "eggs": eggs}


# ---- комбинации из отрисованного ComboLookup
EL_RU_GEN = {"Air": "Воздуха", "Plant": "Растений", "Earth": "Земли", "Water": "Воды",
             "Cold": "Холода", "Fire": "Огня", "Light": "Света", "Psychic": "Психики",
             "Faerie": "Фей", "Bone": "Кости"}


def any_ru(phrase):
    """Переводит «any ...» из описания комбинации."""
    p = phrase.strip()
    m = re.match(r"(?:Any|any) two (\w+) Triples", p)
    if m:
        return "любой трёхстихийный монстр со стихией " + EL_RU_GEN.get(m.group(1), m.group(1))
    table = {"any Triple": "любой трёхстихийный монстр",
             "any Single Ethereal": "любой одностихийный эфирный монстр",
             "any Single Mythical": "любой одностихийный мифический монстр",
             "Aux. Seasonal": "любой дополнительный сезонный монстр"}
    return table.get(p, p)


def combos_from_html(h):
    res, island, pend = [], None, []
    parts = re.split(r'(<img[^>]*>)', h)
    for i, part in enumerate(parts):
        m = re.match(r'<img[^>]*alt="([^"]*)"', part)
        if not m:
            continue
        alt = H.unescape(m.group(1))
        if alt.endswith(" Icon") or " Icon (" in alt:
            island = alt.split(" Icon")[0]
        elif alt.endswith(" Portrait"):
            pend.append(alt[:-len(" Portrait")])
            if len(pend) == 2:
                after = parts[i + 1] if i + 1 < len(parts) else ""
                txt = re.sub(r"<[^>]+>", "", after)
                txt = re.sub(r"\s+", " ", H.unescape(txt)).strip()
                txt = re.sub(r"^(\+|or)\s*|\s*(\+|or)$", "", txt).strip()
                res.append({"island": island, "a": pend[0], "b": pend[1], "desc": txt})
                pend = []
    for c in res:
        d = c.pop("desc", "")
        m = re.match(r"(.*?) and (.*)", d)
        if c["a"] == "Prize" and c["b"] == "Prize":
            lab = any_ru(d)
            c["aText"] = c["bText"] = lab
        elif m:
            if c["a"] == "Prize": c["aText"] = any_ru(m.group(1))
            if c["b"] == "Prize" or "Seasonal" in m.group(2) and "Seasonal" in c["b"]:
                c["bText"] = any_ru(m.group(2))
        for k in ("a", "b"):
            c[k] = re.sub(r" \((Major|Minor)\)$", "", c[k])
    return res, ""


def islands(v):
    main, soon = [], []
    for m in re.finditer(r"\{\{IslandsList\|([^}]*)\}\}", v):
        parts = [p.strip() for p in m.group(1).split("|")]
        up = any(p.lower().startswith("upcoming=") for p in parts)
        parts = [p for p in parts if "=" not in p and p]
        (soon if up else main).extend(parts)
    if not main and not soon:
        # бывает простая ссылка вида {{Clubbox}}[[Clubbox]]
        main = re.findall(r"\[\[([^\]|]+)", v)
    return main, soon


def first_image(f, title):
    v = f.get("image", "")
    v = v.replace("{{PAGENAME}}", title)
    m = re.search(r"([^\n|<>=]+\.(?:png|gif|jpg|webp))", v, re.I)
    return m.group(1).strip() if m else title + ".png"


PRICE_KEYS = {
    "coin": "coins", "gem": "gems", "relics": "relics", "relic": "relics",
    "keys": "keys", "key": "keys", "shards": "shards", "shard": "shards",
    "starpower": "starpower", "wildcard": "wildcards",
}


def prices(f, sub):
    buy = []
    for k, v in f.items():
        m = re.match(r"buying price (\w+)", k)
        if not m:
            continue
        cur = PRICE_KEYS.get(m.group(1))
        if not cur:
            continue
        raw = v
        if "DipsterPrice" in raw:
            kind = "Royal" if sub == "Royal" else ("Elemental" if sub == "Elemental" else "")
            lo = {"Royal": 32, "Elemental": 16}.get(kind, 1)
            buy.append({"cur": "keys", "amount": lo, "note": "зависит от острова", "max": lo + 12 if kind else 7})
            continue
        t = clean(raw)
        note = ""
        mm = re.match(r"([^:\n]+):\s*\n?\s*(.*)", t, re.S)
        if mm and not re.match(r"^\d", t):
            note, t = mm.group(1).strip(), mm.group(2)
        n = num(t)
        if n is None:
            continue
        buy.append({"cur": cur, "amount": n, "note": note})
    return buy


data = {}
for t in titles:
    fn = t.replace("/", "__")
    src = open(P("pages", fn + ".wiki")).read()
    box = infobox_src(src)
    if not box:
        continue
    f = fields(box)
    ibp = P("ib", fn + ".html")
    ib = parse_ib(ibp) if os.path.exists(ibp) else {}
    cls_raw = clean(f.get("class", "")).replace("Fire Monsters|Fire", "Fire")
    cls_raw = re.sub(r"\{\{!\}\}", "|", cls_raw)
    cls = cls_raw.split("|")[-1].strip()
    sub = clean(f.get("subclass", "")).replace("{{!}}", "|").split("|")[-1].strip().strip("'")
    variant = "common"
    base = t
    if cls == "Rare" or t.startswith("Rare "):
        variant = "rare"
    if cls == "Epic" or t.startswith("Epic "):
        variant = "epic"
    if t.startswith("Adult "):
        variant = "adult"
    if variant in ("rare", "epic"):
        rv = re.search(r"\{\{Imagelink\|([^|}]+)", f.get("regular version", ""))
        base = rv.group(1).strip() if rv else re.sub(r"^(Rare|Epic) ", "", t)
        if variant == "rare" and t.startswith("Rare "):
            base = t[5:]
        if variant == "epic" and t.startswith("Epic "):
            base = t[5:]
    if variant == "adult":
        base = t[6:]
    base = {"Gnarl": "Gnarls", "shLep": "ShLep"}.get(base.split("/")[0], base.split("/")[0])
    els = []
    for k in sorted(f):
        if re.match(r"element\d", k):
            e = clean(f[k]).split("|")[0].strip()
            if e and e not in els:
                els.append(e)
    isl, soon = islands(f.get("island(s)", ""))
    lvl = num(clean(f.get("available", "")))
    beds = clean(f.get("beds required", ""))
    rend = rendered.get(t, {})
    combos, ctext = combos_from_html(rend.get("cmb", ""))
    bt = rend.get("bt", "").strip()
    bt = int(bt) if bt.isdigit() and int(bt) > 0 else None
    if f.get("synthesis") or f.get("tune up"):
        combos = []
    synth = re.search(r"\{\{SimpleSynthesisCombo\|([^}]*)\}\}", f.get("synthesis", ""))
    tune = re.search(r"\{\{SimpleTuneUpCombo\|([^}]*)\}\}", f.get("tune up", ""))
    zt = re.search(r"time=(\d+)", f.get("wublin inventory", ""))
    likes = []
    if ib.get("likes"):
        likes = [a for a, _ in ib["likes"]["imgs"]]
    else:
        m = re.search(r"\{\{LikesList\|([^}]*)\}\}", f.get("likes", ""))
        if m:
            likes = [x.strip() for x in m.group(1).split("|") if x.strip() and "=" not in x]
    quote = re.search(r"\{\{Quote\|(.*?)\|Monster Bio\}\}", src, re.S)
    rec = {
        "id": t, "base": base, "variant": variant, "cls": cls, "sub": sub,
        "img": first_image(f, t), "els": els, "islands": isl, "soon": soon,
        "level": lvl, "beds": beds, "size": clean(f.get("size", "")).replace(" ", ""),
        "combos": combos, "comboText": ctext if not combos else "", "btime": bt,
        "buy": prices(f, sub),
        "fillGems": num(clean(f.get("fill price gem", ""))) if f.get("fill price gem") else None,
        "synth": synth.group(1).split("|") if synth else None,
        "tune": tune.group(1).split("|") if tune else None,
        "evolution": bool(f.get("evolution time")),
        "transpose": bool(f.get("transpose price coin") or f.get("transpose price gem")),
        "zap": zap.get(t), "zapDays": int(zt.group(1)) if zt else None,
        "likes": likes[:12],
        "limit": num(clean(f.get("limit", ""))) if f.get("limit") else None,
        "released": clean(f.get("release date", ""))[:10],
        "bio": clean(quote.group(1)) if quote else "",
        "ru": NAMES_RU.get(t),
    }
    data[t] = rec

json.dump(data, open(P("data.json"), "w"), ensure_ascii=False, indent=0)
print("monsters", len(data))
import collections
print(collections.Counter(r["variant"] for r in data.values()))
print(collections.Counter(r["cls"] for r in data.values() if r["variant"] == "common"))
print("no ru:", [r["id"] for r in data.values() if r["variant"] in ("common",) and not r["ru"]])
print("bases missing:", sorted({r["base"] for r in data.values() if r["base"] not in data}))
