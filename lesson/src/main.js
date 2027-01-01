import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import * as K from './models.js';
import { STEPS, CHAPTERS } from './steps.js';
import LOGO from './logo.svg';
const HALF = Math.PI / 2, { box, cyl, grp, mesh, M, C, tube } = K, $ = s => document.querySelector(s);
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), ease = x => { x = clamp(x); return x * x * (3 - 2 * x); }, lerp = (a, b, k) => a + (b - a) * k;
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const ix = Object.fromEntries(STEPS.map((s, i) => [s.id, i]));

// ------------------------------------------------------------------ scene
const cv = $('#cv'), ren = new THREE.WebGLRenderer({ canvas: cv, antialias: true });
ren.setPixelRatio(Math.min(devicePixelRatio, 2)); ren.shadowMap.enabled = true; ren.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(32, 1, 1, 2000), ctl = new OrbitControls(cam, cv);
ctl.enableDamping = true; ctl.minDistance = 20; ctl.maxDistance = 600; ctl.enablePan = false;
const hemi = new THREE.HemisphereLight('#ffffff', '#b9b4a6', 1.9), sun = new THREE.DirectionalLight('#fff6e6', 2.1), rim = new THREE.DirectionalLight('#dfe9ff', .8);
sun.position.set(-70, 60, 150); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .15;
Object.assign(sun.shadow.camera, { left: -130, right: 130, top: 130, bottom: -130, near: 10, far: 400 }); rim.position.set(80, -90, -60); scene.add(hemi, sun, sun.target, rim);
// a little environment so that metal looks like metal
{ const e = new THREE.Scene(); e.background = new THREE.Color('#8d9093'); const p = (w, h, x, y, z, c) => { const k = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: c, side: 2 })); k.position.set(x, y, z); k.lookAt(0, 0, 0); e.add(k); }; p(8, 8, 0, 4, 8, '#fff'); p(4, 9, -9, 0, 2, '#fff'); p(9, 5, 3, -9, 1, '#4a4d50'); scene.environment = new THREE.PMREMGenerator(ren).fromScene(e, .04).texture; scene.environmentIntensity = .55; }
const LIGHT = new THREE.Color('#ecebe6'), DARK = new THREE.Color('#46505c'); scene.background = LIGHT.clone();

const logo = new Image(); const mat = mesh(new THREE.PlaneGeometry(420, 300), C('#ffffff', { roughness: .95 })); mat.castShadow = false; scene.add(mat);
logo.onload = () => { mat.material.map = K.canvasTex(2100, 1500, (c, W, H) => { c.fillStyle = '#f6f4ee'; c.fillRect(0, 0, W, H); c.strokeStyle = '#dcd8cc'; c.lineWidth = 2; for (let x = 0; x <= W; x += 50) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, H); c.stroke(); } for (let y = 0; y <= H; y += 50) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
  c.globalAlpha = .9; for (const [x, y] of [[520, 560], [1560, 560]]) { c.drawImage(logo, x - 120, y, 240, 129); c.fillStyle = '#17181a'; c.textAlign = 'center'; c.font = '500 20px sans-serif'; c.fillText('powered by', x, y + 158); c.font = '700 24px sans-serif'; c.fillText('workshop-diy.org', x, y + 184); } }); mat.material.needsUpdate = true; };
logo.src = LOGO; document.querySelectorAll('img.logo').forEach(i => i.src = LOGO);

