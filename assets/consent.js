/* Mesure d'audience Google Analytics 4, soumise au consentement (règles CNIL).
   Rien n'est chargé chez Google tant que le visiteur n'a pas cliqué « Accepter ».
   Le choix est gardé 13 mois, puis redemandé. « Gérer les cookies » en pied de page permet de le changer. */
(function () {
  var ID = 'G-4P1TRL20WW', KEY = 'colzotto-consent', MAX_AGE = 395 * 864e5; // 13 mois
  var started = false;

  function gtag() { window.dataLayer.push(arguments); }
  function start() {
    if (started) return;
    started = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = gtag;
    gtag('consent', 'default', { analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
    gtag('js', new Date());
    gtag('config', ID, { allow_google_signals: false, allow_ad_personalization_signals: false });
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
    document.head.appendChild(s);
  }
  function wipe() {
    if (started) gtag('consent', 'update', { analytics_storage: 'denied' });
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim();
      if (n === '_ga' || n.indexOf('_ga_') === 0) {
        ['', '; domain=' + location.hostname, '; domain=.' + location.hostname.replace(/^www\./, '')].forEach(function (d) {
          document.cookie = n + '=; Max-Age=0; path=/' + d;
        });
      }
    });
  }
  function read() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY));
      if (v && Date.now() - v.t < MAX_AGE) return v.c;
    } catch (e) {}
    return null;
  }
  function save(choice) {
    try { localStorage.setItem(KEY, JSON.stringify({ c: choice, t: Date.now() })); } catch (e) {}
    if (choice === 'yes') start(); else wipe();
    close();
  }
  function close() {
    var p = document.getElementById('cc');
    if (p) p.remove();
  }
  function open() {
    close();
    var p = document.createElement('section');
    p.id = 'cc';
    p.className = 'cc';
    p.setAttribute('role', 'dialog');
    p.setAttribute('aria-labelledby', 'cc-t');
    p.innerHTML = '<div class="cc-in"><p class="cc-h" id="cc-t">Mesure d’audience</p>' +
      '<p>Avec votre accord, Google Analytics mesure la fréquentation du site (pages vues, type d’appareil). Aucune publicité, aucun suivi tant que vous n’avez pas accepté. ' +
      '<a href="/mentions-legales#cookies">En savoir plus</a></p></div>' +
      '<div class="cc-b"><button class="btn" type="button" data-c="no">Refuser</button><button class="btn" type="button" data-c="yes">Accepter</button></div>';
    p.addEventListener('click', function (e) { var c = e.target.getAttribute('data-c'); if (c) save(c); });
    document.body.appendChild(p);
    p.querySelector('[data-c="no"]').focus({ preventScroll: true });
  }

  var choice = read();
  if (choice === 'yes') start();
  else if (choice !== 'no') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', open); else open();
  }
  document.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('[data-cookies]')) { e.preventDefault(); open(); }
  });
})();
