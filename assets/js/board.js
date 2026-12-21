/* The 12 V to 5 V power supply board in 3D.
   Copper, solder mask, lettering, drill holes and part positions come straight from the
   revision 6.1 manufacturing (Gerber) files, converted to board.json. Part bodies are simplified. */
import {
  AmbientLight, BoxGeometry, CanvasTexture, Color, CylinderGeometry, DirectionalLight, ExtrudeGeometry, Group, Mesh,
  MeshBasicMaterial, MeshPhysicalMaterial, MeshStandardMaterial, NeutralToneMapping, PMREMGenerator, Path,
  PerspectiveCamera, PlaneGeometry, Scene, Shape, ShapeGeometry, SRGBColorSpace, Vector3, WebGLRenderer,
  BackSide, DoubleSide, RoundedBoxGeometry, mergeGeometries
} from './three.min.js';

const S = 0.1;                                  // 1 unit = 10 mm
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const smooth = t => t * t * (3 - 2 * t);

const COLORS = { mask: '#0a2768', relief: '#123c9f', copper: '#b9683a', core: '#cfc4a0', body: '#1d2026' };

function shapes(polys) {
  return polys.map(rings => {
    const ring = (r, P) => { P.moveTo(r[0] / 100, r[1] / 100); for (let i = 2; i < r.length; i += 2) P.lineTo(r[i] / 100, r[i + 1] / 100); P.closePath(); return P; };
    const s = ring(rings[0], new Shape());
    s.holes = rings.slice(1).map(r => ring(r, new Path()));
    return s;
  });
}
const slab = (polys, z, d) => { const g = new ExtrudeGeometry(shapes(polys), { depth: d, bevelEnabled: false, curveSegments: 6 }); g.translate(0, 0, z); return g; };
const flat = (polys, z) => { const g = new ShapeGeometry(shapes(polys)); g.translate(0, 0, z); return g; };