// ------------------------------------------------------------------ the ladder
const root = new THREE.Group(); scene.add(root);
const G = {}, parts = [];
for (const [n, f] of [['base', 'board_1_base'], ['lights', 'board_2_lights'], ['servo', 'board_3_servo'], ['servo90', 'board_4_servo90'], ['oled', 'board_5_oled'], ['joy', 'board_6_joystick'], ['keys', 'board_7_buttons'], ['robot', 'board_8_robot_tht']]) { G[n] = new THREE.Group(); G[n].add(K.board(f)); root.add(G[n]); }
// part: appears in step `s` at time `d`, flying in from `from`
const part = (g, node, x, y, z, s, d, from = [0, 0, 22], o = {}) => { node.position.set(x - 26, -y, z); G[g].add(node); const p = { g, node, home: node.position.clone(), i: ix[s], d, from, ...o }; parts.push(p); return p; };
const blob = (g, x, y, back, s, d, sx = 1, sy = 1, sz = .7) => { const k = mesh(new THREE.SphereGeometry(1, 20, 12), M.solder); k.scale.set(sx, sy, sz); return part(g, k, x, y, back ? 0 : 1, s, d, null, { grow: [sx, sy, sz] }); };
const seams = [['lights', 0], ['servo', 0]];
let n = 0; const ptsB = [], ptsF = [];
for (const [g] of seams) K.CONT.forEach((x, i) => { const first = g === 'lights' && i === 0; if (first) blob(g, x, 0, 1, 'how', 3.2, .95, 1.15, .6); else blob(g, x, 0, 1, 'back', 1.2 + n * .7, .95, 1.15, .6); if (!first) { ptsB.push([g, x, 0]); n++; } blob(g, x, 0, 0, 'front', 2 + ptsF.length * .62, .95, 1.15, .6); ptsF.push([g, x, 0]); });
for (const [g] of seams) for (const x of [12.2, 39.8]) part(g, box(9, 7, .12, M.tape), x + (x < 26 ? 5.5 : -5.5) * 0, 0, 1.05, 'tape', .4 + parts.filter(p => p.tape).length * .7, [0, 0, 14], { tape: 1, until: ix.front });
// lights
[['220', 16.85], ['220', 21.5], ['100', 44.4]].forEach(([t, x], i) => { part('lights', K.res(t), x, 11.5, 1, 'res', .4 + i * 1.9); blob('lights', x, 9.95, 0, 'res', 1.6 + i * 1.9, .85, .7, .55); blob('lights', x, 13.05, 0, 'res', 2.1 + i * 1.9, .85, .7, .55); });
const LED = {}; [['r', '#e8281e', 12.25, 1], ['y', '#ffc400', 26, -1], ['g', '#17b04a', 39.75, 1]].forEach(([k, c, x, s], i) => { const l = K.led(c); if (s < 0) l.rotation.z = Math.PI; LED[k] = l; part('lights', l, x, 11.1, 1.2, 'led', .6 + i * 1.3, [0, 0, 26], { legs: 7.6, fly: 2.8 }); for (const e of [-1.27, 1.27]) blob('lights', x + e, 11.1, 1, 'led', 6.4, .9, .9, 1); });
const jb = [['lights', 14.5], ['lights', 36.4], ['servo', 19.4]]; jb.forEach(([g, x], i) => blob(g, x, 4.95, 0, 'jump', 1.5 + i * 1.9, .75, .95, .55));
// both servo boards
function servoBoard(g, s0, dp, cp, tp, sv, rot) {
  const st = (s) => s0 || s, D = (d) => s0 ? .2 : d;
  part(g, K.diode(), ...dp, 1, st('diode'), D(.8), [0, 0, 20], { legs: 5.6, fly: 2.8 }); for (const e of [-3.81, 3.81]) blob(g, dp[0], dp[1] + e, 1, st('diode'), D(4.4), 1, 1, .9);
  part(g, K.cap(), ...cp, 1, st('cap'), D(.8), [0, 0, 24], { legs: 5.6, fly: 2.8 }); for (const e of [-1.25, 1.25]) blob(g, cp[0], cp[1] + e, 1, st('cap'), D(4.4), .85, .85, .9);
  part(g, K.header(), 9.3, 4.6, 1, st('plug'), D(.6)); for (const e of [-2.54, 0, 2.54]) blob(g, 9.3 + e, 4.6, 1, st('plug'), D(3.4), .85, .85, .9);
  part(g, K.terminal(), ...tp, 1, st('plug'), D(1.8)); for (const e of [-1.27, 1.27]) blob(g, tp[0], tp[1] + e, 1, st('plug'), D(4.2), .95, .95, .9);
  const sm = K.servo(); sm.rotation.z = rot; part(g, sm, ...sv, 1, st('servo'), D(.4), [0, 0, 42]);
  for (const e of [-14, 14]) { const x = sv[0] + e * Math.cos(rot), y = sv[1] - e * Math.sin(rot); part(g, K.screw(2, 8), x, y, 3.5, st('servo'), D(2.6), [0, 0, 20], { spin: 1 }); part(g, K.nut(2), x, y, -1.6, st('servo'), D(3.8), [0, 0, -14], { spin: 1 }); }
  const w = [[M.brown, 6.76], [M.red, 9.3], [M.orange, 11.84]], e = [sv[0] - 9 * Math.cos(rot), sv[1] + 9 * Math.sin(rot)];
  const cable = grp(box(7.8, 2.5, 13, M.black, 0, 0, 3), w.map(([m, x], i) => { const X = x - 9.3, lx = -12.5 - i * .9; return tube([[X, 0, 15.5], [X * .9, 1, 20], [-7, 2, 21 - i], [lx, 0, 12], [lx, -6, 0], [lx, -9, -10], [-3.5, -12 + i * .8 - (rot ? 6 : 0), -14], [e[0] - 9.3, -e[1] + 4.6 + i * .9, -12]], .55, m, 60); }));
  part(g, cable, 9.3, 4.6, 1, st('wire'), D(.6), [0, 0, 16]);
  return sm.userData.arm;
}
const arm1 = servoBoard('servo', 0, [45.4, 13.49], [34.25, 4], [43.5, 4.2], [26, 14.6], 0);
const arm2 = servoBoard('servo90', 'more', [45.4, 20.29], [43.3, 11.2], [43.5, 4.2], [33, 20.8], Math.PI / 2);
blob('servo90', 19.4, 4.95, 0, 'more', .2, .75, .95, .55); K.CONT.forEach((x, i) => { blob('servo90', x, 0, 0, 'more', 2.6 + i * .3, .95, 1.15, .6); blob('servo90', x, 0, 1, 'more', 2.6, .95, 1.15, .6); });
// screen board
const scrn = K.oled(); part('oled', scrn, 26, 8.3, 1, 'oled', 2.6, [0, 0, 30], { fly: 1.8 }); for (const e of [-3.81, -1.27, 1.27, 3.81]) blob('oled', 26 + e, 8.3, 1, 'oled', 4.6, .85, .85, .9);
blob('oled', 12.6, 4.95, 0, 'oled', 5.2, .75, .95, .55); blob('oled', 34.5, 4.95, 0, 'oled', 5.8, .75, .95, .55);
for (const x of [14.25, 37.75]) { part('oled', K.screw(2, 8), x, 32.7, 4.7, 'oled', 4.8, [0, 0, 18], { spin: 1 }); part('oled', K.nut(2), x, 32.7, -1.6, 'oled', 5.2, [0, 0, -14], { spin: 1 }); }
K.CONT.forEach(x => { blob('oled', x, 0, 0, 'oled', 2, .95, 1.15, .6); blob('oled', x, 0, 1, 'oled', 2, .95, 1.15, .6); });
// joystick board
const joy = K.joystick(); part('joy', joy, 26, 12, 1, 'joy', 2.4, [0, 0, 28], { fly: 1.8 });
for (const [x, y] of [[-2.52, 9.98], [0, 9.98], [2.52, 9.98], [9.98, -2.52], [9.98, 0], [9.98, 2.52], [-7.94, 3.21], [-7.94, -3.21], [-12.72, 3.21], [-12.72, -3.21], [-6.65, 7.71], [6.65, 7.71], [-6.65, -7.71], [6.65, -7.71]]) blob('joy', 26 + x, 12 + y, 1, 'joy', 4.4, .95, .95, .9);
blob('joy', 10.5, 18.6, 0, 'joy', 4.8, .75, .95, .55); blob('joy', 41.5, 4.95, 0, 'joy', 5.4, .75, .95, .55);
K.CONT.forEach(x => { blob('joy', x, 0, 0, 'joy', 2, .95, 1.15, .6); blob('joy', x, 0, 1, 'joy', 2, .95, 1.15, .6); });
// five buttons on one pin: name, colour, place, reading on the pin
const KEYS = { up: ['#2f62d6', 26, 7.9, 184], left: ['#1f9d55', 13.4, 21.1, 414], mid: ['#e0483e', 26, 21.1, 0], right: ['#ffd400', 38.6, 21.1, 614], down: ['#f4f4ef', 26, 34.3, 814] }; const KB = {}; let key = '';
[['10k', 39.2, 9, 0], ['2k2', 39.2, 5.4, 0], ['6k8', 10.9, 31.5, 1], ['15k', 41.1, 31.5, 1], ['39k', 15.6, 36.8, 0]].forEach(([t, x, y, v], i) => { const q = K.res(t); q.rotation.z = v ? 0 : HALF; part('keys', q, x, y, 1, 'keys', 2 + i * .25); for (const e of [-1.55, 1.55]) blob('keys', x + (v ? 0 : e), y + (v ? e : 0), 0, 'keys', 3.2 + i * .25, .8, .8, .55); });
Object.entries(KEYS).forEach(([n, [c, x, y]], i) => { const up = n === 'left' || n === 'mid' || n === 'right', q = K.button(c, up); KB[n] = q; part('keys', q, x, y, 1, 'keys', 3.8 + i * .35); for (const [a, b] of [[-6.25, 2.5], [6.25, 2.5], [-6.25, -2.5], [6.25, -2.5]]) blob('keys', x + (up ? b : a), y + (up ? a : b), 1, 'keys', 6.4, 1, 1, .9); });
blob('keys', 12.5, 4.35, 0, 'keys', 7, .75, .95, .55); K.CONT.forEach(x => { blob('keys', x, 0, 0, 'keys', 2, .95, 1.15, .6); blob('keys', x, 0, 1, 'keys', 2, .95, 1.15, .6); });
// robot board: everything fixed under it comes first, the cells last
const mot = [K.n20(), K.n20()]; mot[1].rotation.z = Math.PI;
[[9.2, 33.81], [42.8, 33.81]].forEach(([x, y], i) => { part('robot', K.axial(), x, y, 1, 'robot', 1.8 + i * .2, [0, 0, 20], { legs: 4.4 }); for (const e of [-3.81, 3.81]) blob('robot', x, y + e, 1, 'robot', 4.2, .8, .8, .8); });
[[4.9, 34.41, Math.PI], [47.3, 34.41, Math.PI], [41.6, 51.09, 0]].forEach(([x, y, r], i) => { const q = K.diode(); q.rotation.z = r; part('robot', q, x, y, 1, 'robot', 2.3 + i * .2, [0, 0, 20], { legs: 4.4 }); for (const e of [-3.81, 3.81]) blob('robot', x, y + e, 1, 'robot', 4.2, 1, 1, .8); });
[9.2, 42.8].forEach((x, i) => { part('robot', K.to92(), x, 42.24, 1, 'robot', 2.9 + i * .2, [0, 0, 20], { legs: 4.4 }); for (const e of [-2.54, 0, 2.54]) blob('robot', x, 42.24 + e, 1, 'robot', 4.2, .75, .75, .8); });
{ const c = K.cap(); c.rotation.z = -HALF; part('robot', c, 46.25, 58, 1, 'robot', 3.4, [0, 0, 22], { legs: 4.4 }); const w = K.slide(); w.scale.x = -1; part('robot', w, 7.6, 59.5, 1, 'robot', 3.6); }
[[2, 0], [50, 1]].forEach(([x, i]) => { part('robot', mot[i], x, 17, 0, 'robot', 4.8 + i * .5, [0, 0, -34]); for (const e of [-9, 9]) { part('robot', K.screw(2, 6), x, 17 + e, 2.2, 'robot', 6, [0, 0, 16], { spin: 1 }); } });
for (const [y, px, m, e] of [[3, 12, M.red, -1], [-3, 8.5, M.black, -1], [3, 40, M.red, 1], [-3, 43.5, M.black, 1]]) { part('robot', tube([[e * 3.4, -17 - y, -5], [e * 4.6, -24.5 - y / 3, -6], [(px - 26) * .8, -27, -6], [px - 26, -26.3, -1], [px - 26, -26.3, 1.4]], .6, m, 30), 26, 0, 0, 'robot', 6.2, [0, 0, -14]); blob('robot', px, 26.3, 0, 'robot', 7, 1, 1, .8); }
part('robot', K.caster(), 26, 49.5, 0, 'robot', 5.8, [0, 0, -30]); for (const x of [6, 46]) part('robot', K.screw(3, 6), x, 49.5, 2.8, 'robot', 6.6, [0, 0, 18], { spin: 1 });
part('robot', K.aaa2(), 26, 35.6, 1, 'robot', 7.4, [0, 0, 34]); for (const y of [32.9, 54.5]) part('robot', K.tie(), 26, y, 1, 'robot', 9, [0, 0, 26]); blob('robot', 14.5, 4.95, 0, 'robot', 8.4, .75, .95, .55); blob('robot', 39.4, 4.95, 0, 'robot', 8.4, .75, .95, .55);
K.CONT.forEach(x => { blob('robot', x, 0, 0, 'robot', 2, .95, 1.15, .6); blob('robot', x, 0, 1, 'robot', 2, .95, 1.15, .6); });
// drive in a square: 2 s forwards, 1 s with the left wheel stopped (a quarter turn to the left)
const DRIVE = [[0, 'd1'], [.15, 'd2'], [.3, 'd3'], [2, 'd4'], [2.15, 'd5']], AX = -30.6, WB = 87.8;
const drive = (T) => { let th = 0, x = 0, y = 0, a = 0, b = 0; const q = .02, fw = 22, tr = WB * HALF; for (let u = 0; u < T; u += q) { const f = u % 3 < 2, l = f ? fw : 0, r = f ? fw : tr, v = (l + r) / 2; th += (r - l) / WB * q; x -= Math.sin(th) * v * q; y += Math.cos(th) * v * q; a += l * q; b += r * q; } return { th, x, y, a, b }; };
// micro:bit
part('base', K.microbit(), 26, 10.86, 1.05, 'mbit', .4, [0, 0, 34]);
[4.41, 14.57, 26, 37.43, 47.59].forEach((x, i) => { part('base', K.screw(3, 6), x, 4, 2.75, 'mbit', 2.2 + i * .45, [0, 0, 24], { spin: 1 }); part('base', K.nut(3), x, 4, -2.45, 'mbit', 4.2 + i * .45, [0, 0, -16], { spin: 1 }); });

