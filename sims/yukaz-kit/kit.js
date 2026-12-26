// Yük.az 3D kit: everything a daily reel reuses, so each new sim only writes its idea.
// Studio light and tone mapping, brand palette, furniture, van, keycaps, headline
// overlay inside the Instagram safe zone, and the orange end card.
// Everything is a pure function of t. See yukaz/GUNDELIK.md.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {createStage} from '../kit/stage3d.js';
import {clamp01, easeInOutCubic, easeOutCubic, keyed, lerp} from '../kit/util.js';

export {THREE, clamp01, easeInOutCubic, easeOutCubic, keyed, lerp};

/** 0..1 progress of t between t0 and t1, clamped, then eased (the kit's own prog doesn't clamp). */
export const prog = (t, t0, t1, e = easeInOutCubic) => e(clamp01((t - t0) / (t1 - t0)));

export const COL = {
  bg: '#FFFFFF',
  floor: '#F1EBE3',
  ink: '#1A1918',
  orange: '#FF4C00',
  orange3d: '#FF5E00',
  grey: '#55524E',
  greyLo: '#45423F',
  wallA: '#EAE3DA',
  floorA: '#D7BF9F',
  wallB: '#F8DFCF',
  floorB: '#E4CBAA',
  kraft: '#C89A68',
  kraftLo: '#B08250',
  leaf: '#2F6A55',
  cream: '#F6F2EC',
};
export const SAFE = {left: 90, right: 930};
export const PHONE = '050 209 62 99';

export const ease = {o: easeOutCubic, io: easeInOutCubic};

/** Damped spring 0→1 (pure in t). */
export const spring = (t, t0, w = 16, z = 0.42) => {
  const x = t - t0;
  if (x <= 0) return 0;
  const wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * x) * (Math.cos(wd * x) + ((z * w) / wd) * Math.sin(wd * x));
};

export const mat = (color, o = {}) =>
  new THREE.MeshPhysicalMaterial({color, roughness: o.r ?? 0.6, metalness: o.m ?? 0, clearcoat: o.cc ?? 0, clearcoatRoughness: 0.3, sheen: o.sheen ?? 0, sheenColor: new THREE.Color('#ffffff'), envMapIntensity: o.env ?? 0.7, ...(o.extra || {})});

export const rbox = (w, h, d, r, m) => {
  const mesh = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 4, r), m);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
};
export const cyl = (rt, rb, h, m, seg = 40, open = false) => {
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg, 1, open), m);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
};

export const canvasTex = (w, h, draw) => {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  draw(c.getContext('2d'), w, h);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
};

// ---------- furniture ----------
export const makeSofa = () => {
  const g = new THREE.Group();
  const fabric = mat(COL.grey, {r: 0.92, sheen: 0.6});
  const fabricLo = mat(COL.greyLo, {r: 0.95, sheen: 0.5});
  const seat = rbox(2.3, 0.42, 0.95, 0.12, fabricLo);
  seat.position.set(0, 0.36, 0.05);
  const back = rbox(2.3, 0.8, 0.3, 0.13, fabric);
  back.position.set(0, 0.7, -0.36);
  const armL = rbox(0.3, 0.62, 1.0, 0.13, fabric);
  armL.position.set(-1.12, 0.42, 0.02);
  const armR = armL.clone();
  armR.position.x = 1.12;
  const c1 = rbox(0.62, 0.5, 0.17, 0.08, mat(COL.orange3d, {r: 0.85, sheen: 0.5}));
  c1.position.set(-0.5, 0.78, -0.12);
  c1.rotation.set(-0.25, 0, -0.12);
  const c2 = rbox(0.58, 0.46, 0.17, 0.08, mat(COL.cream, {r: 0.85, sheen: 0.5}));
  c2.position.set(0.45, 0.76, -0.12);
  c2.rotation.set(-0.25, 0, 0.1);
  const legM = mat(COL.ink, {r: 0.4});
  for (const [x, z] of [[-1.15, 0.4], [1.15, 0.4], [-1.15, -0.4], [1.15, -0.4]]) {
    const l = cyl(0.04, 0.03, 0.16, legM, 12);
    l.position.set(x, 0.08, z);
    g.add(l);
  }
  g.add(seat, back, armL, armR, c1, c2);
  return g;
};

