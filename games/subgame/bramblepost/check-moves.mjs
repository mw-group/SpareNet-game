// Plays the moves of Bramblepost without a picture: node check-moves.mjs
import { registerHooks } from 'node:module';
registerHooks({ resolve: (s, c, next) => next(/^\.\/[a-z0-9-]+$/.test(s) ? s + '.ts' : s, c) });
const { World, fresh, still } = await import('./world.ts');
const { enter, hold } = await import('./regions.ts'); (await import('./content/lands.ts')).default.forEach((l, i) => hold(i + 1, l)); enter(1);
const { Ground } = await import('./land.ts'); const ground = new Ground();
let bad = 0; const ok = (name, good, more = '') => { if (!good) bad++; console.log((good ? 'ok   ' : 'FAIL ') + name, more); };
const make = (x, z, y, over = {}) => { const w = new World({ ...fresh(), done: ['odila'], horn: true, ...over }, ground); w.hero.put(x, z, y); w.foes = []; return w; };
const run = (w, seconds, wish = {}, each) => { const all = []; for (let i = 0; i < seconds * 60; i++) { w.step({ ...still(), ...(typeof wish === 'function' ? wish(i, w) : wish) }); all.push(...w.take()); if (each?.(w, i)) break; } return all; };
const h = (w) => w.hero, at = (w) => [h(w).x, h(w).y, h(w).z].map((v) => v.toFixed(1)).join(' ') + ' ' + h(w).state;
const toward = (w, x, z, near = 1) => { const dx = x - h(w).x, dz = z - h(w).z, l = Math.hypot(dx, dz); return l > near ? { x: dx / l, z: dz / l } : {}; };

{ const w = make(-100, -108), a = h(w).x, b = h(w).z; run(w, 2, { x: 1 }); ok('runs about 10 m in 2 s', Math.abs(Math.hypot(h(w).x - a, h(w).z - b) - 10) < 1.8, at(w)); }
{ const w = make(-60, -120), y = h(w).y; let top = 0; const n = run(w, 1.2, (i) => ({ jump: i === 0, hold: i < 30 }), (q) => { top = Math.max(top, h(q).y - y); return false; }); ok('jumps 1.3 to 1.7 m and lands', top > 1.3 && top < 1.7 && n.some((e) => e.t === 'land'), top.toFixed(2)); }
{ const w = make(22, 38.5, 46); let top = 0; run(w, 30, { z: 1 }, (q) => { top = Math.max(top, h(q).y); return h(q).y > 66; }); ok('climbs the tower with pauses on its steps', top > 66, `${top.toFixed(1)} breath ${h(w).breath.toFixed(0)} ${at(w)}`); }
{ const w = make(22, 48, 66.4); const n = run(w, 40, (i) => ({ x: -0.7, z: -0.7, jump: i === 30 || i === 50, hold: i < 60 }), (q, i) => i > 120 && h(q).state === 'walk'); ok('glides far from the tower', Math.hypot(h(w).x - 22, h(w).z - 48) > 90, at(w) + ' ' + [...new Set(n.map((e) => e.t))].join()); }
{ const v = make(0, 0).place.vents[0], w = make(v.x, v.z), y = h(w).y; let top = 0; run(w, 8, (i) => ({ jump: i === 5 || i === 30, hold: true }), (q) => { top = Math.max(top, h(q).y); return false; }); ok('a wind column lifts', top > y + 8, `${(top - y).toFixed(1)} ${at(w)}`); }
{ const w = make(-168, -48); let top = 0; run(w, 25, (i, q) => toward(q, -168, -62, 2), (q) => { top = Math.max(top, h(q).y); return false; }); ok('climbs a crag', top > 29.5, `${top.toFixed(1)} ${at(w)}`); }
{ const w = make(40, 5); let top = 0; run(w, 60, (i, q) => toward(q, 22, 36), (q) => { top = Math.max(top, h(q).y); return false; }); console.log('     straight up the mesa:', top.toFixed(1), at(w)); }
{ const w = make(78, -52, 3); const n = run(w, 14, { x: 1 }); ok('swims and comes out or sinks', n.some((e) => e.t === 'splash'), at(w) + ' breath ' + h(w).breath.toFixed(0)); }
{ const w = make(-40, -60); run(w, 6, { x: -0.9, z: 0.1 }); console.log('     against a house:', at(w)); }
// Nobody sinks into the ground or flies off while running about wildly for four minutes.
{ let worst = 0; for (let k = 0; k < 8; k++) { const w = make([-38, 22, 132, 158, -112, 66, -146, 34][k], [-60, 60, 86, -135, 104, -8, 12, -130][k]); let s = 5 + k * 77; const r = () => ((s = (Math.imul(s, 1103515245) + 12345) >>> 0) / 4294967296); let q = still(); run(w, 30, (i) => { if (i % 25 === 0) { const a = r() * 6.28; q = { ...still(), x: Math.sin(a), z: Math.cos(a), jump: r() < 0.3, hold: r() < 0.6, dodge: r() < 0.15, light: r() < 0.2, heavy: r() < 0.1, sprint: r() < 0.3, horn: r() < 0.05 }; return q; } return { ...q, jump: false, dodge: false, light: false, heavy: false, horn: false }; }, (o) => { const p = h(o), g = o.ground.at(p.x, p.z); if (Number.isNaN(p.x + p.y + p.z)) throw new Error('NaN'); if (p.state !== 'swim' && g > -1) worst = Math.max(worst, g - p.y); return false; }); } ok('never far under the ground', worst < 0.6, worst.toFixed(2)); }
process.exit(bad ? 1 : 0);