// battery, its wires, and the dots that show the current
const batt = K.battery(); batt.position.set(84, -44, -14); const bw = (m, y0, y1) => tube([[21.5, y0, 2.9], [28, y0, 3.5], [38, (y0 + y1) / 2, 2], [50, y1, -4], [57, y1, -6]], .8, m);
const YP = -35.07, YM = -32.53, wires = [grp(bw(M.red, YP, -46), bw(M.black, YM, -38)), grp(bw(M.black, YP, -46), bw(M.red, YM, -38))]; const battG = grp(batt, wires); root.add(battG);
const path = new THREE.CatmullRomCurve3([[48, -45, -2], [30, -36, 5], [18.6, -36, 2.6], [19.4, -39.3, 4.2], [19.4, -43, 4.6], [19.4, -46.9, 4], [17, -44.2, 2.4], [16.6, -38.4, 2.4], [-5, -37.5, 2.4], [-16.7, -34.3, 3]].map(p => new THREE.Vector3(...p)), false, 'centripetal');
const dots = grp([...Array(14)].map(() => mesh(new THREE.SphereGeometry(.85, 14, 10), new THREE.MeshBasicMaterial({ color: '#ffb300' })))); root.add(dots);

// laptop and USB cable
const screen = K.canvasTex(512, 320, (c, W, H) => { c.fillStyle = '#fff'; c.fillRect(0, 0, W, H); c.fillStyle = '#3454d1'; c.fillRect(0, 0, W, 38); c.fillStyle = '#eceff3'; c.fillRect(0, 38, 120, H); const b = (x, y, w, k) => { c.fillStyle = k; c.beginPath(); c.roundRect(x, y, w, 30, 6); c.fill(); }; ['#1e90ff', '#d400d4', '#00a651', '#b22222', '#3455db'].forEach((k, i) => b(12, 54 + i * 40, 92, k)); b(160, 66, 230, '#00a651'); b(176, 98, 230, '#b22222'); b(176, 130, 150, '#3455db'); b(176, 162, 230, '#b22222'); b(176, 194, 190, '#1e90ff'); b(160, 226, 230, '#00a651'); b(14, 274, 96, '#7a3fd1'); c.fillStyle = '#fff'; c.font = '700 15px sans-serif'; c.fillText('Download', 26, 294); });
const lap = grp(box(88, 58, 4, M.ceramic, 0, 0, -4), box(76, 24, .3, M.dark, 0, 9, 0)); const lid = grp(box(88, 3, 58, M.ceramic, 0, 1.5, 0)); { const s = new THREE.Mesh(new THREE.PlaneGeometry(82, 51), new THREE.MeshBasicMaterial({ map: screen })); s.rotation.x = Math.PI / 2; s.position.set(0, -.05, 29); lid.add(s); } lid.position.set(0, 29, 0); lid.rotation.x = -.28; lap.add(lid); lap.rotation.x = -1.15; lap.position.set(86, 0, 0);
const up = [[-.1, 33, -.4], [-.1, 40, -1], [14, 48, 0], [34, 30, 0], [42, 2, 0]], usb = grp(lap, box(9, 9, 6, M.black, 0, 34.5, -3.4), tube(up, 1.4, M.black, 60)); root.add(usb);
const upath = new THREE.CatmullRomCurve3(up.map(p => new THREE.Vector3(...p))), bits = grp([...Array(8)].map(() => box(2.6, 2.6, 2.6, C('#ffd400', { emissive: '#ffb300', emissiveIntensity: .5 })))); root.add(bits);

