"""Builds the Garden World wiki: content/*.md + data/game.json -> *.html at the repo root (GitHub Pages serves it).

Pages are Markdown with a little front matter (title, blurb) and macros in double braces:
  {{shot name "caption"}}        a screenshot from assets/img/shots/<name>.webp
  {{shots a b c}}                a row of screenshots
  {{tip id}}                     the in-game Almanac tip with that id, quoted
  {{table name}}                 a table built from the game's data (see TABLES below)
  {{plant id}} {{folk name}}     a small picture and name, inline
  {{n NAME}}                     a number from the game's data, formatted
Run: python3 tools/build.py
"""
import html, json, os, re, sys
import markdown

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = json.load(open(os.path.join(HERE, "data/game.json")))
T, N = G["tables"], G["nums"]
SP = T["SPECIES"]
TIPS = {t["id"]: t for t in G["tips"]["tips"]}
SEASON = ["Spring", "Summer", "Fall", "Winter"]
SEASON_S = ["Sp", "Su", "Fa", "Wi"]
QUAL = T["QUALITY"]

# ---- pages, in sidebar order ---------------------------------------------------------------------------------------
NAV = [
    ("Start here", [("index", "Home"), ("getting-started", "Getting started"), ("strategy", "Strategy & optimizing")]),
    ("The garden", [("gardening", "Gardening basics"), ("plants", "Plants"), ("traits", "Plant traits"),
                    ("breeding", "Breeding & colors"), ("seasons", "Seasons, weather & time")]),
    ("Money & progress", [("market", "Selling & the economy"), ("shop", "Shops & upgrades"), ("levels", "Levels, badges & collections")]),
    ("People", [("neighbors", "Neighbors & friendship"), ("ships", "Merchant ships")]),
    ("Home & hearth", [("kitchen", "Kitchen, Bakery & Cellar"), ("greenhouse", "Greenhouse & budlings")]),
    ("Places", [("world", "The world"), ("village", "Village Square"), ("pond", "The Duck Pond"), ("orchard", "The Orchard"),
                ("wildwood", "Wildwood & the fair folk"), ("old-town", "Old Town"), ("river", "Up the Silverrun"),
                ("black-forest", "The Black Forest")]),
    ("Outdoors", [("fishing", "Fishing, crabs & salmon"), ("panning", "Gold panning & stones")]),
    ("Collecting", [("collectibles", "Collectibles")]),
    ("Play", [("arcade", "The Arcade"), ("bandstand", "Bandstand & festivals"), ("puzzles", "Puzzles & the Gazette")]),
]

# ---- helpers ------------------------------------------------------------------------------------------------------
def esc(s): return html.escape(str(s), quote=True)
def name(i): return SP[i]["name"] if i in SP else i
def num(n):
    if isinstance(n, float) and not n.is_integer(): return f"{n:,.2f}".rstrip("0").rstrip(".")
    return f"{int(n):,}"
def coin(n): return f'<span class="coin">{num(n)}</span>'
def pct(x): return f"{round(x * 100)}%"
def img_exists(rel): return os.path.exists(os.path.join(HERE, rel))
def icon(rel, alt="", cls="ico"):
    p = f"assets/img/{rel}.webp"
    return f'<img class="{cls}" src="{p}" alt="{esc(alt)}" loading="lazy">' if img_exists(p) else ""
def pl(i, link=True):
    """A plant: its bloom picture and name."""
    t = f'{icon("icons/plant-" + i, name(i))}{esc(name(i))}'
    return f'<a class="pl" href="plants.html#{i}">{t}</a>' if link else f'<span class="pl">{t}</span>'
def seasons(ss): return "".join(f'<span class="sn s{s}" title="{SEASON[s]}">{SEASON_S[s]}</span>' for s in ss) or "–"
NEED_ICON = {"water": "💧", "song": "🎵", "skim": "🥅", "pollen": "🌼"}
def needs(ns): return "".join(f'<span title="{n}">{NEED_ICON.get(n, n)}</span>' for n in ns)
FOLK_PIC = {"Hedgie": "hedgie", "Bun Bun": "bunbun", "Captain Quack": "quackers", "Old Toad": "toad", "Mimi Mole": "mimi",
            "Pip the Wren": "pip", "Professor Snail": "snail", "Hazel": "hazel", "Bramwell": "bramwell", "Russet": "russet",
            "Crocus": "crocus", "Pasha": "pasha", "Bosun": "bosun", "Dusk": "dusk", "Fen": "fen", "Cobble": "cobble"}
def folk_pic(who, cls="ico"):
    k = FOLK_PIC.get(who, who.lower().split()[0])
    return icon("folk/" + k, who, cls)
def folk(who): return f'<a class="pl" href="neighbors.html#{slug(who)}">{folk_pic(who)}{esc(who)}</a>'
def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
def table(head, rows, cls="data"):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls} sortable"><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'
def item_name(k):
    return {"fert": "Fertilizer", "richfert": "Rich Fertilizer", "slowfert": "Slow-Release Fertilizer", "compost": "Compost"}.get(k, k)

TABLES = {}
def tbl(f): TABLES[f.__name__] = f; return f

# ---- plants -------------------------------------------------------------------------------------------------------
def shop_plants(): return [(i, s) for i, s in SP.items() if not s.get("wild") and s.get("seed", 0) > 0]
@tbl
def plants():
    rows = []
    for i, s in sorted(shop_plants(), key=lambda x: (x[1].get("lvl", 0), x[1]["seed"])):
        tr = T["TRAITS"].get(s.get("trait"), {}).get("name", "")
        rows.append([f'<span id="{i}"></span>{pl(i, False)}', s.get("lvl", "–"), seasons(s["seasons"]), coin(s["seed"]), coin(s["base"]),
                     f'{s["grow"]} min', needs(s["needs"]), f'<a href="traits.html#{s["trait"]}">{tr}</a>' if tr else "", esc(s["blurb"])])
    return table(["Plant", "Level", "Seasons", "Seed", "Sells for (★)", "Grows in", "Needs", "Trait", "Notes"], rows)

