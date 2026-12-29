#!/usr/bin/env -S uv run -q --with fonttools --with brotli python
"""Builds the site into docs/. The name of the game is only in src/site.json.
./build.py           writes the pages and cuts the letters down to the characters in use
./build.py --fast    pages only"""
import hashlib, html, json, math, os, random, re, shutil, sys, urllib.request
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__)); SRC = ROOT + "/src"; OUT = ROOT + "/docs"
load = lambda f: json.load(open(f"{SRC}/{f}", encoding="utf-8"))
SITE, TEXT, WORDS = load("site.json"), load("text.json"), load("words.json")
LANGS = list(TEXT); E = html.escape
MONTHS = {"en": "January February March April May June July August September October November December".split(),
          "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()}
LEGAL = {"privacy.html": ("en", "privacy", "privacidad.html"), "privacidad.html": ("es", "privacy", "privacy.html"),
         "support.html": ("en", "help", "ayuda.html"), "ayuda.html": ("es", "help", "support.html"),
         "licenses.html": ("en", "licenses", "licencias.html"), "licencias.html": ("es", "licenses", "licenses.html")}
WORLDS = "meadow desert swamp snow volcano moon sea cake circus sky".split()
ARMS = "rock oil wall bows kinds quake tar fist bees".split()
BUGS = "barrel jumper small_fat balloon shield big_fat pot iron puffer cookie juggler kite".split()
BOSSES = "fat mole frog yeti blob ghost crab octopus tiers mixer strongman tamer storm".split()

def stamp(f):
    """Its content in the address: browsers keep files for ten minutes, and a new page must never run with old code."""
    return f"{f}?v={hashlib.sha256(open(f'{OUT}/{f}', 'rb').read()).hexdigest()[:10]}"
def name(l): return SITE["names"].get(l, SITE["name"])
def sizes(path):
    """Width and height of a webp, so that nothing jumps while it loads."""
    b = open(path, "rb").read(40); k = b[12:16]
    if k == b"VP8X": return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if k == b"VP8 ": return int.from_bytes(b[26:28], "little") & 0x3fff, int.from_bytes(b[28:30], "little") & 0x3fff
    n = int.from_bytes(b[21:25], "little"); return (n & 0x3fff) + 1, ((n >> 14) & 0x3fff) + 1
def img(up, file, alt="", more=""):
    w, h = sizes(f"{OUT}/img/{file}.webp")
    return f'<img src="{up}img/{file}.webp" width="{w}" height="{h}" alt="{E(alt)}" loading="lazy" decoding="async"{more}>'

# ---------------------------------------------------------------- scissors

def torn(seed, bite=7, cut=2.5):
    """A clip-path as the scraps of the game: cut above and below, torn at the ends. In px from each side, so it fits any size."""
    r = random.Random(seed); pts = []; at = lambda v: f"calc(100% - {v:.1f}px)"
    for k in range(7): pts.append((f"{k / 6 * 100:.1f}%" if 0 < k < 6 else ("0px" if k == 0 else "100%"), f"{r.uniform(0, cut):.1f}px"))
    b = 0.0
    for k in range(1, 14): b = min(1, max(0, b + r.uniform(-.55, .55))); pts.append((at(b * bite), f"{k / 14 * 100:.1f}%"))
    for k in range(6, -1, -1): pts.append((f"{k / 6 * 100:.1f}%" if 0 < k < 6 else ("0px" if k == 0 else "100%"), at(r.uniform(0, cut))))
    b = 0.0
    for k in range(13, 0, -1): b = min(1, max(0, b + r.uniform(-.55, .55))); pts.append((f"{b * bite:.1f}px", f"{k / 14 * 100:.1f}%"))
    return "polygon(" + ",".join(f"{x} {y}" for x, y in pts) + ")"

def edge(seed, kind="hill"):
    """The top of a sheet of card: hills, or drips, cut by hand. Two sheets, the one behind darker."""
    r = random.Random(seed)
    def way(low, high, n):
        w = 1440 / n; d = "M0 100V%d" % r.uniform(low, high); x = 0
        for k in range(n):
            y = r.uniform(low, high); top = r.uniform(4, 26) if kind == "hill" else r.uniform(10, 60)
            d += f"Q{x + w / 2:.0f} {top - 20:.0f} {x + w:.0f} {y:.0f}" if kind == "hill" else f"L{x + w * .5:.0f} {top:.0f}L{x + w:.0f} {y:.0f}"; x += w
        return d + "V100Z"
    return f'<svg class="edge" viewBox="0 0 1440 100" preserveAspectRatio="none" aria-hidden="true"><path class="e2" d="{way(38, 60, 5)}"/><path class="e1" d="{way(62, 84, 7)}"/></svg>'

# ---------------------------------------------------------------- the castle

def castle(up, box="0 0 2200 1900", cls="", wall=True):
    """The game's castle in two pictures; the face is drawn between them and castle.js moves it. As it is here, he is worried."""
    eye = lambda x, s: f'''<g class="eye" transform="translate({x} 870)"><clipPath id="{cls}e{s}"><ellipse rx="67" ry="74"/></clipPath><g clip-path="url(#{cls}e{s})"><ellipse rx="67" ry="74" fill="#fffbea"/>
<g class="ball" transform="translate(0 14)"><circle class="iris" r="29" fill="#9a6234"/><circle class="pupil" r="19" fill="#20182c"/><circle class="glint" cx="-8" cy="-9" r="7" fill="#fff"/></g><path class="lid" d="M-80-90H80V-80H-80Z" fill="#efd19c" stroke="#7a3f22" stroke-width="6"/><path class="cheek" d="M-80 90H80V80H-80Z" fill="#efd19c" stroke="#c99a62" stroke-width="4"/></g><ellipse rx="67" ry="74" fill="none" stroke="#6b3f34" stroke-width="6"/></g>
<rect class="brow" x="-68" y="-14" width="136" height="28" rx="6" fill="#7a3f22" transform="translate({x} 752) rotate({-20 if s == 'l' else 20})"/>'''
    return f'''<svg class="castle {cls}" data-castle viewBox="{box}" aria-hidden="true" focusable="false"><g class="head"><image href="{up}img/castle-head.webp" width="2200" height="1900"/>
<g class="face"><clipPath id="{cls}m"><path class="lips" d="M-85 28Q0-46-0-46Q0-46 85 28Q0 60 0 60Q0 60-85 28Z"/></clipPath><g transform="translate(1100 1004)"><path class="lips" d="M-85 28Q0-46-0-46Q0-46 85 28Q0 60 0 60Q0 60-85 28Z" fill="#7a1f35"/><g clip-path="url(#{cls}m)"><ellipse class="tongue" cy="76" rx="52" ry="42" fill="#ff7f78"/><path class="teeth" d="M-120-60H120V0H-120Z" fill="#fffbea"/></g><path class="lips" d="M-85 28Q0-46-0-46Q0-46 85 28Q0 60 0 60Q0 60-85 28Z" fill="none" stroke="#6b3f34" stroke-width="8" stroke-linejoin="round"/></g>{eye(1008, "l")}{eye(1192, "r")}</g></g>{f'<image href="{up}img/castle-wall.webp" width="2200" height="1900"/>' if wall else ""}</svg>'''

CLOUD = "M20 78Q2 74 6 56Q9 40 28 42Q30 18 56 18Q74 2 96 14Q118 4 132 26Q156 22 160 46Q178 50 172 68Q168 78 156 78Z"
def clouds():
    return "".join(f'<svg class="cloud c{k}" viewBox="0 0 180 90" aria-hidden="true"><path d="M58 20V-900M124 20V-900" stroke="#fffaf0" stroke-width="1.6"/><path d="{CLOUD}" transform="translate(3 6)" fill="#2b211d" opacity=".16"/><path d="{CLOUD}" fill="#fffaf0"/><path d="M20 78Q8 74 9 62Q60 70 172 62Q174 74 156 78Z" fill="#dfe6f4"/></svg>' for k in range(1, 5))

def stone():
    """The rock of the logo, that stands for a letter: the same shape, cut out of card like the letters."""
    ring = lambda q, x=0, y=0: " ".join(f"{x + math.cos(math.tau * i / 11) * q * (1 + .07 * math.sin(5 + i * 2.7)):.1f},{y + math.sin(math.tau * i / 11) * q * (1 + .07 * math.sin(5 + i * 2.7)):.1f}" for i in range(11))
    cut = [(120, 5, 13, "#2b211d", .35), (120, 0, 5, "#b98a55", 1), (120, 0, 0, "#fff3d8", 1), (100, 0, 0, "#8b8f99", 1), (72, -16, -16, "#a7abb5", 1), (20, 34, 40, "#70747f", 1), (13, -42, -40, "#c9ccd3", 1)]
    return '<svg class="stone" viewBox="-140 -140 280 280"><g transform="rotate(11)">' + "".join(f'<polygon points="{ring(q, x, y)}" fill="{c}" opacity="{o}"/>' for q, x, y, c, o in cut) + "</g></svg>"

def logo(l):
    """Letters cut out one by one: each word in its colour, none of them quite straight."""
    r = random.Random(11); words = name(l).split(" "); rock = SITE.get("rock") if name(l) == SITE["name"] else None
    out = []
    for i, w in enumerate(words):
        out.append(f'<span class="w w{i % 2}">' + "".join(f'<span style="--r:{r.uniform(-5, 5):.1f}deg;--y:{r.uniform(-.04, .04):.3f}em">{stone() if i == 0 and k == rock else E(c)}</span>' for k, c in enumerate(w)) + "</span>")
    longest = max(sum(1.9 if ord(c) > 0x2e80 else 1 for c in w) for w in words)
    return f'<h1 style="--n:{longest}" aria-label="{E(name(l))}"><span aria-hidden="true">{" ".join(out)}</span></h1>'

def badge(t):
    return f'<a class="badge" href="{E(SITE["store"])}">{E(t["get"])}</a>' if SITE["store"] else f'<p class="badge">{E(t["soon"])}</p>'

def cap(s): return s[:1].upper() + s[1:]

# ---------------------------------------------------------------- pages

def head(l, up, title, about, file, alts=None):
    base = SITE["url"].rstrip("/") + "/" if SITE["url"] else ""
    where = lambda x: base + ("" if x == "en" else x + "/")
    far = "" if not base else f'<link rel="canonical" href="{base}{file}">\n<meta property="og:url" content="{base}{file}">\n<meta property="og:image" content="{base}img/share.jpg">\n<meta name="twitter:card" content="summary_large_image">\n' + "".join(f'<link rel="alternate" hreflang="{x}" href="{u}">\n' for x, u in (alts or {x: where(x) for x in LANGS}).items())
    return f'''<!DOCTYPE html>
<html lang="{'pt-BR' if l == 'pt' else l}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(about)}">
<meta name="theme-color" content="#3f9fdc">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(about)}">
<meta property="og:type" content="website">
{far}<link rel="icon" href="{up}img/icon.png">
<link rel="apple-touch-icon" href="{up}img/icon.png">
<link rel="preload" href="{up}fonts/{'reggae' if l == 'ja' else 'rocker'}.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}{stamp("style.css")}">
</head>
'''

def foot(l, up):
    t = TEXT[l]; p, h, c = ("privacidad.html", "ayuda.html", "licencias.html") if l == "es" else ("privacy.html", "support.html", "licenses.html")
    lang = "" if l in ("en", "es") else ' hreflang="en"'
    return f'''<footer><nav aria-label="{E(name(l))}"><a href="{up}{p}"{lang}>{E(t["privacy"])}</a><a href="{up}{h}"{lang}>{E(t["help"])}</a><a href="{up}{c}"{lang}>{E(t["licenses"])}</a><a href="mailto:{SITE["mail"]}?subject={quote(name(l))}">{E(t["write"])}</a></nav>
<p>© {SITE["updated"][:4]} {E(SITE["company"])}</p><p>{E(t.get("letters", TEXT["en"]["letters"]))}</p></footer>'''

def tongues(l, up):
    t = TEXT[l]; go = lambda x: up + ("" if x == "en" else x + "/") or "./"
    return f'<details class="tongues"><summary aria-label="{E(t["menu"])}: {E(t["lang"])}">{E(t["lang"])}</summary><ul>' + "".join(f'<li><a href="{go(x)}" lang="{x}" hreflang="{x}"{" aria-current=page" if x == l else ""}>{E(TEXT[x]["lang"])}</a></li>' for x in LANGS) + "</ul></details>"

def page(l):
    t = TEXT[l]; w = WORDS[l]; up = "" if l == "en" else "../"; n = name(l)
    how_art = [img(up, "arm-boulder"), img(up, "arm-oil"), img(up, "arm-quake"), img(up, "arm-cow")]
    how = "".join(f'<li class="hang"><div class="art">{how_art[k]}</div><div class="tag"><h3>{E(a)}</h3><p>{E(b)}</p></div></li>' for k, (a, b) in enumerate(t["how"]))
    arms = "".join(f'<li>{img(up, "arm-" + k)}<div><h3>{E(w["D_" + k])}</h3><p>{E(w["W_" + k])}</p></div></li>' for k in ARMS)
    bug = lambda pic, a, b, tip="": f'<li>{img(up, pic)}<h3>{E(cap(a))}</h3><p>{E(cap(b))}</p>' + (f'<p class="tip">{E(tip)}</p>' if tip else "") + "</li>"
    alts = {"meet": f'{cap(w["N_jumper"])}: {w["H_jumper"]}', "offer": f'{w["Y_fire"]} / {w["Y_cow"]}', "shop": w["WORKSHOP"], "album": w["ALBUM"]}
    papers = "".join(f'<li>{img(up, f"page-{k}-{l}", a)}</li>' for k, a in alts.items())
    bugs = bug("foe-plain", *t["plain"]) + "".join(bug("foe-" + k, w["N_" + k], w["A_" + k], w["H_" + k]) for k in BUGS)
    bosses = "".join(bug("boss-" + k, w["N_" + k], w["A_" + k], w["H_" + k]) for k in BOSSES)
    worlds = "".join(f'<li><figure>{img(up, "world-" + k)}<figcaption>{E(cap(w["W_" + k]))}</figcaption></figure></li>' for k in WORLDS)
    faq = "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in t["faq"])
    film = f'<video controls muted loop playsinline preload="none" width="1280" height="720" poster="{up}img/poster.webp" src="{up}{stamp(SITE["video"])}" aria-label="{E(t["still"])}"></video>' if SITE["video"] else img(up, "still", t["still"])
    nav = "".join(f'<a href="#{k}">{E(t["n_" + k])}</a>' for k in ("how", "arms", "bugs", "worlds", "faq"))
    return head(l, up, f"{n} | iPhone, iPad" if l != "ja" else f"{n}｜iPhone・iPad", t["about"], "" if l == "en" else l + "/") + f'''<body class="l-{l}">
<a class="skip" href="#main">{E(t["skip"])}</a>
<header class="top"><nav aria-label="{E(n)}">{nav}</nav>{tongues(l, up)}</header>
<main id="main">
<section class="hero" id="stage">
<div class="sky" aria-hidden="true">{clouds()}</div>
<svg class="hills" viewBox="0 0 1440 320" preserveAspectRatio="none" aria-hidden="true"><path fill="#9ccf6a" d="M0 320V150Q140 20 330 130Q470 10 660 120Q850 0 1050 120Q1230 20 1440 110V320Z"/><path fill="#7fbd5c" d="M0 320V200Q180 90 380 190Q600 90 800 190Q1040 80 1200 180Q1330 110 1440 170V320Z"/><path fill="#86c24d" d="M0 320V262Q360 215 720 250T1440 240V320Z"/></svg>
<div class="say">{logo(l)}<p class="tagline">{E(t["tagline"])}</p>{badge(t)}</div>
<div class="yard">{castle(up, cls="main")}</div>
<canvas id="crowd" aria-hidden="true" data-img="{up}img/"></canvas>
<div class="keys" hidden><button type="button" id="throw">{E(t["throw"])}</button></div>
</section>

<section class="look" id="look">{edge(3)}<div class="wrap"><div class="theatre"><div class="film">{film}</div><i class="cur l"></i><i class="cur r"></i><i class="val"></i></div><div class="words"><h2>{E(t["look_h"])}</h2><p>{E(t["look_p"])}</p></div></div></section>

<section class="how" id="how">{edge(8)}<div class="wrap"><h2>{E(t["how_h"])}</h2><ul class="beam">{how}</ul></div><ul class="papers" tabindex="0" aria-label="{E(n)}">{papers}</ul><div></div></section>

<section class="arms" id="arms">{edge(21, "saw")}<div class="wrap"><h2>{E(t["arms_h"])}</h2><p class="lead">{E(t["arms_p"])}</p><ul class="shelves">{arms}</ul></div></section>

<section class="bugs" id="bugs">{edge(5)}<div class="wrap"><h2>{E(t["bugs_h"])}</h2><p class="lead">{E(t["bugs_p"])}</p><ul class="foes">{bugs}</ul><h3 class="h2">{E(t["boss_h"])}</h3><ul class="foes big">{bosses}</ul><p class="last">{E(t["boss_p"])}</p></div></section>

<section class="worlds" id="worlds">{edge(14)}<div class="wrap"><h2>{E(t["worlds_h"])}</h2><p class="lead">{E(t["worlds_p"])}</p><ul class="cards">{worlds}</ul></div></section>

<section class="faq" id="faq">{edge(30, "saw")}<div class="wrap"><h2>{E(t["faq_h"])}</h2><div class="sheet">{faq}</div></div></section>

<section class="end">{edge(17)}<div class="wrap"><h2>{E(t["end_h"])}</h2>{badge(t)}<div class="peek">{castle(up, "560 300 1080 900", "small", False)}</div></div></section>
</main>
{foot(l, up)}
<div class="tide" aria-hidden="true"><i></i><i></i></div>
<script src="{up}{stamp("castle.js")}" defer></script>
</body>
</html>
'''

def date(l):
    y, m, d = map(int, SITE["updated"].split("-")); return f"{MONTHS['en'][m - 1]} {d}, {y}" if l == "en" else f"{d} de {MONTHS['es'][m - 1]} de {y}"

def legal(file):
    l, what, other = LEGAL[file]; t = TEXT[l]; ol = LEGAL[other][0]; body = open(f"{SRC}/legal/{file}", encoding="utf-8").read()
    for k, v in {"mail": SITE["mail"], "name_url": quote(name(l)), "company": E(SITE["company"]), "address": E(SITE["address"]), "date_en": date("en"), "date_es": date("es")}.items(): body = body.replace("{" + k + "}", v)
    title = re.search("<h1>(.*?)</h1>", body).group(1); base = SITE["url"].rstrip("/") + "/"
    return head(l, "", f"{title} | {name(l)}", f"{title}. {name(l)}.", file, {l: base + file, ol: base + other}) + f'''<body class="paper l-{l}">
<header class="bar"><a class="back" href="{"es/" if l == "es" else "./"}">{castle("", "560 300 1080 900", "small", False)}<span>{E(name(l))}</span></a><a href="{other}" lang="{ol}" hreflang="{ol}">{E(TEXT[ol]["lang"])}</a></header>
<main class="letter">
{body}</main>
{foot(l, "")}
</body>
</html>
'''

def lost():
    # Pages serves this file for any missing address, so its own paths must be absolute when the address is known.
    t = TEXT["en"]; up = "/" + SITE["url"].rstrip("/").split("/", 3)[3] + "/" if SITE["url"].rstrip("/").count("/") > 2 else ("/" if SITE["url"] else "")
    return head("en", up, f'404 | {name("en")}', t["lost_p"], "404.html").replace("</head>", '<meta name="robots" content="noindex">\n</head>') + f'''<body class="paper">
<main class="letter lost">{castle(up, "560 300 1080 900", "small", False)}<h1>{E(t["lost_h"])}</h1><p>{E(t["lost_p"])} <span lang="es">{E(TEXT["es"]["lost_p"])}</span></p><p><a href="{up or './'}">{E(t["home"])}</a> · <a href="{up}es/" lang="es">{E(TEXT["es"]["home"])}</a></p></main>
</body>
</html>
'''

def oldest():
    """The game reads version.json: whoever has an older version has to update. It must be one that can be had, or nobody could play."""
    v = SITE["oldest"]; n = lambda t: [int(x) for x in t.split(".")] + [0] * (3 - t.count("."))
    if not re.fullmatch(r"\d+(\.\d+){0,2}", v): sys.exit(f"site.json: oldest is not a version: {v!r}")
    if n(v) > n("1.0"):
        try:
            with urllib.request.urlopen("https://itunes.apple.com/lookup?id=6853341966&country=us", timeout=15) as r: live = json.load(r)["results"][0]["version"]
        except Exception as e: sys.exit(f"site.json: oldest is {v}, and the App Store does not say which one it has ({type(e).__name__})")
        if n(v) > n(live): sys.exit(f"site.json: oldest is {v} and the App Store has {live}: nobody could play. First release it, and wait a day")
    return json.dumps({"oldest": v})

def write(file, s):
    os.makedirs(os.path.dirname(f"{OUT}/{file}"), exist_ok=True); open(f"{OUT}/{file}", "w", encoding="utf-8").write(s)

def letters():
    from fontTools import subset
    from fontTools.ttLib import TTFont
    ja = json.dumps([TEXT["ja"], WORDS["ja"], name("ja")], ensure_ascii=False); every = json.dumps([TEXT, WORDS, SITE], ensure_ascii=False)
    latin = "".join(sorted(set(every) | set(map(chr, range(32, 383)))))
    for src, out, use in (("NewRocker", "rocker", latin), ("ReggaeOne-Regular", "reggae", ja + "0123456789404")):
        o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["*"]; f = subset.load_font(f"{SRC}/fonts/{src}.ttf", o); have = f.getBestCmap()
        s = subset.Subsetter(o); s.populate(text=use); s.subset(f); subset.save_font(f, f"{OUT}/fonts/{out}.woff2", o); print(out, os.path.getsize(f"{OUT}/fonts/{out}.woff2") // 1024, "KB")
        if out == "reggae": print("not in Reggae One:", {c for c in ja if ord(c) > 127 and ord(c) not in have} or "none")
        else: print("not in New Rocker:", {c for l in LANGS if l != "ja" for c in json.dumps([TEXT[l], WORDS[l], name(l)], ensure_ascii=False) if ord(c) not in have} or "none")

if __name__ == "__main__":
    css = open(f"{SRC}/style.css", encoding="utf-8").read()
    for k in range(1, 7): css = css.replace(f"TORN{k}", torn(k * 7))
    write("style.css", css); shutil.copy(f"{SRC}/castle.js", f"{OUT}/castle.js"); write(".nojekyll", ""); write("version.json", oldest())
    for l in LANGS: write("index.html" if l == "en" else f"{l}/index.html", page(l))
    for f in LEGAL: write(f, legal(f))
    write("404.html", lost())
    if SITE["url"]:
        b = SITE["url"].rstrip("/") + "/"; write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{b}{x}</loc></url>" for x in [("" if l == "en" else l + "/") for l in LANGS] + list(LEGAL)) + "</urlset>\n")
    if "--fast" not in sys.argv: letters()
    print("built:", name("en"))