// tools
const iron = K.iron(), feed = K.wireTip(); root.add(iron, feed);
const smoke = grp([...Array(5)].map(() => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ transparent: true, depthWrite: false, color: '#9aa0a6', map: glowTex() })); return s; })); root.add(smoke);
function glowTex() { return K.canvasTex(128, 128, c => { const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.35, 'rgba(255,255,255,.42)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); }); }
const glow = {}; for (const [k, c] of [['r', '#ff3a2e'], ['y', '#ffcf1a'], ['g', '#25e065']]) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: c, transparent: true, depthWrite: false })); s.position.z = 9; LED[k].add(s); const l = new THREE.PointLight(c, 0, 60, 1.4); l.position.z = 14; LED[k].add(l); glow[k] = [s, l, 0]; }
// multimeter
const scr = document.createElement('canvas'); scr.width = 256; scr.height = 120; const scrT = new THREE.CanvasTexture(scr); scrT.colorSpace = THREE.SRGBColorSpace;
const meter = grp(box(44, 78, 14, M.yellow), box(38, 70, 15, M.dark), cyl(10, 4, M.black, 0, -12, 15), box(2, 9, 1, M.white, 0, -7, 19)); { const s = new THREE.Mesh(new THREE.PlaneGeometry(32, 15), new THREE.MeshBasicMaterial({ map: scrT })); s.position.set(0, 21, 15.1); meter.add(s); } meter.position.set(-66, -24, 0); root.add(meter);
const probe = (m) => { const g = grp(cyl(.15, 10, M.steel, 0, 0, 0, .7), cyl(1.9, 26, m, 0, 0, 10)), o = new THREE.Group(); g.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(-.5, .15, .8).normalize()); o.add(g); return o; };
const pr = [probe(M.red), probe(M.black)]; const pw = [0, 1].map(i => mesh(new THREE.BufferGeometry(), i ? M.black : M.red)); root.add(...pr, ...pw);
let meterTxt = ''; const setMeter = (t, on) => { if (t === meterTxt) return; meterTxt = t; const c = scr.getContext('2d'); c.fillStyle = on ? '#b8f5a0' : '#cfd8c4'; c.fillRect(0, 0, 256, 120); c.fillStyle = '#17181a'; c.font = '700 66px sans-serif'; c.textAlign = 'center'; c.fillText(t, 128, 84); scrT.needsUpdate = true; };
// stand and glasses for the safety step
const coil = grp(box(44, 34, 6, M.dark), tube([...Array(60)].map((_, i) => [Math.cos(i * .62) * 7 + i * .5 - 15, Math.sin(i * .62) * 7, 17 + i * .22]), .7, M.steel, 300)); coil.position.set(10, 14, 0);
const rest = K.iron().children[0]; rest.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(.9, 0, .42).normalize()); rest.position.set(-10, 14, 14); rest.scale.setScalar(.8);
const lens = new THREE.MeshPhysicalMaterial({ color: '#bfe3f5', transparent: true, opacity: .45, roughness: .05 }); const glasses = grp([-16, 16].map(x => [mesh(new THREE.TorusGeometry(13, 1.6, 12, 40), M.blue, x, 0, 13), mesh(new THREE.CircleGeometry(13, 40), lens, x, 0, 13)]).flat(), box(8, 2, 2, M.blue, 0, 4, 12), box(2, 2, 40, M.blue, -29, 0, -27), box(2, 2, 40, M.blue, 29, 0, -27)); glasses.rotation.x = -Math.PI / 2 + .25; glasses.position.set(-18, -30, 14); glasses.scale.setScalar(.8);
const safe = grp(coil, rest, glasses); scene.add(safe);
// tray with one of everything
const tray = new THREE.Group(); scene.add(tray); const trayL = [];
const put = (o, x, y, z, t, ly) => { o.position.set(x, y, z); tray.add(o); if (t) trayL.push([t, x, ly ?? y - 9, 1]); return o; };
{ const lay = (o) => { const g = grp(o); return g; };
  for (const [c, x] of [['#e8281e', -52], ['#ffc400', -43], ['#17b04a', -34]]) { const l = K.led(c); l.userData.legs(1); l.rotation.x = -1.25; put(l, x, 42, 5); } trayL.push(['3 LEDs', -43, 20, 1]);
  put(K.res('220'), -16, 30, 0).scale.setScalar(1.6); put(K.res('220'), -9, 30, 0).scale.setScalar(1.6); put(K.res('100'), -2, 30, 0).scale.setScalar(1.6); trayL.push(['resistors', -9, 23, 1]);
  { const d = K.diode(); d.userData.legs(.6); d.rotation.x = -HALF; put(d, 17, 30, 2, 'diode', 17).scale.setScalar(1.4); } const c = K.cap(); c.userData.legs(1); c.rotation.x = -1.3; put(c, 36, 28, 4, 'capacitor', 12); put(K.header(), 54, 30, 3, 'plug', 22); put(K.terminal(), 54, 8, 2, 'terminal', -1);
  const s = K.servo(); s.userData.arm.visible = false; s.rotation.x = Math.PI / 2; put(s, -42, -12, 6.2, 'servo', -26).scale.setScalar(1.1);
  put(K.microbit(), 2, -36, 1, 'micro:bit V2', -41); for (let i = 0; i < 5; i++) { put(K.screw(3, 6), 38 + i * 6, -14, 6); put(K.nut(3), 38 + i * 6, -22, 0); } trayL.push(['5 M3 screws + nuts', 50, -27, 1]);
  for (let i = 0; i < 2; i++) { put(K.screw(2, 8), 46 + i * 7, -36, 8); put(K.nut(2), 46 + i * 7, -42, 0); } trayL.push(['2 M2 screws + nuts', 50, -46, 1]); }
