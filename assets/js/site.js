/* Behavior for the whole site. Everything here is an extra: without it, every page still reads and every link still works. */
{
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ic = (p, w = 2) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="square" aria-hidden="true"><path d="${p}"/></svg>`;
  const LEFT = ic('M14.5 6l-6 6 6 6'), RIGHT = ic('M9.5 6l6 6-6 6'), X = ic('M6 6l12 12M18 6L6 18');
  const button = (html, label, props = {}) => Object.assign(document.createElement('button'), { type: 'button', innerHTML: html, ...props }, label ? { ariaLabel: label } : {});
  const plain = e => e.button === 0 && !e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey;

  /* ------------------------------------------------ header, copy button */
  const top = $('.top'), links = $$('.top nav a').filter(a => a.getAttribute('href').startsWith('#')), secs = links.map(a => $(a.getAttribute('href')));
  let queued = false;
  const mark = () => {
    queued = false; if (!top) return; top.classList.toggle('on', scrollY > 8); let cur = -1;
    secs.forEach((s, i) => { if (s && s.getBoundingClientRect().top < innerHeight * .45) cur = i; });
    if (scrollY > 8 && innerHeight + scrollY >= document.documentElement.scrollHeight - 4) cur = secs.length - 1;
    links.forEach((a, i) => i === cur && scrollY > 8 ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
  };
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(mark); } }, { passive: true }); mark();
  for (const b of $$('[data-copy]')) { const was = b.textContent; let t = 0; b.addEventListener('click', async () => {
    let ok = true; try { await navigator.clipboard.writeText(b.dataset.copy); } catch { ok = false; }
    b.textContent = ok ? 'Copied' : 'Could not copy'; clearTimeout(t); t = setTimeout(() => { b.textContent = was; }, 2200);
  }); }

  /* ------------------------------------------------ project cards that cycle through their pictures */
  let paused = still;
  const cycles = $$('[data-cycle]').map((pic, n) => {
    const small = pic.clientWidth < 240; if (small) $$('.draw', pic).forEach(d => { if (!d.classList.contains('on')) d.remove(); });   // drawings are too small to read there
    const items = [...pic.children], segs = Object.assign(document.createElement('div'), { className: 'segs' }); let i = 0, seen = false, over = false, on = false;
    segs.setAttribute('aria-hidden', 'true'); segs.innerHTML = '<i><b></b></i>'.repeat(items.length); pic.append(segs);
    const bars = [...segs.children];
    const load = el => { if (!el) return; if (el.dataset.srcset) { el.sizes = el.sizes; el.srcset = el.dataset.srcset; delete el.dataset.srcset; } if (el.dataset.src) { el.src = el.dataset.src; delete el.dataset.src; } };
    const video = () => { const v = items[i]; if (v.tagName !== 'VIDEO') return; if (on && seen) v.play().catch(() => {}); else v.pause(); };
    const hold = () => { pic.classList.toggle('wait', !on || !seen || over); video(); };
    const show = k => {
      const was = items[i]; i = (k + items.length) % items.length; const el = items[i]; load(el); load(items[(i + 1) % items.length]);
      if (was !== el && was.tagName === 'VIDEO') was.pause();
      items.forEach((x, j) => x.classList.toggle('on', j === i));
      bars.forEach((b, j) => { b.className = j < i ? 'past' : j === i ? 'now' : ''; b.style.setProperty('--t', (+items[i].dataset.hold || 4.6) + 's'); }); video();
    };
    if (items.length < 2) segs.remove();
    bars.forEach(b => b.firstChild.addEventListener('animationend', () => show(i + 1)));
    if (items.length > 1) for (const d of [-1, 1]) { const b = button(d < 0 ? LEFT : RIGHT, '', { className: 'flip', tabIndex: -1 }); b.dataset.d = d; b.setAttribute('aria-hidden', 'true'); b.addEventListener('click', e => { e.preventDefault(); e.stopPropagation(); show(i + d); }); pic.append(b); }
    const card = pic.closest('.card'); let sx = null, sy = 0, slid = false;
    card.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') { over = true; hold(); } }); card.addEventListener('pointerleave', () => { over = false; hold(); });
    card.addEventListener('touchstart', e => { sx = e.touches[0].clientX; sy = e.touches[0].clientY; slid = false; }, { passive: true });
    card.addEventListener('touchend', e => { const dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy; if (items.length > 1 && Math.abs(dx) > 45 && Math.abs(dx) > Math.abs(dy) * 1.6) { slid = true; show(i + (dx < 0 ? 1 : -1)); } }, { passive: true });
    card.addEventListener('click', e => { if (slid) { slid = false; e.preventDefault(); e.stopPropagation(); } }, true);
    new IntersectionObserver(e => { seen = e[e.length - 1].isIntersecting; if (seen) load(items[(i + 1) % items.length]); hold(); }, { threshold: .4 }).observe(pic);
    if (still) pic.classList.add('still');
    /* start the cards a moment apart, so they never all change at once */
    setTimeout(() => { load(items[i]); show(i); on = !still && !paused; hold(); }, 250 + n * 750);
    return { set(v) { on = v; hold(); } };
  });
  const pause = $('[data-pause]');
  if (pause && cycles.length && !still) {
    pause.hidden = false;
    pause.addEventListener('click', () => { paused = !paused; pause.textContent = paused ? 'Play pictures' : 'Pause pictures'; cycles.forEach(c => c.set(!paused)); });
  }
  const freeze = v => cycles.forEach(c => c.set(!v && !paused));

  /* ------------------------------------------------ full-screen picture */
  let zoom;
  const enlarge = a => {
    if (!zoom) { zoom = document.createElement('dialog'); zoom.className = 'zoom'; zoom.setAttribute('aria-label', 'Picture'); zoom.innerHTML = `<div><p></p><button type="button" aria-label="Close picture">${X}</button></div><img alt="">`; document.body.append(zoom); zoom.addEventListener('click', e => { if (e.target.tagName !== 'P') zoom.close(); }); zoom.addEventListener('close', () => { $('img', zoom).removeAttribute('src'); }); }
    $('p', zoom).textContent = a.dataset.zoom; const im = $('img', zoom); im.src = a.href; im.alt = $('img', a).alt; zoom.showModal();
  };

  /* ------------------------------------------------ the board: photo-real frames, drawn on a canvas */
  function spin(el, sig) {
    const dir = new URL(el.dataset.spin, document.baseURI).href, N = +el.dataset.n, M = +el.dataset.m, turn = $('.turn', el), range = $('input', el), im = $('img', turn);
    const cv = document.createElement('canvas'), cx = cv.getContext('2d'); cv.width = 1040; cv.height = 650; cv.hidden = true; cv.setAttribute('aria-hidden', 'true'); turn.append(cv);
    turn.tabIndex = 0; turn.setAttribute('role', 'group'); turn.setAttribute('aria-label', 'Power supply board. Use the left and right arrow keys to turn it.');
    const S = Array(N), O = Array(M + 1); let begun = false, a = 0, k = 0, ga = 0, gk = 0, v = 0, raf = 0, names;
    const get = (set, i, f) => set[i] ||= new Promise(r => { const p = new Image(); p.decoding = 'async'; p.onload = () => { (p.decode ? p.decode().catch(() => {}) : Promise.resolve()).then(() => { set[i] = p; r(p); if (!raf) draw(); }); }; p.onerror = () => { set[i] = null; r(null); }; p.src = `${dir}${f}${String(i).padStart(2, '0')}.webp`; });
    const begin = () => { if (begun) return; begun = true; (async () => { const seq = []; for (const st of [8, 4, 2, 1]) for (let i = 0; i < N; i += st) if (!seq.includes(i)) seq.push(i); for (let j = 0; j < seq.length; j += 6) { if (sig?.aborted) return; await Promise.all(seq.slice(j, j + 6).map(i => get(S, i, 's'))); } })(); if (M) (async () => { for (const st of [6, 3, 1]) for (let i = st; i <= M; i += st) { if (sig?.aborted) return; if (!O[i]) await get(O, i, 'o'); } })(); };
    const ready = x => x instanceof Image;
    const near = (set, i, n, wrap) => { for (let d = 0; d <= n; d++) for (const j of [i - d, i + d]) { const q = wrap ? (j % n + n) % n : j; if (q >= 0 && ready(set[q])) return set[q]; } return null; };
    const draw = () => { const f = k > .5 / M && M ? near(O, Math.round(k * M), M, false) : near(S, ((-Math.round(a) % N) + N) % N, N, true); if (!f) return; cx.clearRect(0, 0, 1040, 650); cx.drawImage(f, 0, M ? Math.round(k * 20) : 0, 1040, 650); if (cv.hidden) { cv.hidden = false; im.style.visibility = 'hidden'; } names?.classList.toggle('on', k > .93); };
    const loop = () => {
      raf = 0; let go = false;
      if (gk > 0 || k > .001) { const home = Math.round(a / N) * N; if (Math.abs(a - home) > .05 && gk > 0) { ga = home; a += (home - a) * (still ? 1 : .28); if (Math.abs(a - home) < .3) a = home; go = true; } else { k += (gk - k) * (still ? 1 : .22); if (Math.abs(gk - k) < .004) k = gk; else go = true; } }
      else if (Math.abs(v) > .02) { ga += v; v *= .93; a = ga; go = true; }
      else if (Math.abs(ga - a) > .02) { a += (ga - a) * (still ? 1 : .25); go = true; }
      draw(); if (go) raf = requestAnimationFrame(loop);
    };
    const kick = () => { if (!raf) raf = requestAnimationFrame(loop); };
    const whole = () => { if (gk) { gk = 0; if (range) range.value = 0; } };
    const by = d => { begin(); whole(); v = 0; ga = Math.round(ga) + d; kick(); };
    let px = null, lx = 0, lt = 0;
    turn.addEventListener('pointerenter', begin); turn.addEventListener('focus', begin);
    turn.addEventListener('pointerdown', e => { if (e.button) return; begin(); whole(); px = lx = e.clientX; v = 0; ga = a; turn.setPointerCapture(e.pointerId); turn.classList.add('held'); });
    turn.addEventListener('pointermove', e => { if (px === null) return; const w = turn.clientWidth, d = (e.clientX - lx) / w * N * .62, now = performance.now(); ga += d; v = d * Math.min(1, 16 / Math.max(4, now - lt)); lx = e.clientX; lt = now; a = ga; kick(); });
    const up = () => { if (px === null) return; px = null; turn.classList.remove('held'); if (performance.now() - lt > 60 || still) v = 0; kick(); };
    turn.addEventListener('pointerup', up); turn.addEventListener('pointercancel', up); turn.addEventListener('dragstart', e => e.preventDefault());
    turn.addEventListener('keydown', e => { const d = { ArrowLeft: -2, ArrowRight: 2 }[e.key]; if (d) { e.preventDefault(); e.stopPropagation(); by(d); } });
    $$('[data-t]', el).forEach(b => b.addEventListener('click', () => by(5 * b.dataset.t)));
    if (range) {
      names = document.createElement('ul'); names.className = 'names'; names.setAttribute('aria-hidden', 'true'); names.innerHTML = [['Parts', 17], ['Solder mask', 42.5], ['Copper', 50], ['Fiberglass', 58.5], ['Copper', 66], ['Solder mask', 72.5]].map(([t, y]) => `<li style="top:${y}%">${t}</li>`).join('');
      const fit = document.createElement('div'); fit.style.cssText = 'position:absolute;inset:0;margin:auto;pointer-events:none'; fit.append(names); turn.append(fit);
      const size = () => { const w = turn.clientWidth, h = turn.clientHeight, s = Math.min(w / 16, h / 10); fit.style.width = s * 16 + 'px'; fit.style.height = s * 10 + 'px'; }; new ResizeObserver(size).observe(turn);
      range.addEventListener('input', () => { begin(); v = 0; gk = range.value / 100; range.setAttribute('aria-valuetext', gk > .97 ? 'Apart' : gk < .03 ? 'Whole' : Math.round(gk * 100) + '% apart'); kick(); });
      range.addEventListener('keydown', e => e.stopPropagation()); setTimeout(begin, 400);
    }
    sig?.addEventListener('abort', () => cancelAnimationFrame(raf));
  }

  /* ------------------------------------------------ motor relay: IEC standard inverse curve, t = 0.14 x TMS / (M^0.02 - 1), counted up in real time */
  function rig(el, sig) {
    const trip = m => m > 1 ? .014 / (m ** .02 - 1) : Infinity, W = 5, LIM = 'Limit';
    el.innerHTML = `<div class="mot"><svg viewBox="0 0 200 200" aria-hidden="true"><path d="M8 8H192V192H8Z" fill="#fff" stroke="#0f1b2d" stroke-width="4"/><circle cx="100" cy="100" r="80" fill="#eaeff6" stroke="#0f1b2d" stroke-width="3"/><g class="fan">${[0, 72, 144, 216, 288].map(r => `<path transform="rotate(${r} 100 100)" d="M100 100C84 78 84 44 106 28C128 40 122 80 100 100Z" fill="#0f1b2d"/>`).join('')}<circle cx="100" cy="100" r="15" fill="#fff" stroke="#0f1b2d" stroke-width="4"/></g><g class="rod" visibility="hidden" stroke="#0f1b2d" stroke-width="3" stroke-linejoin="round" transform="rotate(40 100 100)"><path d="M95 2H105V112H95Z" fill="#c9d1dd"/><path d="M84 112H116L120 126V196H80V126Z" fill="#c62f24"/><path d="M92 134V188M108 134V188" stroke-width="2.5"/></g>${[[22, 22], [178, 22], [22, 178], [178, 178]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="4.5" fill="#0f1b2d"/>`).join('')}</svg><p class="say"><i class="led" aria-hidden="true"></i><span>Motor is off</span></p></div>
      <div class="scope"><canvas role="img" aria-label="Live drawing of the motor current against the limit"></canvas><div class="bar"><span>Trip timer</span><b><i></i></b><output aria-live="off">0%</output></div></div>
      <div class="tries"><button type="button" data-a="start">Start the motor</button><button type="button" data-a="mild">Overload it</button><button type="button" data-a="jam">Jam it</button></div><p class="sr" role="status"></p>`;
    const cv = $('canvas', el), cx = cv.getContext('2d'), fan = $('.fan', el), rod = $('.rod', el), say = $('.say span', el), live = $('.sr', el), fill = $('.bar i', el), pct = $('output', el), B = Object.fromEntries($$('[data-a]', el).map(b => [b.dataset.a, b]));
    let mode = 'off', since = 0, T = 0, last = 0, f = 0, over = 0, m = 0, ang = 0, sp = 0, raf = 0, idle = 0, note = null; const tr = [];
    const words = (s, t, loud = true) => { el.dataset.s = s; say.textContent = t; if (loud) live.textContent = t; };
    const set = x => { mode = x; since = T; idle = 0; rod.setAttribute('visibility', x === 'jam' || (x === 'trip' && rod.getAttribute('visibility') === 'visible') ? 'visible' : 'hidden'); const run = ['run', 'mild'].includes(x); B.mild.disabled = B.jam.disabled = !run; B.start.disabled = ['start', 'run', 'mild', 'jam'].includes(x); B.start.textContent = x === 'trip' ? 'Reset and start' : 'Start the motor'; go(); };
    const current = () => { const t = T - since; switch (mode) { case 'start': if (t > 1.0) { set('run'); words('run', 'Running normally. The start surge was ignored'); } return t < .36 ? 3 : t < .69 ? 3 - (t - .36) / .33 * 2.2 : .8; case 'run': return .8; case 'mild': return 1.5; case 'jam': return 3.6; default: return 0; } };
    const draw = () => {
      const w = cv.clientWidth, h = cv.clientHeight, d = Math.min(2, devicePixelRatio || 1); if (!w || !h) return; if (cv.width !== Math.round(w * d) || cv.height !== Math.round(h * d)) { cv.width = Math.round(w * d); cv.height = Math.round(h * d); }
      cx.setTransform(d, 0, 0, d, 0, 0); cx.clearRect(0, 0, w, h); const L = 14, R = 14, Y0 = h - 16, Y1 = 34, y = v => Y0 - (Y0 - Y1) * v / 4, end = Math.max(W, T), x = t => L + (w - L - R) * (t - (end - W)) / W;
      cx.font = `500 ${w < 420 ? 14 : 16}px "Space Grotesk",sans-serif`; cx.fillStyle = '#0f1b2d'; cx.fillText('Motor current', L, 22);
      cx.save(); cx.beginPath(); cx.rect(L, 0, w - L - R, y(1)); cx.clip(); cx.fillStyle = 'rgba(224,154,38,.3)'; cx.beginPath(); tr.forEach(([t, v], i) => i ? cx.lineTo(x(t), y(v)) : cx.moveTo(x(t), y(0))); if (tr.length) cx.lineTo(x(tr.at(-1)[0]), y(0)); cx.fill(); cx.restore();
      cx.strokeStyle = '#566074'; cx.lineWidth = 1.5; cx.setLineDash([6, 6]); cx.beginPath(); cx.moveTo(L, y(1)); cx.lineTo(w - R, y(1)); cx.stroke(); cx.setLineDash([]); cx.fillStyle = '#566074'; cx.fillText(LIM, L, y(1) - 8);
      cx.strokeStyle = '#0f1b2d'; cx.beginPath(); cx.moveTo(L, Y0); cx.lineTo(w - R, Y0); cx.stroke();
      cx.save(); cx.beginPath(); cx.rect(L, 0, w - L - R, h); cx.clip(); cx.strokeStyle = '#1d4ed8'; cx.lineWidth = 3.5; cx.lineJoin = 'round'; cx.beginPath(); tr.forEach(([t, v], i) => i ? cx.lineTo(x(t), y(v)) : cx.moveTo(x(t), y(v))); cx.stroke();
      if (note) { const nx = x(note.t); cx.strokeStyle = '#c62f24'; cx.lineWidth = 2; cx.beginPath(); cx.moveTo(nx, Y1 - 4); cx.lineTo(nx, Y0); cx.stroke(); } cx.restore();
      if (note) { const s = `Off after ${note.s.toFixed(1)} s`, tw = cx.measureText(s).width; cx.fillStyle = '#c62f24'; cx.fillText(s, Math.max(L, Math.min(w - R - tw, x(note.t) - tw / 2)), 22 + (x(note.t) - tw / 2 < 130 ? 0 : 0)); }
    };
    const tick = now => {
      raf = 0; const dt = Math.min(.05, last ? (now - last) / 1000 : 0); last = now; T += dt; m = current(); const was = tr.at(-1); if (was && was[1] !== m && Math.abs(was[1] - m) > .55) tr.push([T, was[1]]); tr.push([T, m]); while (tr.length > 2 && tr[1][0] < T - W) tr.shift();
      if (m > 1) { f += dt / trip(m); over += dt; if (f >= 1) { note = { t: T, s: trip(m) }; f = 1; const jam = mode === 'jam'; set('trip'); words('trip', `${jam ? 'Jam' : 'Overload'}: shut off after ${note.s.toFixed(1)} seconds`); } else if (mode !== 'start' && el.dataset.s !== 'count') words('count', 'Too much current, timing it', false); }
      else if (mode !== 'trip') { f = 0; over = 0; }
      const goal = still ? 0 : { start: 1, run: 1, mild: .6 }[mode] || 0; sp += (goal - sp) * (mode === 'jam' ? 1 : Math.min(1, dt * (goal ? 3.2 : 1.6))); if (sp > .002) { ang = (ang + sp * dt * 620) % 360; fan.setAttribute('transform', `rotate(${ang.toFixed(1)} 100 100)`); }
      const p = Math.round(f * 100); fill.style.transform = `scaleX(${f})`; if (pct.textContent !== p + '%') pct.textContent = p + '%'; draw(); idle = mode === 'trip' || mode === 'off' ? idle + dt : 0; if (idle < 3 && !sig?.aborted) raf = requestAnimationFrame(tick); else last = 0;
    };
    const go = () => { if (!raf) { last = 0; raf = requestAnimationFrame(tick); } };
    B.start.addEventListener('click', () => { f = 0; over = 0; note = null; rod.setAttribute('visibility', 'hidden'); set('start'); words('count', 'Starting: a high surge, and that is normal', true); });
    B.mild.addEventListener('click', () => set('mild')); B.jam.addEventListener('click', () => { const c = document.activeElement === B.jam; set('jam'); if (c) B.start.focus(); });
    el.dataset.s = 'off'; B.mild.disabled = B.jam.disabled = true; new ResizeObserver(draw).observe(cv); document.fonts?.ready.then(draw); draw(); sig?.addEventListener('abort', () => cancelAnimationFrame(raf));
  }

  /* ------------------------------------------------ the stage: one large picture and a strip of small ones */
  function stage(el, sig) {
    const fr = $$('.fr', el), strip = document.createElement('div'); strip.className = 'thumbs'; strip.setAttribute('role', 'group'); strip.setAttribute('aria-label', 'Pictures and video');
    const show = i => { fr.forEach((f, j) => { const on = j === i; if (!on) $('video', f)?.pause(); f.classList.toggle('on', on); strip.children[j]?.setAttribute('aria-pressed', String(on)); }); const v = $('video', fr[i]); if (v && v.muted && !still) v.play().catch(() => {}); };
    fr.forEach((f, i) => {
      const b = button('', $('figcaption', f).textContent.split('. ')[0].replace(/\.$/, '')), v = $('video', f), g = $('.shot img, .turn img', f), s = $('.box>svg, .rig>svg', f);
      if (v) { b.append(Object.assign(new Image(), { src: v.poster, alt: '' })); b.insertAdjacentHTML('beforeend', '<svg class="pl" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 3v18l15-9z"/></svg>'); }
      else if (g) b.append(Object.assign(new Image(), { src: g.src, alt: '' }));
      else if (s) b.append(Object.assign(new Image(), { src: 'data:image/svg+xml,' + encodeURIComponent(new XMLSerializer().serializeToString(s).replace('<svg', '<svg font-family="sans-serif"')), alt: '' }));
      b.addEventListener('click', () => show(i)); strip.append(b);
    });
    el.append(strip); el.dataset.ready = ''; $$('[data-spin]', el).forEach(s => spin(s, sig)); $$('[data-rig]', el).forEach(r => rig(r, sig));
    el.addEventListener('click', e => { const a = e.target.closest('a[data-zoom]'); if (a && plain(e)) { e.preventDefault(); enlarge(a); } }); show(0);
  }

  /* ------------------------------------------------ open a project over the page, so nobody loses their place */
  const home = !!$('.cards'), order = $$('.card a[data-open]').map(a => a.dataset.open), pages = new Map(), base = new URL('.', location.href.split('#')[0]).href;
  $$('.stage').forEach(s => stage(s)); $$('.hero .spin').forEach(s => spin(s));
  if (home && 'HTMLDialogElement' in window) {
    const url = k => `${base}projects/${k}.html`;
    const load = k => { if (!pages.has(k)) pages.set(k, fetch(url(k)).then(r => { if (!r.ok) throw 0; return r.text(); }).then(t => { const p = $('.proj', new DOMParser().parseFromString(t, 'text/html')); if (!p) throw 0; const abs = v => new URL(v, url(k)).href; for (const a of ['src', 'href', 'poster', 'data-spin']) $$(`[${a}]`, p).forEach(n => n.setAttribute(a, abs(n.getAttribute(a)))); $$('[srcset]', p).forEach(n => { n.srcset = n.getAttribute('srcset').split(', ').map(s => { const [u, w] = s.split(' '); return `${abs(u)} ${w}`; }).join(', '); }); return p; }).catch(e => { pages.delete(k); throw e; })); return pages.get(k); };
    const box = document.createElement('dialog'); box.className = 'view'; box.setAttribute('aria-label', 'Project');
    box.innerHTML = `<div class="vbar"><p></p><button type="button" data-go="-1" aria-label="Previous project">${LEFT}<span>Previous</span></button><button type="button" data-go="1" aria-label="Next project"><span>Next</span>${RIGHT}</button><button type="button" data-x><span>Close</span>${X}</button></div><div class="vbody"></div>`;
    document.body.append(box); const body = $('.vbody', box); let cur = null, stop = null, from = null, pushed = false;
    const fill = (k, p) => { stop?.abort(); stop = new AbortController(); cur = k; const n = document.importNode(p, true), h = $('h1', n); h.id = 'view-h'; box.setAttribute('aria-labelledby', 'view-h'); body.replaceChildren(n); body.scrollTop = 0; $('.vbar p', box).textContent = `Project ${order.indexOf(k) + 1} of ${order.length}`; stage($('.stage', n), stop.signal); load(order[(order.indexOf(k) + 1) % order.length]).catch(() => {}); };
    const card = k => $(`.card a[data-open="${k}"]`)?.closest('.card');
    const open = async (k, push, src) => {
      let p; try { p = await load(k); } catch { location.href = url(k); return; }
      if (push) { history[box.open ? 'replaceState' : 'pushState']({ view: k }, '', '#' + k); if (!box.open) pushed = true; }
      if (box.open) { fill(k, p); $('h1', body).focus({ preventScroll: true }); return; }
      from = src || document.activeElement; freeze(true); const pic = card(k)?.querySelector('.pic'), go = () => { fill(k, p); box.showModal(); $('h1', body).focus({ preventScroll: true }); };
      if (!still && document.startViewTransition && pic) { pic.style.viewTransitionName = 'shot'; const t = document.startViewTransition(() => { pic.style.viewTransitionName = ''; go(); const b = $('.fr.on .box', body); if (b) b.style.viewTransitionName = 'shot'; }); t.finished.finally(() => { const b = $('.fr.on .box', body); if (b) b.style.viewTransitionName = ''; }); } else go();
    };
    const shut = () => { if (!box.open) return; box.close(); };
    box.addEventListener('wheel', e => { if (!e.target.closest('.vbody') || body.scrollHeight <= body.clientHeight) e.preventDefault(); }, { passive: false });   // the page behind stays put
    box.addEventListener('close', () => { stop?.abort(); body.replaceChildren(); const k = cur; cur = null; freeze(false); if (location.hash === '#' + k) { if (pushed) history.back(); else history.replaceState(null, '', location.pathname + location.search); } pushed = false; const a = from?.isConnected && from !== document.body ? from : $('h3 a', card(k) || document); a?.focus({ preventScroll: !!from?.isConnected }); });
    box.addEventListener('click', e => { if (e.target === box || e.target.closest('[data-x]')) return shut(); const g = e.target.closest('[data-go]'); if (g) open(order[(order.indexOf(cur) + +g.dataset.go + order.length) % order.length], true); });
    box.addEventListener('keydown', e => { if (e.target.closest('.stage') || e.target.matches('input,video')) return; if (e.key === 'ArrowRight') $('[data-go="1"]', box).click(); if (e.key === 'ArrowLeft') $('[data-go="-1"]', box).click(); });
    document.addEventListener('click', e => { const a = e.target.closest('a[data-open]'); if (a && plain(e)) { e.preventDefault(); open(a.dataset.open, true, a); } });
    document.addEventListener('pointerover', e => { const a = e.target.closest('.card')?.querySelector('a[data-open]') || e.target.closest('a[data-open]'); if (a) load(a.dataset.open).catch(() => {}); }, { passive: true });
    const sync = () => { const k = location.hash.slice(1); if (order.includes(k)) { if (k !== cur) open(k, false); } else if (box.open) { pushed = false; shut(); } };
    addEventListener('popstate', sync); sync();
  }
}
