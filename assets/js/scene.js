/* Runs the 3D board: the opening scene on the home page and the viewer on the board page.
   Without WebGL, with reduced motion or with data saver on, the still pictures stay in place. */
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const root = document.documentElement;
const here = new URL('.', import.meta.url);
const canGL = () => { try { return !!document.createElement('canvas').getContext('webgl2'); } catch { return false; } };
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

async function load(canvas, opt) {
  const [{ createBoard }, data] = await Promise.all([import('./board.js'), fetch(new URL('board.json', here)).then(r => r.json())]);
  return createBoard(canvas, data, opt);
}

/* ---- home: scroll takes the board apart ---- */
const scene = document.querySelector('.scene');
if (scene) {
  const stick = scene.querySelector('.stick'), canvas = stick.querySelector('canvas'), tags = scene.querySelector('.tags');
  const items = [...tags.querySelectorAll('li')], lines = [...tags.querySelectorAll('line')], apart = scene.querySelector('.apart>div'), facts = scene.querySelector('.facts');
  const saver = navigator.connection && navigator.connection.saveData;
  if (still || saver || !canGL()) scene.classList.add('flat');
  else whenSeen(scene, async () => {
    let b; try { b = await load(canvas); } catch (e) { console.warn('3D board not available', e); scene.classList.add('flat'); return; }
    let goal = 0, p = 0, mx = 0, my = 0, tx = 0, ty = 0, enter = scrollY < 80 ? 1 : 0, t0 = 0, last = 0, raf = 0, seen = true;
    const measure = () => { const top = scene.getBoundingClientRect().top, H = innerHeight; goal = clamp((-top - H * 0.08) / (H * 0.8)); };
    const wide = () => stick.clientWidth / stick.clientHeight >= 1;
    /* words step aside while the board moves through them */
    const fade = () => { facts.style.opacity = 1 - clamp(p * 12); const a = wide() ? clamp((p - 0.6) / 0.25) : clamp((p - 0.86) / 0.13); apart.style.opacity = a; apart.classList.toggle('off', a < 0.3); };
    const place = () => {
      fade();
      const show = p > 0.72; tags.classList.toggle('show', show); if (!show) return;
      const W = stick.clientWidth, w = wide(); let col = 0; const pts = items.map(li => { const [n, a, c, z] = (w ? li.dataset.at : li.dataset.slim).split(','); const q = b.at(n, +a, +c, +z); col = Math.max(col, q[0]); return q; });
      const right = W - parseFloat(getComputedStyle(apart.parentNode).paddingLeft) - Math.max(0, (W - 1600) / 2) - Math.max(...items.map(li => li.offsetWidth));
      items.forEach((li, i) => {
        const [x, y] = pts[i];
        if (w) { const lx = Math.min(col + 44, right); li.style.transform = `translate(${lx}px,${y - li.offsetHeight / 2}px)`; const l = lines[i]; l.setAttribute('x1', x + 7); l.setAttribute('x2', lx - 9); l.setAttribute('y1', y); l.setAttribute('y2', y); }
        else li.style.transform = `translate(${Math.max(14, x - 4)}px,${y + 5}px)`;
      });
    };
    const tick = t => {
      raf = 0; if (!t0) t0 = t; const dt = last ? Math.min(100, t - last) : 16.7; last = t;   // same speed on slow and fast screens
      p += (goal - p) * (1 - Math.pow(0.84, dt / 16.7)); if (Math.abs(goal - p) < 0.0006) p = goal;
      mx += (tx - mx) * 0.08; my += (ty - my) * 0.08;
      let k = 0; if (enter) { const u = clamp((t - t0) / 1500); k = Math.pow(1 - u, 4); if (u >= 1) enter = 0; }
      b.set({ p, yaw: mx * 0.16 + k * 1.1, pitch: my * 0.05 + k * 0.28 }); place();
      if (enter || p !== goal || Math.abs(tx - mx) + Math.abs(ty - my) > 0.002) go(); else last = 0;
    };
    const go = () => { if (!raf && seen) raf = requestAnimationFrame(tick); };
    const size = () => { b.size(stick.clientWidth, stick.clientHeight); measure(); go(); };
    new ResizeObserver(size).observe(stick);
    new IntersectionObserver(e => { seen = e[e.length - 1].isIntersecting; if (seen) { measure(); go(); } }).observe(scene);
    addEventListener('scroll', () => { measure(); go(); }, { passive: true });
    if (matchMedia('(hover:hover)').matches) scene.addEventListener('pointermove', e => { tx = e.clientX / innerWidth * 2 - 1; ty = e.clientY / innerHeight * 2 - 1; go(); }, { passive: true });
    measure(); p = goal; size(); scene.classList.add('is3d'); guard(canvas, scene, go);
    window.__board = { settle: v => { goal = p = v; enter = 0; b.set({ p, yaw: 0, pitch: 0 }); place(); } };
  });
}