// party paper
const paper = grp([...Array(70)].map((_, i) => { const k = mesh(new THREE.PlaneGeometry(2.6, 1.6), new THREE.MeshBasicMaterial({ color: ['#ffd400', '#2f62d6', '#1f9d55', '#e0483e', '#fff'][i % 5], side: 2 })); k.castShadow = false; k.userData = { x: (i * 37 % 130) - 65, s: 14 + i * 7 % 13, o: i * 53 % 120, r: i }; return k; })); scene.add(paper);

// ------------------------------------------------------------------ state
let active = '', cur = 0, t = 0, playing = true, auto = false, hand = 'green'; const V = { gap: 0, flip: 0, dark: 0, mat: -.1, arm: Math.PI / 2, arm2: 0 }; const goal = { ...V };
const LOOP = [[0, 'g1'], [.3, 'g2'], [.6, 'g3'], [.9, 'g4'], [5, 'y1'], [5.3, 'y2'], [5.6, 'y3'], [7, 'r1'], [7.3, 'r2'], [7.6, 'r3'], [7.9, 'r4']];
const SCREEN = [[0, 's1'], [.3, 's2'], [.6, 's3'], [.9, 's4'], [5, 's5'], [5.3, 's6'], [5.6, 's7'], [5.9, 's8']];
const sim = (s) => { const m = s.run; if (!m) return { l: '' }; if (m === 'drive') { const u = t % 3; let id; for (const [a, i] of DRIVE) if (u >= a) id = i; return { l: '', id }; } if (m === 'screen') { const u = t % 10; let id; for (const [a, i] of SCREEN) if (u >= a) id = i; return { l: '', open: u > .3 && u < 5.3, id }; } if (m === 'loop') { const u = t % 12; let id; for (const [a, i] of LOOP) if (u >= a) id = i; return { l: u < .3 && t > 12 ? '' : u < 5 ? 'g' : u < 5.3 ? '' : u < 7.1 ? 'y' : u < 7.3 ? '' : 'r', open: u > .6 && u < 7.6, id }; } const h = m === 'hand' ? hand : t > .5 ? m : ''; return { l: { red: 'r', green: 'g', yellow: 'y' }[h] || '', open: m === 'hand' ? h === 'green' || (h === 'yellow' && V.wasOpen) : m === 'green', id: '' }; };
const v3 = new THREE.Vector3(), world = (g, x, y, z) => v3.set(x - 26, -y, z).applyMatrix4(G[g].matrixWorld);
const local = (g, x, y, z) => new THREE.Vector3(x - 26, -y, z).add(G[g].position);