export const makeLamp = () => {
  const g = new THREE.Group();
  const ink = mat(COL.ink, {r: 0.35, m: 0.3});
  const base = cyl(0.26, 0.28, 0.05, ink);
  base.position.y = 0.025;
  const pole = cyl(0.025, 0.025, 1.8, ink, 12);
  pole.position.y = 0.92;
  const shadeM = mat(COL.orange3d, {r: 0.7, extra: {side: THREE.DoubleSide, emissive: new THREE.Color('#ff7a2a'), emissiveIntensity: 0}});
  const shade = cyl(0.2, 0.42, 0.48, shadeM, 48, true);
  shade.position.y = 1.95;
  const bulb = new THREE.PointLight('#ffb070', 0, 6, 1.6);
  bulb.position.y = 1.82;
  g.add(base, pole, shade, bulb);
  g.userData = {shadeM, bulb};
  return g;
};

export const makePlant = () => {
  const g = new THREE.Group();
  const pot = cyl(0.3, 0.23, 0.55, mat(COL.ink, {r: 0.5}));
  pot.position.y = 0.275;
  const band = cyl(0.302, 0.29, 0.1, mat(COL.orange3d, {r: 0.6}));
  band.position.y = 0.45;
  const leafM = mat(COL.leaf, {r: 0.55, sheen: 0.3});
  const leafGeo = new THREE.SphereGeometry(0.22, 18, 12);
  const L = [[0, 1.15, 0, 0, 1.6], [-0.22, 0.95, 0.05, 0.5, 1.3], [0.24, 0.98, -0.05, -0.5, 1.35], [0.05, 0.85, 0.22, 0.2, 1.1], [-0.08, 0.88, -0.22, -0.2, 1.15], [0.3, 0.75, 0.12, -0.9, 1.0], [-0.3, 0.72, -0.1, 0.9, 1.0]];
  for (const [x, y, z, rz, s] of L) {
    const m = new THREE.Mesh(leafGeo, leafM);
    m.scale.set(0.45, s, 0.18);
    m.position.set(x, y, z);
    m.rotation.set(0, Math.atan2(x, z || 0.01), rz);
    m.castShadow = true;
    g.add(m);
  }
  g.add(pot, band);
  return g;
};

export const makeBoxes = () => {
  const g = new THREE.Group();
  const kraft = mat(COL.kraft, {r: 0.85});
  const tape = mat('#E6D2B6', {r: 0.35, cc: 0.4});
  const b1 = rbox(0.95, 0.72, 0.75, 0.04, kraft);
  b1.position.y = 0.36;
  const t1 = rbox(0.2, 0.012, 0.77, 0.004, tape);
  t1.position.y = 0.725;
  const b2 = rbox(0.72, 0.56, 0.6, 0.04, kraft);
  b2.position.set(0.05, 0.72 + 0.28, 0.02);
  b2.rotation.y = 0.28;
  const t2 = rbox(0.16, 0.012, 0.62, 0.004, tape);
  t2.position.set(0.05, 1.285, 0.02);
  t2.rotation.y = 0.28;
  g.add(b1, t1, b2, t2);
  return g;
};

export const makeFrame = () => {
  const g = new THREE.Group();
  const frame = rbox(1.05, 0.8, 0.06, 0.02, mat(COL.ink, {r: 0.4}));
  const art = new THREE.Mesh(
    new THREE.PlaneGeometry(0.92, 0.67),
    new THREE.MeshStandardMaterial({
      roughness: 0.8,
      map: canvasTex(460, 335, (x, w, h) => {
        x.fillStyle = COL.cream;
        x.fillRect(0, 0, w, h);
        x.fillStyle = COL.orange;
        x.beginPath();
        x.arc(w * 0.64, h * 0.4, h * 0.17, 0, Math.PI * 2);
        x.fill();
        x.fillStyle = '#5A5651';
        x.beginPath();
        x.moveTo(0, h);
        x.lineTo(w * 0.32, h * 0.48);
        x.lineTo(w * 0.55, h * 0.78);
        x.lineTo(w * 0.72, h * 0.6);
        x.lineTo(w, h);
        x.fill();
      }),
    }),
  );
  art.position.z = 0.032;
  g.add(frame, art);
  return g;
};

