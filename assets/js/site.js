/* Behavior for the whole site. Everything here is an extra: without it, every page still reads and every link still works. */
{
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const ic = (p, w = 2) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="square" aria-hidden="true"><path d="${p}"/></svg>`;
  const LEFT = ic('M14.5 6l-6 6 6 6'), RIGHT = ic('M9.5 6l6 6-6 6'), X = ic('M6 6l12 12M18 6L6 18');
  const button = (html, label, props = {}) => Object.assign(document.createElement('button'), { type: 'button', innerHTML: html, ...props }, label ? { ariaLabel: label } : {});
  const plain = e => e.button === 0 && !e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey;

  /* ------------------------------------------------ header, email button */
  const top = $('.top'), links = $$('.top nav a').filter(a => a.getAttribute('href').startsWith('#')), secs = links.map(a => $(a.getAttribute('href')));
  let queued = false;
  const mark = () => {
    queued = false; if (!top) return; top.classList.toggle('on', scrollY > 8); let cur = -1;
    secs.forEach((s, i) => { if (s && s.getBoundingClientRect().top < innerHeight * .45) cur = i; });
    if (scrollY > 8 && innerHeight + scrollY >= document.documentElement.scrollHeight - 4) cur = secs.length - 1;
    links.forEach((a, i) => i === cur && scrollY > 8 ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
  };
  addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(mark); } }, { passive: true }); mark();
  /* a mailto link does nothing on a computer with no mail app set up, so copy the address, show it, and offer other ways to write */
  for (const b of $$('[data-mail]')) b.addEventListener('click', async e => {
    if (!plain(e)) return; e.preventDefault(); const row = b.parentNode, to = b.getAttribute('href').slice(7); let ok = true; try { await navigator.clipboard.writeText(to); } catch { ok = false; }
    let p = row.nextElementSibling; if (!p?.matches('.mail')) { p = document.createElement('p'); p.className = 'mail'; p.setAttribute('role', 'status'); row.after(p); await new Promise(r => setTimeout(r, 30)); }
    p.innerHTML = `<span><b>${to}</b>${ok ? ' copied.' : ''}</span> <span>Write in <a href="https://mail.google.com/mail/?view=cm&fs=1&to=${to}" target="_blank" rel="noopener">Gmail</a> <a href="https://outlook.office.com/mail/deeplink/compose?to=${to}" target="_blank" rel="noopener">Outlook</a> <a href="mailto:${to}">Mail app</a></span>`;
  });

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
  for (const a of $$('.trip a')) a.addEventListener('click', e => { if (plain(e)) { e.preventDefault(); enlarge(a); } });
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
    turn.tabIndex = 0; turn.setAttribute('role', 'group'); turn.setAttribute('aria-label', 'Power supply board. Use the left and right arrow keys to turn it, plus and minus to zoom, and up and down to go through its parts.');
    const S = Array(N), O = Array(M + 1), Q = Array(N), QO = Array(1); let begun = false, a = 0, k = 0, ga = 0, gk = 0, v = 0, raf = 0, names;
    /* zoom: z is how much closer, (vx, vy) is the point of the 1040 x 650 picture in the middle of the view; g* are where they are heading */
    const ZMAX = 3.2, FAR = 1.05; let z = 1, gz = 1, vx = 520, vy = 325, gx = 520, gy = 325;
    const base = () => Math.min(turn.clientWidth / 1040, turn.clientHeight / 650) || 1, zoomed = () => gz > FAR;
    const fence = (x, y, zz) => { const q = base() * zz, w = turn.clientWidth / 2 / q, h = turn.clientHeight / 2 / q, m = (v, lo, hi, c, r) => lo + r > hi - r ? c : Math.min(hi - r, Math.max(lo + r, v)); return [m(x, 20, 1035, 520, w), m(y, 40, 635, 325, h)]; };
    const get = (set, i, f) => set[i] ||= new Promise(r => { const p = new Image(); p.decoding = 'async'; p.onload = () => { (p.decode ? p.decode().catch(() => {}) : Promise.resolve()).then(() => { set[i] = p; r(p); if (!raf) draw(); }); }; p.onerror = () => { set[i] = null; r(null); }; p.src = `${dir}${f}${String(i).padStart(2, '0')}.webp`; });
    const begin = () => { if (begun) return; begun = true; know(); (async () => { const seq = []; for (const st of [8, 4, 2, 1]) for (let i = 0; i < N; i += st) if (!seq.includes(i)) seq.push(i); for (let j = 0; j < seq.length; j += 6) { if (sig?.aborted) return; await Promise.all(seq.slice(j, j + 6).map(i => get(S, i, 's'))); } })(); if (M) (async () => { for (const st of [6, 3, 1]) for (let i = st; i <= M; i += st) { if (sig?.aborted) return; if (!O[i]) await get(O, i, 'o'); } })(); };
    /* once the page is quiet, fetch every fourth view, so the very first drag already turns the board */
    const early = () => { if (navigator.connection?.saveData || begun) return; (async () => { for (let i = 0; i < N; i += 4) { if (sig?.aborted || begun) return; await get(S, i, 's'); } })(); };
    const idle = () => ('requestIdleCallback' in window ? requestIdleCallback(early, { timeout: 4000 }) : setTimeout(early, 1200)); if (document.readyState === 'complete') idle(); else addEventListener('load', () => setTimeout(idle, 600), { once: true });
    const ready = x => x instanceof Image;
    new ResizeObserver(() => { if (z > 1) { [gx, gy] = fence(gx, gy, gz); vx = gx; vy = gy; } if (!raf && (z > 1 || sel)) draw(); }).observe(turn);
    const near = (set, i, n, wrap) => { for (let d = 0; d <= n; d++) for (const j of [i - d, i + d]) { const q = wrap ? (j % n + n) % n : j; if (q >= 0 && ready(set[q])) return q; } return -1; };
    let shown = 0; const at = () => ((-Math.round(a) % N) + N) % N, open = () => M && k > .5 / M;
    /* the sharp picture for what is showing, once it has arrived (there is one for every second view, and one fully apart) */
    const sharp = () => { if (z <= FAR) return null; const q = open() ? (k > .99 ? QO[0] : null) : Q[at()]; return ready(q) ? q : null; };
    const fetchSharp = () => { if (!zoomed()) return; if (gk > .99 && M) get(QO, 0, 'zo'); else if (gk < .01) { const i = ((-Math.round(ga) % N) + N) % N; if (i % 2 === 0) get(Q, i, 'z'); } };
    const draw = () => {
      const o = open(), s = sharp(), i = o ? near(O, Math.round(k * M), M, false) : near(S, at(), N, true), f = s || (o ? O : S)[i]; if (!f) return; shown = s ? (o ? M : at()) : i; const y0 = M ? Math.round(k * 20) : 0;
      if (z <= 1.001) { if (cv.width !== 1040 || cv.height !== 650) { cv.width = 1040; cv.height = 650; } cx.clearRect(0, 0, 1040, 650); cx.drawImage(f, 0, y0, 1040, 650); }
      else { const d = Math.min(2, devicePixelRatio || 1), w = Math.round(turn.clientWidth * d), h = Math.round(turn.clientHeight * d), q = base() * z * d; if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } cx.clearRect(0, 0, w, h); cx.imageSmoothingQuality = 'high'; cx.drawImage(f, w / 2 - vx * q, h / 2 + (y0 - vy) * q, 1040 * q, 650 * q); }
      if (cv.hidden) { cv.hidden = false; im.style.visibility = 'hidden'; } names?.classList.toggle('on', k > .93 && z < FAR); turn.classList.toggle('moved', at() !== 0 || z > FAR); if (sel) place();
    };
    /* tap a part to see what it does. The camera below is the one the pictures were rendered with, so the label can follow its part as the board turns, zooms or comes apart. */
    let parts = null, list = null, sel = null; const tag = document.createElement('div'), told = document.createElement('p'); tag.className = 'tag'; tag.hidden = true; tag.setAttribute('aria-hidden', 'true'); tag.innerHTML = '<i></i><div><b></b><span></span></div>'; told.className = 'sr'; told.setAttribute('role', 'status'); turn.append(tag); el.append(told);
    const camera = () => {
      const kk = open() ? shown / M : 0, s = kk * kk * (3 - 2 * kk), az = (open() ? -28 : -28 + 9 * shown) * Math.PI / 180, e = (34 - 10 * s) * Math.PI / 180, D = 207 + 93 * s, tz = 3 * (1 - s) + 2.65 * s * s, lift = 18.36 * s + .07;
      const f = [-Math.cos(e) * Math.sin(az), Math.cos(e) * Math.cos(az), -Math.sin(e)], r = [Math.cos(az), Math.sin(az), 0], u = [r[1] * f[2], -r[0] * f[2], r[0] * f[1] - r[1] * f[0]], c = [-D * f[0], -D * f[1], tz - D * f[2]], q = base() * z, y0 = M ? Math.round(k * 20) : 0, w = turn.clientWidth / 2, h = turn.clientHeight / 2;
      return (x, y, zz) => { const p = [x - c[0], y - c[1], zz + lift - c[2]], d = p[0] * f[0] + p[1] * f[1] + p[2] * f[2]; return [w + (520 + 2744.4 * (p[0] * r[0] + p[1] * r[1]) / d - vx) * q, h + (325 + y0 - 2744.4 * (p[0] * u[0] + p[1] * u[1] + p[2] * u[2]) / d - vy) * q, d]; };
    };
    const outline = (P, see) => { const [, x0, x1, y0, y1, h] = P, c = []; for (const x of [x0, x1]) for (const y of [y0, y1]) for (const zz of [0, h]) c.push(see(x, y, zz)); return c; };
    const hull = c => { const p = [...c].sort((m, n) => m[0] - n[0] || m[1] - n[1]), half = q => { const o = []; for (const t of q) { while (o.length > 1 && (o.at(-1)[0] - o.at(-2)[0]) * (t[1] - o.at(-2)[1]) - (o.at(-1)[1] - o.at(-2)[1]) * (t[0] - o.at(-2)[0]) <= 0) o.pop(); o.push(t); } o.pop(); return o; }; return [...half(p), ...half(p.reverse())]; };
    const inside = (h, x, y) => h.every((p, i) => { const q = h[(i + 1) % h.length]; return (q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]) >= 0; });
    const place = () => {
      const see = camera(), c = outline(sel, see), mid = see((sel[1] + sel[2]) / 2, (sel[3] + sel[4]) / 2, sel[5]), X = c.map(p => p[0]), Y = c.map(p => p[1]), x0 = Math.min(...X) - 4, x1 = Math.max(...X) + 4, y0 = Math.min(...Y) - 4, y1 = Math.max(...Y) + 4, W = turn.clientWidth, H = turn.clientHeight, hero = el.closest('.board') && innerWidth > 960, edge = hero ? 46 : 8, lip = hero && z > FAR ? 27 : 8;
      const gone = mid[0] < 0 || mid[0] > W || mid[1] < 0 || mid[1] > H || (list || []).some(P => P !== sel && inside(hull(outline(P, see)), mid[0], mid[1]) && see((P[1] + P[2]) / 2, (P[3] + P[4]) / 2, P[5] / 2)[2] < mid[2] - 1); /* out of view, or behind a bigger part */ tag.classList.toggle('gone', gone); if (gone) return; const [ring, box] = tag.children; ring.style.cssText = `transform:translate(${x0}px,${y0}px);width:${x1 - x0}px;height:${y1 - y0}px`;
      const bw = box.offsetWidth, bh = box.offsetHeight, up = y0 - bh - 8, dn = y1 + 8, top = up >= lip ? up : dn + bh <= H - 8 ? dn : (y0 + y1) / 2 > H / 2 ? lip : H - bh - 8;
      let left = Math.max(8, Math.min(W - bw - edge, (x0 + x1 - bw) / 2)); const l = tools.offsetLeft, t = tools.offsetTop, r = l + tools.offsetWidth, b = t + tools.offsetHeight;
      if (left < r + 8 && left + bw > l - 8 && top < b + 8 && top + bh > t - 8) left = l > W / 2 ? Math.max(8, l - bw - 8) : Math.min(W - bw - 8, r + 8);
      box.style.transform = `translate(${left}px,${top}px)`;
    };
    const choose = P => { sel = P; tag.hidden = !P; told.textContent = P ? `${P[0]}, ${P[6]}, ${P[7]}. ${P[8]}` : ''; if (P) { $('b', tag).textContent = `${P[6]}, ${P[7]}`; $('span', tag).textContent = P[8]; place(); } };
    const know = () => parts ||= fetch(dir + 'parts.json').then(r => r.json()).catch(() => []).then(j => list = j);
    const tapAt = async (x, y) => {
      await know(); const see = camera(), r = turn.getBoundingClientRect(), px = x - r.left, py = y - r.top; let best = null, far = 1e9;
      for (const P of list) { const c = outline(P, see), m = see((P[1] + P[2]) / 2, (P[3] + P[4]) / 2, P[5] / 2); if (inside(hull(c), px, py) && m[2] < far) { best = P; far = m[2]; } }
      if (!best) { far = 24; for (const P of list) { const m = see((P[1] + P[2]) / 2, (P[3] + P[4]) / 2, P[5] / 2), d = Math.hypot(m[0] - px, m[1] - py); if (d < far) { best = P; far = d; } } }
      choose(best === sel ? null : best);
    };
    let was = 0;   // the motion follows the clock, so it takes the same time on a slow phone and on a fast screen
    const loop = now => {
      raf = 0; let go = false; const n = was ? Math.min(30, Math.max(.2, (now - was) / 16.7)) : 1, part = x => still ? 1 : 1 - (1 - x) ** n; was = now;
      if (gk > 0 || k > .001) { const home = Math.round(a / N) * N; if (Math.abs(a - home) > .05 && gk > 0) { ga = home; a += (home - a) * part(.28); if (Math.abs(a - home) < .3) a = home; go = true; } else { k += (gk - k) * part(.22); if (Math.abs(gk - k) < .004) { k = gk; go = !gk; } else go = true; } }
      else if (px === null && Math.abs(v) > .02) { const q = Math.min(n, 6); ga += v * q; v *= .93 ** q; a = ga; go = true; }
      else if (Math.abs(ga - a) > .02) { a += (ga - a) * part(.25); go = true; }
      if (z !== gz || vx !== gx || vy !== gy) { const e = part(.24); z += (gz - z) * e; vx += (gx - vx) * e; vy += (gy - vy) * e; if (Math.abs(gz - z) < .004 && Math.abs(gx - vx) + Math.abs(gy - vy) < .3) { z = gz; vx = gx; vy = gy; } else go = true; }
      draw(); if (go) raf = requestAnimationFrame(loop); else was = 0;
    };
    const kick = () => { if (!raf) raf = requestAnimationFrame(loop); };
    const whole = () => { if (gk) { gk = 0; if (range) { range.value = 0; range.setAttribute('aria-valuetext', 'Whole'); } } };
    const by = d => { begin(); whole(); v = 0; ga = Math.round(ga) + d; fetchSharp(); kick(); };
    /* zoom to a level, keeping the point under the finger or mouse where it is */
    const tools = document.createElement('div'), hint = $('.drag', el.parentNode), turnText = hint?.textContent; tools.className = 'zoomer'; tools.setAttribute('role', 'group'); tools.setAttribute('aria-label', 'Zoom');
    const out = button(ic('M5 12h14'), 'Zoom out', { disabled: true }), inn = button(ic('M5 12h14M12 5v14'), 'Zoom in'); tools.append(out, inn); el.append(tools);
    const zoomTo = (n, e, now) => {
      begin(); n = Math.min(ZMAX, Math.max(1, n)); if (n < FAR) n = 1; const r = turn.getBoundingClientRect(), q = base(), dx = e ? e.clientX - r.left - r.width / 2 : 0, dy = e ? e.clientY - r.top - r.height / 2 : 0, x = gx + dx / q / gz, y = gy + dy / q / gz;
      /* the buttons zoom toward the chosen part, if there is one */
      let nx = x - dx / q / n, ny = y - dy / q / n; if (!e && sel && !tag.classList.contains('gone')) { const m = camera()((sel[1] + sel[2]) / 2, (sel[3] + sel[4]) / 2, sel[5] / 2); nx = vx + (m[0] - r.width / 2) / q / z; ny = vy + (m[1] - r.height / 2) / q / z; }
      gz = n; [gx, gy] = n === 1 ? [520, 325] : fence(nx, ny, n); if (now) { z = gz; vx = gx; vy = gy; }
      if (zoomed()) { v = 0; if (!gk) ga = 2 * Math.round(ga / 2); } turn.classList.toggle('near', zoomed()); out.disabled = gz === 1; inn.disabled = gz > ZMAX - .01; if (hint) hint.textContent = zoomed() ? 'Drag to move, or tap a part. ' : turnText; fetchSharp(); kick();
    };
    const STEPS = [1, 1.9, ZMAX]; inn.addEventListener('click', () => { zoomTo(STEPS.find(s => s > gz + .05) || ZMAX); if (inn.disabled) out.focus({ preventScroll: true }); }); out.addEventListener('click', () => { zoomTo([...STEPS].reverse().find(s => s < gz - .05) || 1); if (out.disabled) inn.focus({ preventScroll: true }); });
    let wz = 1, gs = 1; turn.addEventListener('wheel', e => { if (!e.ctrlKey) return; e.preventDefault(); wz = Math.min(ZMAX, Math.max(1, (zoomed() ? gz : Math.min(wz, FAR)) * Math.exp(-e.deltaY * .012))); zoomTo(wz, e, true); }, { passive: false });
    turn.addEventListener('gesturestart', e => { e.preventDefault(); gs = gz; }); turn.addEventListener('gesturechange', e => { e.preventDefault(); if (!P.size) zoomTo(gs * e.scale, e, true); });
    const P = new Map(); let px = null, sx = 0, lx = 0, lt = 0, ly = 0, far = 0, tap = 0, tx = 0, ty = 0, pinch = null;
    const two = () => { const [p, q] = [...P.values()]; return { d: Math.hypot(p.clientX - q.clientX, p.clientY - q.clientY) || 1, e: { clientX: (p.clientX + q.clientX) / 2, clientY: (p.clientY + q.clientY) / 2 } }; };
    turn.addEventListener('pointerenter', begin); turn.addEventListener('focus', begin);
    turn.addEventListener('pointerdown', e => {
      if (e.button || P.size > 1) return; begin(); P.set(e.pointerId, e); try { turn.setPointerCapture(e.pointerId); } catch {} turn.classList.add('held'); v = 0; far = P.size > 1 ? 99 : 0;
      if (P.size === 2) { pinch = { d: two().d, z: gz }; px = null; return; }
      px = lx = sx = e.clientX; ly = e.clientY; lt = performance.now(); if (!zoomed()) ga = a;
    });
    turn.addEventListener('pointermove', e => {
      if (!P.has(e.pointerId)) return; P.set(e.pointerId, e); if (pinch && P.size === 2) { const t = two(); zoomTo(pinch.z * t.d / pinch.d, t.e, true); return; }
      if (px === null) return; far += Math.abs(e.clientX - lx) + Math.abs(e.clientY - ly);
      if (zoomed()) { const q = base() * gz; [gx, gy] = fence(gx - (e.clientX - lx) / q, gy - (e.clientY - ly) / q, gz); vx = gx; vy = gy; lx = e.clientX; ly = e.clientY; kick(); return; }
      if (Math.abs(e.clientX - sx) > 8) whole(); ly = e.clientY; const w = turn.clientWidth, d = (e.clientX - lx) / w * N * 1.15, now = performance.now(); ga += d; v = d * .55 * Math.min(1, 16 / Math.max(4, now - lt)); lx = e.clientX; lt = now; a = ga; kick(); });
    const up = e => {
      if (!P.delete(e.pointerId)) return; if (pinch) { if (P.size === 1) { const q = [...P.values()][0]; px = lx = q.clientX; ly = q.clientY; } if (P.size < 2) pinch = null; if (P.size) return; }
      if (P.size) return; turn.classList.remove('held'); if (px === null) return; px = null; const now = performance.now(); if (now - lt > 60 || still || e.type !== 'pointerup') v = 0;
      /* two quick taps or clicks in one place zoom in there, or back out */
      if (far < 8 && e.type === 'pointerup') { if (now - tap < 340 && Math.hypot(e.clientX - tx, e.clientY - ty) < 28) { tap = 0; zoomTo(zoomed() ? 1 : 2.6, e); } else { tap = now; tx = e.clientX; ty = e.clientY; tapAt(tx, ty); } } else tap = 0;
      kick();
    };
    turn.addEventListener('pointerup', up); turn.addEventListener('pointercancel', up); turn.addEventListener('dragstart', e => e.preventDefault());
    turn.addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; const d = { ArrowLeft: -2, ArrowRight: 2 }[e.key]; if (d) { e.preventDefault(); e.stopPropagation(); by(d); } else if (e.key === '+' || e.key === '=') zoomTo(gz * 1.5); else if (e.key === '-') zoomTo(gz / 1.5); else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); const up = e.key === 'ArrowUp'; know().then(() => { const l = list; if (l.length) choose(l[(l.indexOf(sel) + (up ? (sel ? -1 : 0) : 1) + l.length) % l.length]); if (zoomed() && sel) { const m = camera()((sel[1] + sel[2]) / 2, (sel[3] + sel[4]) / 2, sel[5] / 2), q = base() * z; [gx, gy] = fence(vx + (m[0] - turn.clientWidth / 2) / q, vy + (m[1] - turn.clientHeight / 2) / q, gz); kick(); } }); } else if (e.key === 'Escape' && (zoomed() || sel)) { e.preventDefault(); e.stopPropagation(); choose(null); zoomTo(1); } });
    $$('[data-t]', el).forEach(b => b.addEventListener('click', () => by((zoomed() ? 4 : 5) * b.dataset.t)));
    if (range) {
      names = document.createElement('ul'); names.className = 'names'; names.setAttribute('aria-hidden', 'true'); names.innerHTML = [['Parts', 17], ['Solder mask', 42.5], ['Copper', 50], ['Fiberglass', 58.5], ['Copper', 66], ['Solder mask', 72.5]].map(([t, y]) => `<li style="top:${y}%">${t}</li>`).join('');
      const fit = document.createElement('div'); fit.style.cssText = 'position:absolute;inset:0;margin:auto;pointer-events:none'; fit.append(names); turn.append(fit);
      const size = () => { const w = turn.clientWidth, h = turn.clientHeight, s = Math.min(w / 16, h / 10); fit.style.width = s * 16 + 'px'; fit.style.height = s * 10 + 'px'; }; new ResizeObserver(size).observe(turn);
      range.addEventListener('input', () => { begin(); v = 0; gk = range.value / 100; fetchSharp(); range.setAttribute('aria-valuetext', gk > .97 ? 'Apart' : gk < .03 ? 'Whole' : Math.round(gk * 100) + '% apart'); kick(); });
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
      if (note) { const s = `Off after ${note.s.toFixed(1)} s`, tw = cx.measureText(s).width; cx.fillStyle = '#c62f24'; const free = L + cx.measureText('Motor current').width + 14; cx.fillText(s, Math.min(w - R - tw, Math.max(free, x(note.t) - tw / 2)), 22); }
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

  /* ------------------------------------------------ drawings you can drag. Each scene has a slider, draws on a 640 x 330 sheet and steps in real time. */
  const INK = '#0f1b2d', SOFT = '#566074', BLUE = '#1d4ed8', RED = '#c62f24', GREEN = '#13804a', AMBER = '#e09a26', LINE = '#c9d1dd';
  const SCENES = {
    /* Breaker: t = 0.21 / (M - 1) from the schematic (the timer rests about 0.3 V above its 1.95 V level), instant above 2.59 times the setting. Shown three times slower. */
    breaker() {
      const SET = 100, INST = 2.59; let mA = 70, f = 0, off = false, phase = 0; const loop = [[70, 45], [570, 45], [570, 285], [70, 285]], per = 2 * (500 + 240);
      const at = d => { d = ((d % per) + per) % per; for (const [i, L] of [500, 240, 500, 240].entries()) { if (d < L) { const [x0, y0] = loop[i], [x1, y1] = loop[(i + 1) % 4]; return [x0 + (x1 - x0) * d / L, y0 + (y1 - y0) * d / L]; } d -= L; } return loop[0]; };
      return {
        label: 'Current', min: 0, max: 400, step: 5, value: 70, button: 'Reset', aria: 'Drawing of the breaker circuit: a 12 volt supply, a lamp as the load, the sensing resistor and the transistor switch, with dots moving at the speed of the current',
        out: v => v + ' mA', input(v, ui) { mA = v; if (!off) ui.say(mA > SET ? 'count' : 'run', mA > SET ? 'Overload: the timer is running' : mA ? 'Normal current: stays on' : 'No current'); },
        press(ui) { off = false; f = 0; ui.set(70); }, busy: () => !off && mA > 0,
        tick(dt, ui) { if (off) return; const m = mA / SET; phase += mA * dt * .9; if (m >= INST) { off = true; f = 1; ui.say('trip', 'Big overload: shut off right away', true); } else if (m > 1) { const t = .21 / (m - 1); f += dt / (t * 3); if (f >= 1) { f = 1; off = true; ui.say('trip', `Small overload: shut off after ${t < 1 ? t.toFixed(2) : t.toFixed(1)} s`, true); } } else f = Math.max(0, f - dt * 2); },
        draw(c, T) {
          const live = off ? 0 : mA; c.lineWidth = 4; c.strokeStyle = INK; c.strokeRect(70, 45, 500, 240);
          if (live) { c.fillStyle = AMBER; for (let d = phase % 37; d < per; d += 37) { const [x, y] = at(d); c.beginPath(); c.arc(x, y, 5.5, 0, 7); c.fill(); } }
          c.fillStyle = '#fafbfd'; c.fillRect(50, 140, 40, 50); c.beginPath(); c.moveTo(42, 152); c.lineTo(98, 152); c.stroke(); c.lineWidth = 8; c.beginPath(); c.moveTo(54, 178); c.lineTo(86, 178); c.stroke(); T('12 V', 106, 172, 20, 700);
          const g = Math.min(1, live / 260); if (g) { const r = c.createRadialGradient(570, 165, 8, 570, 165, 40 + 60 * g); r.addColorStop(0, `rgba(255,190,40,${.95 * g})`); r.addColorStop(1, 'rgba(255,190,40,0)'); c.fillStyle = r; c.beginPath(); c.arc(570, 165, 40 + 60 * g, 0, 7); c.fill(); }
          c.lineWidth = 4; c.fillStyle = `rgb(255,${Math.round(255 - 40 * g)},${Math.round(255 - 170 * g)})`; c.beginPath(); c.arc(570, 165, 30, 0, 7); c.fill(); c.stroke(); c.lineWidth = 3; c.beginPath(); c.moveTo(549, 144); c.lineTo(591, 186); c.moveTo(591, 144); c.lineTo(549, 186); c.stroke(); T('Load', 528, 172, 20, 700, INK, 'right');
          c.fillStyle = '#fafbfd'; c.fillRect(166, 262, 88, 46); c.lineWidth = 5; c.strokeStyle = off ? RED : INK; c.beginPath(); c.moveTo(254, 285); if (off) c.lineTo(180, 247); else c.lineTo(166, 285); c.stroke(); for (const x of [166, 254]) { c.fillStyle = off ? RED : INK; c.beginPath(); c.arc(x, 285, 7, 0, 7); c.fill(); } T(off ? 'Switch open' : 'Switch', 210, 322, 19, 700, off ? RED : INK, 'center');
          c.strokeStyle = INK; c.lineWidth = 4; c.fillStyle = '#fafbfd'; c.fillRect(396, 266, 88, 38); c.beginPath(); c.moveTo(396, 285); for (let i = 0; i < 6; i++) c.lineTo(406 + i * 13.5, 285 + (i % 2 ? 11 : -11)); c.lineTo(484, 285); c.stroke(); T('2 Ω sensor', 440, 322, 19, 700, INK, 'center');
          const x0 = 180, W = 280, X = v => x0 + W * v / 400; for (const [a, b, col] of [[0, 100, '#cfe6d8'], [100, 259, '#f6dfb4'], [259, 400, '#f2c4bf']]) { c.fillStyle = col; c.fillRect(X(a), 112, X(b) - X(a) - 2, 22); } c.fillStyle = INK; c.beginPath(); c.moveTo(X(mA), 108); c.lineTo(X(mA) - 9, 92); c.lineTo(X(mA) + 9, 92); c.fill(); T('OK', X(50), 156, 17, 500, GREEN, 'center'); T('waits', X(180), 156, 17, 500, '#8a5410', 'center'); T('cuts', X(330), 156, 17, 500, RED, 'center');
          T('Trip timer', x0, 200, 18, 500); c.fillStyle = '#e3e8ef'; c.fillRect(x0, 210, W, 16); c.fillStyle = off ? RED : AMBER; c.fillRect(x0, 210, W * f, 16);
        }
      };
    },
    /* Op-amp filter: gain = 10k / 1.5k as a high-pass with its corner at 10.6 kHz. Dots are the lab readings. */
    opamp() {
      const FC = 10610, R = [[500, .068], [1000, .136], [2000, .268], [5000, .619], [10610, 1.036], [20000, 1.297], [50000, 1.248], [100000, .715], [200000, .353], [500000, .107]].map(([f, v]) => [f, v * 2 * Math.SQRT2 / .6]);
      const gain = f => 10 / 1.5 / Math.sqrt(1 + (FC / f) ** 2), F = v => 500 * 10 ** (v / 100), name = f => f < 1000 ? Math.round(f / 10) * 10 + ' Hz' : f < 1e4 ? (f / 1000).toFixed(1) + ' kHz' : Math.round(f / 1000) + ' kHz'; let f = F(60), ph = 0;
      return {
        label: 'Frequency', min: 0, max: 300, step: 1, value: 60, aria: 'Left: the input wave and the output wave. Right: the calculated response curve with a marker at the chosen frequency and dots for the lab readings',
        out: v => name(F(v)), input(v, ui) { f = F(v); const g = gain(f); ui.say('run', g < 1 ? `Held back: the output is ${g.toFixed(1)} times the input` : `The output is ${g.toFixed(1)} times the input`); }, busy: () => !still, tick(dt) { ph += dt * 3.2; },
        draw(c, T) {
          const g = gain(f), cyc = 1.4 + 6 * Math.log10(f / 500) / 3, sh = Math.PI * 1.5 - Math.atan(f / FC), Y = 172, wave = (A, s, col, w) => { c.strokeStyle = col; c.lineWidth = w; c.lineJoin = 'round'; c.beginPath(); for (let x = 0; x <= 280; x += 2) { const y = Y - A * Math.sin(x / 280 * cyc * 2 * Math.PI - ph + s); x ? c.lineTo(20 + x, y) : c.moveTo(20, y); } c.stroke(); };
          c.strokeStyle = LINE; c.lineWidth = 1.5; c.beginPath(); c.moveTo(20, Y); c.lineTo(300, Y); c.stroke(); wave(15 * g, sh, BLUE, 5); wave(15, 0, AMBER, 4); T('In', 20, 40, 20, 700, '#a8650f'); T('Out', 58, 40, 20, 700, BLUE);
          const x0 = 356, x1 = 624, y0 = 276, y1 = 40, lx = q => x0 + (x1 - x0) * Math.log(q / 400) / Math.log(625000 / 400), ly = q => y0 - (y0 - y1) * Math.log(q / .25) / Math.log(14 / .25); c.lineWidth = 1.5; for (const q of [.5, 1, 2, 5, 10]) { c.strokeStyle = '#e3e8ef'; c.beginPath(); c.moveTo(x0, ly(q)); c.lineTo(x1, ly(q)); c.stroke(); if (q !== .5) T(q + '×', x0 - 8, ly(q) + 6, 16, 400, SOFT, 'right'); }
          c.strokeStyle = INK; c.lineWidth = 2; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y0); c.stroke(); for (const [q, n] of [[1e3, '1k'], [1e4, '10k'], [1e5, '100k']]) T(n, lx(q), y0 + 24, 16, 400, SOFT, 'center'); T('Hz', x1, y0 + 24, 16, 400, SOFT, 'right');
          c.strokeStyle = BLUE; c.lineWidth = 4; c.beginPath(); for (let i = 0; i <= 80; i++) { const q = 420 * (6e5 / 420) ** (i / 80); i ? c.lineTo(lx(q), ly(gain(q))) : c.moveTo(lx(q), ly(gain(q))); } c.stroke(); for (const [q, v] of R) { c.fillStyle = '#b0501e'; c.beginPath(); c.arc(lx(q), ly(v), 5, 0, 7); c.fill(); }
          c.strokeStyle = SOFT; c.lineWidth = 1.5; c.setLineDash([5, 5]); c.beginPath(); c.moveTo(lx(f), y0); c.lineTo(lx(f), ly(g)); c.stroke(); c.setLineDash([]); c.fillStyle = INK; c.strokeStyle = '#fff'; c.lineWidth = 3; c.fillRect(lx(f) - 9, ly(g) - 9, 18, 18); c.strokeRect(lx(f) - 9, ly(g) - 9, 18, 18);
        }
      };
    },
    /* Traffic light: the ten steps read off the breadboard video, drawn as a crossing with cars. */
    lights() {
      const G = '#1f9d55', Yl = '#e8a51c', Rd = '#d8392c', seq = [...Array(4).fill([Rd, G]), [Rd, Yl], ...Array(4).fill([G, Rd]), [Yl, Rd]], CX = 320, CY = 122, HW = 40; let i = 0, t = 0, run = !still;
      /* one lane each way in, so each road is a line of cars. d = distance along the road, the stop line is at 0 */
      const roads = [{ from: -130, to: 260, cars: [-20, -78, 150] }, { from: -330, to: 420, cars: [-20, -78, -210, 190] }], cols = ['#1d4ed8', '#0f1b2d', '#b0501e', '#5b7f9f'];
      const words = () => { const [a, b] = seq[i], n = { [G]: 'green', [Yl]: 'yellow', [Rd]: 'red' }; return `Road A is ${n[a]}, road B is ${n[b]}`; };
      return {
        label: 'Step', min: 1, max: 10, step: 1, value: 1, button: run ? 'Pause' : 'Play', aria: 'Drawing of a crossing seen from above. Cars on road A and road B stop and go with the lights', out: v => v + ' of 10',
        input(v, ui, user) { i = v - 1; t = 0; if (user && run) { run = false; ui.button('Play'); } ui.say('run', words()); }, press(ui) { run = !run; ui.button(run ? 'Pause' : 'Play'); }, busy: () => run || !still,
        tick(dt, ui) {
          if (run) { t += dt; if (t >= 1) { t -= 1; i = (i + 1) % 10; ui.set(i + 1, true); } }
          roads.forEach((r, k) => { const go = seq[i][k] === G, o = roads[1 - k].cars.some(d => d > 4 && d < 2 * HW + 46), len = r.to - r.from; r.cars.sort((a, b) => b - a); r.cars = r.cars.map((d, n) => { let nd = d + 215 * dt; if (d <= 0 && nd > 0 && (!go || o)) nd = 0; const lead = n ? r.cars[n - 1] : Infinity; if (nd > lead - 56) nd = Math.max(d, lead - 56); return nd; }).map((d, n, all) => d > r.to && Math.min(...all) > r.from + 56 ? r.from : d); });
        },
        draw(c, T) {
          c.fillStyle = '#e9eef0'; c.fillRect(0, 0, 640, 244); c.fillStyle = '#48525f'; c.fillRect(CX - HW, 0, 2 * HW, 244); c.fillRect(0, CY - HW, 640, 2 * HW); c.fillStyle = '#fff'; c.fillRect(CX - HW, CY - HW - 9, 2 * HW, 5); c.fillRect(CX - HW - 9, CY - HW, 5, 2 * HW);
          const [a, b] = seq[i]; c.save(); c.beginPath(); c.rect(0, 0, 640, 244); c.clip(); roads.forEach((r, k) => r.cars.forEach((d, n) => { c.fillStyle = cols[(n + k * 2) % 4]; const p = d - 14; k ? (c.fillRect(CX - HW + p - 42, CY - 13, 42, 26), c.fillStyle = 'rgba(255,255,255,.75)', c.fillRect(CX - HW + p - 16, CY - 10, 7, 20)) : (c.fillRect(CX - 13, CY - HW + p - 42, 26, 42), c.fillStyle = 'rgba(255,255,255,.75)', c.fillRect(CX - 10, CY - HW + p - 16, 20, 7)); })); c.restore();
          const head = (x, y, on, n, tx, al) => { c.fillStyle = INK; c.fillRect(x, y, 26, 70); [Rd, Yl, G].forEach((q, j) => { c.fillStyle = q === on ? q : '#3a4658'; c.beginPath(); c.arc(x + 13, y + 14 + j * 21, 8.5, 0, 7); c.fill(); }); T(n, tx, y + 20, 19, 700, INK, al); }; head(CX + HW + 12, 6, a, 'Road A', CX + HW + 46); head(CX - HW - 40, CY + HW + 8, b, 'Road B', CX - HW - 48, 'right');
          c.fillStyle = '#fff'; c.fillRect(0, 244, 640, 86); ['A', 'B'].forEach((n, k) => { c.globalAlpha = 1; T(n, 26, 272 + k * 32, 18, 700, INK, 'center'); seq.forEach((q, j) => { c.fillStyle = q[k]; c.globalAlpha = j === i ? 1 : .42; c.fillRect(48 + j * 58, 256 + k * 32, 54, 22); }); }); c.globalAlpha = 1; c.strokeStyle = INK; c.lineWidth = 3; c.strokeRect(45 + i * 58, 251, 60, 64);
        }
      };
    }
  };
  function live(el, sig) {
    const S = SCENES[el.dataset.live](); el.innerHTML = `<canvas role="img"></canvas><p class="say"><i class="led" aria-hidden="true"></i><span></span></p><div class="ctl"><label><span>${S.label}</span><input type="range" min="${S.min}" max="${S.max}" step="${S.step}" value="${S.value}"><output aria-live="off"></output></label>${S.button ? `<button type="button">${S.button}</button>` : ''}</div><p class="sr" role="status"></p>`;
    const cv = $('canvas', el), cx = cv.getContext('2d'), range = $('input', el), out = $('output', el), say = $('.say span', el), loud = $('.sr', el), btn = $('button', el); let raf = 0, last = 0, seen = false; cv.setAttribute('aria-label', S.aria);
    const paint = (c, w, h, d) => { const k = Math.min(w / 640, h / 330), z = w < 480 ? 1.32 : 1; c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, w, h); c.translate((w - 640 * k) / 2, (h - 330 * k) / 2); c.scale(k, k); S.draw(c, (t, x, y, s, b = 500, col = INK, al = 'left') => { c.font = `${b} ${s * z}px "Space Grotesk",sans-serif`; c.fillStyle = col; c.textAlign = al; c.fillText(t, x, y); }); };
    const draw = () => { const w = cv.clientWidth, h = cv.clientHeight, d = Math.min(2, devicePixelRatio || 1); if (!w || !h) return; if (cv.width !== Math.round(w * d) || cv.height !== Math.round(h * d)) { cv.width = Math.round(w * d); cv.height = Math.round(h * d); } paint(cx, w, h, d); };
    const loop = now => { raf = 0; const dt = Math.min(.05, last ? (now - last) / 1000 : 0); last = now; S.tick(dt, ui); draw(); if (seen && S.busy() && !sig?.aborted) raf = requestAnimationFrame(loop); else last = 0; }, go = () => { if (!raf && seen) raf = requestAnimationFrame(loop); };
    const show = user => { const v = +range.value; out.textContent = S.out(v); range.setAttribute('aria-valuetext', S.out(v)); S.input(v, ui, user); draw(); go(); };
    const ui = { say(s, t, status) { el.dataset.s = s; if (say.textContent !== t) say.textContent = t; if (status) loud.textContent = t; }, set(v, quiet) { range.value = v; if (quiet) { out.textContent = S.out(v); range.setAttribute('aria-valuetext', S.out(v)); S.input(v, ui); } else show(); }, button(t) { btn.textContent = t; } };
    range.addEventListener('input', () => show(true)); range.addEventListener('keydown', e => e.stopPropagation()); btn?.addEventListener('click', () => { S.press(ui); draw(); go(); });
    new IntersectionObserver(e => { seen = e.at(-1).isIntersecting; go(); }, { threshold: .15 }).observe(cv); new ResizeObserver(draw).observe(cv); document.fonts?.ready.then(draw); sig?.addEventListener('abort', () => cancelAnimationFrame(raf)); show();
    const th = document.createElement('canvas'); th.width = 320; th.height = 200; paint(th.getContext('2d'), 320, 200, 1); return th.toDataURL();
  }

  /* ------------------------------------------------ the stage: one large picture and a strip of small ones */
  function stage(el, sig) {
    const fr = $$('.fr', el), strip = document.createElement('div'); strip.className = 'thumbs'; strip.setAttribute('role', 'group'); strip.setAttribute('aria-label', 'Pictures and video');
    const show = i => { fr.forEach((f, j) => { const on = j === i; if (!on) $('video', f)?.pause(); f.classList.toggle('on', on); strip.children[j]?.setAttribute('aria-pressed', String(on)); }); const v = $('video', fr[i]); if (v && v.muted && !still) v.play().catch(() => {}); };
    fr.forEach((f, i) => {
      const L = $('[data-live]', f), shot = L && live(L, sig), b = button('', $('figcaption', f).textContent.split('. ')[0].replace(/\.$/, '')), v = $('video', f), g = $('.shot img, .turn img', f), s = $('.box>svg, .rig>svg', f);
      if (shot) b.append(Object.assign(new Image(), { src: shot, alt: '' }));
      else if (v) { b.append(Object.assign(new Image(), { src: v.poster, alt: '' })); b.insertAdjacentHTML('beforeend', '<svg class="pl" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 3v18l15-9z"/></svg>'); }
      else if (g) b.append(Object.assign(new Image(), { src: g.src, alt: '' }));
      else if (s) b.append(Object.assign(new Image(), { src: 'data:image/svg+xml,' + encodeURIComponent(new XMLSerializer().serializeToString(s).replace('<svg', '<svg font-family="sans-serif"')), alt: '' }));
      if (shot || $('[data-spin],[data-rig]', f)) { b.insertAdjacentHTML('beforeend', '<span class="try">Try it</span>'); b.ariaLabel = 'Try it: ' + b.ariaLabel; }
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