/* soft light tent, like a product photo */
function lightTent(renderer) {
  const sc = new Scene(), geo = [];
  const room = new Mesh(new BoxGeometry(20, 20, 20), new MeshBasicMaterial({ color: '#8f97a3', side: BackSide })); sc.add(room);
  const panel = (w, h, x, y, z, k) => { const c = new Color(k, k, k * 1.02), m = new Mesh(new PlaneGeometry(w, h), new MeshBasicMaterial({ color: c, side: DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); sc.add(m); };
  panel(11, 11, 0, 9.5, 0, 5.2); panel(5, 9, -9, 3, 3, 5.5); panel(5, 9, 9, 2.5, -2, 2.6); panel(9, 3.5, 0, 3, 9.4, 2.4); panel(9, 4, 1, 4, -9.4, 3.2);
  const p = new PMREMGenerator(renderer), t = p.fromScene(sc, 0.035).texture; p.dispose(); return t;
}

function buildParts(parts, M) {
  const bins = {}; const put = (mat, g, x = 0, y = 0, z = 0) => { g = g.index ? g.toNonIndexed() : g; g.deleteAttribute('uv'); g.translate(x, y, z); (bins[mat] ||= []).push(g); };
  const box = (w, h, d, r = 0.12) => new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2.1, h / 2.1, d / 2.1));
  const cyl = (r, h, n = 40) => { const g = new CylinderGeometry(r, r, h, n); g.rotateX(Math.PI / 2); return g; };
  const mid = p => [(p[0].x + p[1].x) / 2, (p[0].y + p[1].y) / 2];
  const chip = (id, L, W, H, mat) => {
    const p = parts[id], [x, y] = mid(p), v = Math.abs(p[0].x - p[1].x) < 0.1, cap = L * 0.2;
    const sz = l => v ? [W, l] : [l, W];
    const b = sz(L - cap * 1.7); put(mat, box(b[0], b[1], H * 0.98, 0.08), x, y, H / 2);
    for (const s of [-1, 1]) { const c = sz(cap), o = s * (L - cap) / 2; put('tin', box(c[0], c[1], H, 0.1), x + (v ? 0 : o), y + (v ? o : 0), H / 2); }
    if (mat === 'resist') { const c = sz(L - cap * 2); put('white', box(c[0] * (v ? 1.005 : 1), c[1] * (v ? 1 : 1.005), H * 0.55, 0.04), x, y, H * 0.28); }
    // solder fillets
    for (const q of p) put('tin', box(v ? W * 1.02 : q.w * 0.82, v ? q.h * 0.82 : W * 1.02, 0.12, 0.05), q.x, q.y, 0.06);
  };
  for (const id of ['C1', 'C2']) chip(id, 3.2, 1.6, 1.4, 'ceramic');
  for (const id of ['C3', 'C4', 'C5', 'C6', 'C7']) chip(id, 2.1, 1.3, 1.0, 'ceramic');
  for (const id of ['C8', 'C9']) chip(id, 3.2, 2.5, 2.1, 'ceramic');
  for (const id of ['R1', 'R2', 'R3', 'R4', 'R5', 'R6']) chip(id, 2.1, 1.3, 0.55, 'resist');
  { // U1, SOIC-8 regulator
    const [x, y] = [-12.2, -0.25]; put('black', box(3.9, 4.9, 1.4, 0.14), x, y, 0.95);
    const dot = cyl(0.27, 0.02, 24); put('mark', dot, x - 1.35, y + 1.85, 1.655);
    for (const q of parts.U1) { const s = Math.sign(q.x - x); put('tin', box(0.75, 0.42, 0.16, 0.05), x + s * 2.72, q.y, 0.09); put('tin', box(0.16, 0.42, 0.85, 0.05), x + s * 2.32, q.y, 0.48); put('tin', box(0.42, 0.42, 0.16, 0.05), x + s * 2.1, q.y, 0.86); }
  }
  { // D1 catch diode
    const [x, y] = mid(parts.D1); put('black', box(2.75, 3.7, 2.1, 0.2), x, y, 1.2); put('mark', box(2.77, 0.5, 2.12, 0.18), x, y - 1.2, 1.2);
    for (const q of parts.D1) put('tin', box(1.5, 1.5, 0.22, 0.06), q.x, q.y + (q.y > y ? -0.1 : 0.1), 0.11);
  }
  { // L1 shielded inductor
    const [x, y] = mid(parts.L1), a = 6.25, c = 1.9, s = new Shape();
    s.moveTo(-a + c, -a); s.lineTo(a - c, -a); s.lineTo(a, -a + c); s.lineTo(a, a - c); s.lineTo(a - c, a); s.lineTo(-a + c, a); s.lineTo(-a, a - c); s.lineTo(-a, -a + c); s.closePath();
    const h = new Path(); h.absarc(0, 0, 5.05, 0, Math.PI * 2, true); s.holes.push(h);
    put('ferrite', new ExtrudeGeometry(s, { depth: 5.5, bevelEnabled: true, bevelSize: 0.16, bevelThickness: 0.16, bevelSegments: 3, curveSegments: 48 }), x, y, 0.45);
    put('ferrite2', cyl(5.06, 3.6, 64), x, y, 2.3); put('ferrite', cyl(4.62, 5.4, 64), x, y, 2.95);
    put('ferrite2', cyl(1.2, 0.03, 40), x, y, 5.66);
    for (const q of parts.L1) put('tin', box(1.6, 4.6, 0.35, 0.08), q.x + (q.x < x ? 0.2 : -0.2), q.y, 0.2);
  }
  const term = (id, dir) => { // screw terminals
    const p = parts[id], x = p[0].x, y = (p[0].y + p[1].y) / 2, cx = x - dir * 0.35, W = 9.6, D = 10.15, H = 9;
    const s = new Shape(); s.moveTo(-W / 2, 0); s.lineTo(W / 2, 0); s.lineTo(W / 2, H * 0.55); s.lineTo(W / 2 - 2.2, H); s.lineTo(-W / 2 + 1.1, H); s.lineTo(-W / 2, H * 0.8); s.closePath();
    const g = new ExtrudeGeometry(s, { depth: D - 0.4, bevelEnabled: true, bevelSize: 0.2, bevelThickness: 0.2, bevelSegments: 3 });
    g.translate(0, 0, -(D - 0.4) / 2); g.rotateX(Math.PI / 2); if (dir > 0) g.rotateZ(Math.PI);
    put('body', g, cx, y, 0.2);
    for (const q of p) {
      put('dark', cyl(2.05, 0.05), cx - dir * 0.25, q.y, H + 0.42); put('tin', cyl(1.75, 0.5), cx - dir * 0.25, q.y, H + 0.3);
      const sl = box(3.0, 0.5, 0.12, 0.02); sl.rotateZ(0.5 + q.y); put('dark', sl, cx - dir * 0.25, q.y, H + 0.52);
      put('dark', box(0.16, 3.5, 3.5, 0.05), cx + dir * (W / 2 + 0.16), q.y, 3.1); put('tin', cyl(0.62, 3), q.x, q.y, -1.2);
    }
  };
  term('J1', -1); term('J2', 1);
  const g = new Group();
  { const c = document.createElement('canvas'); c.width = 256; c.height = 200; const t = c.getContext('2d'); t.fillStyle = '#b9bec7'; t.font = '600 44px sans-serif'; t.textAlign = 'center'; t.fillText('54331', 128, 92); t.fillText('TI', 128, 146);
    const m = new Mesh(new PlaneGeometry(3.2, 2.5), new MeshBasicMaterial({ map: new CanvasTexture(c), transparent: true, opacity: 0.75 })); m.rotation.z = -Math.PI / 2; m.position.set(-12.2, -0.35, 1.662); g.add(m); }
  for (const k in bins) { const m = new Mesh(mergeGeometries(bins[k].map(b => { for (const a in b.attributes) if (a !== 'position' && a !== 'normal') b.deleteAttribute(a); return b; })), M[k]); g.add(m); }
  return g;
}