/* ---- board page: drag to turn, slider to take apart ---- */
const view = document.querySelector('.viewer');
if (view && canGL() && !(navigator.connection && navigator.connection.saveData)) whenSeen(view, async () => {
  const canvas = view.querySelector('canvas'), range = document.querySelector('.slide input');
  let b; try { b = await load(canvas, { poses: (w, h) => { const s = w / h < 1; return [{ yaw: -0.36, pitch: 0.72, fill: s ? 0.84 : 0.62, tall: 0.72, x: 0, y: 0.015 }, { yaw: -0.52, pitch: 0.42, fill: s ? 0.8 : 0.5, tall: 0.7, x: 0, y: 0.03 }]; } }); } catch { return; }
  let yaw = 0, pitch = 0, p = 0, goal = 0, vx = 0, raf = 0, drag = null;
  const tick = () => { raf = 0; p += (goal - p) * (still ? 1 : 0.18); if (Math.abs(goal - p) < 0.001) p = goal; if (!drag) { yaw += vx; vx *= 0.94; if (Math.abs(vx) < 0.0004) vx = 0; } b.set({ p, yaw, pitch }); if (p !== goal || vx) go(); };
  const go = () => { if (!raf) raf = requestAnimationFrame(tick); };
  new ResizeObserver(() => { b.size(view.clientWidth, view.clientHeight); go(); }).observe(view);
  range.addEventListener('input', () => { goal = range.value / 100; go(); });
  canvas.addEventListener('pointerdown', e => { if (e.button) return; drag = [e.clientX, e.clientY]; vx = 0; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', e => { if (!drag) return; const dx = (e.clientX - drag[0]) * 0.008; yaw += dx; vx = still ? 0 : dx; pitch = clamp(pitch + (e.clientY - drag[1]) * 0.005, -0.5, 0.85); drag = [e.clientX, e.clientY]; go(); });
  for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, () => { drag = null; go(); });
  canvas.addEventListener('keydown', e => { const k = { ArrowLeft: [-0.15, 0], ArrowRight: [0.15, 0], ArrowUp: [0, -0.1], ArrowDown: [0, 0.1] }[e.key]; if (!k) return; e.preventDefault(); yaw += k[0]; pitch = clamp(pitch + k[1], -0.5, 0.85); go(); });
  view.classList.add('is3d'); guard(canvas, view, go);
});

/* if the browser drops the 3D context, show the still picture until it comes back */
function guard(canvas, box, go) {
  canvas.addEventListener('webglcontextlost', () => box.classList.remove('is3d'));
  canvas.addEventListener('webglcontextrestored', () => { box.classList.add('is3d'); go(); });
}

/* after the page has loaded, when the browser is idle and the frame is on screen */
function whenSeen(el, f) { whenIdle(() => new IntersectionObserver((e, o) => { if (e.some(x => x.isIntersecting)) { o.disconnect(); f(); } }).observe(el)); }

function whenIdle(f) {
  const run = () => ('requestIdleCallback' in window ? requestIdleCallback(f, { timeout: 1200 }) : setTimeout(f, 200));
  document.readyState === 'complete' ? run() : addEventListener('load', run, { once: true });
}
