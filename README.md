# hope4you-site

hope4you.au, the year-round home of Hope For You: true stories, Messenger and Instagram chat, and help finding a church. Hosted on GitHub Pages from `main`.

## Build

    python3 build.py                  # writes the live pages in place
    python3 build.py --preview DIR    # private copy: relative links, no analytics or Meta Pixel

- `data/stories.json`: the story tiles on the homepage. Each needs `stories/<id>.mp4` (720x1280, captions burned in) and `stories/<id>.jpg` (600x720).
- `data/churches.json`: the churches on the city pages. Only ACC churches, Disciple Makers partners and MII partner churches are listed. Leave `address` empty when a church meets in a hired venue.
- `build.py`: page templates, city list and area pages (Redcliffe, North Shore). It also writes `sitemap.xml`, `robots.txt` and `llms.txt`.
- `site.css`, `site.js`: shared styles, story player and church search.

Never delete `googleffcfc88f95591780.html` (Google Search Console verification). Keep every city address: people arrive on them from Google.

## Analytics

GA4 property "Hope For You (hope4you.au)", `G-GTD9XWH7EC`. `analytics.js` sends:

- `chat_click` (channel, placement, link_ref, story), `help_me_go`, `map_click`, `service_details_click` (a church's website link), `church_connect` (connect_action, church, suburb)
- `search` (search_term, results), `search_no_results`, `search_select` (result), `select_city`
- `section_view` (stories, chat, church), `menu_click`, `list_church_click` (a church asking to be listed, kept out of `chat_click`)

`site.js` sends `story_play`, `story_progress` (25, 50, 75 percent), `story_complete`, `story_close` (percent and seconds reached) and `story_error`, each with `story`.
Every event also carries `content_group` (home or city) and `page_city`. A new parameter only shows in GA reports once it is registered in GA under Admin, Custom definitions.

The Meta Pixel gets PageView, Contact (chat taps), FindLocation (a church's details) and ViewContent (a story, without saying which). Taps on the crisis numbers are deliberately not recorded anywhere.

The names shared with Christmas 2026 are unchanged, so existing reports keep working. Messenger links use `ref=web-...` (Christmas used `xmas26-...`).

## Bringing the service finder back (Easter)

The Christmas 2026 finder is in `archive/christmas-2026/`: `finder.html` (source page with all listings), `listings.json` (the 492 listings), and its `build.py` and `tools/`. The live site as it was is commit `fc6a6f6`. The old `build.py` writes to the same addresses as this site, so change its output folder before running it.