@tbl
def plants_secret():
    groups = {}
    for i, s in SP.items():
        if not s.get("source") or s.get("fish") or s.get("tree") or s.get("parent") or s.get("moth") or s.get("gloam"): continue
        groups.setdefault(s["source"], []).append(i)
    rows = []
    for src, ids in sorted(groups.items()):
        for i in ids:
            s = SP[i]
            rows.append([f'<span id="{i}"></span>{pl(i, False)}', esc(src), seasons(s["seasons"]), coin(s["base"]),
                         f'{s["grow"]} min' if s["grow"] else "–", needs(s["needs"]),
                         T["TRAITS"].get(s.get("trait"), {}).get("name", ""), esc(s["blurb"])])
    return table(["Plant", "Where it comes from", "Seasons", "Sells for (★)", "Grows in", "Needs", "Trait", "Notes"], rows)

@tbl
def plants_wild():
    rows = []
    for i, s in SP.items():
        if s.get("wild") and not s.get("source"):
            rows.append([f'<span id="{i}"></span>{pl(i, False)}', seasons(s["seasons"]), coin(s["base"]), f'{s["grow"]} min', needs(s["needs"]), esc(s["blurb"])])
    return table(["Plant", "Seasons", "Sells for (★)", "Grows in", "Needs", "Notes"], rows)

@tbl
def plants_pond():
    rows = []
    zone = {"water": "Open water", "shallows": "Shallows", "shore": "Shore"}
    for i, s in SP.items():
        if s.get("pond"):
            rows.append([f'<span id="{i}"></span>{pl(i, False)}', zone.get(s["pond"], s["pond"]), seasons(s["seasons"]),
                         coin(s["seed"]) if s["seed"] else esc(s.get("source", "")), coin(s["base"]), f'{s["grow"]} min', needs(s["needs"]),
                         "yes" if s.get("returns") else "no", T["TRAITS"].get(s.get("trait"), {}).get("name", "")])
    return table(["Plant", "Depth", "Seasons", "Seed", "Sells for (★)", "Grows in", "Needs", "Comes back", "Trait"], rows)

@tbl
def plants_gloam():
    rows = []
    for i, s in SP.items():
        if s.get("gloam") and not s.get("moth"):
            rows.append([pl(i, False), seasons(s["seasons"]), coin(s["base"]), f'{s["grow"]} min', needs(s["needs"]), esc(s["blurb"])])
    return table(["Plant", "Seasons", "Sells for (★)", "Grows in", "Needs", "Notes"], rows)

@tbl
def plants_moth():
    rows = []
    for i, v in T["MOTH_VARIETIES"].items():
        rows.append([pl(i, False), pl(v[0], False), esc(T["MOTHS"].get(v[4], {}).get("name", v[4])), esc(v[3])])
    return table(["Color", "Bred from", "Moth that brings it", "Notes"], rows)

@tbl
def traits():
    users = {}
    for i, s in SP.items():
        if s.get("trait") and not s.get("parent"): users.setdefault(s["trait"], []).append(i)
    rows = []
    for k, t in T["TRAITS"].items():
        rows.append([f'<span id="{k}"></span><b>{esc(t["name"])}</b>', esc(t["short"]), " ".join(pl(i) for i in users.get(k, []))])
    return table(["Trait", "What it does", "Plants"], rows)

@tbl
def quality():
    rows = [[f'<b>{q["stars"]} {q["name"]}</b>', f'{q["at"]}+' if q["at"] < 999 else "special", f'×{q["mult"]}',
             pct(T["EXTRA_YIELD"][i])] for i, q in enumerate(QUAL)]
    rows[-1][1] = f'{pct(N["GOLDEN_CHANCE"])} of in-season blooms'
    return table(["Quality", "Mood at bloom", "Price", "Chance of a bumper crop"], rows, "data small")

@tbl
def companions():
    return table(["Plant", "Grows well beside"], [[pl(a), pl(b)] for a, b in T["COMPANIONS"]], "data small")

@tbl
def soil():
    s = T["SOIL"]
    return table(["Soil", "Seedling's starting mood"], [[f'{"★" * i or "–"} {n}', s["startCare"][i] if i else "can't plant"] for i, n in enumerate(s["names"])], "data small")

@tbl
def amendments():
    return table(["Amendment", "Soil levels", "Also"], [[f'{icon("icons/" + a["icon"]) }<b>{esc(a["name"])}</b>', a["adds"], esc(a["desc"])] for a in T["AMENDMENTS"].values()])

@tbl
def varieties():
    rows = []
    for i, v in T["VARIETIES"].items():
        rows.append([pl(i, False), pl(v[0], False), coin(SP[i]["base"]) if i in SP else "", esc(SP.get(i, {}).get("source", "")), esc(v[3])])
    return table(["Color", "Flower", "Sells for (★)", "How", "Notes"], rows)

# ---- economy ------------------------------------------------------------------------------------------------------
@tbl
def upgrades():
    rows = []
    for k, u in T["UPGRADES"].items():
        rows.append([f'{icon("icons/upgrade-" + k) }<b>{esc(u["name"])}</b>', u.get("lvl", "–"), coin(u["price"]),
                     ("needs the " + T["UPGRADES"].get(u.get("needs"), {}).get("name", "Kitchen") + ". ") * bool(u.get("needs")) + esc(u["desc"])])
    return table(["Upgrade", "Level", "Price", "What it does"], rows)

