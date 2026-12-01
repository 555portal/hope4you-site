"""Build the site from the finder source page.

Usage: python3 build.py <christmas-finder.html> [extra output path]
Writes index.html, one page per city at /<city-slug>/ (city preselected,
own title and description), sitemap.xml and robots.txt.
"""
import json, re, sys
from datetime import date

SITE = "https://hope4you.au"

HEAD = """<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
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
{extra}"""

def where(c):
    return f"on the {c}" if c.endswith("Coast") else f"in {c}"

def slug(c):
    return re.sub(r"[^a-z0-9]+", "-", c.lower()).strip("-")

src = open(sys.argv[1], encoding="utf-8").read()
src = src.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
src = src.replace("body{background:var(--bg)", "body{margin:0;background:var(--bg)", 1)
cities = sum((json.loads(re.search(r"const %s=(\[[^\]]*\]);" % n, src).group(1)) for n in ("MAIN_CITIES", "REGIONAL_CITIES")), [])

def page(body_src, **kw):
    head_end = body_src.index("</style>") + len("</style>")
    out = HEAD.format(**kw) + body_src[:head_end] + "\n</head>\n<body>\n" + body_src[head_end:].lstrip("\n")
    if "</body>" not in out:
        out = out.rstrip("\n") + "\n</body>\n</html>\n"
    return out

home = page(src, url=SITE + "/", extra="",
    desc="Find carols nights and Christmas services at welcoming churches across Australia, and chat with the Hope For You team.",
    og_title="Find carols and Christmas services near you",
    og_desc="Free carols nights and Christmas services at welcoming churches across Australia. Search by suburb or postcode.")
for path in ["index.html"] + sys.argv[2:]:
    open(path, "w", encoding="utf-8").write(home)

urls = [SITE + "/"]
for c in cities:
    s, url = slug(c), f"{SITE}/{slug(c)}/"
    body = (src.replace("<title>Find a Christmas Service</title>",
                        f"<title>Carols and Christmas services {where(c)} 2026 | Hope For You</title>", 1)
               .replace("<h1>Find a carols night or Christmas service near you</h1>",
                        f"<h1>Carols nights and Christmas services {where(c)}</h1>", 1))
    html = page(body, url=url,
        extra=f'<script>window.INITIAL_CITY={json.dumps(c)};</script>\n',
        desc=f"Christmas 2026 carols nights and church services {where(c)}: dates, times and venues at welcoming churches. Free to attend, and we can help you go.",
        og_title=f"Carols and Christmas services {where(c)}",
        og_desc=f"Find a carols night or Christmas service {where(c)} this year. Search by suburb or postcode.")
    import os
    os.makedirs(s, exist_ok=True)
    open(f"{s}/index.html", "w", encoding="utf-8").write(html)
    urls.append(url)

today = date.today().isoformat()
open("sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(f"Built home + {len(cities)} city pages")
