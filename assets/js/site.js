/* Small page behaviors. Every one of them is an extra: the site reads and links fine without this file. */
{
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* header line and current section */
  const top = $('.top'), links = $$('.top nav a').filter(a => a.getAttribute('href').startsWith('#')), secs = links.map(a => $(a.getAttribute('href')));
  let busy = false;
  const mark = () => {
    busy = false; top.classList.toggle('on', scrollY > 8); if (!links.length) return;
    let cur = -1; secs.forEach((s, i) => { if (s && s.getBoundingClientRect().top < innerHeight * 0.45) cur = i; });
    if (scrollY > 8 && innerHeight + scrollY >= document.documentElement.scrollHeight - 4) cur = secs.length - 1;
    links.forEach((a, i) => i === cur ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
  };
  addEventListener('scroll', () => { if (!busy) { busy = true; requestAnimationFrame(mark); } }, { passive: true }); mark();

  /* copy email */
  for (const b of $$('[data-copy]')) { const was = b.textContent; let timer = 0; b.addEventListener('click', async () => {
    let ok = true;
    try { await navigator.clipboard.writeText(b.dataset.copy); } catch { ok = false; }
    b.textContent = ok ? 'Copied' : 'Select the address above to copy'; clearTimeout(timer); timer = setTimeout(() => { b.textContent = was; }, 2200);
  }); }

  /* short silent clips play only while on screen, and always have a pause button */
  for (const v of $$('video[data-poster]')) new IntersectionObserver((e, o) => { if (e.some(x => x.isIntersecting)) { v.poster = v.dataset.poster; o.disconnect(); } }, { rootMargin: '1200px' }).observe(v);
  for (const v of $$('video[data-clip]')) {
    const btn = v.parentElement.querySelector('.play'); let want = !still, on = false;
    const sync = () => { if (want && on) v.play().catch(() => {}); else v.pause(); btn.toggleAttribute('data-paused', !want); btn.setAttribute('aria-label', want ? 'Pause video' : 'Play video'); };
    btn.hidden = false; btn.addEventListener('click', e => { e.preventDefault(); want = !want; sync(); });
    new IntersectionObserver(e => { on = e[e.length - 1].isIntersecting; sync(); }, { threshold: 0.35 }).observe(v); sync();
  }

  /* copper map */
  for (const m of $$('.netmap')) {
    const pick = m.nextElementSibling, btns = $$('button', pick), say = $('p', pick), first = say.textContent;
    const set = k => { k ? m.dataset.on = k : delete m.dataset.on; btns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.net === k))); const b = btns.find(b => b.dataset.net === k); say.textContent = b ? b.dataset.say : first; };
    let held = null;
    btns.forEach(b => b.addEventListener('click', () => { held = held === b.dataset.net ? null : b.dataset.net; set(held); }));
    $$('.n', m).forEach(n => { const k = ['vin', 'sw', 'vout', 'gnd'].find(c => n.classList.contains(c)); if (!k) return; n.addEventListener('click', () => { held = held === k ? null : k; set(held); }); });
  }

  /* overload demo. Relay: IEC standard inverse curve, t = 0.14 x TMS / (M^0.02 - 1), counted up the way the firmware does.
     Breaker: t = 0.25 / (M - 1), from the schematic: a 0.242 s integrator that starts one diode drop above the 1.95 V setting and trips at 0.56 V. */
  const TMS = 0.1;
  for (const d of $$('.demo')) {
    const breaker = d.dataset.mode === 'breaker', load = $('[name=load]', d), setting = $('[name=setting]', d), say = $('.say span', d), live = $('.sr', d);
    const curve = $('.curve', d), over = $('.over-zone', d), rise = $('.rise', d), dot = $('.dot', d), limit = $('.limit', d), instant = $('.instant', d), limT = $('.limit-t', d), insT = $('.instant-t', d);
    const X0 = 46, X1 = 606, Y0 = 262, Y1 = 18, TM = breaker ? 2.1 : 4.2, max = breaker ? 500 : 4, INST = 2.59;   // 5.04 V / 1.95 V
    const tripTime = m => m <= 1.0001 ? Infinity : breaker ? 0.25 / (m - 1) : TMS * 0.14 / (Math.pow(m, 0.02) - 1);
    const sx = v => X0 + (X1 - X0) * v / max, sy = t => Y0 - (Y0 - Y1) * Math.min(t, TM) / TM, base = () => breaker ? +setting.value : 1;
    let f = 0, el = 0, state = '', cur = 0, last = 0, raf = 0, script = null, clock = 0;
    const words = (s, t, loud) => { d.dataset.s = s; if (say.textContent !== t) say.textContent = t; live.textContent = loud ? t : ''; };
    const axes = () => {
      const s = base(), pts = []; for (let v = s * 1.01; v <= (breaker ? Math.min(max, s * INST) : max) + 0.001; v += max / 260) { const t = tripTime(v / s); if (t < TM * 1.15) pts.push(`${sx(v).toFixed(1)},${(Y0 - (Y0 - Y1) * t / TM).toFixed(1)}`); }
      curve.setAttribute('d', 'M' + pts.join('L')); limit.setAttribute('x1', sx(s)); limit.setAttribute('x2', sx(s)); limT.setAttribute('x', sx(s));
      if (breaker) { const xi = Math.min(X1, sx(s * INST)); instant.setAttribute('x', xi); instant.setAttribute('width', Math.max(0, X1 - xi)); insT.setAttribute('x', Math.min(xi + 12, X1 - 128)); $('[data-out=setting]', d).textContent = s + ' mA'; setting.setAttribute('aria-valuetext', s + ' mA'); }
    };
    const draw = () => {
      const x = sx(Math.min(cur, max)), m = cur / base(), t = tripTime(m), y = state === 'trip' ? sy(d._at || 0) : m > 1 ? sy(Math.min(f * t, TM)) : Y0;
      rise.setAttribute('x1', x); rise.setAttribute('x2', x); rise.setAttribute('y2', y); dot.setAttribute('cx', x); dot.setAttribute('cy', y);
      dot.style.fill = rise.style.stroke = state === 'trip' ? '#cf2f22' : m > 1 ? '#c27a1c' : '#189a52';
      const o = $('[data-out=load]', d), w = breaker ? Math.round(cur) + ' mA' : cur.toFixed(1) + ' times normal'; if (o.textContent !== w) { o.textContent = w; load.setAttribute('aria-valuetext', w); } if (!load.matches(':active')) load.value = cur;
    };
    const trip = (at, t = at) => { state = 'trip'; d._at = at; words('trip', t < 0.05 ? 'Shut off right away' : `Shut off after ${t.toFixed(1)} seconds`, true); script = null; draw(); };
    const tick = now => {
      raf = 0; const dt = Math.min(0.05, last ? (now - last) / 1000 : 0); last = now; if (state === 'trip') return;
      if (script) { clock += dt; cur = script(clock); }
      const m = cur / base();
      if (breaker && m >= INST) return trip(0);
      if (m > 1) { const T = tripTime(m); f += dt / T; el += dt; if (f >= 1) return trip(T, el - (f - 1) * T); if (state !== 'count') { state = 'count'; words('count', script && script.surge ? 'Starting: high current, timer counting' : 'Overloaded, timer counting', false); } }
      else { if (state === 'count') { state = 'ok'; words('ok', 'Current fell in time, so it kept running', true); } else if (!state) { state = 'ok'; words('ok', 'Running normally', !!script); } f = el = 0; }
      draw(); if (m > 1 || (script && clock < 6)) raf = requestAnimationFrame(tick); else last = 0;
    };
    const go = () => { if (!raf) { last = 0; raf = requestAnimationFrame(tick); } };
    const fresh = () => { state = ''; f = el = clock = 0; };
    const start = s => { fresh(); script = s; go(); };
    load.addEventListener('input', () => { if (state === 'trip') fresh(); script = null; if (!(state === 'count')) state = ''; cur = +load.value; draw(); go(); });
    if (setting) setting.addEventListener('input', () => { fresh(); script = null; axes(); draw(); go(); });
    const plans = breaker
      ? { ok: () => () => base() * 0.7, mild: () => () => base() * 1.2, big: () => () => base() * 3 }
      : { surge: () => Object.assign(t => t < 0.36 ? 3 : t < 0.69 ? 3 - (t - 0.36) / 0.33 * 2.2 : 0.8, { surge: true }), mild: () => () => 1.5, big: () => () => 3.6 };
    $$('.tries button', d).forEach(b => b.addEventListener('click', () => start(plans[b.dataset.try]())));
    cur = breaker ? 70 : 0.8; axes(); draw(); words('ok', 'Running normally', false); state = 'ok';
    d.classList.add('live');
  }

  /* full-screen pictures: click or Enter to open, arrow keys to move, Esc to close */
  const pics = $$('a[data-zoom]');
  if (pics.length && 'HTMLDialogElement' in window) {
    const ic = p => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${p}"/></svg>`;
    const box = document.createElement('dialog'); box.className = 'box'; box.setAttribute('aria-label', 'Picture viewer');
    box.innerHTML = `<div class="in"><div class="bar"><span aria-live="polite"></span><button type="button" data-x aria-label="Close">${ic('M6 6l12 12M18 6L6 18')}</button></div><div class="hold"><img alt=""></div><div class="btns"><button type="button" data-d="-1" aria-label="Previous picture">${ic('M15 5l-7 7 7 7')}</button><p></p><button type="button" data-d="1" aria-label="Next picture">${ic('M9 5l7 7-7 7')}</button></div></div>`;
    document.body.append(box); let i = 0;
    const show = n => { i = (n + pics.length) % pics.length; const a = pics[i], big = $('.hold img', box); if (big.src !== a.href) { big.style.opacity = 0; big.onload = big.onerror = () => { big.style.opacity = 1; }; big.src = a.href; } big.alt = $('img', a).alt; $('.btns p', box).textContent = a.dataset.zoom; $('.bar span', box).textContent = `${i + 1} of ${pics.length}`; };
    pics.forEach((a, n) => a.addEventListener('click', e => { if (e.metaKey || e.ctrlKey || e.shiftKey) return; e.preventDefault(); show(n); box.showModal(); }));
    box.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; 'x' in b.dataset ? box.close() : show(i + +b.dataset.d); });
    box.addEventListener('keydown', e => { if (e.key === 'ArrowRight') show(i + 1); if (e.key === 'ArrowLeft') show(i - 1); });
    let sx = null; box.addEventListener('pointerdown', e => { sx = e.clientX; }); box.addEventListener('pointerup', e => { if (sx !== null && (!window.visualViewport || visualViewport.scale < 1.05) && Math.abs(e.clientX - sx) > 60 && e.pointerType === 'touch') show(i + (e.clientX < sx ? 1 : -1)); sx = null; });
    if (pics.length < 2) $$('[data-d]', box).forEach(b => { b.hidden = true; b.style.display = 'none'; });
  }
}