@tbl
def beds():
    pc = T["PLOT_COST"]
    rows = []
    for b in T["BEDS"]:
        m = b.get("mult", 1)
        extra = [c * m for c in pc if c]
        rows.append([f'<b>{b["name"]}</b>', b.get("lvl", "start"), coin(b["price"]) if b.get("price") else "free",
                     f'{coin(min(extra))} to {coin(max(extra))} ({coin(sum(extra))} for all 9)'])
    return table(["Bed", "Level", "Price", "Its other 9 plots"], rows)

@tbl
def storage():
    rows = [[f"Basket ({n} spaces)", coin(p) if p else "start"] for n, p in T["BASKET_STEPS"]]
    rows += [[f"Pantry ({n} spaces)", coin(p) if p else "start"] for n, p in T["PANTRY_STEPS"]]
    return table(["Size", "Price"], rows, "data small")

@tbl
def places_prices():
    rows = [
        ["Kitchen", "tap your cottage", coin(N["KITCHEN_PRICE"])],
        ["The Cellar", "from the Kitchen", coin(N["CELLAR_PRICE"])],
        ["Stillroom", "the counter in the Cellar", coin(N["STILL_RESTORE"])],
        ["Greenhouse pots", "behind the West Bed (the budling moves in at Level 2)", coin(N["HOUSE_PRICE"])],
        ["Greenhouse table (3 more pots)", "inside the greenhouse", coin(N["TABLE_PRICE"])],
        ["Beehive", "the Garden Shop", coin(N["HIVE_PRICE"])],
        ["Duck Pond", f'the Meadows, from Level {N["POND_LVL"]}', coin(N["POND_PRICE"])],
        ["The Orchard", f'the Meadows, from Level {N["ORCHARD_LVL"]}', coin(N["ORCHARD_PRICE"])],
        ["Orchard sapling", "the Orchard", f'{coin(N["SAPLING_PRICE"])}, then ×{N["SAPLING_STEP"]} each'],
        ["Graft", "the Orchard, in winter", coin(N["GRAFT_PRICE"])],
        ["The Old Bridge (Old Town)", "the riverside", coin(N["BRIDGE_PRICE"])],
        ["Gloaming Garden glasshouse", "the Spencer estate", coin(N["GLOAM_HOUSE_PRICE"])],
        ["Moth Parlour", "the Spencer estate", coin(N["PARLOUR_RESTORE"])],
    ]
    return table(["What", "Where", "Price"], rows)

@tbl
def weather():
    rows = []
    for s, odds in enumerate(T["WEATHER_ODDS"]):
        rows.append([f'<b>{SEASON[s]}</b>'] + [pct(odds.get(k, 0)) if odds.get(k) else "–" for k in ["sun", "rain", "heat", "frost"]])
    return table(["Season", "Sunny", "Rain", "Heatwave", "Frost"], rows, "data small")

@tbl
def weather_kinds():
    return table(["Weather", "What it does"], [[f'<b>{w["name"]}</b>', esc(w["desc"])] for w in T["WEATHER"].values()], "data small")

# ---- levels -------------------------------------------------------------------------------------------------------
TASK_TEXT = {"requests": "Fill {n} neighbor requests", "fine": "Harvest {n} plants of Fine quality or better", "pairs": "Discover {n} companion pairs",
             "bed": "Own the {bed}", "futures": "Complete a futures contract", "mastered": "Master {n} plants", "golden": "Grow {n} Golden blooms",
             "forage": "Search the Wildwood on {n} days", "kitchen": "Own the Kitchen", "cooked": "Cook {n} dishes", "pond": "Harvest {n} plants from the Duck Pond",
             "greenhouse": "Own the Greenhouse", "budling": "Raise your budling to grown-up", "bred": "Breed a new flower color",
             "bouquet": "Give a 3-star bouquet", "glade": "Find the Moonlit Glade", "friends": "Reach 3 hearts with {n} neighbors", "visitors": "Meet {n} garden visitors"}
@tbl
def levels():
    rows, total = [], 0
    for i, L in enumerate(T["LEVELS"]):
        lvl = i + 1
        xp = L.get("xp", 0); total += xp
        t = L.get("task")
        task = TASK_TEXT.get(t[0], t[0]).format(n=t[1], bed=T["BEDS"][t[1] - 1]["name"] if t[0] == "bed" else "") if t else ""
        seeds = ", ".join(pl(k) for k, s in SP.items() if not s.get("wild") and s.get("lvl") == lvl and s.get("seed"))
        feat = T["FEATURES"].get(str(lvl), "")
        rows.append([f'<b>{lvl}</b>', esc(L["title"]), num(xp) if xp else "–", num(total) if xp else "–", esc(task), seeds, esc(feat)])
    return table(["Level", "Title", "XP for this level", "Total XP", "Milestone", "New seeds", "Opens"], rows)

@tbl
def badges():
    return table(["Badge", "Needs", "XP"], [[f'<b>{esc(b["name"])}</b>', b["need"], b["xp"]] for b in T["BADGES"]], "data small")

@tbl
def collections():
    rows = []
    for c in T["COLLECTIONS"]:
        half = ", ".join(f'{v} {item_name(k)}' for k, v in c["half"].items())
        rows.append([f'<b>{c["name"]}</b>', esc(c["what"]), half, f'{icon("icons/" + c["keep"]["art"])}<b>{c["keep"]["name"]}</b>: {esc(c["keep"]["perk"])}'])
    return table(["Collection", "Counts", "Halfway", "Whole set"], rows)

