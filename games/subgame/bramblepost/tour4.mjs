// The way of the stand-ins over the high pass, for check-story.mjs; what the parts mean stands in tour2.mjs.
import { pass } from './pass.ts';

export const COMES = { land: 4, horn: true, gust: true, blade: 3, ribbons: 3, seals: 6, stamps: 30, x: 60, y: 18, z: -180, yaw: 0, done: ['looked', 'odila', 'chest-hall', 'gate-north', 'letter-tobit', 'letter-runa', 'letter-maren', 'letter-ansgar', 'land-2', 'land-3'] };
export const MARKS = ['chest-four', 'thanks-tobit'];

export function tour({ w, h, step, fight, go, calm, spot, use, heart, box, map }) {
  const at = () => `${h.x.toFixed(1)},${h.y.toFixed(1)},${h.z.toFixed(1)}`, rest = (n) => { for (let i = 0; i < n; i++) step({}); };
  const to = (x, z, near = 0.3, limit = 900) => { for (let i = 0; i < limit; i++) { const d = Math.hypot(x - h.x, z - h.z); if (d < near) return true; const k = Math.min(1, d); step({ x: (x - h.x) / d * k, z: (z - h.z) / d * k }); } return false; };
  /** Runs to the edge at x = `edge` and jumps for x, z. */
  const leap = (edge, x, z) => { let j = 0; for (let i = 0; i < 300; i++) { const d = Math.hypot(x - h.x, z - h.z) || 1; if (j && h.grounded && h.state === 'walk' && i > j + 12) return; const k = j ? Math.min(1, d * 0.8) : 1, off = !j && h.x >= edge; step({ x: (x - h.x) / d * k, z: (z - h.z) / d * k, sprint: true, hold: true, jump: off }); if (off) j = i; } };
  const hand = (id) => { rest(20); if (w.near?.id !== id) return `cannot use ${id} at ${at()}: near is ${w.near?.id}`; w.use(); w.take(); return ''; };
  const roofs = (list) => { for (const x of list) { const c = pass(w).cabins.find((q) => Math.abs(q.x - x) < 0.2); if (!c) return; to(x - 7.4, c.z, 0.3); leap(x - 5.2, x - 0.4, c.z); } };
  /** Up into the hall, and by the levers from roof to roof. */
  const cable = () => {
    for (let t = 0; t < 7; t++) {
      const e = go(-26, 24.3, 0.8); if (e) return e; calm(); for (let i = 0; i < 700 && !(h.state === 'walk' && h.y > 61); i++) step({ z: 1 }); if (h.y < 61) continue;
      to(-28.3, 25.4); to(-28.3, 30.2); to(-23.6, 30.8, 0.4); if (!w.did('stretch-1')) { const q = hand('lever-1'); if (q) return q; rest(170); }
      to(-23, 28.75); leap(-19.5, -16, 28.4); roofs([-10, -4, 2]); to(1.2, 27.5); leap(3.1, 7.3, 29); if (h.y < 62) continue;
      to(9.2, 28.95, 0.2); to(9.2, 30.1); while (!w.did('stretch-2')) { const q = hand('lever-2'); if (q) return q; rest(170); }
      to(9.1, 29, 0.2); to(6.9, 28.9, 0.15); leap(9.1, 13, 27.4); roofs([19.7, 26.4, 33.1]); to(32, 27.4); leap(34.2, 39.3, 29); if (h.y < 63) continue;
      to(41.2, 28.95, 0.2); to(41.2, 30.1); if (!w.did('stretch-3')) { const q = hand('lever-3'); if (q) return q; rest(170); }
      to(41.1, 29, 0.2); to(38.9, 28.9, 0.15); leap(41.1, 45, 27.3); roofs([51.3, 57.6, 63.9]); if (h.y < 66) continue;
      const q = hand('chest-four'); if (q) return q;
      // Down into the gulf with the kite.
      for (let i = 0; i < 60 * 40 && !(i > 100 && h.state === 'walk' && h.y < 50); i++) step({ x: 0.3, z: -1, jump: h.state === 'walk' && i % 60 === 30 || (h.state === 'air' && h.t > 0.3 && i % 20 === 0), hold: true });
      return '';
    }
    return `never came to cabin four: at ${at()}`;
  };
  /** Up on the wind before the shelf, over to the crooked mast. */
  const ridge = () => {
    for (let t = 0; t < 8 && h.y < 76; t++) {
      const v = spot('vent4-4'), e = go(56, 98, 1); if (e) return e; calm(); to(58.6, 99.4, 0.5);
      for (let i = 0; i < 60 * 40 && !(h.grounded && i > 200); i++) { const up = h.y > 84 || h.x > v.x + 5, x = up ? 98 : v.x, z = up ? 116 : v.z, d = Math.hypot(x - h.x, z - h.z) || 1, k = Math.min(1, d / 2); step({ x: (x - h.x) / d * k, z: (z - h.z) / d * k, jump: (h.state === 'walk' && i % 30 === 0) || (h.state === 'air' && h.t > 0.25 && i % 14 === 0), hold: true }); }
    }
    return h.y < 76 ? `cannot get up to the ridge: ${at()}` : heart('heart-mast');
  };
  const down = () => { for (let i = 0; i < 60 * 40 && !(i > 100 && h.state === 'walk' && h.y < 70); i++) step({ x: -1, z: -0.35, jump: h.state === 'walk' && i % 60 === 30 || (h.state === 'air' && h.t > 0.3 && i % 20 === 0), hold: true }); return ''; };
  /** Down the long slope on the sledge. */
  const sledge = () => { const e = use('sledge'); if (e) return e; let far = 0, fast = 0; for (let i = 0; i < 60 * 40 && pass(w).sledge.aboard; i++) { const s = pass(w).sledge, x = -146, z = -147, d = Math.hypot(x - s.x, z - s.z) || 1; step({ x: (x - s.x) / d, z: (z - s.z) / d }); far = Math.max(far, Math.hypot(s.x + 54.6, s.z + 84.4)); fast = Math.max(fast, s.v); } return far < 70 ? `the sledge went only ${far.toFixed(0)} m, ${fast.toFixed(1)} m/s fast, off at ${at()}` : ''; };
  const gate = () => { for (let t = 0; t < 5 && !w.did('gate-pass'); t++) { const e = go(-30, 181, 1.5); if (e) return e; calm(); for (let i = 0; i < 9; i++) step({ z: 1 }); step({ z: 1, horn: true }); for (let i = 0; i < 200; i++) step(fight() ?? {}); } return w.did('gate-pass') ? '' : 'the gate stays shut'; };
  return [['hut box', () => box('box4-hut')], ['signe', () => use('signe')], ['tove', () => use('tove')], ['postman', () => use('postman')], ['station box', () => box('box4-station')], ['halvar', () => use('halvar')], ['cable', cable], ['halvar 2', () => use('halvar')], ['signe 2', () => use('signe')], ['tove 2', () => use('tove')], ['heart-spring', () => heart('heart-spring')], ['signe 3', () => use('signe')], ['slope box', () => box('box4-slope')], ['heart-slope', () => heart('heart-slope')], ['chest foot', () => use('chest4-foot')], ['tove 3', () => use('tove')], ['sledge', sledge], ['chest wood', () => use('chest4-wood')], ['chest gulf', () => use('chest4-gulf')], ['fall box', () => box('box4-fall')], ['saddle box', () => box('box4-saddle')], ['mast box', () => box('box4-mast')], ['ridge', ridge], ['down', down], ['halvar 3', () => use('halvar')], ['gate box', () => box('box4-gate')], ['gate', gate]];
}
