/* Le Colzotto des Champs : interactions (aucune dépendance). */
(function () {
  'use strict';
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* En-tête : ombre au défilement + bouton retour en haut */
  var header = $('.site-header'), toTop = $('.to-top'), ticking = false;
  function onScroll() {
    var y = window.scrollY;
    if (header) header.classList.toggle('is-scrolled', y > 8);
    if (toTop) toTop.classList.toggle('is-visible', y > 900);
    ticking = false;
  }
  window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();
  if (toTop) toTop.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: reduced ? 'auto' : 'smooth' });
    var skip = $('.skip'); if (skip) skip.focus({ preventScroll: true });
  });

  /* Menu mobile : ouverture, Échap, piège du focus, fermeture au clic */
  var menuBtn = $('.menu-btn'), menu = $('#menu-mobile');
  function setMenu(open) {
    if (!menuBtn || !menu) return;
    menuBtn.setAttribute('aria-expanded', open);
    menuBtn.setAttribute('aria-label', open ? 'Fermer le menu' : 'Ouvrir le menu');
    menu.classList.toggle('is-open', open);
    document.body.classList.toggle('menu-open', open);
    if (open) { var first = $('a', menu); if (first) first.focus(); } else if (menu.contains(document.activeElement)) menuBtn.focus();
  }
  if (menuBtn && menu) {
    menuBtn.addEventListener('click', function () { setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'); });
    menu.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    document.addEventListener('keydown', function (e) {
      if (!menu.classList.contains('is-open')) return;
      if (e.key === 'Escape') setMenu(false);
      if (e.key === 'Tab') {
        var f = [menuBtn].concat($$('a,button', menu)), i = f.indexOf(document.activeElement);
        if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
        else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus(); }
      }
    });
    window.matchMedia('(min-width: 1024px)').addEventListener('change', function (m) { if (m.matches) setMenu(false); });
  }

  /* Apparition des sections au défilement */
  var reveals = $$('.reveal');
  if ('IntersectionObserver' in window && !reduced) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('is-in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    reveals.forEach(function (el) { io.observe(el); });
  } else reveals.forEach(function (el) { el.classList.add('is-in'); });

  /* Sommaire : met en évidence la section en cours de lecture */
  var tocLinks = $$('.toc a[href^="#"]');
  if (tocLinks.length && 'IntersectionObserver' in window) {
    var map = {}, visible = {};
    tocLinks.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { visible[en.target.id] = en.isIntersecting; });
      var current = null;
      tocLinks.forEach(function (a) { var id = a.getAttribute('href').slice(1); if (!current && visible[id]) current = id; });
      if (current) tocLinks.forEach(function (a) { a.classList.toggle('is-active', a.getAttribute('href') === '#' + current); });
    }, { rootMargin: '-20% 0px -65% 0px' });
    Object.keys(map).forEach(function (id) { var h = document.getElementById(id); if (h) spy.observe(h); });
  }

  /* Recette : nombre de personnes */
  var out = $('#servings-out');
  if (out) {
    var base = +out.textContent, n = base;
    var fmt = function (x) { return (Math.round(x * 10) / 10).toLocaleString('fr-FR'); };
    var update = function () {
      out.textContent = n;
      $$('[data-servings-label]').forEach(function (e) { e.textContent = n; });
      $$('#ingredient-list [data-qty]').forEach(function (b) {
        var v = b.dataset.qty * n / base, unit = b.parentNode.querySelector('[data-unit]');
        b.textContent = fmt(v);
        if (unit) unit.textContent = v > 1 ? unit.dataset.many : unit.dataset.one;
      });
      $('[data-servings="-1"]').disabled = n <= 1;
      $('[data-servings="1"]').disabled = n >= 12;
    };
    $$('[data-servings]').forEach(function (btn) {
      btn.addEventListener('click', function () { n = Math.min(12, Math.max(1, n + +btn.dataset.servings)); update(); });
    });
    update();
  }
  var print = $('[data-print]'); if (print) print.addEventListener('click', function () { window.print(); });
  var reset = $('[data-reset]');
  if (reset) reset.addEventListener('click', function () {
    $$('#ingredient-list input').forEach(function (c) { c.checked = false; });
    $$('.steps > li.is-done').forEach(function (li) { toggleStep(li, false); });
  });

  /* Recette : étapes marquées comme faites */
  function toggleStep(li, done) {
    var b = $('.step-toggle', li);
    li.classList.toggle('is-done', done);
    if (b) { b.setAttribute('aria-pressed', done); b.textContent = done ? 'Annuler' : 'Marquer comme fait'; }
  }
  $$('.step-toggle').forEach(function (b) {
    b.addEventListener('click', function () { var li = b.closest('li'); toggleStep(li, !li.classList.contains('is-done')); });
  });

  /* Recette : minuteurs */
  $$('[data-timer]').forEach(function (btn) {
    var outT = btn.nextElementSibling, label = $('span', btn), initial = label.textContent, id = null, end = 0;
    var show = function (s) { outT.textContent = Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2); };
    var stop = function (msg) {
      clearInterval(id); id = null; btn.classList.remove('is-running'); label.textContent = initial; outT.textContent = msg || '';
    };
    btn.addEventListener('click', function () {
      if (id) { stop('Minuteur arrêté'); return; }
      end = Date.now() + btn.dataset.timer * 1000;
      btn.classList.add('is-running'); label.textContent = 'Arrêter';
      show(+btn.dataset.timer);
      id = setInterval(function () {
        var s = Math.max(0, Math.round((end - Date.now()) / 1000));
        if (s <= 0) { stop('Terminé !'); if (navigator.vibrate) navigator.vibrate(300); return; }
        show(s);
      }, 500);
    });
  });

  /* Quiz vrai ou faux */
  var quiz = $('#quiz');
  if (quiz) {
    var items = $$('.quiz-list li').map(function (li) {
      var ex = $('.ex', li).cloneNode(true), strong = $('strong', ex); if (strong) strong.remove();
      return { q: $('.q', li).textContent, a: li.dataset.answer, ex: ex.textContent.trim() };
    });
    var body = $('[data-quiz-body]', quiz), step = $('[data-quiz-step]', quiz), score = $('[data-quiz-score]', quiz), bar = $('.progress span', quiz);
    var i = 0, pts = 0;
    quiz.hidden = false;
    var icon = function (n) { return '<svg class="i" aria-hidden="true"><use href="/assets/icons.svg#' + n + '"/></svg>'; };
    var render = function () {
      bar.style.transform = 'scaleX(' + (i / items.length) + ')';
      score.textContent = 'Score : ' + pts;
      if (i >= items.length) {
        step.textContent = 'Terminé';
        var msg = pts >= 6 ? 'Bravo, vous maîtrisez le colzotto !' : pts >= 4 ? 'Pas mal ! La page sur le concept vous aidera à progresser.' : 'Un tour par la page sur le concept et la FAQ vous aidera.';
        body.innerHTML = '<div class="quiz__score"><p class="eyebrow" style="justify-content:center">Votre score</p><p class="big">' + pts + '<span style="font-size:.4em;color:var(--muted)"> / ' + items.length + '</span></p><p class="lead">' + msg + '</p>' +
          '<div class="btn-row"><button class="btn" type="button" data-restart>' + icon('refresh') + ' Rejouer</button><a class="btn btn--ghost" href="/recette">Voir la recette</a></div></div>';
        $('[data-restart]', body).addEventListener('click', function () { i = 0; pts = 0; render(); $('.answer-btn', body).focus(); });
        $('[data-restart]', body).focus();
        return;
      }
      var it = items[i];
      step.textContent = 'Question ' + (i + 1) + ' sur ' + items.length;
      body.innerHTML = '<p class="quiz__q">' + it.q + '</p><div class="quiz__answers"><button class="answer-btn" type="button" data-v="v">' + icon('check') + ' Vrai</button><button class="answer-btn" type="button" data-v="f">' + icon('x') + ' Faux</button></div><div class="quiz__feedback"></div>';
      $$('.answer-btn', body).forEach(function (b) {
        b.addEventListener('click', function () {
          var ok = b.dataset.v === it.a;
          if (ok) pts++;
          score.textContent = 'Score : ' + pts;
          $$('.answer-btn', body).forEach(function (x) {
            x.disabled = true;
            if (x.dataset.v === it.a) x.classList.add('is-right'); else if (x === b) x.classList.add('is-wrong'); else x.classList.add('is-faded');
          });
          bar.style.transform = 'scaleX(' + ((i + 1) / items.length) + ')';
          $('.quiz__feedback', body).innerHTML = '<div class="notice ' + (ok ? 'is-right' : 'is-wrong') + '">' + icon(ok ? 'check' : 'info') + '<p><strong>' + (ok ? 'Bonne réponse.' : 'Pas tout à fait.') + '</strong> ' + it.ex + '</p></div>' +
            '<button class="btn" type="button" data-next>' + (i + 1 < items.length ? 'Question suivante' : 'Voir mon score') + ' ' + icon('arrow-right') + '</button>';
          var next = $('[data-next]', body); next.focus();
          next.addEventListener('click', function () { i++; render(); var a = $('.answer-btn', body); if (a) a.focus(); });
        });
      });
    };
    render();
  }
})();