@tbl
def visitors():
    return table(["Visitor", "When it comes"], [[f'{icon("icons/visitor-" + k)}<b>{v["name"]}</b>', esc(v["hint"])] for k, v in T["VISITORS"].items()], "data small")

# ---- neighbors ----------------------------------------------------------------------------------------------------
@tbl
def milestones():
    P = T["MILESTONE_PERKS"]
    return table(["Hearts", "Title", "Opens (for every neighbor)"], [[f'{"♥" * h}', f'<b>{t}</b>', esc(P.get(str(h), ""))] for h, t in T["MILESTONES"]])

def nb_card(who):
    info = T["NB_INFO"].get(who, {})
    F, L, D = T["FAVORITES"].get(who, []), T["LIKES"].get(who, []), T["DISLIKES"].get(who)
    facts = []
    if info.get("role"): facts.append(f'<div class="role">{esc(info["role"])}</div>')
    if info.get("where"): facts.append(f'<div><b>Where:</b> {esc(info["where"])}</div>')
    if info.get("hours"): facts.append(f'<div><b>About:</b> {esc(info["hours"])}</div>')
    if F: facts.append(f'<div><b>Loves:</b> {" ".join(pl(i) for i in F)}</div>')
    if L: facts.append(f'<div><b>Likes:</b> {" ".join(pl(i) for i in L)}</div>')
    if D: facts.append(f'<div><b>Doesn\'t care for:</b> {pl(D)}</div>')
    perks = info.get("perks") or {}
    perks = {k: v for k, v in perks.items() if v}
    if perks: facts.append("<div><b>Their own perks:</b> " + "; ".join(f'{"♥" * int(k)} {esc(v)}' for k, v in perks.items()) + "</div>")
    return f'<div class="nb" id="{slug(who)}">{folk_pic(who, "nbpic")}<div><h3>{esc(who)}</h3>{"".join(facts)}</div></div>'

@tbl
def neighbors_core(): return '<div class="nbs">' + "".join(nb_card(w) for w in T["CRITTERS"]) + "</div>"
@tbl
def neighbors_town(): return '<div class="nbs">' + "".join(nb_card(w) for w in ["Crocus", "Pasha", "Bosun", "Dusk", "Fen", "Cobble"]) + "</div>"
@tbl
def neighbors_shy(): return '<div class="nbs">' + "".join(nb_card(w) for w in T["SHY_NAMES"]) + "</div>"

@tbl
def gift_finder():
    """Every plant a neighbor loves or likes, so you know who to give what."""
    by = {}
    for who in T["FAVORITES"]:
        for i in T["FAVORITES"][who]: by.setdefault(i, [[], []])[0].append(who)
        for i in T["LIKES"].get(who, []): by.setdefault(i, [[], []])[1].append(who)
    rows = [[pl(i), ", ".join(by[i][0]) or "–", ", ".join(by[i][1]) or "–"] for i in sorted(by, key=name)]
    return table(["Gift", "Loved by", "Liked by"], rows)

@tbl
def merchants():
    out = []
    for k in T["MERCHANT_ORDER"]:
        m = T["MERCHANTS"][k]
        wants = {"honey": "honey", "wine": "wine", "aged": "aged wine", "bake": "Bakery bread", "dish": "dishes", "still": "Stillroom bottles", "radiant": "Radiant blooms"}
        out.append(f'<div class="nb" id="{k}">{icon("folk/" + k, m["name"], "nbpic")}<div><h3>{esc(m["name"])}</h3>'
                   f'<div class="role">{esc(m["what"])}, from {esc(m["from"])}</div>'
                   f'<div><b>Ship:</b> {esc(m["ship"])}</div>'
                   f'<div><b>Wants:</b> {", ".join(wants.get(w, w) for w in m["wants"])}</div>'
                   f'<div><b>Sells seeds of:</b> {" ".join(pl(i) for i in m["sells"])}</div>'
                   f'<blockquote>{esc(m["lines"][0])}</blockquote></div></div>')
    return '<div class="nbs">' + "".join(out) + "</div>"

@tbl
def ship_seeds():
    rows = []
    for i, s in SP.items():
        if s.get("ship"):
            rows.append([pl(i), esc(T["MERCHANTS"][s["ship"]]["name"]), coin(s.get("shipPrice", 0)), coin(s["base"]), seasons(s["seasons"]), f'{s["grow"]} min', needs(s["needs"])])
    return table(["Seed", "Merchant", "Seed price", "Sells for (★)", "Seasons", "Grows in", "Needs"], rows)

# ---- kitchen ------------------------------------------------------------------------------------------------------
def ingr(needs_, extra):
    parts = [f'{n}× {pl(i)}' for i, n in needs_.items()]
    for k in ("honey", "flour", "vinegar"):
        if extra.get(k): parts.append(f'{extra[k]}× {k}')
    return ", ".join(parts)
def unit_base(needs_, extra):
    v = sum(SP[i]["base"] * n for i, n in needs_.items() if i in SP)
    return v
def frm(f):
    if f == "start": return "you start with it"
    if isinstance(f, dict):
        if "cooked" in f: return f'cook {f["cooked"]} dishes'
        if "baked" in f: return f'bake {f["baked"]} batches'
        if "who" in f: return f'{esc(f["who"])} at {f["hearts"]} {"heart" if f["hearts"] == 1 else "hearts"}'
        if "fruit" in f: return f'grow {name(f["fruit"])} in the Orchard'
        if "vinegar" in f: return "your first vinegar"
        if "bakery" in f: return "the Bakery"
        if "pasha" in f: return "Pasha the pier cat"
        if "catch" in f: return f'catch your first {name(f["catch"])}'

        return ", ".join(f"{k} {v}" for k, v in f.items())
    return esc(f)
