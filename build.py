"""Build hope4you.au from data/churches.json and data/stories.json.

    python3 build.py                  writes the live pages in place
    python3 build.py --preview DIR    writes a private copy to DIR: relative links,
                                      no analytics or Meta Pixel, not indexed

Every page address from the Christmas 2026 site is kept. The Christmas finder is in
archive/christmas-2026/ (see README.md for bringing it back at Easter).
"""
import html, json, os, re, shutil, sys
from datetime import date
from urllib.parse import quote

SITE = "https://hope4you.au"
PREVIEW = sys.argv[2] if sys.argv[1:2] == ["--preview"] else None
OUT = PREVIEW or "."
e = lambda s: html.escape(str(s), quote=True)

MAIN = ["Sydney", "Melbourne", "Brisbane", "Perth", "Adelaide", "Hobart", "Darwin", "Canberra"]
REGIONAL = ["Gold Coast", "Sunshine Coast", "Newcastle", "Central Coast", "Wollongong", "Geelong", "Townsville", "Cairns",
            "Toowoomba", "Ballarat", "Bendigo", "Launceston", "Albury-Wodonga", "Mackay", "Rockhampton", "Bunbury",
            "Bundaberg", "Coffs Harbour", "Hervey Bay", "Wagga Wagga", "Mildura"]
CITIES = MAIN + REGIONAL
STATE = dict(zip(CITIES, "NSW VIC QLD WA SA TAS NT ACT QLD QLD NSW NSW NSW VIC QLD QLD QLD VIC VIC TAS NSW QLD QLD WA QLD NSW QLD NSW VIC".split()))
# Area pages: a group of suburbs inside a city, with its own page.
AREAS = [
    {"slug": "redcliffe", "name": "Redcliffe", "city": "Brisbane", "where": "in Redcliffe",
     "suburbs": ["Redcliffe", "Clontarf", "Rothwell", "Kippa-Ring", "Scarborough", "Margate", "Woody Point", "Newport"]},
    {"slug": "north-shore", "name": "North Shore", "city": "Sydney", "where": "on Sydney's North Shore",
     "suburbs": ["Kirribilli", "Milsons Point", "Neutral Bay", "Balmoral", "Chatswood", "Roseville", "Pymble", "Turramurra",
                 "St Ives", "Wahroonga", "Hornsby", "Willoughby East", "Macquarie Park", "North Ryde"]},
]
churches = json.load(open("data/churches.json", encoding="utf-8"))
stories = json.load(open("data/stories.json", encoding="utf-8"))

slug = lambda c: re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")
where = lambda c: f"on the {c}" if c.endswith("Coast") else f"in {c}"

FB = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2C6.4 2 2 6.1 2 11.4c0 2.8 1.2 5.2 3.2 6.9V22l3.4-1.9c1 .3 2.2.4 3.4.4 5.6 0 10-4.1 10-9.4S17.6 2 12 2zm1 12.6-2.6-2.7-5 2.7 5.5-5.8 2.6 2.7 4.9-2.7-5.4 5.8z"/></svg>'
IG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor"/></svg>'
PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 3.5v17l14-8.5z"/></svg>'
CLOSE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>'


def chat(ref, short=False):
    a, b = ("Messenger", "Instagram") if short else ("Chat on Messenger", "Chat on Instagram")
    return (f'<div class="btns"><a class="btn fb" href="https://m.me/hopeforyouau?ref={ref}" target="_blank" rel="noopener">{FB}{a}</a>'
            f'<a class="btn ig" href="https://ig.me/m/hopeforyouau" target="_blank" rel="noopener">{IG}{b}</a></div>')