function shadowTexture() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const x = c.getContext('2d');
  x.shadowColor = 'rgba(11,21,38,.9)'; x.shadowBlur = 52; x.shadowOffsetX = 600; x.fillRect(96 - 600, 74, 320, 108);   // canvas filter is off in Safari
  const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; return t;
}

/* a short pause between layers, so building the board never blocks scrolling for long */
const rest = () => new Promise(r => setTimeout(r));

export async function createBoard(canvas, data, opt = {}) {
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance', preserveDrawingBuffer: !!opt.capture });
  renderer.debug.checkShaderErrors = false;
  renderer.toneMapping = NeutralToneMapping; renderer.toneMappingExposure = 1.02;
  await rest(); const scene = new Scene(); scene.environment = lightTent(renderer); scene.environmentIntensity = 0.5; await rest();
  const key = new DirectionalLight('#fff', 1.15); key.position.set(-3, 8, 5); scene.add(key, new AmbientLight('#fff', 0.22));
  const cam = new PerspectiveCamera(opt.fov || 26, 2, 2, 100);
  const C = { ...COLORS, ...(opt.colors || {}) };
  const std = (color, roughness, metalness = 0, o = {}) => new MeshStandardMaterial({ color, roughness, metalness, ...o });
  const M = {
    tin: std('#dfe3e8', 0.26, 1), black: std('#17191d', 0.42), mark: std('#c9ced6', 0.6), ferrite: std('#2a2d33', 0.62), ferrite2: std('#101216', 0.8),
    ceramic: std('#a98663', 0.5), resist: std('#1b1d22', 0.3), white: std('#e9e9e6', 0.6), dark: std('#0c0e12', 0.7), body: std(C.body, 0.42)
  };
  const board = new Group(), L = {};                 // board lies flat: z of the files becomes up
  const layer = n => (L[n] = new Group(), board.add(L[n]), L[n]);
  const T = 0.8;
  layer('parts').add(buildParts(data.parts, M)); L.parts.children[0].position.z = T + 0.12;
  await rest(); const maskMat = new MeshPhysicalMaterial({ color: C.mask, roughness: 0.46, metalness: 0, clearcoat: 0.35, clearcoatRoughness: 0.3, transparent: true, opacity: 0.97 });
  layer('mask').add(new Mesh(slab(data.mask, T + 0.07, 0.05), maskMat));
  await rest(); const reliefMat = new MeshPhysicalMaterial({ color: C.relief, roughness: 0.44, clearcoat: 0.35, clearcoatRoughness: 0.3, transparent: true, opacity: 0.97 });
  L.mask.add(new Mesh(flat(data.relief, T + 0.123), reliefMat));
  L.mask.add(new Mesh(flat(data.silk, T + 0.128), new MeshStandardMaterial({ color: '#fdfdfb', roughness: 0.7, side: DoubleSide })));
  await rest(); layer('copper'); const cu = std(C.copper, 0.36, 0.9);
  for (const n in data.top) L.copper.add(new Mesh(slab(data.top[n], T, 0.06), cu));
  L.copper.add(new Mesh(flat(data.pads, T + 0.066), std('#e9c883', 0.28, 0.95)));
  await rest(); layer('core').add(new Mesh(slab(data.core, -T, 2 * T), std(C.core, 0.72)));
  layer('bottom'); for (const n in data.bottom) L.bottom.add(new Mesh(slab(data.bottom[n], -T - 0.06, 0.06), cu));
  await rest(); layer('bmask').add(new Mesh(slab(data.bmask, -T - 0.12, 0.05), maskMat));
  board.scale.setScalar(S); board.rotation.x = -Math.PI / 2;
  const spin = new Group(); spin.add(board); scene.add(spin);
  const sh = new Mesh(new PlaneGeometry(9.6, 4.8), new MeshBasicMaterial({ map: shadowTexture(), transparent: true, depthWrite: false, opacity: 0.4 })); sh.rotation.x = -Math.PI / 2; spin.add(sh);

  const gap = opt.gap || { parts: 21, mask: 10.5, copper: 3.2, core: -4, bottom: -11.2, bmask: -17 };
  const st = { p: 0, yaw: 0, pitch: 0, w: 0, h: 0 };
  /* Two poses, whole and apart. fill = share of the frame width, tall = share of the height, x/y = shift. */
  const poses = opt.poses || ((w, h) => {
    const s = clamp((780 - h) / 180), t = clamp((600 - h) / 50);   // phones with the browser bars showing
    if (w / h < 1) return [
      { yaw: -0.4, pitch: 0.66, fill: lerp(0.86, 0.66, s) - 0.16 * t, tall: 0.6, x: -0.01, y: lerp(0.17, 0.19, s) + 0.03 * t },
      { yaw: -0.5, pitch: 0.46, fill: lerp(0.8, 0.7, s), tall: lerp(0.46, 0.42, s), x: 0, y: lerp(0.225, 0.245, s) }];
    if (h < 500 && w < 960) return [   // phone on its side
      { yaw: -0.36, pitch: 0.6, fill: 0.44, tall: 0.62, x: 0.24, y: 0.03 },
      { yaw: -0.52, pitch: 0.42, fill: 0.38, tall: 0.62, x: 0.22, y: 0.075 }];
    const low = clamp(h / 860, 0.82, 1), slim = clamp((w - 1000) / 400);   // short laptops, narrow windows
    return [
      { yaw: -0.36, pitch: 0.6, fill: 0.58, tall: 0.48 * low, x: -0.01, y: 0.15 },
      { yaw: -0.52, pitch: 0.42, fill: lerp(0.37, 0.45, slim), tall: 0.69, x: w > 1600 ? 0.03 : lerp(0.115, 0.055, slim), y: lerp(0.085, 0.062, clamp((h - 640) / 160)) }];
  });
  const HB = [3.1, 5.3], WB = 5.7, K = 2 * Math.tan((opt.fov || 26) * Math.PI / 360);

  function render() {
    const e = smooth(clamp(st.p));
    for (const n in gap) L[n].position.z = gap[n] * e;
    maskMat.opacity = reliefMat.opacity = lerp(0.97, 0.84, e);
    const low = Math.min(0, gap.bmask * e) * S - 0.12; sh.position.y = low - lerp(0.02, 0.5, e); sh.material.opacity = lerp(0.42, 0.2, e); sh.scale.setScalar(lerp(1, 1.12, e));
    const [A, B] = poses(st.w, st.h), m = k => lerp(A[k], B[k], e), asp = st.w / st.h || 1;
    spin.rotation.y = m('yaw') + st.yaw;
    const pitch = clamp(m('pitch') + st.pitch, 0.06, 1.52);
    const d = Math.max(WB / (m('fill') * K * asp), lerp(HB[0], HB[1], e) / (m('tall') * K));
    cam.position.set(0, Math.sin(pitch) * d, Math.cos(pitch) * d); cam.lookAt(0, lerp(0.15, 0.05, e), 0);
    cam.setViewOffset(st.w, st.h, -m('x') * st.w, -m('y') * st.h, st.w, st.h);
    renderer.render(scene, cam);
  }
  canvas.addEventListener('webglcontextrestored', () => { scene.environment = lightTent(renderer); render(); });
  await rest(); cam.updateProjectionMatrix(); if (renderer.extensions.has('KHR_parallel_shader_compile')) await renderer.compileAsync(scene, cam);
  const v = new Vector3();
  return {
    layers: L, state: st,
    size(w, h, dpr = Math.min(devicePixelRatio || 1, 2)) { st.w = w; st.h = h; renderer.setPixelRatio(dpr); renderer.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); render(); },
    set(o) { Object.assign(st, o); render(); },
    render,
    /* screen position of a point on a layer, board mm */
    at(name, x, y, z = 0) { v.set(x, y, z + (name === 'parts' ? 1 : 0)); L[name].localToWorld(v); v.project(cam); return [(v.x + 1) / 2 * st.w, (1 - v.y) / 2 * st.h]; },
    dispose() { renderer.dispose(); }
  };
}