HONEY_MIN = min(h["price"] for h in T["HONEY"].values())
def bake_piece(k, q=0):
    d = T["BAKES"][k]
    base = sum(SP[i]["base"] * n for i, n in d["needs"].items()) + d.get("honey", 0) * HONEY_MIN + d["flour"] * N["FLOUR_PRICE"]
    return round(base * QUAL[q]["mult"] * N["BAKE_MARKUP"] / 4)
def dish_price(k):
    d = T["DISHES"][k]
    base = sum(SP[i]["base"] * n for i, n in d["needs"].items()) + d.get("honey", 0) * HONEY_MIN + d.get("vinegar", 0) * N["VINEGAR_PRICE"] \
        + d.get("bread", 0) * min(bake_piece(b) for b in ["honeyloaf", "rolls", "focaccia", "cornbread"]) + d.get("fish", 0) * SP["smelt"]["base"]
    return round(base * N["DISH_MARKUP"])
@tbl
def dishes():
    rows = []
    for k, d in T["DISHES"].items():
        extra = dict(d); 
        parts = ingr(d["needs"], d) + (f', {d["bread"]}× bread' if d.get("bread") else "") + (f', {d["fish"]}× any fish' if d.get("fish") else "")
        rows.append([f'{icon("icons/dish-" + k)}<b>{esc(d["name"])}</b>', parts, coin(dish_price(k)), f'{d["mins"]} min', frm(d.get("from"))])
    return table(["Dish", "Ingredients", "Sells for (★)", "Cooks in", "How you learn it"], rows)
@tbl
def bakes():
    rows = []
    for k, d in T["BAKES"].items():
        rows.append([f'{icon("icons/bake-" + k)}<b>{esc(d["name"])}</b>', ingr(d["needs"], d), coin(bake_piece(k)), f'{d["mins"]} min', frm(d.get("from"))])
    return table(["Bake (4 pieces)", "Ingredients", "Each piece sells for (★)", "Bakes in", "How you learn it"], rows)
@tbl
def wines():
    rows = []
    for k, w in T["WINES"].items():
        fr = "3 jars of honey" if k == "honey" else f'3× {pl(k)}'
        base = (HONEY_MIN if k == "honey" else SP[k]["base"]) * 3 * w["mult"]
        rows.append([f'{icon("icons/wine-" + k)}<b>{esc(w["name"])}</b>', fr, f'×{w["mult"]}', coin(round(base * N["DISH_MARKUP"] / 2))])
    return table(["Wine", "Pressed from", "Value multiplier", "A ★ bottle, unrested"], rows, "data small")
@tbl
def honey():
    return table(["Honey", "Sells for"], [[f'{icon("icons/honey-" + k)}<b>{esc(h["name"])}</b>', coin(h["price"])] for k, h in T["HONEY"].items()], "data small")
@tbl
def herbs(): return " ".join(pl(i) for i in T["HERBS"])

# ---- places -------------------------------------------------------------------------------------------------------
def needs_list(ns):
    out = []
    for n in ns:
        if n["kind"] == "crop": out.append(f'{n["n"]}× {pl(n["id"])} (Fine or better)')
        else: out.append(f'{n["n"]} {esc(n["name"])}')
    return "<br>".join(out) or "–"
@tbl
def village_projects():
    rows = []
    order = ["tavern", "bakery", "post", "pier", "bandstand", "lighthouse"]
    for k in order:
        p = T["VILLAGE_PROJECTS"][k]
        rows.append([f'<b>{T["VILLAGE_SPOTS"][k]["name"]}</b>', p["lvl"], needs_list(p["needs"]), coin(p["price"]), esc(p["opens"])])
    return table(["Place", "Level", "Gifts it needs", "Then", "Opens"], rows)
@tbl
def oldtown_projects():
    rows = []
    for k in ["curio", "clocktower", "boathouse", "mill"]:
        p = T["OLDTOWN_PROJECTS"][k]
        rows.append([f'<b>{T["OLDTOWN_SPOTS"][k]["name"]}</b>', needs_list(p["needs"]), coin(p["price"]), esc(p["opens"])])
    return table(["Place", "Gifts it needs", "Then", "Opens"], rows)
@tbl
def estate_areas():
    rows = []
    for k, a in T["ESTATE_AREAS"].items():
        rows.append([f'<b>{esc(a["name"])}</b>', needs_list(a.get("needs", [])), coin(a["price"]) if a.get("price") else "–", esc(a.get("opens", ""))])
    return table(["Room", "Gifts it needs", "Then", "Opens"], rows)
@tbl
def gadgets():
    rows = []
    for k, g in T["GADGETS"].items():
        parts = ", ".join(f'{n} {T["PARTS"][p]["name"]}' for p, n in g["parts"].items())
        rows.append([f'<b>{esc(g["name"])}</b>', coin(g["buy"]) if g.get("buy") else "–", parts, coin(g["fee"]) if g.get("fee") else "–", esc(g["does"])])
    return table(["Gadget", "Buy (broken)", "Parts", "Mending fee", "What it does"], rows)
@tbl
def parts(): return table(["Part", "Where to find it"], [[f'<b>{p["name"]}</b>', esc(p["where"])] for p in T["PARTS"].values()], "data small")
@tbl
def canoes():
    return table(["Canoe", "Fee", "Reaches"], [[f'<b>{c["name"]}</b>', coin(c["fee"]) if c.get("fee") else "comes with the Boathouse", esc(c["does"])] for c in T["CANOES"]])
