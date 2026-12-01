"""Build index.html from the finder source page.

Usage: python3 build.py <christmas-finder.html> [extra output path]
Adds the doctype, head metadata and Google Analytics tag around the source.
"""
import sys

HEAD = """<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="description" content="Find carols nights and Christmas services at welcoming churches across Australia, and chat with the Hope For You team.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://hope4you.au/">
<meta property="og:title" content="Find carols and Christmas services near you">
<meta property="og:description" content="Free carols nights and Christmas services at welcoming churches in every capital city. Search by suburb or postcode.">
<meta property="og:image" content="https://hope4you.au/ads/carols-square.png">
<meta property="og:image:width" content="1080">
<meta property="og:image:height" content="1080">
<meta name="twitter:card" content="summary_large_image">
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-GTD9XWH7EC"></script>
<script src="/analytics.js"></script>
"""

src = open(sys.argv[1], encoding="utf-8").read()
src = src.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
src = src.replace("body{background:var(--bg)", "body{margin:0;background:var(--bg)", 1)
head_end = src.index("</style>") + len("</style>")
out = HEAD + src[:head_end] + "\n</head>\n<body>\n" + src[head_end:].lstrip("\n")
if "</body>" not in out:
    out = out.rstrip("\n") + "\n</body>\n</html>\n"
for path in ["index.html"] + sys.argv[2:]:
    open(path, "w", encoding="utf-8").write(out)
