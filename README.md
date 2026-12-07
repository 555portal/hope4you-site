# hope4you-site

The Hope For You Christmas service finder: carols nights and Christmas services at welcoming churches across Australia, with Messenger and Instagram chat buttons to the Hope For You team.

- `index.html` is the whole site (listings are in the `SERVICES` array in the page script).
- Listings are refreshed daily from the Christmas 2026 services sheet.
- Hosted on GitHub Pages from the `main` branch.

## Analytics

Google Analytics 4 property "Hope For You (hope4you.au)", measurement ID `G-GTD9XWH7EC`. The tag is in the page head, and `analytics.js` sends these events:

- `chat_click` (channel messenger or instagram, placement hero, help_section or sticky_bar)
- `help_me_go` (the Messenger button on a listing, with the church in `link_ref`)
- `select_city`, `search`, `map_click`, `service_details_click`

Rebuild `index.html` after changing the finder source with `python3 build.py <christmas-finder.html>`, so the tag stays in.

## City pages

`build.py` also writes a page for every city in the finder's `MAIN_CITIES` and `REGIONAL_CITIES` lists (for example `/brisbane/`), with its own title and description and that city preselected, plus `sitemap.xml` and `robots.txt`. Add a city to one of those lists in the finder source and rebuild; its page appears automatically.

## Area pages

`/redcliffe/` is hand-made from `/brisbane/` (not written by `build.py`): it sets `window.INITIAL_Q="Redcliffe"` so the search box starts on Redcliffe Peninsula listings, and its JSON-LD and full list hold only Redcliffe Peninsula suburbs. Every page supports `window.INITIAL_Q`. If you rebuild with `build.py`, re-make this page and its sitemap, llms.txt and city-link entries.