@tbl
def reaches():
    rows = []
    for k, r in T["REACHES"].items():
        rows.append([f'<b>{esc(r["name"])}</b>', esc(T["CANOES"][r["canoe"]]["name"]), esc(r["about"]), ", ".join(esc(s["name"]) for s in r["spots"])])
    return table(["Reach", "Canoe needed", "About", "Places to search"], rows)
@tbl
def palace(): return table(["Piece", "What it looks like"], [[f'<b>{p["name"]}</b>', esc(p["said"])] for p in T["PALACE"]], "data small")
@tbl
def keepsakes():
    return table(["Keepsake", "Room", "Inscription"], [[f'<b>{esc(k["name"])}</b>', esc(T["ESTATE_AREAS"].get(k["area"], {}).get("name", k["area"].title())), esc(k["says"])] for k in T["KEEPSAKES"].values()])
@tbl
def constellations():
    tier = {1: "★", 2: "★★", 3: "★★★"}
    return table(["Constellation", "Seasons", "Difficulty", "Its boon"], [[f'<b>{esc(c["name"])}</b> <i>{esc(c["latin"])}</i>', seasons(c["seasons"]), tier.get(c["tier"], c["tier"]), esc(c["boon"])] for c in T["CONSTELLATIONS"].values()])
@tbl
def moths():
    return table(["Moth", "Seasons", "Found in the wild", "Rare"], [[f'<b>{esc(m["name"])}</b> <i>{esc(m["sci"])}</i>', seasons(m["seasons"]), esc(m["where"]), "yes" if m.get("rare") else ""] for m in T["MOTHS"].values()])

# ---- outdoors -----------------------------------------------------------------------------------------------------
@tbl
def fish():
    rows = []
    bait = T["BAITS"]
    for k, f in T["FISHING"].items():
        s = SP.get(k, {})
        rows.append([pl(k, False), seasons(s.get("seasons", [])), "far out" if f["zone"] == "far" else "near the pier", esc(bait.get(f["bait"], f["bait"])),
                     "●" * f["pull"], f'{f["len"]} in', esc(f.get("when", "any time")), coin(s.get("base", 0)), "★ rare" if f.get("rare") else ""])
    return table(["Fish", "Seasons", "Where", "Best bait", "Fight", "Length", "Bites", "Sells for (★)", ""], rows)
@tbl
def crabs():
    return table(["Crab", "Seasons", "Sells for (★)", ""], [[pl(k, False), seasons(SP[k]["seasons"]), coin(SP[k]["base"]), "rare" if c.get("rare") else ""] for k, c in T["CRABS"].items()], "data small")
@tbl
def stones():
    return table(["Find", "Glint pays", "About"], [[f'{icon("icons/stone-" + k)}<b>{esc(s["name"])}</b>', coin(s["sell"]), esc(s["about"])] for k, s in T["STONES"].items()])

# ---- arcade -------------------------------------------------------------------------------------------------------
def ups_table(ups):
    rows = []
    for k, u in ups.items():
        for i, p in enumerate(u["prices"]):
            rows.append([f'<b>{esc(u["name"])}</b> {i + 1}', coin(p), esc(u["say"][i])])
    return table(["Upgrade", "Price", "What it does"], rows)
@tbl
def pin_ups(): return ups_table(T["PIN_UPS"])
@tbl
def lo_ups(): return ups_table(G["lastOrders"]["ups"])
DUCK_UPS = {
    "quack": {"name": "Quack Call", "prices": [40000, 120000, 350000], "say": ["Tap Captain Quack and the river holds still for 2 seconds, once a duckling.", "Holds still for 3 seconds.", "Holds still for 4 seconds."]},
    "raft": {"name": "Reed Raft", "prices": [30000, 90000, 250000], "say": ["Once a game, a duckling who falls in is floated to the sandbar.", "Twice a game.", "Three times a game."]},
    "waddle": {"name": "Quick Waddle", "prices": [35000, 110000], "say": ["Quicker hops, and 5 more seconds a duckling.", "Quicker still, and 10 more seconds."]},
    "extra": {"name": "Extra Try", "prices": [100000, 300000], "say": ["A fourth try every game.", "A fifth try every game."]},
}
@tbl
def duck_ups(): return ups_table(DUCK_UPS)
@tbl
def gogo_racers():
    rows = []
    for k, r in T["GOGO_RACERS"].items():
        rows.append([f'<b>{esc(r["name"])}</b>', esc(r["style"]), r["top"], r["acc"], r["turn"], r["wt"]])
    return table(["Racer", "Style", "Top speed", "Acceleration", "Turning", "Weight"], rows)
@tbl
def gogo_karts():
    return table(["Kart", "Trait", "Top speed", "Acceleration", "Turning", "Weight"], [[f'<b>{esc(k["name"])}</b>', esc(k["trait"]), k["mod"]["top"], k["mod"]["acc"], k["mod"]["turn"], k["mod"]["wt"]] for k in T["GOGO_KARTS"].values()])
@tbl
def gogo_courses(): return " · ".join(esc(c["name"][0].upper() + c["name"][1:]) for c in T["GOGO_COURSES"])
@tbl
def band_songs():
    rows = [[f'<b>{esc(s["name"])}</b>', esc(s.get("by", "")), esc(s["level"]), s.get("bpm", ""), s.get("need", 0)] for s in T["BAND_SONGS"]]
    return table(["Song", "Composer", "Level", "Tempo (bpm)", "Stars to open"], rows)
@tbl
def festivals():
    return table(["Festival (day 6)", "Season", "Show your finest"], [[f'<b>{f["name"]}</b>', SEASON[i], esc(f["whats"])] for i, f in enumerate(T["FESTIVALS"])], "data small")