// ---------- rooms ----------
export const makeRoom = (wall, floor, win) => {
  const g = new THREE.Group();
  const slab = rbox(5.2, 0.4, 5.2, 0.12, mat(floor, {r: 0.55, cc: 0.25}));
  slab.position.y = 0.2;
  const wm = mat(wall, {r: 0.9});
  const back = rbox(5.2, 2.75, 0.25, 0.06, wm);
  back.position.set(0, 1.775, -2.475);
  const left = rbox(0.25, 2.75, 5.2, 0.06, wm);
  left.position.set(-2.475, 1.775, 0);
  const base = rbox(4.9, 0.12, 0.05, 0.02, mat('#FFFFFF', {r: 0.5}));
  base.position.set(0.15, 0.46, -2.33);
  g.add(slab, back, left, base);
  if (win) {
    const glass = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 1.5), new THREE.MeshStandardMaterial({color: '#DCEBF1', emissive: '#F4FAFF', emissiveIntensity: 0.55, roughness: 0.1}));
    glass.position.set(1.15, 2.05, -2.34);
    const fm = mat('#FFFFFF', {r: 0.4});
    for (const [w, h, x, y] of [[1.45, 0.08, 1.15, 2.8], [1.45, 0.08, 1.15, 1.3], [0.08, 1.58, 0.45, 2.05], [0.08, 1.58, 1.85, 2.05], [0.05, 1.5, 1.15, 2.05], [1.3, 0.05, 1.15, 2.05]]) {
      const b = rbox(w, h, 0.08, 0.02, fm);
      b.position.set(x, y, -2.31);
      g.add(b);
    }
    g.add(glass);
  }
  return g;
};

export const makeRug = (color, r) => {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 0.02, 64), mat(color, {r: 0.95, sheen: 0.4}));
  m.receiveShadow = true;
  return m;
};