def head(title, desc, path, ld=None):
    url = SITE + path
    tags = '<meta name="claude:search" content="Private preview of the Hope For You website: video stories, chat buttons and a church search by city. Teal header with an orange sunrise.">\n<meta name="robots" content="noindex">' if PREVIEW else f"""<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Hope For You">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/brand/h4u-cover-1640x624.png">
<meta property="og:image:width" content="1640">
<meta property="og:image:height" content="624">
<meta name="twitter:card" content="summary_large_image">
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-GTD9XWH7EC"></script>
<script src="/analytics.js"></script>"""
    if ld and not PREVIEW:
        tags += '\n<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    return f"""<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#123a44">
{tags}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&family=Inter:wght@400;500;600&display=swap">
<link rel="stylesheet" href="/site.css">
</head>
"""


LOGO = '<a class="logo" href="/"><img src="/brand/h4u-badge-192.png" alt="" width="44" height="44">Hope For You</a>'
NAV = f"""<nav class="nav wrap" aria-label="Main">{LOGO}
    <ul><li class="opt"><a href="/#stories">Stories</a></li><li class="opt"><a href="/#chat">Talk to us</a></li><li><a href="/#church">Find a church</a></li></ul>
  </nav>"""


def foot(ref):
    return f"""
<div class="safe"><p class="wrap"><span>Our chat isn't an emergency service. If you or someone else is in danger, call <a href="tel:000">000</a>. To talk to someone right now, call Lifeline on <a href="tel:131114">13 11 14</a> or text <a href="sms:0477131114">0477 13 11 14</a>, any time of day or night.</span></p></div>
<footer><div class="wrap">
  <div>{LOGO}<p>Hope For You is a ministry of Media Impact International.</p>
  <p><a href="https://www.facebook.com/hopeforyouau" target="_blank" rel="noopener">Facebook</a>, <a href="https://www.instagram.com/hopeforyouau/" target="_blank" rel="noopener">Instagram</a></p></div>
  <div><p>When you tap a chat button, you start a Facebook Messenger or Instagram chat with our team. We only use what you share to talk with you and help you connect with a church.</p>
  <p>We use Google Analytics and the Meta Pixel to count visits and to show Hope For You ads to people who have visited this site. They record which pages you view and which buttons you tap. Google Analytics also records what you type in the church search and how much of a story you watch.</p>
  <p>Is your church missing, or do its details need fixing? <a href="https://m.me/hopeforyouau?ref=web-church-listing" target="_blank" rel="noopener">Send us the details</a>.</p></div>
</div></footer>
<div class="chatbar" role="complementary" aria-label="Chat with our team"><div class="wrap"><p>Want to talk? Message our team.</p>{chat(ref + "-bar", True)}</div></div>
<script src="/site.js"></script>
</body>
</html>
"""


def write(path, text):
    """path is a site path such as / or /brisbane/."""
    f = os.path.join(OUT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(f) or ".", exist_ok=True)
    if PREVIEW:
        up = "../" if path != "/" else ""
        text = re.sub(r'(href|src)="/(#[^"]*)?"', lambda m: f'{m[1]}="{up}index.html{m[2] or ""}"', text)
        text = re.sub(r'(href|src)="/([a-z-]+)/"', lambda m: f'{m[1]}="{up}{m[2]}/index.html"', text)
        text = re.sub(r'(href|src)="/([^"/][^"]*)"', lambda m: f'{m[1]}="{up}{m[2]}"', text)
        text = re.sub(r'"/([a-z-]+)/"', lambda m: f'"{up}{m[1]}/index.html"', text)
    open(f, "w", encoding="utf-8").write(text)


def city_links(names, here=None):
    out = []
    for c in names:
        out.append((slug(c), c))
        out += [(a["slug"], a["name"]) for a in AREAS if a["city"] == c]
    return "".join(f'<li><a href="/{s}/"{" aria-current=page" if n == here else ""}>{e(n)}</a></li>' for s, n in out)


# ---------- Home ----------
tiles = "".join(f"""<li><a class="story" href="/stories/{s['id']}.mp4" data-id="{s['id']}" data-name="{e(s['name'])}" data-about="{e(s['about'])}">
      <span class="pic"><img src="/stories/{s['id']}.jpg" alt="" width="600" height="720"><span class="play">{PLAY}</span></span>
      <q>{e(s['quote'])}</q><b>Watch {e(s['name'])}'s story</b></a></li>""" for s in stories)
places = [[c, c, f"/{slug(c)}/", "city"] for c in CITIES] + [[a["name"], a["city"], f"/{a['slug']}/", "city"] for a in AREAS]
seen = {p[0] for p in places}
for c in churches:
    for label in (c["suburb"], c["name"]):
        if (label, c["city"]) not in seen and label not in seen:
            seen.add((label, c["city"]))
            places.append([label, c["city"], f"/{slug(c['city'])}/", "place"])

