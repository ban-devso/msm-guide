"""Собирает index.html гайда из data.json."""
import hashlib, json, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from deco_ru import deco_ru
from ru_dict import ISLANDS, ISLAND_GROUPS, NOTE_RU, ELEMENTS, SEASONS, CLASSES, CLASS_ORDER

D, OUT = sys.argv[1], sys.argv[2]
TPL = os.path.join(os.path.dirname(__file__), "template.html")
data = json.load(open(os.path.join(D, "data.json")))


def path(fname):
    """Путь картинки на CDN вики: a/ab/Имя_файла.png."""
    f = fname.strip().replace(" ", "_")
    f = f[0].upper() + f[1:]
    h = hashlib.md5(f.encode()).hexdigest()
    return f"{h[0]}/{h[:2]}/{urllib.parse.quote(f, safe='')}"


def norm_class(r):
    c = r["cls"]
    if r["variant"] in ("rare", "epic"):
        b = data.get(r["base"])
        c = b["cls"] if b else (r["sub"] or c)
    if "Seasonal" in c:
        return "Seasonal"
    return c


FREE = {"coins", "relics", "keys", "shards", "starpower"}
recs, por = [], {}


def portrait(name):
    if name not in por:
        por[name] = path(name + " Portrait.png")
    return name


for r in data.values():
    c = norm_class(r)
    base = data.get(r["base"], r)
    season = base["sub"] if "Seasonal" in base["cls"] else ""
    buy = [[b["cur"], b["amount"], NOTE_RU.get(b["note"], b["note"])] for b in r["buy"]]
    how = []
    if r["combos"] or r["synth"] or r["tune"]:
        how.append("breed")
    if r["zap"]:
        how.append("zap")
    if any(b[0] in FREE for b in buy):
        how.append("free")
    if any(b[0] == "gems" for b in buy) and not how:
        how.append("gems")
    # пробуждение — главный способ только у статуй; у остальных это доп. путь (Янтарный остров)
    if "zap" in how and "free" in how and c not in ("Supernatural", "Celestial"):
        how.remove("zap"); how.insert(how.index("free") + 1, "zap")
    if c == "Primordial" or r["id"] == "T-Pirainha":
        how = ["other"]
    if not how:
        how.append("other")
    lim = r["variant"] in ("rare", "epic") or c == "Seasonal"
    if lim:
        how.append("lim")
    combos = []
    for co in r["combos"]:
        portrait(co["a"]); portrait(co["b"])
        combos.append([co["island"], co["a"], co["b"], co.get("aText", ""), co.get("bText", "")])
    zap = None
    if r["zap"]:
        eggs = []
        for e, n in r["zap"]["eggs"]:
            if "Flex" not in e:
                portrait(e)
            eggs.append([e, n])
        zap = {"s": r["zap"]["section"], "e": eggs}
    likes = []
    lower = {k.lower(): k for k in data}
    for l in r["likes"]:
        l = lower.get(l.lower(), l)
        if l in data:
            portrait(l); likes.append([l, 1])
        else:
            likes.append([l, 0, path(l + ".png"), deco_ru(l)])
    rec = {
        "id": r["id"], "b": r["base"], "v": r["variant"], "c": c, "s": r["sub"],
        "ru": r["ru"] or "", "img": path(r["img"]), "por": path(r["img"][:-4] + " Portrait.png"),
        "el": r["els"], "is": r["islands"], "soon": r["soon"], "lv": r["level"],
        "beds": re.sub(r"\{\{.*?\}\}", "", r["beds"]).replace("Zero", "0").replace("N/A", "—"),
        "sz": r["size"].split("\n")[0], "co": combos, "bt": r["btime"], "buy": buy,
        "syn": r["synth"], "tune": r["tune"], "evo": r["evolution"], "zap": zap,
        "zd": r["zapDays"], "lk": likes, "how": how, "sea": season, "rel": r["released"],
        "lim": r["limit"],
    }
    recs.append(rec)

order = {c: i for i, c in enumerate(CLASS_ORDER)}
vorder = {"common": 0, "rare": 1, "epic": 2, "adult": 3}
recs.sort(key=lambda x: (order.get(x["c"], 99), x["lv"] or 99, x["rel"] or "9", vorder[x["v"]], x["id"]))

icons = {}
for i in ISLANDS:
    icons[i] = path(i + " Icon.png")
icons["Paironormal Carnival"] = path("Paironormal Carnival Icon (Major).png")
els = {e: path(e + " Element.png") for e in ELEMENTS}
for e in sorted({e for r in recs for e in r["el"]}):
    els.setdefault(e, path(e + " Element.png"))
cur = {k: path(v) for k, v in {"coins": "Coins.png", "gems": "Diamonds.png", "relics": "Relics.png",
       "keys": "Keys.png", "shards": "Shards.png", "starpower": "Starpower.png"}.items()}
meebs = {m: path(m + " Meeb Portrait.png") for m in ["Plasma", "Mech", "Crystal", "Poison", "Shadow"]}
for m in sorted({x for r in recs for x in (r["syn"] or [])}):
    meebs.setdefault(m, path(m + " Meeb Portrait.png"))

bundle = {
    "recs": recs, "por": por, "icons": icons, "els": els, "cur": cur, "meebs": meebs,
    "islands": {k: list(v) for k, v in ISLANDS.items()}, "igroups": ISLAND_GROUPS,
    "elRu": ELEMENTS, "seasons": SEASONS,
    "classes": {k: list(v) for k, v in CLASSES.items()}, "corder": CLASS_ORDER,
}
js = json.dumps(bundle, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
html = open(TPL).read().replace("/*__DATA__*/null", js)
open(OUT, "w").write(html)
print("ok", len(recs), "records,", round(len(html) / 1024), "KB")