function pose(dt) {
  const s = STEPS[cur], rate = dt ? 1 - Math.exp(-dt * 5) : 1;
  const all = s.all, show = (name) => !s.tray && !s.safe;
  goal.gap = s.gap || 0; goal.flip = s.flip && t > .2 ? 1 : 0; goal.dark = s.dark ? 1 : 0;
  const mounted = cur >= ix.servo || (all && !s.bare); goal.mat = s.tray || s.safe ? 0 : s.robot ? -26.6 : mounted ? -60 : s.flip || (cur === ix.front && t < 1.4) ? -13 : cur >= ix.led && cur <= ix.jump ? (t < 6.6 && (cur === ix.led || cur === ix.cap || cur === ix.diode) ? -19 : -6) : -.1;
  for (const k of ['gap', 'dark', 'mat']) V[k] = lerp(V[k], goal[k], rate); V.flip = lerp(V.flip, goal.flip, dt ? 1 - Math.exp(-dt * 3.5) : 1);
  const m = sim(s); if (s.run) V.wasOpen = m.open;
  if (s.joy) V.jx = s.id === 'joyc' ? +$('#jx').value / 511.5 - 1 : t > 6 ? Math.sin((t - 6) * 1.4) : 0; else V.jx = 0; joy.userData.stick.rotation.y = V.jx * .4;
  if (s.keys) { if (s.id === 'keys') key = t > 8 ? ['up', '', 'down', ''][Math.floor((t - 8) / 1.3) % 4] : ''; if (key === 'up') V.door = 1; if (key === 'down') V.door = 0; for (const n in KB) { const c = KB[n].userData.cap; c.position.z = lerp(c.position.z, n === key ? -1.1 : 0, dt ? 1 - Math.exp(-dt * 25) : 1); } }
  const aGoal = s.keys ? (V.door ? Math.PI / 2 : 0) : s.joy ? (V.jx + 1) * Math.PI / 4 : s.id === 'guard' ? (t % 9 < 4.2 && t > .8 ? Math.PI / 2 + .55 * (1 - Math.cos((t % 9 - .8) * 3.7)) / 2 : Math.PI / 2) : m.open ? Math.PI / 2 : 0; V.arm += clamp(aGoal - V.arm, -3.2 * (dt || 9), 3.2 * (dt || 9));
  // boards
  root.visible = show(); root.rotation.y = V.flip * Math.PI; root.position.z = V.flip * 1; root.position.x = root.position.y = root.rotation.z = 0; if (s.robot) V.mat = -26.6;
  if (s.robot) { const q = s.run === 'drive' ? drive(t % 12) : { th: 0, x: 0, y: 0, a: 0, b: 0 }; root.rotation.z = q.th; root.position.x = q.x - AX * Math.sin(q.th) * -1; root.position.y = q.y + AX - AX * Math.cos(q.th); mot[0].userData.wheel.rotation.x = -q.a / 21.5; mot[1].userData.wheel.rotation.x = q.b / 21.5; }
  const stack = s.five ? ['base', 'servo', 'oled'] : s.joy ? ['base', 'servo', 'joy'] : s.keys ? ['base', 'servo', 'keys'] : s.robot ? ['base', 'robot'] : s.pic ? ['base', 'lights', 'servo', 'servo90', 'oled', 'joy', 'keys', 'robot'] : s.four ? ['base', 'lights', 'servo', 'servo90'] : ['base', 'lights', 'servo'];
  let y = 0; for (const k in G) G[k].visible = false; for (const k of stack) { G[k].visible = true; G[k].position.set(0, -y, 0); y += K.BH[k] + V.gap; }
  if (s.id === 'click') { const a = ease((t - .6) / 1.6), b = ease((t - 3.4) / 1.6); G.lights.position.z = 26 * (1 - a); const c = ease((t - 2.4) / 1.3); G.servo.position.z = Math.min(1, c * 1.4) * 22 * (1 - b); G.servo.position.y -= 26 * (1 - c); }
  if (s.four) { const a = ease((t - .5) / 1.8); G.servo90.position.z = 30 * (1 - a); G.servo90.position.y -= 8 * (1 - a); }
  if (s.id === 'oled' || s.id === 'joy' || s.id === 'keys' || s.id === 'robot') { const a = ease((t - .4) / 1.5); G[s.id].position.z = 26 * (1 - a); }
  // parts
  for (const p of parts) {
    let vis, k = 1;
    if (p.g === 'servo90') { vis = !!s.four; if (p.grow && t < p.d) vis = false; }
    else if (p.g === 'oled' || p.g === 'joy' || p.g === 'keys' || p.g === 'robot') { vis = G[p.g].visible; if (s.id === p.g) { k = (t - p.d) / (p.grow ? .45 : p.fly || 1.1); vis = k > 0; } }
    else if (all) vis = !s.bare; else if (p.i < cur) vis = true; else if (p.i > cur) vis = false; else { k = (t - p.d) / (p.grow ? .45 : p.fly || 1.1); vis = k > 0; }
    if (p.until !== undefined) { if (cur === p.until) { k = 1; vis = t < 2; if (t > 1.2) k = 1 - (t - 1.2) / .8; } else if (cur > p.until || all) vis = false; }
    if (s.gap && p.grow && Math.abs(p.home.y) < .01) vis = false; p.node.visible = vis; if (!vis) continue; const e = ease(k);
    if (p.grow) p.node.scale.set(p.grow[0] * (.3 + .7 * e), p.grow[1] * (.3 + .7 * e), p.grow[2] * (.05 + .95 * e));
    else { const q = 1 - e; p.node.position.set(p.home.x + p.from[0] * q, p.home.y + p.from[1] * q, p.home.z + p.from[2] * q); if (p.spin) p.node.rotation.z = q * 14; }
    if (p.legs) p.node.userData.legs(p.i === cur && !all && t < p.legs ? 1 : 0);
  }
  arm1.visible = !(s.noarm && s.id !== 'guard'); arm2.visible = !s.noarm; arm1.rotation.z = V.arm; arm2.rotation.z = V.arm - Math.PI / 2;
  scrn.userData.show(!s.run || (s.id === 'oled' && t < 6.4) ? '' : m.open ? 'GO!' : 'STOP');
  // lights
  for (const k in glow) { const [sp, pl] = glow[k], on = m.l === k ? 1 : 0; glow[k][2] = lerp(glow[k][2], on, dt ? 1 - Math.exp(-dt * 16) : 1); const a = glow[k][2]; LED[k].userData.mat.emissiveIntensity = .1 + a * 2.2; sp.material.opacity = a * .85; sp.scale.setScalar(.01 + a * 30); pl.intensity = a * 120; }
  hemi.intensity = lerp(1.25, 1.1, V.dark); sun.intensity = lerp(1.9, 1.2, V.dark); scene.environmentIntensity = lerp(.55, .3, V.dark); scene.background.lerpColors(LIGHT, DARK, V.dark);
  mat.position.z = V.mat; mat.visible = V.mat > -40 && V.dark < .3;
  // battery
  const bOn = (cur >= ix.batt && cur < ix.mk && !all); battG.visible = bOn && t > (s.id === 'batt' ? .3 : -1); battG.position.x = s.id === 'batt' ? 60 * (1 - ease((t - .3) / 1.6)) : 0;
  const swap = s.guard && t % 9 >= 4.5; wires[0].visible = !swap; wires[1].visible = !!swap;
  dots.visible = !!s.guard; if (s.guard) dots.children.forEach((d, i) => { const u = (i / 14 + (swap ? 0 : t * .16)) % 1; path.getPoint(swap ? Math.max(0, .3 - i * .035) : u, d.position); d.visible = !swap || i < 8; d.material.color.set(swap ? '#8a8f95' : '#ffb300'); });
  // usb
  usb.visible = !!s.usb; bits.visible = !!s.send; if (s.send) bits.children.forEach((b, i) => { const u = (i / 8 + t * .28) % 1; upath.getPoint(1 - u, b.position); b.position.z += 2.4; b.rotation.set(t * 2 + i, t * 3, 0); b.visible = t > .6 && t < s.dur - .3; });
  // iron
  let tip = null, touch = 0, wire = 0; const back = !!s.flip || (s.id === 'led' || s.id === 'cap' || s.id === 'plug');
  const hop = (pts, t0, per, z) => { const u = (t - t0) / per, i = Math.floor(u); if (u < 0 || i >= pts.length) return; const f = u - i, a = local(...pts[i], z), b = local(...pts[Math.min(i + 1, pts.length - 1)], z); tip = a.lerp(b, ease((f - .75) / .25)); const l = Math.sin(clamp((f - .75) / .25) * Math.PI) * 3; tip.z += z > 0 ? l : -l; touch = f < .75 ? 1 : 0; wire = touch; };
  if (s.id === 'how') { if (t > 1 && t < 7.6) { tip = local('lights', 9.5, 0, 0); const q = 1 - ease((t - 1) / .9) + ease((t - 6) / 1.2); tip.z -= q * 26; tip.y -= q * 10; touch = q < .05; wire = t > 3 && t < 5.2 ? 1 : 0; } }
  if (s.id === 'back') hop(ptsB, .8, .7, 0); if (s.id === 'front') hop(ptsF, 2, .6, 1);
  if (s.id === 'res') hop([16.85, 21.5, 44.4].flatMap(x => [['lights', x, 9.6], ['lights', x, 13.4]]), 1.5, .95, 1.2);
  if (s.id === 'jump') hop(jb.map(([g, x]) => [g, x, 4.95]), 1.1, 1.9, 1.3);
  iron.visible = !!tip; feed.visible = !!tip && (s.id === 'how' ? t > 2.4 && t < 5.9 : !!wire); smoke.visible = !!touch;
  if (tip) { const sg = back ? -1 : 1; iron.position.copy(tip); iron.scale.set(back ? -1 : 1, 1, sg); iron.position.x += back ? -.5 : .5; feed.position.copy(tip); feed.position.x += back ? .5 : -.5; feed.scale.set(back ? -1 : 1, 1, sg); if (s.id === 'how') feed.position.z -= (wire ? 0 : 7); smoke.children.forEach((k, i) => { const u = (t * .5 + i / 5) % 1; k.position.set(tip.x + Math.sin(u * 6 + i) * .8, tip.y + u * 8, tip.z + sg * (1 + u * 9)); k.scale.setScalar(1 + u * 4); k.material.opacity = .28 * (1 - u); }); }
  // multimeter
  const bp = !!s.beep; meter.visible = bp; pr.forEach((p, i) => { p.visible = pw[i].visible = bp; });
  if (bp) { const u = t % 9, seq = [['P0', 15, 15, 1], ['3V', 37, 37, 1], ['', 15, 20.5, 0]], i = Math.min(2, Math.floor(u / 3)), [, xa, xb, ok] = seq[i], f = u - i * 3, l = (1 - ease(f / .5) + ease((f - 2.6) / .4)) * 8, a = local('lights', xa, -1, 1.6), b = ok ? local('servo', xb, 1, 1.6) : local('lights', xb, -1, 1.6); a.z += l; b.z += l; pr[0].position.copy(a); pr[1].position.copy(b); const con = l < .3; setMeter(con ? (ok ? 'BEEP!' : 'quiet') : '---', con && ok);
    [a, b].forEach((p, j) => { const q = p.clone().add(new THREE.Vector3(-14.5, 4.4, 23)); pw[j].geometry.dispose(); pw[j].geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([q, q.clone().add(new THREE.Vector3(-5, 1, 5)), new THREE.Vector3(-54 - j * 4, -66, 12), new THREE.Vector3(-58 - j * 14, -62, 7)]), 24, .7, 6); }); }
  tray.visible = !!s.tray; safe.visible = !!s.safe;
  paper.visible = !!s.party; if (s.party) paper.children.forEach(k => { const d = k.userData; k.position.set(d.x + Math.sin(t + d.r) * 5, 60 - ((t * d.s + d.o) % 150), (d.r % 9) * 8 - 20); k.rotation.set(t * 2 + d.r, t * 3 + d.r, 0); });
  return m;
}

