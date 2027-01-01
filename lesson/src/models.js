import * as THREE from 'three';
import BOARDS from './boards.json';
export const C = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: .55, metalness: .05, ...o });
export const M = {
  steel: C('#c9ced3', { metalness: .75, roughness: .32 }), nut: C('#aab0b6', { metalness: .7, roughness: .4 }),
  solder: C('#d9dde0', { metalness: .85, roughness: .22 }), gold: C('#dcb55a', { metalness: .6, roughness: .35 }),
  black: C('#1c1e21'), dark: C('#2b2f34'), white: C('#f5f4ef'), blue: C('#2f62d6'), fr4: C('#b9ad72', { roughness: .8 }),
  green: C('#2f9a5b'), red: C('#d8352c'), brown: C('#6b4226'), orange: C('#f08a1d'), yellow: C('#ffd400'), capb: C('#23408f'),
  ceramic: C('#e9e6dc'), tape: new THREE.MeshStandardMaterial({ color: '#f4c95d', transparent: true, opacity: .72, roughness: .9 })
};
export const mesh = (g, m, x = 0, y = 0, z = 0) => { const k = new THREE.Mesh(g, m); k.position.set(x, y, z); k.castShadow = k.receiveShadow = true; return k; };
export const box = (w, d, h, m, x = 0, y = 0, z = 0) => mesh(new THREE.BoxGeometry(w, d, h), m, x, y, z + h / 2);   // sits on z
export const cyl = (r, h, m, x = 0, y = 0, z = 0, r2 = r, n = 32) => { const g = new THREE.CylinderGeometry(r2, r, h, n); g.rotateX(Math.PI / 2); return mesh(g, m, x, y, z + h / 2); };
export const grp = (...k) => { const g = new THREE.Group(); k.flat().forEach(o => g.add(o)); return g; };
export const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
export const tube = (pts, r, m, seg = 30) => mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), seg, r, 8), m);

// a board from its KiCad outline and artwork. Local frame: x-26, -y, z 0 (back) .. 1 (front)
const loader = new THREE.TextureLoader();
export function board(name) {
  const B = BOARDS[name], [x0, y0, x1, y1] = B.b, toP = ([x, y]) => new THREE.Vector2(x - 26, -y);
  const sh = new THREE.Shape(B.o.map(toP)); sh.holes = B.i.map(r => new THREE.Path(r.map(toP)));
  const face = (side) => {
    const g = new THREE.ShapeGeometry(sh), p = g.attributes.position, uv = g.attributes.uv;
    for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) + 26 - x0) / (x1 - x0), 1 - (-p.getY(i) - y0) / (y1 - y0));
    const t = loader.load(B[side]); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    const k = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map: t, roughness: .5, side: side === 'F' ? THREE.FrontSide : THREE.BackSide }));
    k.position.z = side === 'F' ? 1 : 0; k.receiveShadow = true; return k;
  };
  const eg = new THREE.ExtrudeGeometry(sh, { depth: 1, bevelEnabled: false });
  const none = new THREE.MeshBasicMaterial({ visible: false });
  const side = new THREE.Mesh(eg, [none, M.fr4]); side.castShadow = true;
  const caster = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: THREE.DoubleSide })); caster.castShadow = true; caster.position.z = .5;
  const g = grp(face('F'), face('B'), side, caster);
  const gold = M.gold.clone(); gold.side = THREE.DoubleSide;
  const ends = name === 'board_1_base' ? [[B.h, 1]] : name === 'board_8_robot_tht' ? [[0, -1]] : [[0, -1], [B.h, 1]];
  for (const [y, s] of ends) for (const x of CONT) {          // plated half-holes
    const c = new THREE.CylinderGeometry(.6, .6, 1, 16, 1, true, 0, Math.PI); c.rotateX(Math.PI / 2);
    const k = new THREE.Mesh(c, gold); k.position.set(x - 26, -y, .5); k.rotation.z = s * HALF; g.add(k);
  }
  return g;
}
const HALF = Math.PI / 2;
export const CONT = [9.5, 15, 20.5, 31.5, 37, 42.5], NETS = ['GND', 'P0', 'P1', 'P2', '3V', 'GND'];
export const BH = { base: 13.6, lights: 16, servo: 24, servo90: 38, oled: 36.8, joy: 24.2, keys: 41.5, robot: 62 };

