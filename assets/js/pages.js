/* 4wellness — interactions for the inner pages (site.js runs first) */
(() => {
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- Speakers: filter by speakers or musicians ---------- */
  const grid = $('[data-dir-grid]');
  if (grid) {
    const chips = $$('[data-filter]');
    const status = $('[data-filter-status]');
    const cards = $$('.scard', grid);
    const people = cards.filter((c) => c.dataset.kind);
    cards.forEach((c, i) => { c.style.viewTransitionName = 'scard-' + i; });
    const apply = (kind) => {
      let n = 0;
      people.forEach((c) => {
        const show = kind === 'all' || c.dataset.kind === kind;
        c.hidden = !show;
        if (show) { n++; c.classList.add('in'); }
      });
      grid.dataset.count = n;
      chips.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.filter === kind)));
      const chip = chips.find((b) => b.dataset.filter === kind);
      if (status) status.textContent = kind === 'all' ? '' : 'Showing ' + n + ' ' + (chip ? chip.dataset[n === 1 ? 'one' : 'label'] : '') + '.';
    };
    chips.forEach((b) => b.addEventListener('click', () => {
      if (b.getAttribute('aria-pressed') === 'true') return;
      if (!reduce && document.startViewTransition) document.startViewTransition(() => apply(b.dataset.filter));
      else apply(b.dataset.filter);
    }));
  }

  /* ---------- Numbers that count up when they come into view ---------- */
  const counters = $$('[data-count-to]');
  if (counters.length && !reduce && 'IntersectionObserver' in window) {
    const run = (el) => {
      const to = +el.dataset.countTo, t0 = performance.now(), dur = 1400;
      const tick = (t) => {
        const p = Math.min(1, (t - t0) / dur);
        el.textContent = Math.round(to * (1 - Math.pow(1 - p, 3)));
        if (p < 1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    };
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      if (e.isIntersecting) { io.unobserve(e.target); run(e.target); }
    }), { threshold: 0.6 });
    counters.forEach((el) => { el.textContent = '0'; io.observe(el); });
  }

  /* ---------- Go global: live local times ---------- */
  const clocks = $('[data-clocks]');
  if (clocks) {
    const rows = $$('[data-tz]', clocks);
    const fmt = {};
    const update = () => rows.forEach((li) => {
      const tz = li.dataset.tz;
      fmt[tz] = fmt[tz] || new Intl.DateTimeFormat('en-GB', { timeZone: tz, hour: '2-digit', minute: '2-digit', hourCycle: 'h23' });
      const parts = fmt[tz].formatToParts(new Date());
      const h = +parts.find((p) => p.type === 'hour').value;
      const m = parts.find((p) => p.type === 'minute').value;
      const time = $('time', li);
      time.textContent = String(h).padStart(2, '0') + ':' + m;
      const day = h >= 7 && h < 19;
      li.classList.toggle('is-day', day);
      li.classList.toggle('is-night', !day);
      $('.c-state', li).textContent = h >= 9 && h < 17 ? 'Working hours' : day ? 'Daytime' : 'Night-time';
    });
    update();
    setInterval(update, 20000);
  }

  /* ---------- Article: copy the link ---------- */
  const copy = $('[data-copy-link]');
  if (copy) {
    const note = $('[data-share-note]');
    copy.addEventListener('click', async () => {
      const url = ($('link[rel="canonical"]') || {}).href || location.href.split('#')[0];
      try { await navigator.clipboard.writeText(url); note.textContent = 'Link copied'; }
      catch (e) { note.textContent = url; }
      setTimeout(() => { note.textContent = ''; }, 4000);
    });
  }
})();