// ------------------------------------------------------------------ camera
let tw = null; const dir = (az, el) => { az *= Math.PI / 180; el *= Math.PI / 180; return new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)); };
function view(s) { const c = s.cam, hv = Math.tan(cam.fov * Math.PI / 360), d = c.r / Math.min(hv, hv * cam.aspect) * 1.02 + (c.r < 15 ? 4 : 0); const tg = new THREE.Vector3(...c.t); return { tg, pos: dir(c.az, c.el).multiplyScalar(d).add(tg) }; }
function aim(now) { const v = view(STEPS[cur]); if (now || calm) { cam.position.copy(v.pos); ctl.target.copy(v.tg); tw = null; ctl.update(); return; } tw = { k: 0, a: cam.position.clone(), b: v.pos, c: ctl.target.clone(), d: v.tg }; }
ctl.addEventListener('start', () => tw = null);
const size = () => { const r = $('#stage').getBoundingClientRect(); ren.setSize(r.width, r.height, false); cam.aspect = r.width / r.height; cam.setViewOffset(r.width, r.height, 0, 24, r.width, r.height); cam.updateProjectionMatrix(); aim(true); };
new ResizeObserver(size).observe($('#stage'));

// ------------------------------------------------------------------ panel
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;'), bt = s => esc(s).split('|').map((p, i) => i % 2 ? `<b>${p}</b>` : p).join('');
const block = b => b.k ? `<div class="bk wrap ${b.c}"><div class="hd">${bt(b.t)}</div><div class="in">${b.b.map(block).join('')}</div><div class="ft"></div></div>` : `<div class="bk ${b.c}" data-id="${b.id}">${bt(b.t)}</div>`;
$('#chaps').innerHTML = CHAPTERS.map((c, i) => `<button data-c="${i}"><i>${i + 1}</i>${c}</button>`).join('');
$('#chaps').onclick = e => { const b = e.target.closest('button'); if (b) go(STEPS.findIndex(s => s.ch === +b.dataset.c)); };
let tags = [];
function go(i, first) {
  cur = clamp(i, 0, STEPS.length - 1); t = 0; const s = STEPS[cur]; hush();
  $('#count').textContent = `Step ${cur + 1} of ${STEPS.length}`; $('#title').textContent = s.title; $('#text').textContent = s.text;
  $('#extra').innerHTML = (s.warn ? `<p class="warn"><b>Careful</b>${esc(s.warn)}</p>` : '') + (s.copy || []).map(c => `<p class="cp"><code>${esc(c)}</code><button type="button">Copy</button></p>`).join('') + (s.id === 'keysc' ? `<div class="pad">${['up', 'left', 'mid', 'right', 'down'].map(n => `<button type="button" data-k="${n}" style="grid-area:${n}">${n === 'mid' ? 'middle' : n}</button>`).join('')}</div><table class="pins"><tr><th>P0</th><td id="kp"></td></tr><tr><th>P2</th><td id="ks"></td></tr></table>` : '') + (s.id === 'joyc' ? `<label class="jx">Move the stick<input id="jx" type="range" min="0" max="1023" value="700"></label><table class="pins"><tr><th>P0</th><td id="jp"></td></tr><tr><th>P2</th><td>servo at <span id="js"></span></td></tr></table>` : '') + (s.blocks ? `<div class="blocks">${s.blocks.map(block).join('')}</div>` : '') + (s.list ? `<ul class="list">${s.list.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : '')
    + (s.hand ? `<div class="hand"><button data-h="green" class="g">Green</button><button data-h="yellow" class="y">Yellow</button><button data-h="red" class="r">Red</button></div><table class="pins"><tr><th>P0</th><td id="p0"></td></tr><tr><th>P1</th><td id="p1"></td></tr><tr><th>P2</th><td id="p2"></td></tr></table>` : '')
    + (s.link ? `<p><a class="btn" href="https://makecode.microbit.org" target="_blank" rel="noopener">Open MakeCode</a></p>` : '') + (s.tips ? `<ul class="tips">${s.tips.map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : '');
  $('#scroll').scrollTop = 0; active = '-'; $('#now').hidden = true; document.querySelectorAll('#chaps button').forEach((b, k) => { b.toggleAttribute('aria-current', k === s.ch); b.classList.toggle('done', k < s.ch); }); if (!first) $('#chaps button[aria-current]').scrollIntoView({ block: 'nearest', inline: 'center' });
  $('#bar').style.width = (cur + 1) / STEPS.length * 100 + '%'; $('#prev').disabled = !cur; $('#next').textContent = cur === STEPS.length - 1 ? 'Start again' : 'Next';
  $('#tags').innerHTML = ''; tags = [...(s.labels || []), ...(s.tray ? trayL.map(l => [l[0], null, l[1], l[2], l[3]]) : [])].map(l => { const e = document.createElement('span'); e.className = 'tag'; e.textContent = l[0]; $('#tags').append(e); return [e, ...l.slice(1)]; });
  if (s.guard) { const e = document.createElement('span'); e.className = 'tag big'; $('#tags').append(e); tags.push([e, 'servo', 40, -9, 8]); }
  if (s.hand) { const hs = () => { document.querySelectorAll('.hand button').forEach(b => b.setAttribute('aria-pressed', b.dataset.h === hand)); $('#p0').textContent = { green: '0, green is on', yellow: 'listening, both off', red: '1, red is on' }[hand]; $('#p1').textContent = hand === 'yellow' ? '1, yellow is on' : '0, yellow is off'; $('#p2').textContent = { green: 'servo at 90, barrier open', yellow: 'servo stays where it is', red: 'servo at 0, barrier closed' }[hand]; }; hs(); $('.hand').onclick = e => { const b = e.target.closest('button'); if (b) { hand = b.dataset.h; hs(); } }; }
  key = ''; if (s.id === 'keysc') { V.door = 0; const f = () => { $('#kp').textContent = key ? `${KEYS[key][3]}: ${key === 'mid' ? 'middle' : key}` : '1023: no button'; $('#ks').textContent = (key === 'up' || (key !== 'down' && V.door)) ? 'servo at 90, barrier open' : 'servo at 0, barrier closed'; document.querySelectorAll('.pad button').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === key)); }; f(); let tm; $('.pad').onclick = e => { const b = e.target.closest('button'); if (!b) return; key = b.dataset.k; f(); clearTimeout(tm); tm = setTimeout(() => { if (STEPS[cur].id !== 'keysc') return; key = ''; f(); }, 1400); }; }
  if (s.id === 'joyc') { const jx = $('#jx'), f = () => { $('#jp').textContent = jx.value; $('#js').textContent = Math.round(jx.value / 1023 * 90) + '°'; }; f(); jx.oninput = f; }
  document.querySelectorAll('.cp').forEach(p => { const [c, b] = p.children; b.onclick = async () => { try { await navigator.clipboard.writeText(c.textContent); b.textContent = 'Copied'; } catch { const r = document.createRange(); r.selectNodeContents(c); getSelection().removeAllRanges(); getSelection().addRange(r); b.textContent = 'Selected'; } }; });
  history.replaceState(null, '', '#' + s.id); aim(first); setPlay(true); if (talk) say();
}
const next = () => go(cur === STEPS.length - 1 ? 0 : cur + 1);
$('#next').onclick = next; $('#prev').onclick = () => go(cur - 1); $('#again').onclick = () => { t = 0; aim(); setPlay(true); };
function setPlay(p) { playing = p; $('#play').textContent = p ? 'Pause' : 'Play'; } $('#play').onclick = () => setPlay(!playing);
$('#auto').onclick = () => { auto = !auto; $('#auto').setAttribute('aria-pressed', auto); };
let talk = false; const syn = window.speechSynthesis, hush = () => { try { syn && syn.cancel(); } catch { } };
function say() { const s = STEPS[cur], u = new SpeechSynthesisUtterance([s.title + '.', s.text, s.warn ? 'Careful. ' + s.warn : ''].join(' ')); u.lang = 'en-GB'; u.rate = .92; syn.speak(u); }
if (!syn) $('#talk').hidden = true; $('#talk').onclick = () => { talk = !talk; $('#talk').setAttribute('aria-pressed', talk); hush(); if (talk) say(); };
addEventListener('keydown', e => { if ($('#splash').open || e.target.closest('a')) return; if (e.key === 'ArrowRight') next(); else if (e.key === 'ArrowLeft') go(cur - 1); });
const sp = $('#splash'); $('#start').onclick = () => { sp.close(); $('#next').focus({ preventScroll: true }); };