// ---------- van ----------
export const makeVan = () => {
  const g = new THREE.Group();
  const body = new THREE.Group();
  const dark = mat(COL.ink, {r: 0.32, cc: 1, env: 0.9});
  const orange = mat(COL.orange3d, {r: 0.3, cc: 1, env: 0.9});
  const cargo = rbox(3.3, 2.0, 2.0, 0.16, dark);
  cargo.position.set(-0.55, 1.35, 0);
  const cab = rbox(1.35, 1.45, 1.95, 0.22, orange);
  cab.position.set(1.75, 1.07, 0);
  const hood = rbox(0.55, 0.75, 1.9, 0.18, orange);
  hood.position.set(2.45, 0.72, 0);
  const glassM = mat('#1F2A30', {r: 0.08, cc: 1, env: 1.2});
  const ws = rbox(0.06, 0.5, 1.6, 0.03, glassM);
  ws.position.set(2.42, 1.4, 0);
  const side = rbox(0.75, 0.55, 2.0, 0.05, glassM);
  side.position.set(1.65, 1.42, 0);
  const bumper = rbox(0.18, 0.28, 2.0, 0.06, mat('#2A2928', {r: 0.6}));
  bumper.position.set(2.72, 0.45, 0);
  const chassis = rbox(4.9, 0.25, 1.8, 0.06, mat('#222120', {r: 0.7}));
  chassis.position.set(0.25, 0.42, 0);
  const lightM = new THREE.MeshStandardMaterial({color: '#FFF6E8', emissive: '#FFF1D6', emissiveIntensity: 0.9});
  for (const z of [-0.72, 0.72]) {
    const hl = rbox(0.05, 0.16, 0.32, 0.03, lightM);
    hl.position.set(2.73, 0.78, z);
    body.add(hl);
  }
  const logo = canvasTex(1024, 360, (x, w, h) => {
    x.clearRect(0, 0, w, h);
    const s = 96, cx = 150, cy = h / 2;
    const a = s * 0.866;
    const face = (pts, c) => {
      x.fillStyle = c;
      x.beginPath();
      pts.forEach(([px, py], i) => (i ? x.lineTo(cx + px, cy + py) : x.moveTo(cx + px, cy + py)));
      x.closePath();
      x.fill();
    };
    face([[0, -s], [a, -s / 2], [0, 0], [-a, -s / 2]], COL.orange);
    face([[-a, -s / 2 + 8], [-6, 8], [-6, s], [-a, s / 2]], '#8A8785');
    face([[a, -s / 2 + 8], [6, 8], [6, s], [a, s / 2]], COL.orange);
    x.font = '600 150px Unbounded';
    x.textBaseline = 'middle';
    x.fillStyle = '#FFFFFF';
    x.fillText('yük', 290, cy + 6);
    const wy = x.measureText('yük').width;
    x.fillStyle = COL.orange;
    x.beginPath();
    x.arc(290 + wy + 34, cy + 6, 18, 0, Math.PI * 2);
    x.fill();
    x.fillStyle = '#FFFFFF';
    x.fillText('az', 290 + wy + 70, cy + 6);
  });
  const decalM = new THREE.MeshStandardMaterial({map: logo, transparent: true, roughness: 0.5});
  for (const z of [1.005, -1.005]) {
    const d = new THREE.Mesh(new THREE.PlaneGeometry(2.8, 0.98), decalM);
    d.position.set(-0.55, 1.4, z);
    if (z < 0) d.rotation.y = Math.PI;
    body.add(d);
  }
  body.add(cargo, cab, hood, ws, side, bumper, chassis);
  g.add(body);
  const wheels = [];
  const tire = mat('#1C1B1A', {r: 0.85});
  const rim = mat('#B9B4AD', {r: 0.3, m: 0.8});
  for (const [x, z] of [[-1.35, 0.95], [-1.35, -0.95], [1.75, 0.95], [1.75, -0.95]]) {
    const w = new THREE.Group();
    const t = cyl(0.42, 0.42, 0.32, tire, 36);
    t.rotation.x = Math.PI / 2;
    const r = cyl(0.22, 0.22, 0.34, rim, 24);
    r.rotation.x = Math.PI / 2;
    const spokeM = mat('#8D8881', {r: 0.4, m: 0.6});
    for (let k = 0; k < 5; k++) {
      const bolt = cyl(0.03, 0.03, 0.37, spokeM, 10);
      bolt.rotation.x = Math.PI / 2;
      bolt.position.set(Math.sin((k / 5) * Math.PI * 2) * 0.13, Math.cos((k / 5) * Math.PI * 2) * 0.13, 0);
      w.add(bolt);
    }
    w.add(t, r);
    w.position.set(x, 0.42, z);
    g.add(w);
    wheels.push(w);
  }
  g.userData = {body, wheels};
  return g;
};

// ---------- keycaps (screen-fixed, children of the camera) ----------
export const makeKey = (label, w, accent) => {
  const g = new THREE.Group();
  const cap = rbox(w, 0.26, 0.5, 0.07, mat(accent ? COL.orange3d : '#FAF8F5', {r: 0.42, cc: 0.6, env: 0.9}));
  cap.castShadow = false;
  const labelTex = canvasTex(Math.round(512 * (w / 0.5)), 512, (x, cw, ch) => {
    x.clearRect(0, 0, cw, ch);
    x.fillStyle = accent ? '#FFFFFF' : COL.ink;
    x.textAlign = 'center';
    x.textBaseline = 'middle';
    x.font = label.length > 1 ? '600 170px InterAZ' : '700 260px Unbounded';
    x.fillText(label, cw / 2, ch / 2 + 10);
  });
  const lm = new THREE.MeshStandardMaterial({map: labelTex, transparent: true, roughness: 0.5, emissive: new THREE.Color(COL.orange), emissiveIntensity: 0, emissiveMap: labelTex});
  const top = new THREE.Mesh(new THREE.PlaneGeometry(w * 0.86, 0.43), lm);
  top.rotation.x = -Math.PI / 2;
  top.position.y = 0.132;
  g.add(cap, top);
  g.userData = {lm};
  return g;
};

