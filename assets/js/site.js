(() => {
  const root = document.documentElement;
  root.classList.add('js');
  window.__fw = 1;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const isMouse = (e) => e.pointerType === 'mouse';
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  let editing = false;

  /* =========================================================
     Editable text
     Each editable element's content is kept as a short list of
     tokens: a string, {em}, {mark}, {br:1} or {arr, d}.
     ========================================================= */
  const EDIT_SEL = 'h1,h2,h3,p,blockquote,.concept-label,.acro,.exp-head small,.exp-head strong,.exp-desc,.step strong,.step small,.pillar b,.pillar span,.acc-tags li,.roll>span,.tlink,.sound>span:last-child,.promise li,.proof b,.proof span,.format li,.agenda b,.agenda span,.lp figcaption,.cal-month,.faq-item summary span,.factors b,.factors span,.opt-box b,.opt-box small,.chips .opt-box,legend,.q-label,.themes li,.ticks li,.prose li,.tl b,.tl span,.lang span,.stat span,.countries li,.clocks b';
  // Inside the quote form only plain-text copy is editable, so inputs and icons stay intact
  const Q_EDIT = '.q-h,.q-sub,.opt-box b,.opt-box small,.chips .opt-box,legend:not(:has(span)),.q-label:not(:has(span)),.q-sent h3,.q-sent>p';

  function serialize(el) {
    const out = [];
    const push = (t) => {
      if (typeof t === 'string' && typeof out[out.length - 1] === 'string') out[out.length - 1] += t;
      else out.push(t);
    };
    const walk = (node) => node.childNodes.forEach((n) => {
      if (n.nodeType === 3) { push(n.textContent); return; }
      if (n.nodeType !== 1 || n.nodeName.toLowerCase() === 'svg') return;
      const tag = n.nodeName;
      if (tag === 'BR') push({ br: 1 });
      else if (tag === 'EM' || tag === 'I') push({ em: n.textContent });
      else if (tag === 'MARK') push({ mark: n.textContent });
      else if (n.classList.contains('arr')) push({ arr: n.textContent, d: n.classList.contains('down') ? 1 : 0 });
      else if (tag === 'DIV' || tag === 'P') { if (out.length) push({ br: 1 }); walk(n); }
      else walk(n);
    });
    walk(el);
    const res = out.map((t) => (typeof t === 'string' ? t.replace(/\s+/g, ' ') : t));
    if (typeof res[0] === 'string') res[0] = res[0].replace(/^\s+/, '');
    const L = res.length - 1;
    if (typeof res[L] === 'string') res[L] = res[L].replace(/\s+$/, '');
    return res.filter((t) => t !== '');
  }

  function render(el, tokens) {
    el.textContent = '';
    tokens.forEach((t) => {
      if (typeof t === 'string') { el.append(t); return; }
      let n = null;
      if (t.br) n = document.createElement('br');
      else if (t.em != null) { n = document.createElement('em'); n.textContent = t.em; }
      else if (t.mark != null) { n = document.createElement('mark'); n.textContent = t.mark; }
      else if (t.arr != null) {
        n = document.createElement('span');
        n.className = 'arr' + (t.d ? ' down' : '');
        n.setAttribute('aria-hidden', 'true');
        n.textContent = t.arr;
      }
      if (n) el.append(n);
    });
    syncRoll(el);
  }
  const syncRoll = (el) => {
    const r = el.parentElement;
    if (r && r.classList.contains('roll')) r.dataset.text = el.textContent;
  };
  const clean = (ts) => (Array.isArray(ts) ? ts : []).map((t) => {
    if (typeof t === 'string') return t;
    if (!t || typeof t !== 'object') return '';
    if (t.br) return { br: 1 };
    if (typeof t.em === 'string') return { em: t.em };
    if (typeof t.mark === 'string') return { mark: t.mark };
    if (typeof t.arr === 'string') return { arr: t.arr, d: t.d ? 1 : 0 };
    return '';
  }).filter((t) => t !== '');
  const plain = (ts) => ts.map((t) => (typeof t === 'string' ? t : t.br ? ' / ' : t.em != null ? '*' + t.em + '*' : (t.mark ?? t.arr ?? ''))).join('').trim();

  // Give every editable element a stable key from its original text
  const hash = (s) => { let h = 5381; for (let i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) | 0; return (h >>> 0).toString(36); };
  const editables = [];
  const seen = {};
  $$(EDIT_SEL).forEach((el) => {
    if (el.closest('.ed-ui,.curtain,.mnav,.hdr,.q-live')) return;
    if (el.closest('.q-card') && !el.matches(Q_EDIT)) return;
    if (el.querySelector(EDIT_SEL)) return;
    el._orig = serialize(el);
    el._tokens = el._orig;
    const base = el.nodeName.toLowerCase() + '-' + hash(JSON.stringify(el._orig));
    seen[base] = (seen[base] ?? -1) + 1;
    el.dataset.e = base + '-' + seen[base];
    editables.push(el);
  });
  const changed = (el) => !same(el._tokens, el._orig);

  /* ---------- Decorations that rebuild an element's text ---------- */
  // A sprout of leaves from the 4wellness emblem grows from the end of the hero's coloured word
  const SPROUT = '<svg class="sprout" viewBox="0 0 100 100" aria-hidden="true"><g class="sway"><g transform="rotate(-86 50 66)"><path class="leaf" style="--k:3" d="M50 57C39 50.4 40.6 35.2 51.5 24C59.9 36.5 58.8 50.4 50 57Z"/></g><g transform="rotate(-43 50 66)"><path class="leaf" style="--k:1" d="M50 57C38.5 49.6 40.2 32.6 51.5 20C60.4 34.1 59.2 49.6 50 57Z"/></g><g transform="rotate(0 50 66)"><path class="leaf" style="--k:0" d="M50 57C38 48.8 39.8 29.9 51.5 16C60.8 31.6 59.6 48.8 50 57Z"/></g><g transform="rotate(43 50 66)"><path class="leaf" style="--k:2" d="M50 57C38.5 49.6 40.2 32.6 51.5 20C60.4 34.1 59.2 49.6 50 57Z"/></g><g transform="rotate(86 50 66)"><path class="leaf" style="--k:4" d="M50 57C39 50.4 40.6 35.2 51.5 24C59.9 36.5 58.8 50.4 50 57Z"/></g><circle class="bud" cx="50" cy="66" r="7.5"/></g></svg>';

  function splitWords(el) {
    let i = 0;
    const out = document.createDocumentFragment();
    const wrap = (node) => {
      const w = document.createElement('span'); w.className = 'w';
      const inner = document.createElement('span'); inner.className = 'wi';
      inner.style.setProperty('--i', i++);
      inner.appendChild(node); w.appendChild(inner); return w;
    };
    const walk = (nodes, shell) => nodes.forEach((node) => {
      if (node.nodeType === 3) {
        node.textContent.split(/(\s+)/).forEach((tok) => {
          if (!tok) return;
          if (/^\s+$/.test(tok)) { out.appendChild(document.createTextNode(' ')); return; }
          let piece = document.createTextNode(tok);
          if (shell) { const c = shell.cloneNode(false); c.appendChild(piece); piece = c; }
          out.appendChild(wrap(piece));
        });
      } else if (node.nodeName === 'BR') {
        out.appendChild(document.createElement('br'));
      } else if (node.nodeType === 1) {
        walk([...node.childNodes], node);
      }
    });
    walk([...el.childNodes], null);
    el.textContent = '';
    el.appendChild(out);
  }

  let hlWords = [];
  function splitHighlight(el) {
    const frag = document.createDocumentFragment();
    const walk = (nodes, key, target) => nodes.forEach((n) => {
      if (n.nodeType === 3) {
        n.textContent.split(/(?<=\s)/).forEach((tok) => {
          if (!tok) return;
          const s = document.createElement('span');
          s.className = 'hw' + (key ? ' key' : '');
          s.textContent = tok; target.appendChild(s);
        });
      } else if (n.nodeType === 1) {
        const m = n.cloneNode(false);
        walk([...n.childNodes], true, m);
        target.appendChild(m);
      }
    });
    walk([...el.childNodes], false, frag);
    el.textContent = '';
    el.appendChild(frag);
    hlWords = $$('.hw', el);
  }

  const decorated = (el) => el.matches('[data-split],[data-highlight],.acro');
  function decorate(el) {
    if (el.matches('[data-split]')) {
      splitWords(el);
      if (el.matches('.hero-title')) {
        const em = $('em', el);
        if (em) em.closest('.w').insertAdjacentHTML('beforeend', SPROUT);
      }
    } else if (el.matches('[data-highlight]')) {
      splitHighlight(el);
    } else if (el.matches('.acro')) {
      const t = el.textContent.trim();
      el.setAttribute('aria-label', t);
      el.textContent = '';
      [...t].forEach((c, i) => {
        const s = document.createElement('span');
        s.style.setProperty('--i', i); s.textContent = c; el.append(s);
      });
    }
  }
  editables.filter(decorated).forEach(decorate);
  $$('[data-split]').filter((el) => !el.dataset.e).forEach(splitWords);
  const hl = $('[data-highlight]');

  function applyEdit(el, tokens) {
    el._tokens = tokens;
    render(el, tokens);
    if (!editing && decorated(el)) decorate(el);
  }

  /* ---------- Footer wordmark letters ---------- */
  const fw = $('[data-ftr-word]');
  if (fw) fw.innerHTML = [...fw.textContent].map((c, i) => `<span style="--i:${i}">${c}</span>`).join('');

  /* ---------- Intro curtain → hero entrance ---------- */
  const curtain = $('[data-curtain]');
  let heroStarted = false;
  const startHero = () => {
    if (heroStarted) return; heroStarted = true;
    document.body.classList.add('hero-in');
    setTimeout(startSteps, 1400);
  };
  if (reduce || !curtain) {
    if (curtain) curtain.remove();
    startHero();
  } else {
    root.classList.add('is-locked');
    let lifted = false;
    const lift = () => {
      if (lifted) return; lifted = true;
      curtain.classList.add('lift');
      root.classList.remove('is-locked');
      setTimeout(startHero, 280);
      setTimeout(() => curtain.remove(), 1300);
    };
    const t = setTimeout(lift, 1350);
    curtain.addEventListener('click', () => { clearTimeout(t); lift(); });
  }

  /* ---------- Reveal on scroll ---------- */
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
    });
  }, { threshold: 0.18, rootMargin: '0px 0px -6% 0px' });
  // With reduced motion, show everything straight away instead of on scroll
  $$('[data-reveal], [data-split]:not([data-split="hero"]), [data-ftr-word]').forEach((el) => (reduce ? el.classList.add('in') : io.observe(el)));

  /* ---------- Header + scroll-linked effects ---------- */
  const hdr = $('[data-hdr]');
  let lastY = scrollY, menuOpen = false;
  const manifesto = $('[data-manifesto]');
  const mPanel = manifesto && $('.manifesto-panel', manifesto);
  const proc = $('[data-process]');
  const procSteps = proc ? $$('.pstep', proc) : [];
  const ease = (t) => 1 - Math.pow(1 - t, 3);

  let ticking = false;
  function onScroll() {
    const y = scrollY, vh = innerHeight;
    hdr.classList.toggle('is-pill', y > 40);
    if (Math.abs(y - lastY) > 6) {
      hdr.classList.toggle('is-hidden', y > lastY && y > 520 && !menuOpen);
      lastY = y;
    }
    const max = document.documentElement.scrollHeight - vh;
    hdr.style.setProperty('--p', max > 0 ? (y / max).toFixed(4) : 0);

    if (reduce) {
      hlWords.forEach((w) => w.classList.add('lit'));
    } else {
      if (hl && hlWords.length) {
        const r = hl.getBoundingClientRect();
        const p = clamp((vh * 0.82 - r.top) / (r.height + vh * 0.3), 0, 1);
        const lit = Math.round(p * hlWords.length * 1.1);
        hlWords.forEach((w, i) => w.classList.toggle('lit', i < lit));
      }
      if (mPanel) {
        const r = manifesto.getBoundingClientRect();
        const p = clamp((vh - r.top) / (vh * 0.75), 0, 1);
        mPanel.style.setProperty('--m', (1 - ease(p)).toFixed(4));
      }
      if (proc) {
        const r = proc.getBoundingClientRect();
        const p = clamp((vh * 0.62 - r.top) / (r.height * 0.82), 0, 1);
        proc.style.setProperty('--pf', p.toFixed(4));
        procSteps.forEach((s) => {
          const sr = s.getBoundingClientRect();
          s.classList.toggle('lit', sr.top + 32 < vh * 0.62);
        });
      }
    }
    ticking = false;
  }
  const requestTick = () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } };
  addEventListener('scroll', requestTick, { passive: true });
  addEventListener('resize', requestTick);
  if (reduce) {
    procSteps.forEach((s) => s.classList.add('lit'));
    if (proc) proc.style.setProperty('--pf', 1);
    if (mPanel) mPanel.style.setProperty('--m', 0);
  }
  onScroll();

  /* ---------- Mobile menu ---------- */
  const menuBtn = $('[data-menu-btn]');
  const setMenu = (open) => {
    menuOpen = open;
    root.classList.toggle('menu-open', open);
    root.classList.toggle('is-locked', open);
    menuBtn.setAttribute('aria-expanded', String(open));
    hdr.classList.remove('is-hidden');
  };
  menuBtn.addEventListener('click', () => setMenu(!menuOpen));
  $$('[data-mnav] a').forEach((a) => a.addEventListener('click', () => setMenu(false)));
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && menuOpen) setMenu(false); });

  /* ---------- Hero stage: Reflect / Connect / Discover cycle ---------- */
  const stepsEl = $('[data-steps]');
  const steps = stepsEl ? $$('.step', stepsEl) : [];
  const CYCLE = 5200;
  let si = 0, stepTimer = 0, stepPaused = false;
  const setStep = (i) => {
    steps.forEach((s) => s.classList.remove('is-active'));
    void stepsEl.offsetWidth; // restart the progress bar
    steps[i].classList.add('is-active'); si = i;
  };
  const scheduleStep = () => {
    clearTimeout(stepTimer);
    stepTimer = setTimeout(() => {
      if (!stepPaused && !editing) setStep((si + 1) % steps.length);
      scheduleStep();
    }, CYCLE);
  };
  function startSteps() {
    if (!steps.length || reduce) return;
    stepsEl.style.setProperty('--cycle', CYCLE + 'ms');
    setStep(0); scheduleStep();
    steps.forEach((s, i) => {
      s.addEventListener('pointerenter', () => { if (editing) return; stepPaused = true; stepsEl.classList.add('is-paused'); if (si !== i) setStep(i); });
      s.addEventListener('pointerleave', () => { if (editing) return; stepPaused = false; stepsEl.classList.remove('is-paused'); setStep(si); scheduleStep(); });
    });
  }

  /* ---------- Experience rows: direction-aware fill ---------- */
  $$('[data-dir]').forEach((row) => {
    const set = (e) => {
      const r = row.getBoundingClientRect();
      row.style.setProperty('--origin', e.clientY < r.top + r.height / 2 ? '0%' : '100%');
    };
    row.addEventListener('pointerenter', set);
    row.addEventListener('pointerleave', set);
  });

  /* ---------- Speaker image accordion ---------- */
  const acc = $('[data-acc]');
  if (acc) {
    const panels = $$('.acc-panel', acc);
    const dotsWrap = $('[data-acc-dots]');
    let current = Math.max(0, panels.findIndex((p) => p.classList.contains('is-open')));
    const dots = panels.map((p, i) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.setAttribute('aria-label', 'Show ' + ($('.acc-vname', p)?.textContent || 'speaker ' + (i + 1)));
      b.setAttribute('aria-current', String(i === current));
      b.addEventListener('click', () => open(i));
      dotsWrap.appendChild(b); return b;
    });
    function open(i, focus) {
      if (i !== current) {
        current = i;
        panels.forEach((p, j) => {
          const on = j === i;
          p.classList.toggle('is-open', on);
          $('.acc-trigger', p).setAttribute('aria-expanded', String(on));
          dots[j].setAttribute('aria-current', String(on));
        });
      }
      if (focus) $('.acc-trigger', panels[i]).focus();
    }
    panels.forEach((p, i) => {
      const t = $('.acc-trigger', p);
      t.addEventListener('click', () => open(i));
      let hover = 0;
      p.addEventListener('pointerenter', (e) => {
        if (!isMouse(e) || matchMedia('(max-width: 820px)').matches) return;
        if (editing && p.contains(document.activeElement)) return;
        hover = setTimeout(() => open(i), editing ? 350 : 110);
      });
      p.addEventListener('pointerleave', () => clearTimeout(hover));
      t.addEventListener('keydown', (e) => {
        const n = panels.length;
        const map = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: n - 1 };
        if (e.key in map) { e.preventDefault(); open((map[e.key] + n) % n, true); }
      });
    });
  }

  /* ---------- A pause: three guided breaths ---------- */
  const breath = $('[data-breath]');
  if (breath) {
    const bBtn = $('[data-breath-btn]', breath);
    const bLabel = $('[data-breath-label]', breath);
    const bBursts = $('[data-breath-bursts]', breath);
    const bStatus = $('[data-breath-status]');
    const IN = 4000, OUT = 6000, ROUNDS = 3;
    const START = bLabel.textContent;
    let timers = [], running = false;
    const later = (fn, ms) => timers.push(setTimeout(fn, ms));
    const phase = (cls) => { breath.classList.remove('is-in', 'is-out'); if (cls) breath.classList.add(cls); };
    const stopBreath = (label, status) => {
      timers.forEach(clearTimeout); timers = []; running = false;
      breath.classList.remove('is-running'); phase(null);
      bBtn.setAttribute('aria-pressed', 'false'); bBtn.removeAttribute('aria-label');
      bLabel.textContent = label; bStatus.textContent = status;
    };
    const burst = () => {
      if (reduce) return;
      const s = document.createElement('span'); s.className = 'breath-burst';
      bBursts.appendChild(s); setTimeout(() => s.remove(), 6200);
    };
    bBtn.addEventListener('click', () => {
      if (editing) return;
      if (running) { stopBreath(START, ''); return; }
      running = true;
      breath.classList.add('is-running');
      bBtn.setAttribute('aria-pressed', 'true');
      bBtn.setAttribute('aria-label', 'Stop the breathing exercise');
      let t = 0;
      for (let r = 1; r <= ROUNDS; r++) {
        later(() => { phase('is-in'); bLabel.textContent = 'Breathe in'; bStatus.textContent = 'Breath ' + r + ' of ' + ROUNDS + '. Breathe in slowly…'; }, t);
        t += IN;
        later(() => { phase('is-out'); bLabel.textContent = 'Breathe out'; bStatus.textContent = '…and let it go.'; burst(); }, t);
        t += OUT;
      }
      later(() => stopBreath('Once more?', 'Nicely done. That pause is what we mean by Reflect.'), t);
    });
  }

  /* ---------- Wellbeing calendar ---------- */
  const cal = $('[data-cal]');
  if (cal) {
    const track = $('[data-cal-track]', cal);
    const bar = $('[data-cal-bar]', cal);
    const prevB = $('[data-cal-prev]', cal), nextB = $('[data-cal-next]', cal);
    const cards = $$('.cal-card', track);
    const month = new Date().getMonth() + 1;
    const soon = cards.find((c) => c.dataset.months.split(' ').some((m) => +m >= month)) || cards[0];
    if (soon) {
      soon.classList.add('is-next');
      const b = document.createElement('span');
      b.className = 'cal-badge'; b.textContent = 'Coming up';
      soon.prepend(b);
    }
    const stepW = () => (cards[0] ? cards[0].getBoundingClientRect().width + 18 : 300);
    const sync = () => {
      const max = track.scrollWidth - track.clientWidth;
      bar.style.width = (track.clientWidth / track.scrollWidth * 100).toFixed(2) + '%';
      bar.style.transform = 'translateX(' + (track.scrollLeft / track.clientWidth * 100).toFixed(2) + '%)';
      prevB.disabled = track.scrollLeft <= 2;
      nextB.disabled = track.scrollLeft >= max - 2;
    };
    const go = (d) => track.scrollBy({ left: d * stepW() * (innerWidth > 820 ? 2 : 1), behavior: reduce ? 'auto' : 'smooth' });
    prevB.addEventListener('click', () => go(-1));
    nextB.addEventListener('click', () => go(1));
    track.addEventListener('scroll', sync, { passive: true });
    addEventListener('resize', sync);
    sync();
  }

  /* ---------- Enquire for a quote: four short steps ---------- */
  const qf = $('[data-quote]');
  if (qf) {
    const card = qf.closest('.q-card');
    const qSteps = $$('[data-qstep]', qf);
    const prog = $$('[data-qprog] li', qf);
    const qBack = $('[data-qback]', qf), qNext = $('[data-qnext]', qf), qSend = $('[data-qsend]', qf);
    const qCount = $('[data-qcount]', qf);
    const live = $('[data-qlive]'), empty = $('[data-qempty]');
    const sent = $('[data-qsent]', card), sum = $('[data-qsum]', card);
    const NAMES = ['Your event', 'People & speakers', 'Date & logistics', 'Your details'];
    let qi = 0, sentText = '';

    // Link every error message to its control
    $$('[data-req]', qf).forEach((h, i) => {
      const err = $('.q-error', h);
      if (!err) return;
      err.id = 'q-err-' + i;
      const ctl = h.matches('fieldset') ? null : $('input,select,textarea', h);
      if (ctl) ctl.setAttribute('aria-describedby', ((ctl.getAttribute('aria-describedby') || '') + ' ' + err.id).trim());
      else h.setAttribute('aria-describedby', err.id);
    });

    const data = () => new FormData(qf);
    const optLabel = (name, value) => {
      const inp = $$(`input[name="${name}"]`, qf).find((i) => i.value === value);
      const box = inp && $('.opt-box', inp.closest('.opt'));
      return box ? ($('b', box) || box).textContent.trim() : value;
    };
    function rows(all) {
      const d = data();
      const g = (n) => (d.get(n) || '').toString().trim();
      const out = [];
      const add = (k, v) => { if (v) out.push([k, v]); };
      const f = g('format');
      add('Event style', g('style') && optLabel('style', g('style')));
      add('Format', f && optLabel('format', f));
      add('Included', d.getAll('include').map((v) => (v === 'other' && g('include_other') ? 'Something else: ' + g('include_other') : optLabel('include', v))).join(', '));
      add('Employees taking part', g('attendees'));
      add('Organisation size', g('orgsize'));
      add('Length', g('length') && optLabel('length', g('length')));
      const n = parseInt(g('sessions'), 10);
      if (n > 1) add('Sessions', n + ' sessions');
      add('Presenter', g('tier') && optLabel('tier', g('tier')));
      add('Speaker in mind', g('speaker'));
      add('Date', [g('when'), d.get('flexible') ? 'dates are flexible' : ''].filter(Boolean).join(', '));
      add('Occasion', g('occasion'));
      if (f === 'onsite' || f === 'both') {
        add('Location', [g('location'), g('location') ? g('sites') : ''].filter(Boolean).join(', '));
        add('Venue', g('venue'));
        add('Space', g('space'));
        add('Equipment available', g('av') && optLabel('av', g('av')));
      }
      if (f === 'online' || f === 'both') add('Platform', g('platform'));
      add('Recording', g('recording') && optLabel('recording', g('recording')));
      add('About the audience', g('needs'));
      if (all) {
        add('Name', g('name')); add('Job title', g('role')); add('Organisation', g('org'));
        add('Email', g('email')); add('Phone', g('phone')); add('Budget', g('budget')); add('Anything else', g('notes'));
      }
      return out;
    }
    const fillDl = (dl, list, animateNew) => {
      const before = new Map($$('dd', dl).map((dd) => [dd.dataset.k, dd.textContent]));
      dl.textContent = '';
      list.forEach(([k, v]) => {
        const dt = document.createElement('dt'); dt.textContent = k;
        const dd = document.createElement('dd'); dd.textContent = v; dd.dataset.k = k;
        if (!animateNew || before.get(k) === v) dd.style.animation = 'none';
        dl.append(dt, dd);
      });
    };
    let lastLive = '';
    const renderLive = () => {
      const r = rows(false);
      const key = JSON.stringify(r);
      if (key === lastLive) return;
      lastLive = key;
      empty.hidden = r.length > 0;
      fillDl(live, r, true);
    };
    const syncCond = () => {
      const f = data().get('format') || '';
      $$('[data-when]', qf).forEach((g) => { g.hidden = !g.dataset.when.split(' ').includes(f); });
      const otherBox = $('input[name="include"][value="other"]', qf);
      $('[data-other]', qf).hidden = !otherBox.checked;
    };

    // Validation
    function checkOne(h) {
      const name = h.dataset.req;
      const v = (data().get(name) || '').toString().trim();
      const ok = name === 'email' ? /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) : !!v;
      const err = $('.q-error', h);
      if (err) err.hidden = ok;
      if (h.matches('fieldset')) h.toggleAttribute('data-invalid', !ok);
      else { const c = $('input,select,textarea', h); if (c) c.setAttribute('aria-invalid', String(!ok)); }
      return ok;
    }
    function check(stepEl) {
      let first = null;
      $$('[data-req]', stepEl).forEach((h) => {
        if (h.closest('.q-cond[hidden]')) return;
        if (!checkOne(h) && !first) first = $('input,select,textarea', h);
      });
      if (first) first.focus();
      return !first;
    }

    function show(n, dir) {
      qSteps[qi].hidden = true;
      const el = qSteps[n];
      el.hidden = false;
      el.classList.remove('from-left', 'from-right');
      if (!reduce) { void el.offsetWidth; el.classList.add(dir > 0 ? 'from-right' : 'from-left'); }
      qi = n;
      prog.forEach((li, i) => { li.classList.toggle('is-active', i === n); li.classList.toggle('is-done', i < n); });
      qBack.hidden = n === 0;
      qNext.hidden = n === qSteps.length - 1;
      qSend.hidden = n !== qSteps.length - 1;
      qCount.textContent = 'Step ' + (n + 1) + ' of ' + qSteps.length + ' · ' + NAMES[n];
      syncCond();
      const top = card.getBoundingClientRect().top;
      if (top < 0) scrollBy({ top: top - 100, behavior: reduce ? 'auto' : 'smooth' });
      $('.q-h', el).focus({ preventScroll: true });
    }
    qNext.addEventListener('click', () => { if (editing || check(qSteps[qi])) show(qi + 1, 1); });
    qBack.addEventListener('click', () => show(qi - 1, -1));
    qf.addEventListener('submit', (e) => {
      e.preventDefault();
      if (editing || !check(qSteps[qi])) return;
      if (qi < qSteps.length - 1) { show(qi + 1, 1); return; }
      const r = rows(true);
      fillDl(sum, r, false);
      sentText = 'Quote enquiry\n\n' + r.map(([k, v]) => k + ': ' + v).join('\n');
      const org = (data().get('org') || '').toString().trim();
      $('[data-qmail]', card).href = 'mailto:info@4wellness.co.uk?subject=' + encodeURIComponent('Quote enquiry' + (org ? ' from ' + org : '')) + '&body=' + encodeURIComponent(sentText);
      qf.hidden = true;
      sent.hidden = false;
      const top = card.getBoundingClientRect().top;
      if (top < 0) scrollBy({ top: top - 100, behavior: reduce ? 'auto' : 'smooth' });
      sent.focus({ preventScroll: true });
    });
    const onChange = (e) => {
      syncCond(); renderLive();
      const h = e.target instanceof Element && e.target.closest('[data-req]');
      if (h) { const err = $('.q-error', h); if (err && !err.hidden) checkOne(h); }
    };
    qf.addEventListener('input', onChange);
    qf.addEventListener('change', onChange);

    const copyBtn = $('[data-qcopy]', card);
    copyBtn.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(sentText); copyBtn.textContent = 'Copied'; }
      catch (err) {
        const range = document.createRange(); range.selectNodeContents(sum);
        const s = getSelection(); s.removeAllRanges(); s.addRange(range);
        copyBtn.textContent = 'Summary selected: copy it now';
      }
      setTimeout(() => { copyBtn.textContent = 'Copy details'; }, 3000);
    });
    $('[data-qnew]', card).addEventListener('click', () => {
      qf.reset();
      $$('.q-error', qf).forEach((x) => { x.hidden = true; });
      $$('[aria-invalid]', qf).forEach((x) => x.removeAttribute('aria-invalid'));
      $$('[data-invalid]', qf).forEach((x) => x.removeAttribute('data-invalid'));
      sent.hidden = true; qf.hidden = false;
      lastLive = ''; renderLive();
      show(0, -1);
    });

    // Links elsewhere on the page can pre-fill the form
    document.addEventListener('click', (e) => {
      const a = e.target instanceof Element && e.target.closest('[data-prefill-style],[data-occasion]');
      if (!a || editing) return;
      const set = (name, value) => { const el = qf.elements[name]; if (el) el.value = value; };
      if (a.dataset.prefillStyle) set('style', a.dataset.prefillStyle);
      if (a.dataset.occasion) set('occasion', a.dataset.occasion);
      syncCond(); renderLive();
    });
    syncCond(); renderLive();
  }

  /* =========================================================
     Edit mode: toolbar and saving
     Saved to the artifact's database when it is available,
     otherwise to this browser only.
     ========================================================= */
  const ui = $('[data-ed]');
  // The toolbar is for reviewing the concept, so it never shows on the live 4wellness.co.uk site
  if (/(^|\.)4wellness\.co\.uk$/.test(location.hostname)) ui.hidden = true;
  const toggleBtn = $('[data-ed-toggle]', ui);
  const copyBtn = $('[data-ed-copy]', ui);
  const resetBtn = $('[data-ed-reset]', ui);
  const statusEl = $('[data-ed-status]', ui);
  const hint = $('[data-ed-hint]', ui);
  const copyBox = $('[data-ed-copybox]', ui);
  let db = null;
  let statusTimer = 0;

  const setStatus = (msg, bad) => {
    statusEl.textContent = msg;
    statusEl.classList.toggle('bad', !!bad);
    clearTimeout(statusTimer);
    if (msg && !bad && /^Saved|^Copied/.test(msg)) statusTimer = setTimeout(() => { statusEl.textContent = countLabel(); }, 2500);
  };
  const countLabel = () => {
    const n = editables.filter(changed).length;
    return n ? n + (n === 1 ? ' edit' : ' edits') : '';
  };
  const updateCount = () => { if (!/…$/.test(statusEl.textContent)) statusEl.textContent = countLabel(); };

  const LS_EDITS = 'fw-edits-v1';
  const lsRead = (k) => { try { return JSON.parse(localStorage.getItem(k) || 'null'); } catch (e) { return null; } };
  const lsWrite = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); return true; } catch (e) { return false; } };

  const chains = {};
  function save(el) {
    const key = el.dataset.e;
    const isOrig = !changed(el);
    const rec = { key, tokens: el._tokens, orig: el._orig, at: Date.now() };
    if (!db) {
      const all = lsRead(LS_EDITS) || {};
      if (isOrig) delete all[key]; else all[key] = rec;
      if (lsWrite(LS_EDITS, all)) setStatus('Saved in this browser');
      else setStatus('Not saved: storage is off here', true);
      return;
    }
    setStatus('Saving…');
    const ref = db.doc('edits/' + key);
    chains[key] = (chains[key] || Promise.resolve())
      .then(() => (isOrig ? ref.delete() : ref.set(rec)))
      .then(() => setStatus('Saved'), () => setStatus('Not saved. Try again.', true));
  }
  function flush(el) {
    clearTimeout(el._t);
    const tokens = serialize(el);
    if (same(tokens, el._tokens)) return;
    el._tokens = tokens;
    syncRoll(el);
    save(el);
  }
  function applyRecords(recs) {
    const byKey = new Map(editables.map((el) => [el.dataset.e, el]));
    recs.forEach((r) => {
      const el = r && byKey.get(r.key);
      if (!el || !same(clean(r.orig), el._orig) || el === document.activeElement) return;
      applyEdit(el, clean(r.tokens));
    });
    updateCount();
    requestTick();
  }

  function setEditing(on) {
    editing = on;
    root.classList.toggle('editing', on);
    toggleBtn.setAttribute('aria-pressed', String(on));
    toggleBtn.textContent = on ? 'Done' : 'Edit text';
    hint.hidden = !on;
    if (on) {
      stepsEl?.classList.add('is-paused');
    } else {
      stepsEl?.classList.remove('is-paused');
    }
    editables.forEach((el) => {
      if (on) {
        if (decorated(el)) render(el, el._tokens);
        el.contentEditable = 'true';
        el.spellcheck = true;
      } else {
        el.removeAttribute('contenteditable');
        flush(el);
        if (decorated(el)) { render(el, el._tokens); decorate(el); }
      }
    });
    requestTick();
  }
  toggleBtn.addEventListener('click', () => setEditing(!editing));

  const editTarget = (e) => (editing && e.target instanceof Element ? e.target.closest('[data-e]') : null);
  document.addEventListener('input', (e) => {
    const el = editTarget(e); if (!el) return;
    clearTimeout(el._t);
    el._t = setTimeout(() => flush(el), 700);
    syncRoll(el);
  });
  document.addEventListener('focusout', (e) => { const el = editTarget(e); if (el) flush(el); });
  document.addEventListener('keydown', (e) => {
    const el = editTarget(e); if (!el) return;
    if (e.key === 'Enter') {
      e.preventDefault();
      if (e.shiftKey) document.execCommand('insertLineBreak'); else el.blur();
    } else if (e.key === 'Escape') {
      el.blur();
    } else if ((e.metaKey || e.ctrlKey) && /^[bu]$/i.test(e.key)) {
      e.preventDefault(); // only italic is supported
    }
  });
  document.addEventListener('paste', (e) => {
    const el = editTarget(e); if (!el) return;
    e.preventDefault();
    const t = (e.clipboardData?.getData('text/plain') || '').replace(/\s+/g, ' ');
    document.execCommand('insertText', false, t);
  });
  // While editing, links don't navigate so their text can be clicked into
  document.addEventListener('click', (e) => {
    if (editing && e.target instanceof Element && e.target.closest('a[href],summary,label') && !e.target.closest('.ed-ui')) e.preventDefault();
  }, true);

  /* ---------- Copy edits / reset ---------- */
  copyBtn.addEventListener('click', async () => {
    const list = editables.filter(changed).map((el) => '- "' + plain(el._orig) + '"\n  -> "' + plain(el._tokens) + '"');
    const where = document.title.split(' | ')[0];
    const text = list.length ? 'Text edits on "' + where + '":\n' + list.join('\n') : 'No text edits yet.';
    try { await navigator.clipboard.writeText(text); setStatus('Copied'); }
    catch (err) {
      copyBox.hidden = false;
      const ta = $('textarea', copyBox); ta.value = text; ta.focus(); ta.select();
      setStatus('Select and copy the text above');
    }
  });
  $('[data-ed-copyclose]', ui).addEventListener('click', () => { copyBox.hidden = true; });
  let armed = 0;
  resetBtn.addEventListener('click', () => {
    if (!armed) {
      resetBtn.textContent = 'Reset all edits?'; resetBtn.classList.add('warn');
      armed = setTimeout(() => { armed = 0; resetBtn.textContent = 'Reset'; resetBtn.classList.remove('warn'); }, 3500);
      return;
    }
    clearTimeout(armed); armed = 0; resetBtn.textContent = 'Reset'; resetBtn.classList.remove('warn');
    editables.filter(changed).forEach((el) => { applyEdit(el, el._orig); save(el); });
    requestTick();
  });

  /* ---------- Load saved edits ---------- */
  applyRecords(Object.values(lsRead(LS_EDITS) || {}));
  (async () => {
    if (!window.claude || typeof window.claude.use !== 'function') return;
    let d = null;
    try { d = await window.claude.use('db'); } catch (err) { d = null; }
    if (!d) return;
    db = d;
    const slow = setTimeout(() => setStatus('Saved edits are slow to load', true), 10000);
    try {
      const snap = await db.collection('edits').get();
      applyRecords(snap.docs.map((s) => s.data()));
      clearTimeout(slow);
      setStatus(countLabel());
    } catch (err) {
      clearTimeout(slow);
      setStatus('Could not load saved edits', true);
    }
  })();
})();
