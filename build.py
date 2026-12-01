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
