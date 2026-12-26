"""Build the site from the finder source page.

Usage: python3 build.py <christmas-finder.html> [extra output path]
Writes index.html, one page per city at /<city-slug>/ (city preselected,
own title and description), sitemap.xml and robots.txt.
"""
import datetime
import os
import json, re, sys
from datetime import date

SITE = "https://hope4you.au"

HEAD = """<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{og_title}">
<meta property="og:description" content="{og_desc}">
<meta property="og:image" content="https://hope4you.au/ads/carols-square.png">
<meta property="og:image:width" content="1080">
<meta property="og:image:height" content="1080">
<meta name="twitter:card" content="summary_large_image">
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-GTD9XWH7EC"></script>
<script src="/analytics.js"></script>
<script>window.CITY_NAV=true;</script>
{extra}"""

def where(c):
    return f"on the {c}" if c.endswith("Coast") else f"in {c}"

def slug(c):
    return re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")

src = open(sys.argv[1], encoding="utf-8").read()
src = src.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
src = src.replace("body{background:var(--bg)", "body{margin:0;background:var(--bg)", 1)
cities = sum((json.loads(re.search(r"const %s=(\[[^\]]*\]);" % n, src).group(1)) for n in ("MAIN_CITIES", "REGIONAL_CITIES")), [])


OFFSET = {"Brisbane":"+10:00","Gold Coast":"+10:00","Sunshine Coast":"+10:00","Townsville":"+10:00","Cairns":"+10:00","Toowoomba":"+10:00",
    "Mackay":"+10:00","Rockhampton":"+10:00","Bundaberg":"+10:00","Hervey Bay":"+10:00","Perth":"+08:00","Bunbury":"+08:00",
    "Adelaide":"+10:30","Darwin":"+09:30"}  # everyone else is on AEDT

# Area pages: a suburb group inside a city, with its own page that opens on a search.
AREAS = [{"slug": "redcliffe", "name": "Redcliffe", "city": "Brisbane", "q": "Redcliffe",
          "where": "on the Redcliffe Peninsula",
          "suburbs": ["Redcliffe", "Clontarf", "Rothwell", "Kippa-Ring", "Scarborough", "Margate", "Woody Point", "Newport"],
          "desc": "Christmas 2026 carols nights and church services on the Redcliffe Peninsula: Redcliffe, Clontarf, Rothwell, Kippa-Ring and Scarborough. Dates, times and venues at welcoming churches. Free to attend, and we can help you go.",
          "og_desc": "Find a carols night or Christmas service in Redcliffe, Clontarf, Rothwell, Kippa-Ring or Scarborough this Christmas."},
         {"slug": "north-shore", "name": "North Shore", "city": "Sydney", "q": "",
          "where": "on Sydney's North Shore",
          "suburbs": ["Kirribilli", "Milsons Point", "Neutral Bay", "Balmoral", "Chatswood", "Roseville", "Pymble", "Turramurra", "St Ives", "Wahroonga", "Macquarie Park", "North Ryde"],
          "desc": "Christmas 2026 carols nights and church services on Sydney's North Shore: Kirribilli, Neutral Bay, Chatswood, Pymble, St Ives, Wahroonga and Macquarie Park. Dates, times and venues at welcoming churches. Free to attend, and we can help you go.",
          "og_desc": "Find a carols night or Christmas service on Sydney's North Shore this Christmas, from Kirribilli to Wahroonga."}]

def area_rows(rows, a):
    return [r for r in rows if r[0] == a["city"] and r[7] in a["suburbs"]]

def services(src):
    a = src.index("const SERVICES = [") + len("const SERVICES = [")
    b = src.index("\n].map", a)
    return [json.loads(l.rstrip().rstrip(",")) for l in src[a:b].splitlines() if l.strip().startswith("[")]

def first_time(t):
    m = re.match(r"\s*(\d{1,2})(?:\.(\d{2}))?\s*(am|pm)", t or "")
    if not m:
        return None
    h = int(m.group(1)) % 12 + (12 if m.group(3) == "pm" else 0)
    return f"{h:02d}:{m.group(2) or '00'}:00"

