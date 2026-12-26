/* Story player, church search and the chat bar for hope4you.au. */
{
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const track = (name, params) => { try { window.gtag && window.gtag('event', name, params); } catch (e) {} };

  /* Chat bar: only while no other chat buttons are on screen */
  const bar = $('.chatbar'), spots = $$('.talk,#chat .btns');
  if (bar && spots.length && 'IntersectionObserver' in window) {
    const seen = new Set();
    const io = new IntersectionObserver(es => {
      es.forEach(e => e.isIntersecting ? seen.add(e.target) : seen.delete(e.target));
      bar.classList.toggle('on', !seen.size);
    });
    spots.forEach(s => io.observe(s));
  } else if (bar) bar.classList.add('on');

  /* Story player */
  const dlg = $('#player');
  if (dlg && dlg.showModal) {
    const v = $('video', dlg);
    let marks = [], top = 0;
    const pct = () => v.duration ? Math.round(100 * top / v.duration) : 0;
    v.addEventListener('timeupdate', () => {
      top = Math.max(top, v.currentTime);
      while (marks.length && pct() >= marks[0]) track('story_progress', { story: dlg.dataset.id, percent: marks.shift() });
    });
    v.addEventListener('error', () => { if (v.getAttribute('src')) track('story_error', { story: dlg.dataset.id }); });
    $$('.story').forEach(a => a.addEventListener('click', e => {
      e.preventDefault();
      const id = a.dataset.id;
      v.poster = $('img', a).src; v.src = a.href;
      $('h2', dlg).textContent = `${a.dataset.name}'s story`;
      $('.about', dlg).textContent = a.dataset.about;
      const m = $('.fb', dlg); m.href = m.href.replace(/ref=.*/, 'ref=web-story-' + id);
      dlg.dataset.id = id; dlg.showModal();
      v.play().catch(() => {});
      marks = [25, 50, 75]; top = 0;
      track('story_play', { story: id });
      try { window.fbq && window.fbq('track', 'ViewContent', { content_name: 'story' }); } catch (err) {}
    }));
    v.addEventListener('ended', () => track('story_complete', { story: dlg.dataset.id }));
    dlg.addEventListener('close', () => { track('story_close', { story: dlg.dataset.id, percent: pct(), seconds: Math.round(top) }); v.pause(); v.removeAttribute('src'); v.load(); });
    $('.close', dlg).addEventListener('click', () => dlg.close());
    dlg.addEventListener('click', e => { if (e.target === dlg) dlg.close(); });
  }

  /* Postcode to the nearest city we list */
  const RANGES = [[4550,4575,'Sunshine Coast'],[4208,4230,'Gold Coast'],[4270,4275,'Gold Coast'],[2280,2308,'Newcastle'],[2320,2323,'Newcastle'],[2250,2263,'Central Coast'],[2500,2535,'Wollongong'],[3211,3228,'Geelong'],[4810,4819,'Townsville'],[4865,4879,'Cairns'],[4350,4352,'Toowoomba'],[3350,3357,'Ballarat'],[3550,3556,'Bendigo'],[7248,7277,'Launceston'],[2640,2641,'Albury-Wodonga'],[3689,3691,'Albury-Wodonga'],[4740,4751,'Mackay'],[4700,4714,'Rockhampton'],[6229,6236,'Bunbury'],[4670,4670,'Bundaberg'],[2450,2456,'Coffs Harbour'],[4650,4655,'Hervey Bay'],[2650,2652,'Wagga Wagga'],[3496,3505,'Mildura'],[2600,2618,'Canberra'],[2900,2920,'Canberra'],[800,999,'Darwin'],[1000,2999,'Sydney'],[3000,3999,'Melbourne'],[4000,4999,'Brisbane'],[5000,5999,'Adelaide'],[6000,6999,'Perth'],[7000,7999,'Hobart']];
  const byPostcode = q => { const n = +q, r = RANGES.find(([a, b]) => n >= a && n <= b); return r ? r[2] : null; };
  const el = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text) x.textContent = text; return x; };

  const q = $('#q'), found = $('.found'), form = $('form.search');
  if (form) form.addEventListener('submit', e => { e.preventDefault(); const a = found && $('a[href]:not([target])', found); if (a) a.click(); else q.blur(); });

  /* Home: results under the search box. PLACES is [label, city, page, kind]. */
  if (q && found && window.PLACES) {
    const show = () => {
      const s = q.value.trim().toLowerCase(); found.replaceChildren();
      if (s.length < 2) return;
      let hits = [];
      if (/^\d+$/.test(s)) {
        if (s.length < 4 && !(s.length === 3 && +s >= 800)) return;
        const c = byPostcode(s), p = c && window.PLACES.find(x => x[3] === 'city' && x[0] === c);
        if (p) hits = [[p[0], 'Nearest city we list to ' + s, p[2]]];
      } else {
        const rank = x => x[0].toLowerCase().startsWith(s) ? 0 : 1;
        hits = window.PLACES.filter(x => x[0].toLowerCase().includes(s)).sort((a, b) => rank(a) - rank(b)).slice(0, 6)
          .map(x => [x[0], x[3] === 'city' ? 'See churches' : 'In ' + x[1], x[3] === 'city' ? x[2] : x[2] + '?q=' + encodeURIComponent(x[0])]);
      }
      hits.forEach(([t, sub, href]) => { const li = el('li'), a = el('a'); a.href = href; a.append(el('b', '', t), el('span', '', sub)); li.append(a); found.append(li); });
      if (!hits.length) {
        const li = el('li', 'none', "We don't have a church listed there yet. "), a = el('a', '', 'Message us and we\u2019ll help you find one');
        a.href = 'https://m.me/hopeforyouau?ref=web-search-none'; a.target = '_blank'; a.rel = 'noopener';
        a.style.cssText = 'display:inline;padding:0;text-decoration:underline'; li.append(a); found.append(li);
      }
    };
    q.addEventListener('input', show); show();
  }

  /* City pages: filter the list */
  const list = $('.list');
  if (q && list) {
    const cards = $$('.card', list), count = $('#count'), none = $('.empty'), total = cards.length;
    const filter = () => {
      const s = q.value.trim().toLowerCase(); let n = 0;
      cards.forEach(c => { const ok = !s || c.dataset.find.includes(s); c.hidden = !ok; if (!ok) c.style.display = 'none'; else { c.style.display = ''; n++; } });
      count.textContent = s ? `${n} of ${total} churches` : `${total} ${total === 1 ? 'church' : 'churches'}`;
      none.hidden = n > 0;
    };
    try { q.value = new URLSearchParams(location.search).get('q') || ''; } catch (e) {}
    q.addEventListener('input', filter); filter();
  }
}
