/* Google Analytics 4 for hope4you.au (property "Hope For You (hope4you.au)", G-GTD9XWH7EC).
   Page views, scrolls and outbound clicks come from GA4 enhanced measurement.
   This file adds named events for the actions that matter to the campaign. */
(function () {
  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;
  /* Crisis numbers in the safety strip: nobody's tap on them is recorded, by us, Google or Meta.
     This runs first and hides the tap from every other listener; the call or text still opens. */
  window.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('a[href^="tel:"],a[href^="sms:"]')) e.stopImmediatePropagation();
  }, true);

  /* Every event carries the kind of page (content group) and the city, for example city / brisbane. */
  var page = location.pathname.replace(/^\/|\/(index\.html)?$/g, '');
  gtag('js', new Date());
  gtag('config', 'G-GTD9XWH7EC', { content_group: page ? 'city' : 'home', page_city: page || '(home)' });

  function send(name, params) { try { window.gtag('event', name, params || {}); } catch (e) {} }

  function placement(a) {
    if (a.closest('.chatbar')) return 'sticky_bar';
    if (a.closest('#player')) return 'story';
    if (a.closest('#chat')) return 'help_section';
    if (a.closest('.talk')) return 'hero';
    if (a.closest('.card')) return 'listing';
    if (a.closest('.found')) return 'search_no_results';
    return 'other';
  }
  function story() { var d = document.getElementById('player'); return d && d.open ? d.dataset.id : ''; }
  function refOf(href) {
    var m = /[?&]ref=([^&]+)/.exec(href);
    return m ? decodeURIComponent(m[1]) : '';
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    if (a.closest('#cities')) send('select_city', { city: a.textContent.trim() });
    if (a.closest('.nav') && !a.classList.contains('logo')) send('menu_click', { link_name: a.textContent.trim() });
    if (a.closest('.found') && a.target !== '_blank') {
      send('search_select', { result: a.querySelector('b').textContent.slice(0, 60), search_term: document.getElementById('q').value.trim().slice(0, 40) });
    }
    var href = a.href;
    if (/ref=web-church-listing/.test(href)) {
      send('list_church_click'); /* a church asking to be listed, not a seeker */
    } else if (/^https:\/\/m\.me\//.test(href)) {
      var where = placement(a);
      send(where === 'listing' ? 'help_me_go' : 'chat_click', {
        channel: 'messenger', placement: where, link_ref: refOf(href), story: story()
      });
    } else if (/^https:\/\/ig\.me\//.test(href)) {
      send('chat_click', { channel: 'instagram', placement: placement(a), story: story() });
    } else if (/google\.com\/maps/.test(href)) {
      send('map_click', { placement: placement(a) });
    } else if (a.classList.contains('small') && a.closest('.card')) {
      send('service_details_click', { link_url: href });
    }
    /* Soft church connection (Ben, 2 Dec): someone took a church's details from a listing,
       by opening its page, its map or asking us to help them go. One event so GA can count people. */
    var card = a.closest('.card');
    if (card) {
      var act = /^https:\/\/(m|ig)\.me\//.test(href) ? 'help_me_go' : /google\.com\/maps/.test(href) ? 'map' : a.classList.contains('small') ? 'church_page' : '';
      if (act) {
        var org = card.querySelector('.org'), meta = card.querySelector('.meta span:last-child');
        send('church_connect', { connect_action: act, church: org ? org.textContent.split(' \u00b7 ')[0].slice(0, 90) : '',
          suburb: meta ? meta.textContent.split(', ').pop().slice(0, 60) : '' });
        try { if (window.fbq) fbq('track', 'FindLocation', { content_name: act }); } catch (err) {}
      }
    }
  }, true);

  /* Search: send what was typed once the person pauses (suburb, postcode or church name). */
  var t = null;
  document.addEventListener('input', function (e) {
    if (!e.target || e.target.id !== 'q') return;
    clearTimeout(t);
    var v = e.target.value.trim();
    if (v.length < 3) return;
    t = setTimeout(function () { 
      var home = document.querySelector('.found');
      var hits = home ? home.querySelectorAll('a:not([target])').length : document.querySelectorAll('.list .card:not([hidden])').length;
      send('search', { search_term: v.slice(0, 40), results: hits });
      if (!hits) send('search_no_results', { search_term: v.slice(0, 40) });
    }, 1500);
  });

  /* Which parts of the page people reach: stories, chat, church (once each per visit to the page). */
  document.addEventListener('DOMContentLoaded', function () {
    if (!('IntersectionObserver' in window)) return;
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (x) { if (x.isIntersecting) { io.unobserve(x.target); send('section_view', { section: x.target.id || 'other_places' }); } });
    }, { rootMargin: '0px 0px -35% 0px' });
    document.querySelectorAll('#stories,#chat,section.church').forEach(function (s) { io.observe(s); });
  });
})();

/* Meta Pixel for hope4you.au: PageView on each visit, Contact when someone taps a chat or Help me go button,
   FindLocation for a church's details, ViewContent for a story (site.js). Meta is never told which story or what was searched. */
(function () {
  var PIXEL_ID = '2101813130477473';
  if (!/^\d+$/.test(PIXEL_ID)) return;
  !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
  fbq('init', PIXEL_ID);
  fbq('track', 'PageView');
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    if (/^https:\/\/(m|ig)\.me\//.test(a.href) && !/ref=web-church-listing/.test(a.href)) {
      try { fbq('track', 'Contact', { content_name: a.closest('.card') ? 'help_me_go' : 'chat_click' }); } catch (err) {}
    }
  }, true);
})();
