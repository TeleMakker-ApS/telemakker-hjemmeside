/* BESOEGSMAALING MED POSTHOG, UDEN COOKIES.
   Data ligger hos PostHog i EU (Frankfurt). cookieless_mode "always" betyder,
   at der hverken saettes cookies eller gemmes noget i den besoegendes browser.
   Noeglen er offentlig og kan kun skrive data, saa den maa gerne ligge her.
   Skaermoptagelse er slaaet fra. Paa /proev/ skjules teksten i det, der
   klikkes paa, fordi siden kan vise, hvad den besoegende selv har skrevet. */
(function () {
  /* EGNE HAENDELSER: window.maal('navn'). Kun navnet sendes, aldrig det,
     den besoegende har skrevet. Kaldes den, foer PostHog er hentet, venter
     den i koeen. Er PostHog blokeret, sker der ingenting. */
  var koe = [], klar = false, talt = {};
  function send(navn) { try { window.posthog.capture(navn); } catch (f) {} }
  window.maal = function (navn, kunEnGang) {
    if (kunEnGang && talt[navn]) return;
    talt[navn] = true;
    if (klar) send(navn); else koe.push(navn);
  };
  document.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('a[href^="tel:"]')) window.maal('telefon_klik');
  });

  // Maal kun paa den rigtige side, ikke naar den aabnes lokalt.
  if (!/(^|\.)telemakker\.dk$/.test(location.hostname)) return;

  var s = document.createElement('script');
  s.src = 'https://eu-assets.i.posthog.com/static/array.js';
  s.async = true;
  s.crossOrigin = 'anonymous';
  s.onload = function () {
    if (!window.posthog || !window.posthog.init) return;
    window.posthog.init('phc_ur76nugHtS5gTQiwNr4GCyze6H5jF4mYxBJTYvTyyMon', {
      api_host: 'https://eu.i.posthog.com',
      ui_host: 'https://eu.posthog.com',
      cookieless_mode: 'always',
      disable_session_recording: true,
      disable_surveys: true,
      mask_all_text: location.pathname.indexOf('/proev') === 0
    });
    klar = true;
    koe.splice(0).forEach(send);
  };
  document.head.appendChild(s);
})();