def events_ld(rows, city, url):
    items = []
    slug = url.rstrip("/").rsplit("/", 1)[-1]
    img = f"https://hope4you.au/share/{slug}.jpg" if os.path.exists(f"share/{slug}.jpg") else "https://hope4you.au/ads/carols-square.png"
    for r in rows:
        c, d, t, ev, org, trad, venue, sub, status, note, link = r
        if c != city or not status.startswith("Confirmed") or not re.match(r"\d{4}-\d{2}-\d{2}$", d or ""):
            continue
        tm = first_time(t)
        start = f"{d}T{tm}{OFFSET.get(city, '+11:00')}" if tm else d
        if tm:
            st = datetime.datetime.strptime(f"{d} {tm}", "%Y-%m-%d %H:%M:%S") + datetime.timedelta(minutes=90)
            end = st.strftime("%Y-%m-%dT%H:%M:%S") + OFFSET.get(city, '+11:00')
        else:
            end = d
        e = {"@type": "Event", "name": f"{ev}, {org}", "startDate": start, "endDate": end,
             "image": [img],
             "offers": {"@type": "Offer", "price": 0, "priceCurrency": "AUD", "availability": "https://schema.org/InStock",
                        "url": url, "validFrom": "2026-11-01"},
             "performer": {"@type": "PerformingGroup", "name": org},
             "eventStatus": "https://schema.org/EventScheduled",
             "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
             "location": {"@type": "Place", "name": org, "address": {"@type": "PostalAddress",
                 "streetAddress": venue, "addressLocality": sub, "addressCountry": "AU"}},
             "organizer": {"@type": "Organization", "name": org, **({"url": link} if link else {})},
             "isAccessibleForFree": True, "url": url,
             "description": (note + " " if note else "") + f"{ev} at {org}, {sub}. Times: {t}."}
        items.append(e)
    if not items:
        return ""
    blob = json.dumps({"@context": "https://schema.org", "@graph": items}, ensure_ascii=False).replace("</", "<\\/")
    return f'<script type="application/ld+json">{blob}</script>\n'

import html as _h
from datetime import date as _d
LIST_CSS = ".alllist{margin-top:1.5rem;border-top:1px solid var(--line);padding-top:1rem}.alllist summary{cursor:pointer;font-weight:600}.alllist ul{padding-left:1.1rem;margin:.6rem 0 0}.alllist li{margin:.35rem 0;font-size:14px}.alllist .small{display:block}.citylinks{display:flex;flex-wrap:wrap;gap:.4rem .9rem;padding:0;list-style:none}.alllist a{color:var(--ink)}"

def nice_date(d):
    try:
        x = _d.fromisoformat(d)
        return x.strftime("%a %-d %b")
    except Exception:
        return "Date to be confirmed"

def static_list(rows, city, label=None):
    mine = sorted([r for r in rows if r[0] == city], key=lambda r: (r[1] or "9999", r[4]))
    if not mine:
        return ""
    e = _h.escape
    items = []
    for c, d, t, ev, org, trad, venue, sub, status, note, link in mine:
        when = nice_date(d) + (f", {t}" if t else "")
        flag = "" if status.startswith("Confirmed") else " (times to be confirmed)"
        src = f' <a href="{e(link)}" rel="noopener">Details</a>' if link else ""
        items.append(f"<li><strong>{e(ev)}</strong>, {e(org)}. {e(when)}{flag}. {e(venue)}{', ' + e(sub) if sub else ''}.{src}</li>")
    return (f'<details class="alllist"><summary>Full list of carols and Christmas services {label or where(city)} ({len(mine)})</summary>'
            f'<ul>{"".join(items)}</ul></details>\n')

def city_links(cities):
    links = []
    for c in cities:
        links.append((slug(c), c))
        links += [(a["slug"], a["name"]) for a in AREAS if a["city"] == c]
    lis = "".join(f'<li><a href="/{s}/">{_h.escape(n)}</a></li>' for s, n in links)
    ask = '<p class="small">Is your church running carols or a Christmas service? <a href="https://m.me/hopeforyouau?ref=xmas26-church-listing" target="_blank" rel="noopener">Send us the details</a></p>'
    return f'<section class="alllist"><h2>Carols and Christmas services by city</h2><ul class="citylinks">{lis}</ul>{ask}</section>\n'

def add_section(body, extra_html):
    body = body.replace("</style>", LIST_CSS + "\n</style>", 1) if LIST_CSS not in body else body
    return body.replace("\n</main>", "\n" + extra_html + "</main>", 1)

BRAND_CSS = ".eyebrow.brand{display:flex;align-items:center;gap:.65rem}.eyebrow.brand img{width:36px;height:36px;border-radius:9px;flex:none;display:block}.eyebrow.brand .home-link{display:block;line-height:0;border-radius:9px}"

def brand(html):
    """Put the H4U badge beside the hero eyebrow. Safe to run twice."""
    if 'class="eyebrow brand"' in html:
        return html
    html = html.replace('<p class="eyebrow">Hope For You',
        '<p class="eyebrow brand"><a href="/" class="home-link" aria-label="Hope For You home"><img src="/h4u-badge.png" alt="" width="36" height="36"></a>Hope For You', 1)
    return html.replace("</style>", BRAND_CSS + "\n</style>", 1)