@tbl
def records():
    E = T["EDITIONS"]
    return table(["Record", "Its own ultra-rare pressing"], [[f'<b>{esc(r["title"])}</b>', esc(E.get(r.get("ultra") or r["edition"], {}).get("name", ""))] for r in T["RECORDS"].values()], "data small")
@tbl
def puzzles():
    rows = []
    for p in T["PUZZLES"]:
        gift = ", ".join([coin(p["gift"]["coins"])] + [f'{v} {item_name(k)}' for k, v in p["gift"].get("items", {}).items()]) if p.get("gift") else ""
        rows.append([f'<b>{esc(p["title"])}</b>', folk(p["who"]) if p["who"] in T["NB_INFO"] else esc(p["who"]), f'“{esc(p["say"])}”', ", ".join(f'{n}× {pl(i)}' for i, n in p["seeds"].items()), gift])
    return table(["Puzzle", "From", "Asks", "Seeds", "Reward"], rows)

# ---- budlings -----------------------------------------------------------------------------------------------------
@tbl
def budlings():
    rows = []
    for k, p in T["PET_TYPES"].items():
        rows.append([f'{icon("icons/pet-" + k)}<b>{esc(p["kind"])}</b>', esc(p["name"]), "dark budling (the Black Forest)" if p.get("dark") else "greenhouse"])
    return table(["Kind", "Usual name", "Where"], rows, "data small")
@tbl
def tempers():
    return table(["Temperament", "In short"], [[f'<b>{t["name"]}</b>', f'{esc(t["blurb"]).capitalize()}.'] for t in T["TEMPERS"].values()], "data small")

# ---- strategy -----------------------------------------------------------------------------------------------------
@tbl
def plant_value():
    """A rough guide: what a planting is worth at Fine and Prize, against its seed, by the hour of plot time and by the tap."""
    rows = []
    for i, s in sorted(shop_plants(), key=lambda x: x[1].get("lvl", 0)):
        picks = 1 + (s.get("picks") or 0)
        g = s["grow"]
        if not g: continue
        taps = len(s["needs"]) + 1
        fine = s["base"] * 1.3 * picks - s["seed"]
        prize = s["base"] * 1.7 * picks - s["seed"]
        rows.append([pl(i), s.get("lvl", "–"), g, coin(round(fine)), coin(round(prize)), num(round(prize / g * 60)), num(round(prize / (taps * picks)))])
    return table(["Plant", "Level", "Minutes to bloom", "Profit at ★★ Fine", "Profit at ★★★ Prize", "Prize coins / hour of plot", "Prize coins / tap"], rows)

# ---- collectibles -------------------------------------------------------------------------------------------------
def cimg(name, alt=""):
    p = f"assets/img/collect/{name}.webp"
    return f'<img src="{p}" alt="{esc(alt)}" loading="lazy">' if img_exists(p) else ""
def gallery(items, cls="gal"):
    """items: (picture html, title, small text)"""
    return f'<div class="{cls}">' + "".join(f'<figure>{p}<figcaption><b>{t}</b>{"<span>" + s + "</span>" if s else ""}</figcaption></figure>' for p, t, s in items) + "</div>"
@tbl
def sulky_gallery():
    ks = [f[11:-5] for f in sorted(os.listdir(os.path.join(HERE, "assets/img/collect"))) if f.startswith("sulky-rare-")]
    items = []
    for k in ks:
        items.append((cimg("sulky-rare-" + k, name(k)), esc(name(k)), "Rare, gold foil"))
        if img_exists(f"assets/img/collect/sulky-ultra-{k}.webp"): items.append((cimg("sulky-ultra-" + k, name(k)), esc(name(k)), "Ultra-rare, full foil"))
    return gallery(items[:8], "gal cards4")
@tbl
def sulky_odds():
    S = T["SULKY"]
    return table(["Pack", "Cards", "Rare (gold) chance per card", "Ultra-rare (full foil) chance per card", "Spares Glint swaps for a missing card"],
                 [[coin(S["pack"]), S["size"], pct(S["rare"]), f'{S["ultra"] * 100:.1f}%', S["trade"]]])
@tbl
def moth_gallery():
    items = []
    for k, m in T["MOTHS"].items():
        items.append((cimg("moth-" + k, m["name"]), esc(m["name"]), f'<i>{esc(m["sci"])}</i> · {esc(m["span"])}<br>{esc(m["facts"][0])}'))
    return gallery(items, "gal wide")
@tbl
def records():
    items = [(cimg("record-sleeve-" + k, r["title"]), esc(r["title"]), f'Its ultra-rare pressing: {esc(T["EDITIONS"][r["edition"]]["name"])}') for k, r in T["RECORDS"].items()]
    return gallery(items)
@tbl
def pressings():
    items = [(cimg("record-disc-" + k, e["name"]), esc(e["name"]), esc(e["rarity"])) for k, e in T["EDITIONS"].items()]
    return gallery(items, "gal small")
@tbl
def shy_ones():
    reach = {"marsh": "Reed Marsh", "riffles": "Salmon Riffles", "beaver": "Beaver Pond"}
    items = [(cimg("shy-" + k, s["name"]), f'{esc(s["name"])}', f'{esc(s["kind"])} · {reach.get(s["reach"], s["reach"])}<br><i>{esc(s["spot"])}</i>') for k, s in T["SHY"].items()]
    return gallery(items)
@tbl
def palace():
    return gallery([(cimg("find-" + p["id"], p["name"]), esc(p["name"]), esc(p["said"])) for p in T["PALACE"]], "gal small")
@tbl
def keepsakes():
    area = {"hall": "Hall", "conservatory": "Conservatory", "music": "Music room", "attic": "Attic", "vault": "Wine vault", "grounds": "Grounds"}
    return table(["Keepsake", "Found in", "What it says"], [[f'<b>{esc(k["name"])}</b>', area.get(k["area"], k["area"]), esc(k["says"])] for k in T["KEEPSAKES"].values()])