export function microbit() {
  const W = 51.6, H = 42, s = new THREE.Shape(), r = 3;
  s.moveTo(r, 0); s.lineTo(W - r, 0); s.quadraticCurveTo(W, 0, W, r); s.lineTo(W, H - r); s.quadraticCurveTo(W, H, W - r, H); s.lineTo(r, H); s.quadraticCurveTo(0, H, 0, H - r); s.lineTo(0, r); s.quadraticCurveTo(0, 0, r, 0);
  const rx = [4.21, 14.37, 25.8, 37.23, 47.39];
  s.holes = rx.map(x => new THREE.Path().absarc(x, 6.86, 2, 0, Math.PI * 2));
  const g = grp(mesh(new THREE.ExtrudeGeometry(s, { depth: 1.6, bevelEnabled: false }), M.dark));
  for (const z of [1.6, -.06]) {
    rx.forEach(x => { const ring = new THREE.Shape().absarc(x, 6.86, 2.9, 0, 7); ring.holes = [new THREE.Path().absarc(x, 6.86, 2, 0, 7)]; g.add(mesh(new THREE.ExtrudeGeometry(ring, { depth: .06, bevelEnabled: false }), M.gold, 0, 0, z)); g.add(box(3.9, 4.6, .06, M.gold, x, 2.4, z)); });
    rx.slice(0, 4).forEach((a, i) => { const n = [4, 5, 5, 4][i], m = (a + rx[i + 1]) / 2; for (let k = 0; k < n; k++) g.add(box(.95, 5, .06, M.gold, m + (k - (n - 1) / 2) * 1.27, 2.7, z)); });
  }
  const led = C('#8c2a26');
  for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) g.add(box(.9, 1.7, .5, led, 17.8 + 4 * i, 12 + 4 * j, 1.6));
  for (const [x, t] of [[5.86, 'A'], [45.74, 'B']]) { g.add(box(6, 6, 3.2, M.steel, x, 20.96, 1.6), cyl(1.7, 1.2, M.black, x, 20.96, 4.8)); const k = new THREE.Mesh(new THREE.PlaneGeometry(5, 5), new THREE.MeshBasicMaterial({ transparent: true, map: canvasTex(64, 64, c => { c.fillStyle = '#fff'; c.font = '700 48px sans-serif'; c.textAlign = 'center'; c.fillText(t, 32, 48); }) })); k.position.set(x, 27, 1.65); g.add(k); }
  g.add(box(7.6, 5, 2.7, M.steel, 25.9, H - 2.5, -2.7), box(7.9, 7.4, 5.5, M.white, W - 7, H - 3.9, -5.5), box(7, 7, .9, M.black, 12, 25, -.9), box(9, 9, 3, M.black, 25.8, 21.7, -3));
  g.children.forEach(k => k.position.x += -25.8); return g;
}
const hex = (r, h, hole) => { const s = new THREE.Shape(); for (let i = 0; i < 6; i++) s[i ? 'lineTo' : 'moveTo'](r * Math.cos(i * Math.PI / 3), r * Math.sin(i * Math.PI / 3)); s.holes = [new THREE.Path().absarc(0, 0, hole, 0, 7)]; return new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: false }); };
export const screw = (d, L) => grp(cyl(d, d * .6, M.steel, 0, 0, 0, d * .8), cyl(d / 2, L, M.steel, 0, 0, -L), box(d * 1.1, d * .22, .12, M.black, 0, 0, d * .6 - .05), box(d * .22, d * 1.1, .12, M.black, 0, 0, d * .6 - .05));
export const nut = (d) => grp(mesh(hex(d * .95, d * .8, d / 2), M.nut));

