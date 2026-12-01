/* Google Analytics 4 for hope4you.au (property "Hope For You (hope4you.au)", G-GTD9XWH7EC).
   Page views, scrolls and outbound clicks come from GA4 enhanced measurement.
   This file adds named events for the actions that matter to the campaign. */
(function () {
  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;
  gtag('js', new Date());
  gtag('config', 'G-GTD9XWH7EC');

  function send(name, params) { try { window.gtag('event', name, params || {}); } catch (e) {} }

  function placement(a) {
    if (a.closest('.chatbar')) return 'sticky_bar';
    if (a.closest('#chat')) return 'help_section';
    if (a.closest('.talk')) return 'hero';
    if (a.closest('.card')) return 'listing';
    return 'other';
  }
  function refOf(href) {
    var m = /[?&]ref=([^&]+)/.exec(href);
    return m ? decodeURIComponent(m[1]) : '';
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) {
      var chip = e.target.closest && e.target.closest('#cities .chip:not(.more)');
      if (chip) send('select_city', { city: chip.textContent.trim() });
      return;
    }
    var href = a.href;
    if (/^https:\/\/m\.me\//.test(href)) {
      var where = placement(a);
      send(where === 'listing' ? 'help_me_go' : 'chat_click', {
        channel: 'messenger', placement: where, link_ref: refOf(href)
      });
    } else if (/^https:\/\/ig\.me\//.test(href)) {
      send('chat_click', { channel: 'instagram', placement: placement(a) });
    } else if (/google\.com\/maps/.test(href)) {
      send('map_click', { placement: placement(a) });
    } else if (a.classList.contains('small') && a.closest('.card')) {
      send('service_details_click', { link_url: href });
    }
  }, true);

  /* Search: send what was typed once the person pauses (suburb, postcode or church name). */
  var t = null;
  document.addEventListener('input', function (e) {
    if (!e.target || e.target.id !== 'q') return;
    clearTimeout(t);
    var v = e.target.value.trim();
    if (v.length < 3) return;
    t = setTimeout(function () { send('search', { search_term: v.slice(0, 40) }); }, 1500);
  });
})();

/* Meta Pixel for hope4you.au: PageView on each visit, Contact when someone taps a chat or Help me go button. */
(function () {
  var PIXEL_ID = '4563452633970459';
  if (!/^\d+$/.test(PIXEL_ID)) return;
  !function(f,b,e,v,n,t,s){if(f.fbq)return;n=f.fbq=function(){n.callMethod?n.callMethod.apply(n,arguments):n.queue.push(arguments)};if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';n.queue=[];t=b.createElement(e);t.async=!0;t.src=v;s=b.getElementsByTagName(e)[0];s.parentNode.insertBefore(t,s)}(window,document,'script','https://connect.facebook.net/en_US/fbevents.js');
  fbq('init', PIXEL_ID);
  fbq('track', 'PageView');
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href]');
    if (!a) return;
    if (/^https:\/\/(m|ig)\.me\//.test(a.href)) {
      try { fbq('track', 'Contact', { content_name: a.closest('.card') ? 'help_me_go' : 'chat_click' }); } catch (err) {}
    }
  }, true);
})();