def page(body_src, **kw):
    body_src = brand(body_src)
    head_end = body_src.index("</style>") + len("</style>")
    out = HEAD.format(**kw) + body_src[:head_end] + "\n</head>\n<body>\n" + body_src[head_end:].lstrip("\n")
    if "</body>" not in out:
        out = out.rstrip("\n") + "\n</body>\n</html>\n"
    return out

rows = services(src)
home = page(add_section(src, city_links(cities)), url=SITE + "/", extra="",
    desc="Find carols nights and Christmas services at welcoming churches across Australia, and chat with the Hope For You team.",
    og_title="Find carols and Christmas services near you",
    og_desc="Free carols nights and Christmas services at welcoming churches across Australia. Search by suburb or postcode.")
for path in ["index.html"] + sys.argv[2:]:
    open(path, "w", encoding="utf-8").write(home)

urls = [SITE + "/"]
for c in cities:
    s, url = slug(c), f"{SITE}/{slug(c)}/"
    body = (src.replace("<title>Find a Christmas Service</title>",
                        f"<title>Christmas Eve and Christmas Day church services {where(c)} 2026 | Hope For You</title>", 1)
               .replace("<h1>Find a carols night or Christmas service near you</h1>",
                        f"<h1>Christmas Eve and Christmas Day services {where(c)}</h1>", 1))
    body = add_section(body, static_list(rows, c) + city_links(cities))
    html = page(body, url=url,
        extra=f'<script>window.INITIAL_CITY={json.dumps(c)};</script>\n' + events_ld(rows, c, url),
        desc=f"Christmas Eve (Thu 24 Dec) and Christmas Day (Fri 25 Dec) 2026 church services {where(c)}: times, maps and venues at welcoming churches. Free to attend, and we can help you go.",
        og_title=f"Christmas Eve and Christmas Day services {where(c)}",
        og_desc=f"Find a carols night or Christmas service {where(c)} this year. Search by suburb or postcode.")
    import os
    os.makedirs(s, exist_ok=True)
    open(f"{s}/index.html", "w", encoding="utf-8").write(html)
    urls.append(url)

for a in AREAS:
    url = f"{SITE}/{a['slug']}/"
    mine = area_rows(rows, a)
    body = (src.replace("<title>Find a Christmas Service</title>",
                        f"<title>Christmas Eve and Christmas Day church services in {a['name']} 2026 | Hope For You</title>", 1)
               .replace("<h1>Find a carols night or Christmas service near you</h1>",
                        f"<h1>Christmas Eve and Christmas Day services in {a['name']}</h1>", 1))
    body = add_section(body, static_list([[a["city"]] + r[1:] for r in mine], a["city"], a["where"]) + city_links(cities))
    html = page(body, url=url,
        extra=f'<script>window.INITIAL_CITY={json.dumps(a["city"])};window.INITIAL_Q={json.dumps(a["q"])};</script>\n' + events_ld(mine, a["city"], url),
        desc=a["desc"], og_title=f"Carols and Christmas services {a['where']}", og_desc=a["og_desc"])
    os.makedirs(a["slug"], exist_ok=True)
    open(f"{a['slug']}/index.html", "w", encoding="utf-8").write(html)
    urls.append(url)

today = date.today().isoformat()
open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
lines = ["# Hope For You: Christmas carols and services finder (Australia, 2026)", "",
    "> Free carols nights and Christmas church services across Australia, gathered in one place with dates, times, venues and links to each organiser's page. Run by Hope For You, a ministry of Media Impact International. People can chat with the team on Messenger (https://m.me/hopeforyouau) for help finding a welcoming church.", "",
    "Times are local to each city. Always check the organiser's linked page before going, as details can change.", "", "## City pages"]
for c in cities:
    lines.append(f"- [{c}]({SITE}/{slug(c)}/): {sum(1 for r in rows if r[0]==c)} carols nights and Christmas services {where(c)}")
    for a in AREAS:
        if a["city"] == c:
            lines.append(f"- [{a['name']}]({SITE}/{a['slug']}/): {len(area_rows(rows, a))} carols nights and Christmas services {a['where']} ({', '.join(a['suburbs'][:5])})")
lines += ["", "## Contact", "- Messenger: https://m.me/hopeforyouau", "- Instagram: https://ig.me/m/hopeforyouau"]
open("llms.txt", "w", encoding="utf-8").write("\n".join(lines) + "\n")
print(f"Built home + {len(cities)} city pages + {len(AREAS)} area pages")