export function led(col) {                           // origin between the legs; + leg at +x, long
  const m = new THREE.MeshStandardMaterial({ color: col, transparent: true, opacity: .88, roughness: .2, emissive: col, emissiveIntensity: .12 });
  const collar = new THREE.Shape(); collar.absarc(0, 0, 2.95, Math.PI * .82, -Math.PI * .82, true);   // flat side at -x
  const dome = new THREE.SphereGeometry(2.5, 28, 14, 0, 7, 0, HALF); dome.rotateX(HALF);
  const legs = grp(box(.5, .5, 1, M.steel, -1.27, 0, -1), box(.5, .5, 1, M.steel, 1.27, 0, -1)); legs.children[1].userData.plus = true;
  const g = grp(mesh(new THREE.ExtrudeGeometry(collar, { depth: 1, bevelEnabled: false }), m), cyl(2.5, 5, m, 0, 0, 1), mesh(dome, m, 0, 0, 6), legs, mesh(new THREE.BoxGeometry(1.7, .8, 1.2), M.steel, -.4, 0, 2.6));
  g.userData = { mat: m, legs: (k) => legs.children.forEach(l => { const L = 1.8 + k * (l.userData.plus ? 16 : 12); l.scale.z = L; l.position.z = -L / 2; }) }; g.userData.legs(0);
  return g;
}
export const res = (txt) => { const g = grp(box(1.25, 1.3, .5, M.black), box(1.25, .35, .52, M.solder, 0, .825), box(1.25, .35, .52, M.solder, 0, -.825)); g.add(decal(txt, 1.2, 1.25, '#1c1e21', '#fff', HALF, .52)); return g; };
const decal = (txt, w, h, bg, fg, rot = 0, z = 0) => { const k = new THREE.Mesh(new THREE.PlaneGeometry(rot ? h : w, rot ? w : h), new THREE.MeshStandardMaterial({ roughness: .6, map: canvasTex(128, Math.round(128 * (rot ? w / h : h / w)), (c, W, H) => { c.fillStyle = bg; c.fillRect(0, 0, W, H); c.fillStyle = fg; c.font = `700 ${H * .62}px sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(txt, W / 2, H / 2 + 2, W * .9); }) })); k.position.z = z + .01; k.rotation.z = rot; return k; };
export const diode = () => {                         // through-hole, lying flat; stripe (-) at -y
  const b = cyl(1.3, 5, M.black), k = cyl(1.33, .9, M.steel); for (const c of [b, k]) c.geometry.rotateX(HALF); b.position.set(0, 0, 1.5); k.position.set(0, -1.7, 1.5);
  const legs = grp(box(.7, .7, 1, M.steel, 0, 3.81, -1), box(.7, .7, 1, M.steel, 0, -3.81, -1));
  const g = grp(b, k, box(.7, 1.7, .7, M.steel, 0, 3.3, 1.15), box(.7, 1.7, .7, M.steel, 0, -3.3, 1.15), legs);
  g.userData.legs = (q) => legs.children.forEach(l => { const L = 3.4 + q * 11; l.scale.z = L; l.position.z = 1.8 - L / 2; }); g.userData.legs(0); return g;
};
export const cap = () => { const g = grp(cyl(3.15, 10.6, M.capb, 0, 0, .4), cyl(2.7, .1, M.steel, 0, 0, 11), box(2.6, .25, 9.6, M.white, 0, 3.08, .8)); const legs = grp(box(.5, .5, 1, M.steel, 0, 1.25, -1), box(.5, .5, 1, M.steel, 0, -1.25, -1)); legs.children[1].userData.plus = true; g.add(legs); g.userData.legs = (k) => legs.children.forEach(l => { const L = 1.8 + k * (l.userData.plus ? 13 : 9); l.scale.z = L; l.position.z = -L / 2; }); g.userData.legs(0); return g; };   // - stripe at +y
export const header = () => grp(box(7.6, 2.5, 2.5, M.black), [-2.54, 0, 2.54].map(x => box(.64, .64, 11.5, M.gold, x, 0, -2.8)));
export const terminal = () => grp(box(6.3, 5.6, 8.2, M.green, .3, 0), [1.27, -1.27].map(y => [cyl(1.15, .2, M.steel, .8, y, 8.2), box(2, .3, .1, M.black, .8, y, 8.35), box(.1, 1.7, 2.4, M.black, 3.46, y, 1), box(.8, .8, 2.2, M.steel, 0, y, -2.2)]).flat());
export function servo() {                            // origin at the cut-out centre, z 0 = board's front; shaft at -x
  const sx = -5.45, g = grp(box(22.7, 12, 22.6, M.blue, 0, 0, -15.9), cyl(5.9, 4, M.blue, sx, 0, 6.7), cyl(2.6, 4, M.blue, sx + 6, 0, 6.7), cyl(2.3, 2.6, M.white, sx, 0, 10.7));
  const ear = new THREE.Shape([[-16.1, -5.9], [16.1, -5.9], [16.1, 5.9], [-16.1, 5.9]].map(p => new THREE.Vector2(...p))); ear.holes = [-14, 14].map(x => new THREE.Path().absarc(x, 0, 1.05, 0, 7));
  g.add(mesh(new THREE.ExtrudeGeometry(ear, { depth: 2.5, bevelEnabled: false }), M.blue));
  const d = decal('SERVO', 10, 3.4, '#e9eefb', '#1f3f93'); d.position.set(5, -6.02, -6); d.rotation.x = HALF; g.add(d);
  const stripe = canvasTex(256, 24, (c, W, H) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.fillStyle = '#d8352c'; for (let i = -1; i < 8; i++) { c.beginPath(); c.moveTo(i * 36, H); c.lineTo(i * 36 + 18, H); c.lineTo(i * 36 + 30, 0); c.lineTo(i * 36 + 12, 0); c.fill(); } });
  const arm = grp(cyl(3.5, 1.6, M.white), box(16, 4, 1.5, M.white, 6, 0), mesh(new THREE.BoxGeometry(46, 5, .6), new THREE.MeshStandardMaterial({ map: stripe, roughness: .8 }), 22, 0, 1.9), cyl(1.3, .7, M.steel, 0, 0, 1.6));
  arm.position.set(sx, 0, 11.9); g.add(arm); g.userData.arm = arm; return g;
}
export const oled = (draw) => {                       // origin: middle of the pin row, z 0 = board's front
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 256; const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Shape([[-13.65, 1.5], [13.65, 1.5], [13.65, -26.3], [-13.65, -26.3]].map(p => new THREE.Vector2(...p))); s.holes = [[-11.75, -.4], [11.75, -.4], [-11.75, -24.4], [11.75, -24.4]].map(([x, y]) => new THREE.Path().absarc(x, y, 1.1, 0, 7));
  const lit = new THREE.Mesh(new THREE.PlaneGeometry(21.7, 10.9), new THREE.MeshBasicMaterial({ map: tex })); lit.position.set(0, -11.7, 5.13);
  const g = grp(mesh(new THREE.ExtrudeGeometry(s, { depth: 1.2, bevelEnabled: false }), C('#16307a'), 0, 0, 2.5), box(26.7, 19.3, 1.4, M.black, 0, -13.1, 3.7), lit, box(10.16, 2.5, 2.5, M.black), [-3.81, -1.27, 1.27, 3.81].map(x => box(.64, .64, 8, M.gold, x, 0, -2.9)));
  let was; g.userData.show = (t) => { if (t === was) return; was = t; const c = cv.getContext('2d'); c.fillStyle = '#05070c'; c.fillRect(0, 0, 512, 256); c.fillStyle = '#9fe3ff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `700 ${t.length > 5 ? 84 : 150}px monospace`; c.fillText(t, 256, 136); tex.needsUpdate = true; }; g.userData.show(''); return g;
};
export const joystick = () => {                          // Xbox 360 type, switch at -x, X pot at -y, Y pot at +x
  const teal = C('#0f8f95'), legs = [[-2.52, -9.98], [0, -9.98], [2.52, -9.98], [9.98, -2.52], [9.98, 0], [9.98, 2.52], [-7.94, 3.21], [-7.94, -3.21], [-12.72, 3.21], [-12.72, -3.21], [-6.65, 7.71], [6.65, 7.71], [-6.65, -7.71], [6.65, -7.71]].map(([x, y]) => box(.7, .7, 3, M.steel, x, y, -2.6));
  const g = grp(box(15.4, 16.4, 10.4, C('#b9bdc2', { metalness: .6, roughness: .4 }), 0, 0, .4), box(13, 13, .6, M.black, 0, 0, 10.8), box(3, 11, 10.6, teal, 9.2, 0, .4), box(11, 3, 10.6, teal, 0, -9.7, .4), box(5.8, 7.6, 5, M.black, -10.6, 0, .4), legs);
  const cap = cyl(8.6, 3, M.dark, 0, 0, 12), dish = cyl(6.6, .3, M.black, 0, 0, 14.9), st = grp(cyl(2.1, 9, M.black, 0, 0, 3), cyl(4, 3, M.dark, 0, 0, 9.4), cap, dish); st.position.z = 5.5; g.add(st); g.userData.stick = st; return g;
};
export const button = (col, up) => {                    // 12 x 12 mm push button with a round cap
  const cap = grp(cyl(5.4, 3.2, C(col), 0, 0, 5.6, 5), cyl(3.3, 2.2, M.black, 0, 0, 3.6)), pins = [[-6.25, 2.5], [6.25, 2.5], [-6.25, -2.5], [6.25, -2.5]].map(([x, y]) => box(.3, 1, 4, M.steel, x, y, -2.6));
  const g = grp(box(12, 12, 3.4, M.black, 0, 0, .1), box(11.6, 11.6, .3, M.steel, 0, 0, 3.5), cap, pins); if (up) pins.forEach(p => { p.position.set(p.position.y, p.position.x, p.position.z); p.rotation.z = HALF; }); g.userData.cap = cap; return g;
};
// robot board: z 0 = the board's back, shaft and wheel towards -x
export const n20 = () => {
  const tyre = cyl(21.5, 19, M.black, 0, 0, -9.5, 21.5, 48), rim = cyl(17, 19.4, M.yellow, 0, 0, -9.7, 17, 48), hub = cyl(5, 20, M.dark, 0, 0, -10), sp = [0, 1, 2].map(i => { const b = box(30, 3.4, 20, C('#d9a900'), 0, 0, -10); b.rotation.z = i * Math.PI / 3; return b; });
  const turn = grp(tyre, rim, hub, sp), w = grp(turn); turn.rotation.y = HALF; w.position.set(-19.9, 0, -5);
  const sh = cyl(1.5, 9, M.steel); sh.rotation.y = -HALF; sh.position.set(-11, 0, -5);
  const g = grp(box(9, 12, 10, M.gold, -2, 0, -10), box(15, 11.8, 10, M.steel, 10, 0, -10), box(2, 11, 9.6, M.white, 18.5, 0, -9.8), box(6.5, 13.6, .8, M.white, 0, 0, -10.9), box(6.5, .8, 10.4, M.white, 0, 6.5, -10.4), box(6.5, .8, 10.4, M.white, 0, -6.5, -10.4), box(6.5, 5, .8, M.white, 0, 9, -.8), box(6.5, 5, .8, M.white, 0, -9, -.8), sh, w);
  g.userData.wheel = w; return g;
};
export const caster = () => { const s = new THREE.Shape([[-22, 4.6], [-4.7, 11.6], [0, 12.5], [4.7, 11.6], [22, 4.6], [25, 0], [22, -4.6], [4.7, -11.6], [0, -12.5], [-4.7, -11.6], [-22, -4.6], [-25, 0]].map(p => new THREE.Vector2(...p))); return grp(mesh(new THREE.ExtrudeGeometry(s, { depth: 2.5, bevelEnabled: false }), M.white, 0, 0, -9), box(17, 17, 12.5, M.white, 0, 0, -21.5), mesh(new THREE.SphereGeometry(7.5, 32, 20), M.steel, 0, 0, -19), [-20, 20].map(x => mesh(hex(3.1, 6.5, 1.5), M.gold, x, 0, -6.5))); };
export const aaa2 = () => { const g = grp(box(24.6, 53, 2, M.black), box(1.2, 53, 9, M.black, -11.7), box(1.2, 53, 9, M.black, 11.7), box(1, 53, 6, M.black), box(24.6, 1.4, 11, M.black, 0, 25.8), box(24.6, 1.4, 11, M.black, 0, -25.8)); [-1, 1].forEach(s => { for (const [r, L, m, y] of [[5.1, 32, M.orange, s * 5], [5.15, 11.5, M.black, s * -16.5], [1.9, 1.6, M.steel, s * 22.9]]) { const c = cyl(r, L, m); c.geometry.rotateX(HALF); c.position.set(s * 5.9, y * (s > 0 ? 1 : 1), 7); g.add(c); } }); return g; };
export const tie = () => grp(box(28, 2.5, 1.1, M.white, 0, 0, 13.2), box(28, 2.5, 1.1, M.white, 0, 0, -2.2), box(1.1, 2.5, 15.4, M.white, -13.5, 0, -1.6), box(1.1, 2.5, 15.4, M.white, 13.5, 0, -1.6), box(4.4, 4.6, 3.4, M.white, 15.4, 0, 9), box(1.1, 2.5, 7, M.white, 15.8, 0, 12));
export const axial = () => {                         // 470 ohm resistor lying along y: yellow, violet, brown, gold
  const c = (r, L, m, y) => { const k = cyl(r, L, m); k.geometry.rotateX(HALF); k.position.set(0, y, 1.5); return k; };
  const legs = grp([3.81, -3.81].map(y => box(.6, .6, 1, M.steel, 0, y, -1)));
  const g = grp(c(1.15, 5.6, C('#d8b98a'), 0), c(1.3, 1.2, C('#d8b98a'), 2.5), c(1.3, 1.2, C('#d8b98a'), -2.5), [['#ffd400', 1.5], ['#7a3fb0', .6], ['#7a4a22', -.3], ['#c9a227', -1.7]].map(([k, y]) => c(1.19, .5, C(k), y)), [3.5, -3.5].map(y => box(.6, 1.2, .6, M.steel, 0, y, 1.2)), legs);
  g.userData.legs = (q) => legs.children.forEach(l => { const L = 3.4 + q * 11; l.scale.z = L; l.position.z = 1.8 - L / 2; }); g.userData.legs(0); return g;
};
export const to92 = () => {                          // flat side at -x, three legs along y
  const s = new THREE.Shape(); s.moveTo(-1.6, -1.75); s.lineTo(-1.6, 1.75); s.absarc(0, 0, 2.37, 2.31, -2.31, true);
  const legs = grp([2.54, 0, -2.54].map(y => box(.5, .5, 1, M.steel, 0, y, -1)));
  const g = grp(mesh(new THREE.ExtrudeGeometry(s, { depth: 4.6, bevelEnabled: false }), M.black, 0, 0, 3.2), [2.54, 0, -2.54].map(y => tube([[0, y, .6], [0, y, 1.6], [0, y / 2, 3.3]], .28, M.steel, 8)), legs);
  g.userData.legs = (q) => legs.children.forEach(l => { const L = 2.6 + q * 11; l.scale.z = L; l.position.z = .8 - L / 2; }); g.userData.legs(0); return g;
};
export const slide = () => grp(box(8.8, 4.4, 4.7, M.steel), box(2, 4, 2, M.black, -1, -3.4, 1.4), [-2, 0, 2].map(x => box(.5, .5, 3, M.steel, x, 0, -2.6)));
export const battery = () => { const g = grp(box(58, 62, 14, M.black)); for (let i = 0; i < 4; i++) { const b = cyl(6.9, 46, M.orange); b.geometry.rotateX(HALF); b.position.set(-21.6 + i * 14.4, 0, 11); const b2 = cyl(6.95, 12, M.black); b2.geometry.rotateX(HALF); b2.position.set(-21.6 + i * 14.4, (i % 2 ? 1 : -1) * 17, 11); const tip = cyl(2.4, 2, M.steel); tip.geometry.rotateX(HALF); tip.position.set(-21.6 + i * 14.4, (i % 2 ? -1 : 1) * 24, 11); g.add(b, b2, tip); } return g; };
export const iron = () => { const g = grp(cyl(.25, 12, M.steel, 0, 0, 0, 1.3), cyl(1.9, 22, M.steel, 0, 0, 12), cyl(4.2, 5, M.black, 0, 0, 31, 4.2), cyl(4.4, 44, C('#ffd400'), 0, 0, 36, 5), cyl(1.6, 30, M.black, 0, 0, 80)); const o = new THREE.Group(); o.add(g); g.scale.setScalar(.5); g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(.55, -.5, .67).normalize()); return o; };
export const wireTip = () => { const g = tube([[0, 0, 0], [-5, 1.5, 4], [-14, 4, 12], [-30, 6, 18]], .45, M.solder); return grp(g); };