home = head("Hope For You | Real stories. Someone to talk to.",
            "Watch true stories of people who found hope in Jesus, message our team, or find a church near you in Australia.", "/",
            {"@context": "https://schema.org", "@type": "Organization", "name": "Hope For You", "url": SITE + "/",
             "logo": SITE + "/favicon-192.png", "parentOrganization": {"@type": "Organization", "name": "Media Impact International"},
             "sameAs": ["https://www.facebook.com/hopeforyouau", "https://www.instagram.com/hopeforyouau/"]}) + f"""<body class="home">
<header class="top">
  {NAV}
  <div class="hero wrap">
    <h1>Real stories. Someone to talk to.</h1>
    <p class="lede">Watch how five people found hope in Jesus when life was at its hardest. If you'd like to talk about your own story, our team would love to hear from you.</p>
    <div class="talk">{chat("web-hero")}<p>It's free, and a real person will reply.</p></div>
    <div class="rise" id="stories"><h2 class="sr">Stories</h2><ul class="stories">{tiles}</ul></div>
  </div>
</header>
<main>
  <section id="chat"><div class="wrap two">
    <div class="txt"><h2>You don't have to work it out alone</h2>
      <p>Send us a message and someone from our team will write back. Say as much or as little as you like. You don't need to know anything about church or the Bible.</p>
      <p>We can listen, pray with you, talk about Jesus, or help you find a welcoming church nearby.</p>
      {chat("web-help")}</div>
    <div><p class="start">Not sure what to say? You could start with:</p><ul class="says">
      <li>Can I just chat first?</li><li>I've lost someone</li><li>Would you pray for me?</li><li>Who is Jesus?</li><li>I'd like to find a church near me</li></ul></div>
  </div></section>
  <section class="church" id="church"><div class="wrap">
    <h2>Find a church near you</h2>
    <form class="search" role="search"><label for="q" class="sr">City, suburb or postcode</label><input id="q" type="search" placeholder="City, suburb or postcode" autocomplete="off"></form>
    <ul class="found" aria-live="polite"></ul>
    <ul class="cities" id="cities" aria-label="Cities">{city_links(CITIES)}</ul>
  </div></section>
</main>
<dialog id="player" aria-label="Story video"><button class="close" type="button" aria-label="Close">{CLOSE}</button>
  <div class="player"><video controls playsinline preload="none"></video>
  <div class="side"><h2></h2><p class="about"></p><p class="ask">Want to talk about it? Our team is here.</p>{chat("web-story", True)}</div></div></dialog>
<script>window.PLACES={json.dumps(places, ensure_ascii=False).replace("</", "<" + chr(92) + "/")};</script>""" + foot("web")
write("/", home)


# ---------- City and area pages ----------
def card(c, page):
    ref = ("web-" + page + "-" + slug(c["name"]))[:60].strip("-")
    place = ", ".join(x for x in (c["address"], c["suburb"]) if x)
    q = quote(", ".join([c["name"], place, STATE[c["city"]]]))
    acts = [f'<a href="https://m.me/hopeforyouau?ref={ref}" target="_blank" rel="noopener">Help me go</a>',
            f'<a href="https://www.google.com/maps/search/?api=1&amp;query={q}" target="_blank" rel="noopener">Map</a>']
    if c["website"]:
        label = "Facebook page" if "facebook.com" in c["website"] else "Mass times" if "mass-times" in c["website"] else "Website"
        acts.append(f'<a class="small" href="{e(c["website"])}" target="_blank" rel="noopener">{label}</a>')
    find = " ".join([c["name"], c["tradition"], place, c["city"]]).lower()
    return (f'<article class="card" data-find="{e(find)}"><h3 class="org">{e(c["name"])}</h3>'
            f'<p class="meta"><span>{e(c["tradition"] + ". " if c["tradition"] else "")}</span><span>{e(place)}</span></p><div class="actions">{"".join(acts)}</div></article>')