// ---------- DOM overlay ----------
const css = `
.yk-ov{position:absolute;inset:0;pointer-events:none;font-family:'InterAZ',sans-serif;color:${COL.ink};}
.yk-ov.on-dark,.yk-ov.on-dark .yk-s,.yk-ov.on-dark .yk-lbl b,.yk-ov.on-dark .yk-lbl i{color:#fff}
.yk-ov .yk-lbl{position:absolute;left:${SAFE.left}px;right:${1080 - SAFE.right}px;top:276px;display:flex;justify-content:space-between;align-items:center;}
.yk-ov .yk-lbl b{font-family:'Unbounded';font-weight:500;font-size:22px;letter-spacing:.24em;color:rgba(26,25,24,.62)}
.yk-ov .yk-lbl i{font-style:normal;font-family:'JetBrains Mono';font-weight:600;font-size:24px;color:rgba(26,25,24,.4)}
.yk-ov .yk-lbl i span{color:${COL.orange}}
.yk-ov .yk-h{position:absolute;left:${SAFE.left}px;top:332px;font-family:'Unbounded';font-weight:700;font-size:108px;line-height:1.25;letter-spacing:-.035em;white-space:nowrap;overflow:hidden;padding:0 10px;margin-left:-10px}
.yk-ov .yk-h span{display:inline-block}
.yk-ov .yk-h em{font-style:normal;color:${COL.orange}}
.yk-ov .yk-s{position:absolute;left:${SAFE.left + 4}px;top:478px;font-weight:500;font-size:38px;color:rgba(26,25,24,.62)}
.yk-cov{position:absolute;inset:0;pointer-events:none;color:${COL.ink}}
.yk-cov .lock{position:absolute;left:${SAFE.left}px;top:440px;display:flex;align-items:center;gap:16px;font-family:'Unbounded';font-weight:600;font-size:46px;letter-spacing:-.02em}
.yk-cov .cw{position:absolute;left:${SAFE.left}px;font-family:'Unbounded';font-weight:700;font-size:118px;line-height:1.1;letter-spacing:-.035em;white-space:nowrap}
.yk-cov .cw em{font-style:normal;color:${COL.orange}}
.yk-fin{position:absolute;inset:0;background:${COL.orange};opacity:0;color:#fff;font-family:'InterAZ',sans-serif}
.yk-fin .glow{position:absolute;inset:0;background:radial-gradient(ellipse 70% 45% at 30% 30%,rgba(255,255,255,.18),rgba(255,255,255,0) 70%)}
.yk-fin .lock{position:absolute;left:${SAFE.left}px;top:312px;display:flex;align-items:center;gap:20px;font-family:'Unbounded';font-weight:600;font-size:56px;letter-spacing:-.02em}
.yk-fin .w{position:absolute;left:${SAFE.left}px;font-family:'Unbounded';font-weight:700;font-size:112px;line-height:1.25;letter-spacing:-.035em;overflow:hidden;padding:0 10px;margin-left:-10px;white-space:nowrap}
.yk-fin .w span{display:inline-block}
.yk-fin .slogan{position:absolute;left:${SAFE.left + 4}px;top:930px;font-weight:600;font-size:46px}
.yk-fin .pill{position:absolute;left:${SAFE.left}px;top:1030px;display:flex;align-items:center;gap:24px;height:120px;padding:0 46px 0 14px;border-radius:60px;background:${COL.ink};box-shadow:0 24px 60px rgba(26,25,24,.3)}
.yk-fin .pill .ic{width:92px;height:92px;border-radius:46px;background:${COL.orange};display:flex;align-items:center;justify-content:center}
.yk-fin .pill b{font-family:'JetBrains Mono';font-weight:600;font-size:56px}
.yk-fin .cta{position:absolute;left:${SAFE.left + 6}px;top:1186px;font-weight:500;font-size:36px;color:rgba(255,255,255,.9)}
.yk-fin .foot{position:absolute;left:${SAFE.left}px;top:1320px;display:flex;align-items:center;gap:18px;font-weight:600;font-size:30px;color:rgba(26,25,24,.75)}
.yk-fin .foot i{display:block;width:56px;height:4px;border-radius:2px;background:${COL.ink}}
`;