@tbl
def gadgets():
    P = T["PARTS"]
    rows = []
    for k, g in T["GADGETS"].items():
        parts = ", ".join(f'{n}× {esc(P[p]["name"])}' for p, n in g["parts"].items() if p in P)
        rows.append([f'{cimg("gadget-" + k, g["name"]).replace("<img", "<img class=ico")}<b>{esc(g["name"])}</b>', (coin(g["buy"]) if g.get("buy") else "Found by " + esc(g.get("from", "–"))), parts, coin(g["fee"]), esc(g["does"])])
    return table(["Gadget", "Broken, from", "Parts", "Mending fee", "What it does"], rows)
@tbl
def parts():
    return gallery([(cimg("part-" + k, p["name"]), esc(p["name"]), "From " + esc(p["where"])) for k, p in T["PARTS"].items()], "gal small")
@tbl
def collections_keeps():
    return gallery([(cimg(c["keep"]["art"], c["keep"]["name"]), f'{esc(c["name"])}: {esc(c["keep"]["name"])}', esc(c["keep"]["perk"])) for c in T["COLLECTIONS"]], "gal small")
@tbl
def badge_gallery():
    return gallery([(cimg("badge-" + b["id"], b["name"]), esc(b["name"]), f'{num(b["xp"])} XP') for b in T["BADGES"]], "gal small")

# ---- macros & rendering ------------------------------------------------------------------------------------------
SHOT_SIZES = {}
def shot(name, cap=""):
    p = f"assets/img/shots/{name}.webp"
    if not img_exists(p): print("  missing shot", name, file=sys.stderr); return ""
    c = f"<figcaption>{esc(cap)}</figcaption>" if cap else ""
    return f'<figure class="shot"><a href="{p}"><img src="{p}" alt="{esc(cap or name)}" loading="lazy"></a>{c}</figure>'
def tip(tid):
    t = TIPS.get(tid)
    if not t: print("  missing tip", tid, file=sys.stderr); return ""
    body = "".join(f"<p>{esc(p)}</p>" for p in t["body"] if not p.startswith("♥") and "right now" not in p and "you've found" not in p)
    return f'<aside class="almanac"><div class="alm-h">📖 The Almanac: {esc(t["title"])}</div>{body}</aside>'
def macro(m):
    kind, rest = m.group(1), m.group(2).strip()
    args = re.findall(r'"[^"]*"|\S+', rest); args = [a.strip('"') for a in args]
    if kind == "shot": return shot(args[0], args[1] if len(args) > 1 else "")
    if kind == "shots":
        items = []
        for tok in rest.split():
            if "|" in tok or not items: items.append(tok)
            else: items[-1] += " " + tok
        figs = []
        for a in items:
            n, _, c = a.partition("|"); figs.append(shot(n, c.strip('"')))
        return f'<div class="shots">{"".join(figs)}</div>'
    if kind == "tip": return tip(args[0])
    if kind == "table":
        if args[0] not in TABLES: print("  missing table", args[0], file=sys.stderr); return ""
        return TABLES[args[0]]()
    if kind == "plant": return pl(args[0])
    if kind == "folk": return folk(" ".join(args))
    if kind == "n": return num(N[args[0]])
    if kind == "coins": return coin(N[args[0]])
    return m.group(0)

def page_list(): return [p for _, ps in NAV for p in ps]

TEMPLATE = open(os.path.join(HERE, "tools/page.html")).read()

def build():
    search = []
    for slug_, title in page_list():
        src = open(os.path.join(HERE, "content", slug_ + ".md")).read()
        meta = {}
        if src.startswith("---"):
            _, fm, src = src.split("---", 2)
            for line in fm.strip().splitlines():
                k, _, v = line.partition(":"); meta[k.strip()] = v.strip()
        body = re.sub(r"\{\{(\w+)([^}]*)\}\}", macro, src)
        h = markdown.markdown(body, extensions=["tables", "attr_list", "md_in_html", "toc", "sane_lists"],
                              extension_configs={"toc": {"permalink": "#", "toc_depth": "2-3"}})
        md = markdown.Markdown(extensions=["toc"], extension_configs={"toc": {"toc_depth": "2-3"}}); md.convert(body)
        toc = md.toc if md.toc_tokens else ""
        nav = ""
        for group, ps in NAV:
            nav += f'<div class="ng"><div class="ngh">{group}</div>' + "".join(
                f'<a href="{s}.html"{" class=on" if s == slug_ else ""}>{t}</a>' for s, t in ps) + "</div>"
        title_full = meta.get("title", title)
        out = TEMPLATE.replace("{{TITLE}}", esc(title_full)).replace("{{BLURB}}", esc(meta.get("blurb", ""))).replace("{{NAV}}", nav) \
            .replace("{{BODY}}", h).replace("{{TOC}}", toc if slug_ != "index" else "").replace("{{SLUG}}", slug_)
        open(os.path.join(HERE, slug_ + ".html"), "w").write(out)
        text = re.sub(r"<[^>]+>", " ", h)
        heads = re.findall(r'<h([23]) id="([^"]+)">(.*?)<a', h)
        search.append({"u": slug_ + ".html", "t": title_full, "h": [[i, re.sub(r"<[^>]+>", "", x)] for _, i, x in heads],
                       "x": re.sub(r"\s+", " ", html.unescape(text))[:20000]})
        print("built", slug_)
    json.dump(search, open(os.path.join(HERE, "assets/search.json"), "w"))

if __name__ == "__main__":
    build()
