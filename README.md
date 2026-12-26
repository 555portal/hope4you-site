# hope4you-site

hope4you.au, the year-round home of Hope For You: true stories, Messenger and Instagram chat, and help finding a church. Hosted on GitHub Pages from `main`.

## Build

    python3 build.py                  # writes the live pages in place
    python3 build.py --preview DIR    # private copy: relative links, no analytics or Meta Pixel

- `data/stories.json`: the story tiles on the homepage. Each needs `stories/<id>.mp4` (720x1280, captions burned in) and `stories/<id>.jpg` (600x720).
- `data/churches.json`: the churches on the city pages. Leave `address` empty when a church meets in a hired venue.
- `build.py`: page templates, city list and area pages (Redcliffe, North Shore). It also writes `sitemap.xml`, `robots.txt` and `llms.txt`.
- `site.css`, `site.js`: shared styles, story player and church search.

Never delete `googleffcfc88f95591780.html` (Google Search Console verification). Keep every city address: people arrive on them from Google.

## Analytics

GA4 property "Hope For You (hope4you.au)", `G-GTD9XWH7EC`. `analytics.js` sends:

- `chat_click` (placement hero, story, help_section or sticky_bar), `help_me_go`, `map_click`, `service_details_click` (a church's website link), `church_connect`
- `select_city`, `search`

`site.js` sends `story_play` and `story_complete`. The names shared with Christmas 2026 are unchanged, so existing reports keep working. Messenger links use `ref=web-...` (Christmas used `xmas26-...`).

## Bringing the service finder back (Easter)

The Christmas 2026 finder is in `archive/christmas-2026/`: `finder.html` (source page with all listings), `listings.json` (the 492 listings), and its `build.py` and `tools/`. The live site as it was is commit `fc6a6f6`. The old `build.py` writes to the same addresses as this site, so change its output folder before running it.
