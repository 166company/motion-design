import {runSim} from '../kit/runtime.js';
import {
  COL, THREE, createStudio, createText, ease, easeOutCubic, keyed, lerp, makeBoxes, makeFrame, makeKey, makeLamp,
  makePlant, makeRoom, makeRug, makeSofa, makeVan, mat, prog, rbox, spring,
} from '../yukaz-kit/kit.js';
import TL from './timeline.json';

// Yük.az · "Kəs. Daşı. Yapışdır." — moving explained as Ctrl+X / Ctrl+V.
// A miniature room on a warm studio floor; Ctrl+X lifts its furniture into a
// Yük.az van, the van drives to the new room, Ctrl+V sets everything down,
// then the camera dives into the orange V key and the CTA opens on orange.
// Layout 1080×1920 CSS px. Text stays in the Instagram safe zone:
// x 90–930, y 260–1480 (see src/yukaz/brand.ts SAFE).

const DEFAULTS = {
  duration: TL.duration,
  fps: 60,
  theme: 'light',
  hud: {enabled: false, title: 'Yük.az', subtitle: ''},
  director: {enabled: false},
  watermark: '',
};

const ROOM_B_X = 15;
const VAN_Z = 4.6;

runSim(DEFAULTS, async ({cfg, canvas, capture}) => {
  const COVER = !!cfg.cover;
  const {st, scene, camera, look} = await createStudio(canvas, capture);

  // rooms
  const roomA = makeRoom(COL.wallA, COL.floorA, false);
  const roomB = makeRoom(COL.wallB, COL.floorB, true);
  roomB.position.x = ROOM_B_X;
  const rugA = makeRug('#CFC6BB', 1.5);
  rugA.position.set(-0.2, 0.41, 0.0);
  const rugB = makeRug('#F3A57E', 1.55);
  rugB.position.set(ROOM_B_X + 0.1, 0.41, 0.05);
  scene.add(roomA, roomB, rugA, rugB);

  // items: [maker, room A pose, room B pose] — poses are [x, y, z, rotY] in world space
  const F0 = 0.4;
  const defs = [
    [makeFrame, [-0.1, 2.15, -2.33, 0], [ROOM_B_X - 1.0, 2.1, -2.33, 0]],
    [makeLamp, [-1.85, F0, -1.85, 0], [ROOM_B_X - 1.95, F0, -1.7, 0]],
    [makeSofa, [-0.35, F0, -1.45, 0], [ROOM_B_X - 0.35, F0, -1.4, 0]],
    [makePlant, [1.75, F0, -1.75, 0], [ROOM_B_X + 1.95, F0, -1.55, 0]],
    [makeBoxes, [1.45, F0, 0.95, -0.3], [ROOM_B_X - 1.55, F0, 1.2, 0.35]],
  ];
  const items = defs.map(([mk, a, b], i) => {
    const g = mk();
    // per-item emissive for the selection glow
    g.traverse((o) => {
      if (o.isMesh && o.material.isMeshPhysicalMaterial) {
        o.material = o.material.clone();
        o.material.emissive = new THREE.Color(COL.orange);
        o.material.emissiveIntensity = 0;
      }
    });
    scene.add(g);
    return {g, a, b, i};
  });

  const van = makeVan();
  scene.add(van);

  // keys
  const keys = new THREE.Group();
  const plate = rbox(1.62, 0.12, 0.78, 0.06, mat('#3A3937', {r: 0.35, m: 0.6, env: 0.9}));
  plate.castShadow = false;
  plate.position.y = -0.14;
  const kCtrl = makeKey('Ctrl', 0.78, false);
  kCtrl.position.x = -0.35;
  const kX = makeKey('X', 0.5, false);
  kX.position.x = 0.4;
  const kV = makeKey('V', 0.5, true);
  kV.position.x = 0.4;
  keys.add(plate, kCtrl, kX, kV);
  camera.add(keys);
  const keyLight = new THREE.DirectionalLight('#FFFFFF', 0.15);
  keyLight.position.set(1, 3, 2);
  keyLight.target = keys;
  camera.add(keyLight);

  const text = createText({
    label: 'YÜK.AZ · EV KÖÇÜ',
    heads: [
      ['Ev köçü', '?', 'Əslində çox sadədir.', TL.hook, TL.headA - 0.35],
      ['Kəs', '.', 'Hər əşya ehtiyatla paketlənir.', TL.headA, TL.headB - 0.35],
      ['Daşı', '.', 'Təlimli komanda, sığortalı yol.', TL.headB, TL.headC - 0.35],
      ['Yapışdır', '.', 'Yeni evdə, öz yerində.', TL.headC, TL.zoom],
    ],
    steps: [TL.headA, TL.headB, TL.headC],
    labelOut: TL.zoom,
    end: {iris: TL.iris, lockup: TL.lockup, words: [['Kəs.', TL.l1], ['Daşı.', TL.l2], ['Yapışdır.', TL.l3]], slogan: TL.slogan, pill: TL.pill, cta: TL.cta, footer: TL.footer},
    cover: {lines: ['Kəs', 'Daşı', 'Yapışdır']},
    isCover: COVER,
  });

  const vanX = (t) => {
    if (t < TL.vanStop) return lerp(-16, 0.2, ease.o(prog(t, TL.vanIn, TL.vanStop, (x) => x)));
    if (t < TL.drive) return 0.2;
    if (t < TL.driveEnd) return lerp(0.2, ROOM_B_X + 0.2, prog(t, TL.drive, TL.driveEnd, ease.io));
    return ROOM_B_X + 0.2;
  };
  const door = (t) => new THREE.Vector3(vanX(t) - 2.1, 1.4, VAN_Z);
  const pose = (p) => ({pos: new THREE.Vector3(p[0], p[1], p[2]), ry: p[3]});

  const camKeys = (t) => {
    // [pos, target] keyed over the shot; tracks the van during the drive
    const k = [
      [0, [18.4, 14.2, 29.2, 0.2, 1.0, 1.0]],
      [2.2, [19.6, 14.2, 31.2, 0.6, 0.6, 1.8]],
      [TL.drive, [19.6, 14.2, 31.2, 0.6, 0.6, 1.8]],
      [TL.driveEnd, [ROOM_B_X + 19.6, 14.2, 31.2, ROOM_B_X + 0.6, 0.6, 1.8]],
      [TL.zoom, [ROOM_B_X + 18.6, 13.6, 29.4, ROOM_B_X + 0.4, 0.8, 1.4]],
    ];
    const c = [...keyed(k, t, ease.io)];
    // while driving there are no keys on screen: let the scene dip so walls clear the subtitle
    c[4] += 1.5 * prog(t, TL.drive - 0.25, TL.drive + 0.35) * (1 - prog(t, TL.driveEnd - 0.45, TL.driveEnd + 0.15));
    return c;
  };

  return {
    render(t) {
      // camera (slow breathing drift on top of the keys)
      const c = COVER ? [ROOM_B_X + 17.5, 12.6, 27.5, ROOM_B_X - 0.6, 5.4, 1.6] : camKeys(t);
      look(c[0] + Math.sin(t * 0.35) * 0.25, c[1], c[2], c[3], c[4], c[5]);

      // van
      const vx = vanX(t);
      van.position.set(vx, 0, VAN_Z);
      const moving = (t > TL.vanIn && t < TL.vanStop) || (t > TL.drive && t < TL.driveEnd);
      const dist = vx + 16;
      van.userData.wheels.forEach((w) => (w.rotation.z = -dist / 0.42));
      van.userData.body.position.y = moving ? Math.sin(t * 34) * 0.012 : Math.sin(t * 50) * 0.003;
      const brake = Math.max(spring(t, TL.vanStop, 12, 0.5) - 1, -1) * 0;
      van.userData.body.rotation.z = (t > TL.vanStop - 0.1 ? (1 - spring(t, TL.vanStop - 0.1, 14, 0.35)) * 0.025 : 0) + brake;

      // items
      for (const it of items) {
        const A = pose(it.a);
        const B = pose(it.b);
        const c0 = TL.cut + it.i * 0.15;
        const p0 = TL.paste + it.i * 0.15;
        const sel = prog(t, TL.lift, TL.lift + 0.25, ease.o) * (1 - prog(t, c0, c0 + 0.3, ease.o));
        let pos = A.pos.clone();
        let s = 1;
        let ry = A.ry;
        let visible = true;
        if (t < c0) {
          pos.y += 0.18 * sel + Math.sin(t * 6 + it.i) * 0.02 * sel;
        } else if (t < p0) {
          const k = prog(t, c0, c0 + 0.6, ease.io);
          const d = door(c0 + 0.6);
          pos = A.pos.clone().lerp(d, k);
          pos.y += Math.sin(k * Math.PI) * 1.3 + 0.18 * (1 - k);
          s = lerp(1, 0.15, k);
          ry = A.ry + k * 1.2;
          visible = k < 0.98;
        } else {
          const k = prog(t, p0, p0 + 0.55, ease.io);
          const d = door(p0);
          pos = d.clone().lerp(B.pos, k);
          pos.y += Math.sin(k * Math.PI) * 1.4;
          const land = k >= 1 ? 1 + (1 - spring(t, p0 + 0.55, 22, 0.32)) * -0.12 : 1;
          s = lerp(0.15, 1, easeOutCubic(k));
          it.g.scale.set(s, s * land, s);
          ry = lerp(A.ry - 1.2, B.ry, k);
        }
        it.g.position.copy(pos);
        it.g.rotation.y = ry;
        if (t < p0) it.g.scale.setScalar(s);
        it.g.visible = visible;
        it.g.traverse((o) => {
          if (o.isMesh && o.material.emissive && o.material.isMeshPhysicalMaterial) o.material.emissiveIntensity = 0.12 * sel;
        });
        if (it.g.userData.bulb) {
          const on = prog(t, TL.lamp, TL.lamp + 0.6, ease.o);
          it.g.userData.bulb.intensity = 3.5 * on;
          it.g.userData.shadeM.emissiveIntensity = 0.35 * on;
        }
      }

      // keys: screen-fixed group in front of the camera
      const inA = spring(t, TL.keysA, 15, 0.55) * (1 - prog(t, TL.keysAOut, TL.keysAOut + 0.3, ease.o));
      const inB = spring(t, TL.keysB, 15, 0.55);
      const isB = t >= TL.drive;
      const kin = isB ? inB : inA;
      const zoom = prog(t, TL.zoom, TL.iris + 0.25, (x) => x * x * x);
      const press = (d, u) => prog(t, d, d + 0.07, ease.o) * (1 - prog(t, u, u + 0.12, ease.o));
      const pc = isB ? press(TL.ctrlB, TL.releaseB + 0.05) : press(TL.ctrlA, TL.releaseA + 0.05);
      const pl = isB ? press(TL.vB, TL.releaseB) : press(TL.xA, TL.releaseA);
      keys.visible = kin > 0.001 && !COVER;
      keys.position.set(lerp(-0.02, -0.4, zoom), lerp(-0.68, -0.05, ease.io(zoom)) - (1 - kin) * 0.6, lerp(-6.6, -0.9, zoom));
      keys.rotation.set(lerp(0.78, 1.45, zoom), lerp(0, 0, zoom), 0);
      keys.scale.setScalar(Math.max(0.0001, kin) * lerp(0.66, 1, zoom));
      kCtrl.children[0].position.y = -pc * 0.09;
      kCtrl.children[1].position.y = 0.132 - pc * 0.09;
      const letter = isB ? kV : kX;
      kX.visible = !isB;
      kV.visible = isB;
      letter.children[0].position.y = -pl * 0.09;
      letter.children[1].position.y = 0.132 - pl * 0.09;
      kCtrl.userData.lm.emissiveIntensity = pc * 0.9;
      kX.userData.lm.emissiveIntensity = pl * 0.9;
      plate.visible = zoom < 0.5;
      kCtrl.visible = zoom < 0.6;

      if (text.needs3d(t)) st.render();
      text.render(t);
      return {};
    },
    resize() {
      st.resize();
    },
  };
});
