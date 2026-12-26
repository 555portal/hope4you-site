"""Design update, 7 Dec 2026 (Ben approved 1 to 5). Idempotent: safe to run again
on any built page, e.g. after a rebuild with build.py:
    python3 tools/design_v2.py index.html */index.html
1. Phones: search and city chips come straight after the heading; the hero chat
   buttons sit side by side below them, so a listing shows on the first screen.
2. Cards: one row of actions (Help me go, Map, Share, Details).
3. City pages: the intro names the city instead of "across Australia".
4. Filter chips stay visible on phones (one scrollable row).
5. Help box no longer promises to tell the church you're coming.
"""
import re, sys

MARK = "/* design v2 */"
CSS = MARK + """
.btn-share svg{width:16px;height:16px;flex:none}
.actions .small{margin-left:2px}
@media (max-width:560px){
 .hero{padding-top:calc(env(safe-area-inset-top,0px) + 1.25rem);padding-bottom:1.1rem}
 .hero .wrap{display:flex;flex-direction:column}
 .hero .eyebrow{order:0}.hero h1{order:1;font-size:1.85rem;margin:.35rem 0 .75rem}
 .hero .search{order:2}.hero .chips{order:3}
 .hero .lede{order:4;font-size:14px;margin:.9rem 0 .6rem}
 .hero .talk{order:5;margin:0;gap:6px}
 .hero .talk-label{display:none}
 .hero .talk-row{flex-wrap:nowrap;gap:8px}
 .hero .talk-row .btn-chat{flex:1 1 0;font-size:14px;padding:.6rem .5rem}
 main{padding-top:1rem}
 .bar{margin-bottom:.4rem}
 .kinds{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;margin:0 -16px;padding:2px 16px 4px;width:calc(100% + 32px);-webkit-mask-image:linear-gradient(90deg,#000 88%,transparent);mask-image:linear-gradient(90deg,#000 88%,transparent)}
 .kinds::-webkit-scrollbar{display:none}
 .kinds .chip{flex:none}
 .day{margin-top:1.2rem}
 .card{padding:12px 14px}
 .actions{flex-wrap:nowrap;gap:6px}
 .actions .btn{padding:.55rem .75rem}
}
"""
SHARE_OLD = 'const sh=el("button",{class:"btn btn-ghost btn-share",type:"button",text:"Send to a friend"});'
SHARE_NEW = ('const sh=el("button",{class:"btn btn-ghost btn-share",type:"button","aria-label":"Send to a friend",text:"Share"});'
             'sh.insertAdjacentHTML("afterbegin",\'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7"/><path d="M16 6l-4-4-4 4"/><path d="M12 2v13"/></svg>\');')
DETAILS = 'const u=safeUrl(s.url); if(u) acts.append(el("a",{class:"small",href:u,target:"_blank",rel:"noopener",text:"Details"}));'
HELP_OLD = "We'll find a welcoming church near you and can let them know you're coming."
HELP_NEW = "We'll help you find a welcoming church near you."
LEDE_OLD = "Churches across Australia are opening their doors this Christmas. Search your city, suburb or postcode, and if you'd like, we'll help you go."

for f in sys.argv[1:]:
    s = open(f, encoding="utf-8").read()
    o = s
    if MARK not in s:
        s = s.replace("</style>", CSS + "</style>", 1)
    if SHARE_OLD in s:
        s = s.replace(SHARE_OLD, SHARE_NEW, 1)
        # Details link after Share, so the buttons line up first
        s = s.replace(DETAILS + "\n", "", 1)
        s = s.replace("acts.append(sh);", "acts.append(sh);\n  " + DETAILS, 1)
    s = s.replace(HELP_OLD, HELP_NEW)
    m = re.search(r"<h1>Carols nights and Christmas services (in|on the) ([^<]+)</h1>", s)
    if m and LEDE_OLD in s:
        s = s.replace(LEDE_OLD, f"Churches {m.group(1)} {m.group(2)} are opening their doors this Christmas. Search your suburb or postcode, and if you'd like, we'll help you go.", 1)
    if s != o:
        open(f, "w", encoding="utf-8").write(s)
        print("updated", f)