def city_page(path, name, at, mine, city):
    page = path.strip("/")
    n = len(mine)
    if n:
        body = f"""<div class="bar"><form class="search" role="search"><label for="q" class="sr">Suburb or church name</label><input id="q" type="search" placeholder="Suburb or church name" autocomplete="off"></form><p id="count" aria-live="polite">{n} {"church" if n == 1 else "churches"}</p></div>
    <div class="list">{"".join(card(c, page) for c in mine)}</div>
    <div class="empty" hidden><p>No church here matches that search. Tell us your suburb and we'll help you find one.</p></div>
    <p class="note after">Check service times and the address with the church before you go. This isn't every church {at}, so if none of these suit, message us and we'll help you look.</p>"""
        lede = f"Here are some churches {at} you could visit. If walking in on your own feels hard, message us and we'll help you take the first step."
    else:
        body = f"""<h2>We're still adding churches here</h2><div class="empty"><p>Tell us your suburb or town, and we'll help you find a welcoming church {at} or nearby.</p></div>"""
        lede = f"Message our team and we'll help you find a welcoming church {at}."
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": f"Churches {at}", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "item": {"@type": "Church", "name": c["name"], **({"url": c["website"]} if c["website"] else {}),
         "address": {"@type": "PostalAddress", **({"streetAddress": c["address"]} if c["address"] else {}), "addressLocality": c["suburb"],
                     "addressRegion": STATE[c["city"]], "addressCountry": "AU"}}} for i, c in enumerate(mine)]} if n else None
    write(path, head(f"Find a church {at} | Hope For You",
                     f"Looking for a church {at}? " + (f"See {n} {'church' if n == 1 else 'churches'} with maps and websites, " if n else "") + ("or message" if n else "Message") + " our team and we'll help you find a welcoming one near you.",
                     path, ld) + f"""<body class="city">
<header class="top">
  {NAV}
  <div class="hero wrap">
    <h1>Find a church {e(at)}</h1>
    <p class="lede">{e(lede)}</p>
    <div class="talk">{chat("web-" + page)}</div>
  </div>
</header>
<main>
  <section><div class="wrap">{body}</div></section>
  <section class="church"><div class="wrap"><h2>Other places</h2><ul class="cities" id="cities">{city_links(CITIES, name)}</ul></div></section>
</main>""" + foot("web-" + page))


pages = ["/"]
for c in CITIES:
    city_page(f"/{slug(c)}/", c, where(c), [x for x in churches if x["city"] == c], c)
    pages.append(f"/{slug(c)}/")
for a in AREAS:
    city_page(f"/{a['slug']}/", a["name"], a["where"], [x for x in churches if x["city"] == a["city"] and x["suburb"] in a["suburbs"]], a["city"])
    pages.append(f"/{a['slug']}/")

if PREVIEW:
    for f in ["site.css", "site.js", "favicon-32.png", "favicon-192.png", "apple-touch-icon.png"]:
        shutil.copy(f, OUT)
    os.makedirs(f"{OUT}/brand", exist_ok=True); shutil.copy("brand/h4u-badge-192.png", f"{OUT}/brand/")
    os.makedirs(f"{OUT}/stories", exist_ok=True)
    for s in stories:
        for x in ("mp4", "jpg"):
            shutil.copy(f"stories/{s['id']}.{x}", f"{OUT}/stories/")
else:
    today = date.today().isoformat()
    open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{today}</lastmod></url>\n" for p in pages) + "</urlset>\n")
    open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nDisallow: /archive/\nSitemap: {SITE}/sitemap.xml\n")
    lines = ["# Hope For You (Australia)", "",
             "> True stories of people who found hope in Jesus, a team you can message on Messenger or Instagram, and help finding a church in cities across Australia. Hope For You is a ministry of Media Impact International.", "",
             "## Find a church"]
    for c in CITIES:
        k = sum(x["city"] == c for x in churches)
        lines.append(f"- [{c}]({SITE}/{slug(c)}/): " + (f"{k} {'church' if k == 1 else 'churches'} {where(c)}" if k else f"help finding a church {where(c)}"))
        lines += [f"- [{a['name']}]({SITE}/{a['slug']}/): churches {a['where']}" for a in AREAS if a["city"] == c]
    lines += ["", "Service times aren't listed. Check each church's website before visiting.", "", "## Contact",
              "- Messenger: https://m.me/hopeforyouau", "- Instagram: https://ig.me/m/hopeforyouau"]
    open("llms.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"Built {len(pages)} pages, {len(churches)} churches, into {OUT}")