export const cubeSvg = (top, left, right, s = 70) =>
  `<svg width="${s}" height="${s * 1.14}" viewBox="-35 -40 70 80"><polygon points="0,-34 29,-17 0,0 -29,-17" fill="${top}"/><polygon points="-29,-14 -2,1 -2,34 -29,18" fill="${left}"/><polygon points="29,-14 2,1 2,34 29,18" fill="${right}"/></svg>`;


/**
 * Fonts + renderer + studio. Returns {st, scene, camera, sun, look}.
 * bg is linear RGB; above 1 stays white after tone mapping. For a coloured set pass e.g.
 * new THREE.Color('#FFD9C4').toArray(). Keep Neutral tone mapping: ACES washes the brand orange out.
 */
export async function createStudio(canvas, capture, {bg = [2.0, 1.985, 1.95]} = {}) {
  await Promise.all([document.fonts.load('700 100px Unbounded'), document.fonts.load('600 100px InterAZ'), document.fonts.load('500 100px InterAZ')]).catch(() => {});

  const hud = {viewport: () => ({top: 0, bottom: 0})};
  const st = createStage(canvas, hud, {bg: COL.bg, fov: 30, bloom: {strength: 0.0, radius: 0.2, threshold: 1.0}, capture, exposure: 0.95});
  const {scene, camera, renderer} = st;
  // Neutral keeps brand colours true; ACES washes saturated orange out.
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = 0.42;
  scene.background = new THREE.Color(...bg); // above 1 so it stays white after tone mapping
  scene.add(camera);

  // studio floor
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({color: '#5A3A22', opacity: 0.62}));
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  scene.add(floor);

  const hemi = new THREE.HemisphereLight('#FFFFFF', '#E3D3C0', 0.7);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight('#FFF4E8', 1.75);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.camera.left = -15;
  sun.shadow.camera.right = 15;
  sun.shadow.camera.top = 15;
  sun.shadow.camera.bottom = -15;
  sun.shadow.camera.far = 60;
  sun.shadow.radius = 6;
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.02;
  scene.add(sun, sun.target);
  const rim = new THREE.DirectionalLight('#FFD9C2', 0.35);
  rim.position.set(-10, 8, -12);
  scene.add(rim);

  /** Point camera (x,y,z) at (tx,ty,tz); the sun and its shadow follow. Raise ty to move the set DOWN on screen. */
  const look = (x, y, z, tx, ty, tz) => {
    camera.position.set(x, y, z);
    camera.lookAt(tx, ty, tz);
    sun.position.set(tx + 9, 16, tz + 7);
    sun.target.position.set(tx, 0, tz);
  };
  return {st, scene, camera, sun, look};
}

/**
 * All on-screen text. heads: [text, accentEnd, subtitle, inSec, outSec][]; leave ≥0.35 s between one out and the next in.
 * steps: start times of the numbered steps (counter 01 / 0N), or [] for no counter.
 * end: {iris, lockup, words: [[text, sec], ...max 3], slogan, pill, cta, footer} — orange card from `iris` on.
 * cover: {lines: [max 3 short lines]} shown when isCover.
 */
