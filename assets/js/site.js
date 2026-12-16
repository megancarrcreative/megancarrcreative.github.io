// Megan Carr portfolio — page behavior (fades, mobile menu, grids, lightbox).
(function () {
  var body = document.body;
  var html = document.documentElement;

  // ---------- page fade in / out ----------
  function fadeIn() {
    body.classList.remove('transition-out');
    body.classList.add('transition-in');
  }
  fadeIn();
  window.addEventListener('pageshow', function (e) { if (e.persisted) fadeIn(); });

  document.addEventListener('click', function (e) {
    var a = e.target.closest('a');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    var href = a.getAttribute('href');
    if (!href || href.charAt(0) === '#' || a.target === '_blank' || /^(mailto|tel):/.test(href)) return;
    var url = new URL(a.href, location.href);
    if (url.origin !== location.origin) return;
    e.preventDefault();
    body.classList.remove('transition-in');
    body.classList.add('transition-out');
    setTimeout(function () { location.href = a.href; }, 250);
  });

  // ---------- mobile menu ----------
  var burger = document.querySelector('.hamburger-click-area');
  var closer = document.querySelector('.close-responsive-click-area');
  if (burger) burger.addEventListener('click', function () { body.classList.add('show-responsive-nav'); });
  if (closer) closer.addEventListener('click', function () { body.classList.remove('show-responsive-nav'); });

  // ---------- back to top ----------
  document.querySelectorAll('.back-to-top-fixed').forEach(function (b) {
    b.addEventListener('click', function (e) { e.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }); });
  });

  // ---------- covers on touch screens: first tap shows the hover state ----------
  document.querySelectorAll('.project-cover').forEach(function (c) {
    c.addEventListener('touchstart', function () {
      document.querySelectorAll('.project-cover.touch-hover').forEach(function (o) { if (o !== c) o.classList.remove('touch-hover'); });
      c.classList.add('touch-hover');
    }, { passive: true });
  });

  // ---------- justified grids with a "max images per row" setting ----------
  function layoutGrids() {
    document.querySelectorAll('.grid--main').forEach(function (grid) {
      var max = parseInt((grid.getAttribute('data-grid-max-images') || '').trim(), 10);
      var items = Array.prototype.slice.call(grid.querySelectorAll('.grid__item-container'));
      if (!max) {
        // no row limit: rows form naturally; on narrow screens shrink every image
        // by the same factor so rows keep the same images as on a desktop screen
        var scale = Math.min(1, grid.getBoundingClientRect().width / 1419);
        items.forEach(function (it) {
          if (!it.dataset.baseWidth) it.dataset.baseWidth = parseFloat(it.style.width);
          it.style.width = (it.dataset.baseWidth * scale) + 'px';
        });
        return;
      }
      var gap = parseFloat(getComputedStyle(grid.parentNode).getPropertyValue('--gap')) || 8;
      var rowWidth = grid.getBoundingClientRect().width;
      for (var i = 0; i < items.length; i += max) {
        var row = items.slice(i, i + max);
        var ratios = row.map(function (it) { return it.dataset.width / it.dataset.height; });
        var sum = ratios.reduce(function (a, b) { return a + b; }, 0);
        var free = rowWidth - gap * row.length;
        row.forEach(function (it, k) {
          it.style.width = Math.floor(free * ratios[k] / sum) + 'px';
          it.style.flexGrow = ratios[k];
        });
      }
    });
  }
  layoutGrids();
  var resizeTimer;
  window.addEventListener('resize', function () { clearTimeout(resizeTimer); resizeTimer = setTimeout(layoutGrids, 100); });

  // ---------- lightbox ----------
  var imgs = Array.prototype.slice.call(document.querySelectorAll('[data-full]'));
  if (!imgs.length) return;
  var arrow = function (d) {
    return '<svg width="60" height="60" viewBox="0 0 60 60"><circle class="lb-bg" cx="30" cy="30" r="30"/>' +
      '<path class="lb-arrow" d="' + (d === 'prev' ? 'M34 18 22 30l12 12 2-2-10-10 10-10z' : 'M26 18l12 12-12 12-2-2 10-10-10-10z') + '"/></svg>';
  };
  var lb = document.createElement('div');
  lb.id = 'lightbox';
  lb.innerHTML =
    '<button class="lb-control lb-prev" aria-label="Previous">' + arrow('prev') + '</button>' +
    '<img alt="">' +
    '<button class="lb-control lb-next" aria-label="Next">' + arrow('next') + '</button>' +
    '<button class="lb-control lb-close" aria-label="Close"><svg width="40" height="40" viewBox="0 0 40 40">' +
    '<circle class="lb-bg" cx="20" cy="20" r="20"/><path fill="#9a9a9a" d="M14 12.6 20 18.6l6-6 1.4 1.4-6 6 6 6-1.4 1.4-6-6-6 6-1.4-1.4 6-6-6-6z"/></svg></button>';
  body.appendChild(lb);
  var big = lb.querySelector('img');
  var current = 0;

  function show(i) {
    current = (i + imgs.length) % imgs.length;
    big.src = imgs[current].getAttribute('data-full');
  }
  function open(i) {
    show(i);
    lb.classList.toggle('single', imgs.length < 2);
    lb.classList.add('open');
    html.classList.add('lightbox-open');
  }
  function close() { lb.classList.remove('open'); html.classList.remove('lightbox-open'); }

  imgs.forEach(function (el, i) { el.addEventListener('click', function () { open(i); }); });
  lb.querySelector('.lb-prev').addEventListener('click', function (e) { e.stopPropagation(); show(current - 1); });
  lb.querySelector('.lb-next').addEventListener('click', function (e) { e.stopPropagation(); show(current + 1); });
  lb.querySelector('.lb-close').addEventListener('click', close);
  lb.addEventListener('click', function (e) { if (e.target === lb || e.target === big) close(); });
  document.addEventListener('keydown', function (e) {
    if (!lb.classList.contains('open')) return;
    if (e.key === 'Escape') close();
    if (e.key === 'ArrowLeft') show(current - 1);
    if (e.key === 'ArrowRight') show(current + 1);
  });
})();
