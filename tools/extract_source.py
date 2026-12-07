"""Recover the finder source page from the built index.html, so the site can be
rebuilt without the original scratch file:
    python3 tools/extract_source.py index.html /tmp/finder.html
    python3 build.py /tmp/finder.html
"""
import re,sys
s=open(sys.argv[1],encoding='utf-8').read()
s=s[s.index("<title>"):]
s=s.replace("\n</head>\n<body>\n","\n",1)
s=re.sub(r'<section class="alllist"><h2>Carols and Christmas services by city</h2>.*?</section>\n','',s,flags=re.S)
LIST_CSS=".alllist{margin-top:1.5rem;border-top:1px solid var(--line);padding-top:1rem}.alllist summary{cursor:pointer;font-weight:600}.alllist ul{padding-left:1.1rem;margin:.6rem 0 0}.alllist li{margin:.35rem 0;font-size:14px}.alllist .small{display:block}.citylinks{display:flex;flex-wrap:wrap;gap:.4rem .9rem;padding:0;list-style:none}.alllist a{color:var(--ink)}"
s=s.replace(LIST_CSS+"\n","",1)
open(sys.argv[2],"w",encoding='utf-8').write(s)