export function createText({label, heads, steps = [], labelOut, end, cover, isCover = false, dark = false}) {
  const style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);
  const app = document.getElementById('app');
  const ov = document.createElement('div');
  ov.className = 'yk-ov';
  ov.innerHTML = `<div class="yk-lbl"><b>${label}</b><i><span>01</span> / 0${steps.length}</i></div>` +
    heads.map((_, i) => `<div class="yk-h" data-h="${i}"><span></span></div><div class="yk-s" data-s="${i}"></div>`).join('');
  const fin = document.createElement('div');
  fin.className = 'yk-fin';
  fin.innerHTML = `<div class="glow"></div><div class="lock">${cubeSvg('#FFFFFF', COL.ink, 'rgba(255,255,255,.82)')}<span>yük<span style="color:${COL.ink}">•</span>az</span></div>` +
    end.words.map(([w], i) => `<div class="w" data-w="${i}" style="top:${490 + i * 140}px;color:${i === end.words.length - 1 ? COL.ink : '#fff'}"><span>${w}</span></div>`).join('') +
    `<div class="slogan">Yükünüz bizə əmanət!</div><div class="pill"><div class="ic"><svg width="44" height="44" viewBox="0 0 24 24"><path fill="#fff" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg></div><b>${PHONE}</b></div>` +
    `<div class="cta">Zəng edin və ya WhatsApp-da yazın</div><div class="foot"><i></i>yuk.az · 7/24 · Bakı · Sumqayıt · Gəncə</div>`;
  app.append(ov, fin);
  const cov = document.createElement('div');
  cov.className = 'yk-cov';
  cov.innerHTML = `<div class="lock">${cubeSvg(COL.orange, '#8A8785', COL.orange, 60)}<span>yük<span style="color:${COL.orange}">•</span>az</span></div>` +
    cover.lines.map((w, i) => `<div class="cw" style="top:${560 + i * 132}px">${w}<em>.</em></div>`).join('');
  if (isCover) {
    app.append(cov);
    ov.style.display = 'none';
  }
  const hEls = heads.map((h, i) => {
    const el = ov.querySelector(`[data-h="${i}"] span`);
    el.innerHTML = `${h[0]}<em>${h[1]}</em>`;
    const s = ov.querySelector(`[data-s="${i}"]`);
    s.textContent = h[2];
    return {el, s, box: ov.querySelector(`[data-h="${i}"]`)};
  });
  const lbl = ov.querySelector('.yk-lbl');
  const counter = ov.querySelector('.yk-lbl i span');
  const counterBox = ov.querySelector('.yk-lbl i');
  const wEls = end.words.map((_, i) => fin.querySelector(`[data-w="${i}"] span`));
  const q = (s) => fin.querySelector(s);
  const finEls = {lock: q('.lock'), slogan: q('.slogan'), pill: q('.pill'), cta: q('.cta'), foot: q('.foot')};
  const rise = (el, k, dy = 22) => {
    el.style.opacity = k;
    el.style.transform = `translateY(${(1 - k) * dy}px)`;
    el.style.filter = k < 1 ? `blur(${(1 - k) * 5}px)` : 'none';
  };
  const mask = (el, k, out = 0) => {
    el.style.transform = `translateY(${((1 - k) - out) * 115}%) rotate(${(1 - k) * 4}deg)`;
    el.style.opacity = 1 - out;
  };

  if (dark) ov.classList.add('on-dark');
  if (dark) cov.style.color = '#fff'; // cover lines on a dark set
  return {
    render(t) {
    const step = steps.filter((s) => t >= s).length;
    counter.textContent = '0' + Math.max(1, step);
    counterBox.style.opacity = steps.length ? prog(t, steps[0], steps[0] + 0.5, ease.o) : 0;
    lbl.style.opacity = 1 - prog(t, labelOut, labelOut + 0.3, ease.o);
    heads.forEach((h, i) => {
      const k = prog(t, h[3], h[3] + 0.8, ease.o);
      const out = prog(t, h[4], h[4] + 0.35, (x) => x * x);
      mask(hEls[i].el, k, out);
      hEls[i].box.style.visibility = t > h[3] - 0.05 && t < h[4] + 0.5 ? 'visible' : 'hidden';
      rise(hEls[i].s, prog(t, h[3] + 0.35, h[3] + 1.0, ease.o) * (1 - prog(t, h[4] - 0.05, h[4] + 0.25, ease.o)));
    });

    // finale
    fin.style.opacity = isCover ? 0 : prog(t, end.iris, end.iris + 0.3, ease.o);
    const w = (st0) => prog(t, st0, st0 + 0.8, ease.o);
    end.words.forEach(([, s0], i) => mask(wEls[i], w(s0)));
    rise(finEls.lock, w(end.lockup));
    rise(finEls.slogan, w(end.slogan));
    const pill = spring(t, end.pill, 14, 0.5);
    finEls.pill.style.opacity = clamp01(pill * 1.3);
    finEls.pill.style.transform = `translateY(${(1 - pill) * 40}px)`;
    rise(finEls.cta, w(end.cta));
    rise(finEls.foot, w(end.footer));
    },
    /** False once the orange card covers the canvas: skip the 3D render, it saves 40% of capture time. */
    needs3d: (t) => isCover || t < end.iris + 0.35,
  };
}
