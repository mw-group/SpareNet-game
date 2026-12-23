// The way through the drowned coast for the stand-ins of check-story.mjs: the bell on the sea-mark, both wheels of the toll
// house, four letters, three hearts, a trip in the boat, and over the bar to the stairs.

/** A courier as one comes here. */
export const COMES = { land: 3, x: 10, y: 14, z: -178, yaw: 0, horn: true, gust: true, blade: 3, ribbons: 2, seals: 6, stamps: 20, done: ['looked', 'odila', 'chest-hall', 'gate-north', 'letter-tobit', 'letter-runa', 'letter-maren', 'letter-ansgar', 'stray-1', 'stray-2', 'stray-3', 'stray-4', 'land-2', 'fog', 'drained', 'chest-mine', 'gate-gorge', 'letter-berthe', 'thanks-maren', 'thanks-ebba'] };
/** What else people here may know of. */
export const MARKS = ['tide-bell', 'thanks-ebba', 'thanks-maren', 'swept'];

export function tour({ w, h, step, fight, go, calm, spot, use, heart, box, map }) {
  /** Straight to a place, over planks and ledges, without looking for a way. */
  const straight = (x, z, near, seconds, wish = {}) => { for (let i = 0; i < 60 * seconds; i++) { const l = Math.hypot(x - h.x, z - h.z); if (l < near) return true; step(fight() ?? { x: (x - h.x) / l, z: (z - h.z) / l, ...wish }); } return false; };
  const rest = (n) => { for (let i = 0; i < n; i++) step({}); };
  /** Calls the sea, or sends it away, at the nearest post. */
  const tide = (up) => {
    for (let t = 0; t < 4 && w.own.up !== up; t++) {
      const q = ['dune', 'perch', 'toll', 'foot', 'reef', 'landing'].map((k) => spot('tide-' + k)).sort((a, b) => Math.hypot(a.x - h.x, a.z - h.z) - Math.hypot(b.x - h.x, b.z - h.z))[0], e = go(q.x, q.z, 1.7); if (e) return e;
      calm(); rest(20); if (w.near?.id === q.id) { w.use(); w.take(); }
    }
    if (w.own.up !== up) return 'the sea does not listen'; for (let i = 0; i < 60 * 7; i++) step(fight() ?? {}); map(w); return '';
  };
  const bell = () => {
    if (!w.own.mastered) for (let i = 0; i < 60 * 300 && w.own.tide > 0.1; i++) step(fight() ?? {}); map(w); const e = go(32.6, -10.5, 1); if (e) return e; calm();
    for (let i = 0; i < 60 * 90 && !(h.y > 11.4 && h.state === 'walk'); i++) step({ z: 1, x: Math.max(-1, Math.min(1, (32.6 - h.x) * 0.8)) });
    if (h.y < 11.4) return `only ${h.y.toFixed(1)} m high at ${h.x.toFixed(1)},${h.z.toFixed(1)} (${h.state})`;
    for (let i = 0; i < 200 && w.near?.id !== 'tide-bell'; i++) { const l = Math.hypot(32.46 - h.x, -5.2 - h.z) || 1; step(l > 0.3 ? { x: ((32.46 - h.x) / l) * 0.5, z: ((-5.2 - h.z) / l) * 0.5 } : {}); }
    if (w.near?.id !== 'tide-bell') return `cannot reach the bell at ${h.x.toFixed(1)},${h.y.toFixed(1)},${h.z.toFixed(1)}`; w.use(); w.take();
    // Down with the kite.
    for (let i = 0; i < 60 * 40 && !(i > 100 && h.state === 'walk' && h.y < 4) && h.state !== 'swim'; i++) step({ x: 1, z: -0.4, jump: (h.state === 'walk' && i % 60 === 59) || (h.state === 'air' && h.t > 0.3 && i % 20 === 0), hold: true }); map(w); return '';
  };
  /** Over the planks to Femke's deck. */
  const femke = () => {
    const e = go(-13.4, -74, 1); if (e) return e; calm();
    for (const [x, z] of [[-14.6, -69.5], [-17, -60.9], [-19.05, -53.2], [-19.4, -49.8]]) if (!straight(x, z, 0.7, 20)) return `stuck at ${h.x.toFixed(1)},${h.y.toFixed(1)},${h.z.toFixed(1)}`;
    rest(20); if (w.near?.id !== 'femke') return `near is ${w.near?.id}`; w.use(); w.take(); w.talked('femke'); return '';
  };
  /** Rows to a place in straight lines and jumps out there. */
  const row = (points) => {
    const e = tide(true); if (e) return e; rest(60); const b = w.own.boat, e2 = go(b.x, b.z, 2.2); if (e2) return e2; calm(); rest(20); if (w.near?.id !== 'boat') return `no boat: ${w.near?.id}`; w.use(); w.take();
    for (const [x, z] of points) { for (let i = 0; i < 60 * 60 && Math.hypot(x - h.x, z - h.z) > 4 && w.own.aboard; i++) { const l = Math.hypot(x - h.x, z - h.z); step({ x: (x - h.x) / l, z: (z - h.z) / l }); } if (Math.hypot(x - h.x, z - h.z) > 7) return `the boat does not come to ${x},${z}: ${h.x.toFixed(0)},${h.z.toFixed(0)}`; }
    const [x, z] = points.at(-1), l = Math.hypot(x - h.x, z - h.z) || 1; step({ jump: true, hold: true, x: (x - h.x) / l, z: (z - h.z) / l }); rest(60); map(w); return w.own.aboard ? 'still in the boat' : '';
  };
  const gate = () => { for (let t = 0; t < 5 && !w.did('gate-stairs'); t++) { const e = go(60, 184, 1.5); if (e) return e; calm(); for (let i = 0; i < 9; i++) step({ z: 1 }); step({ z: 1, horn: true }); for (let i = 0; i < 200; i++) step(fight() ?? {}); } return w.did('gate-stairs') ? '' : 'the gate stays shut'; };
  return [
    ['stilts box', () => box('box3-stilts')], ['joost', () => use('joost')], ['femke', femke], ['mark box', () => box('box3-mark')], ['bell', bell], ['toll box', () => tide(false) || box('box3-toll')],
    ['wheel ebb', () => tide(false) || go(-66.5, 1, 1.2) || use('wheel-ebb')], ['wheel flood', () => tide(true) || go(-92, 10, 1.2) || use('wheel-flood')], ['bag', () => go(-96.5, 3, 1.2) || use('chest-toll')],
    ['mirre', () => tide(false) || use('mirre')], ['heart-rocks', () => heart('heart-rocks')], ['mirre 2', () => use('mirre')], ['wreck', () => use('chest3-wreck')], ['slip box', () => box('box3-slip')], ['joost 2', () => use('joost')], ['heart-slip', () => heart('heart-slip')], ['joost 3', () => use('joost')],
    ['femke 2', femke], ['heart-bank', () => tide(false) || heart('heart-bank')], ['femke 3', femke], ['row to the reef', () => row([[-41, -50], [-50, 10], [-62, 60], [-58, 84]])], ['reef', () => use('chest3-reef')],
    ['pines', () => tide(false) || use('chest3-wood')], ['tenant', () => tide(false) || use('tenant')], ['tenant 2', () => use('tenant')], ['tenant box', () => box('box3-tenant')], ['crag', () => use('chest3-crag')], ['stairs box', () => tide(false) || box('box3-stairs')], ['gate', gate],
  ];
}