// ------------------------------------------------------------------ run
let last = 0;
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(.05, (now - last) / 1000 || 0); last = now; step(dt);
}
function step(dt) {
  const s = STEPS[cur]; if (playing && !sp.open || sp.open && !calm) t += dt;
  if (auto && !sp.open && playing && t > s.dur + 4 && !(talk && syn.speaking)) { next(); return; }
  if (!s.run && !s.guard && !s.beep && !s.send && t > s.dur + 30) t = s.dur + 30;
  const m = pose(dt); let id = m.id; if (s.on) { id = ''; for (const [a, k] of s.on) if (t > a) id = k; }
  if (id !== active) { active = id; const nw = $('#now'); nw.hidden = true; document.querySelectorAll('.bk[data-id]').forEach(b => { const on = b.dataset.id === id; b.classList.toggle('on', on); if (on) { nw.innerHTML = b.innerHTML; nw.className = b.className.replace(' on', ''); nw.hidden = false; } }); }
  if (tw) { tw.k = Math.min(1, tw.k + dt / 1.5); const e = ease(tw.k); cam.position.lerpVectors(tw.a, tw.b, e); ctl.target.lerpVectors(tw.c, tw.d, e); if (tw.k >= 1) tw = null; }
  ctl.update(); scene.updateMatrixWorld(); ren.render(scene, cam);
  const w = cv.clientWidth, h = cv.clientHeight; for (const [e, g, x, y, z, early] of tags) {
    const legs = z === 'L', out = 0; if (g) world(g, x, y, legs ? -12 : z); else v3.set(x, y, z); if (legs) { const p = parts.find(p => p.legs && p.g === 'lights' && Math.abs(p.home.x + 26 - x) < 2); const up = p && p.node.visible ? p.node.position.z - p.home.z : 0; v3.z += up; v3.hide = up < 9; }
    v3.project(cam); const k = tags.length && (early || t > 1.2 || s.tray || !playing) && !(legs && (v3.hide || t < .8)); e.style.opacity = k ? 1 : 0; const half = e.offsetWidth / 2 + 4; e.style.left = clamp((v3.x + 1) / 2 * w, half, w - half) + 'px'; e.style.top = clamp((1 - v3.y) / 2 * h, 14, h - 14) + 'px';
    if (e.classList.contains('big')) { const sw = t % 9 >= 4.5; e.textContent = sw ? 'Swapped: door shut, nothing breaks' : 'Right way: power flows'; e.classList.toggle('no', sw); }
  }
}
const h0 = ix[location.hash.slice(1)]; size(); go(h0 ?? 0, true); if (h0 === undefined) sp.showModal(); window.__lesson = { go, step, set: (v) => { playing = v; }, STEPS, time: v => { t = v; for (let i = 0; i < 60; i++) pose(.05); t = v; step(0); } };
if (!new URLSearchParams(location.search).has('still')) requestAnimationFrame(frame);
