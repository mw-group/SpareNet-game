// The way of the stand-ins through the last land, for check-story.mjs; what the parts mean stands in tour2.mjs.
import { HEART, heart as state, nearestOn, unread } from './heart.ts';
import { cleft, RING } from './land5.ts';

export const COMES = { land: 5, horn: true, gust: true, blade: 4, ribbons: 4, seals: 7, stamps: 30, x: -30, y: 20, z: -180, yaw: 0, done: ['looked', 'odila', 'chest-hall', 'gate-north', 'letter-tobit', 'thanks-tobit', 'letter-runa', 'thanks-runa', 'letter-ansgar', 'letter-orlo', 'thanks-berthe', 'letter-tenant', 'thanks-signe', 'land-2', 'land-3', 'land-4'] };
export const MARKS = ['jorun-2', 'home5', 'unopened', 'after5', 'road5'];

export function tour({ w, h, log, step, fight, go, calm, spot, use, heart, box, map, rnd, K }) {
  const at = () => `${h.x.toFixed(1)},${h.y.toFixed(1)},${h.z.toFixed(1)}`, rest = (n) => { for (let i = 0; i < n; i++) step({}); };
  /** Off the edge with the kite, up on the wind out of the cleft, over to the other side. */
  const over = () => {
    for (let t = 0; t < 6; t++) {
      const e = go(2, -38, 1); if (e) return e; calm();
      for (let i = 0; i < 60 * 40 && !(h.z > 4 && h.grounded); i++) { if (h.y < 9 && h.grounded) break; step({ x: (2 - h.x) * 0.2, z: 1, sprint: true, jump: (h.state === 'walk' && h.z > -32 && i % 20 === 0) || (h.state === 'air' && h.t > 0.25 && i % 14 === 0), hold: true }); }
      if (h.z > 4 && h.y > 15) { log.falls = t; return ''; }
    }
    return `cannot get over the cleft: ${at()}`;
  };
  const listen = () => { for (const k of ['jorun-1', 'jorun-2']) { const got = w.says('jorun'); if (got !== k) return `she says ${got}, not ${k}`; const e = use('jorun'); if (e) return e; } return w.says('jorun') === 'jorun-wait' ? '' : `she says ${w.says('jorun')}, not jorun-wait`; };
  /** One step of the last fight. */
  let seen = null, sees = false, pause = 0, lit = null;
  const move = () => {
    const o = state(w), to = (x, z, k = 1) => { const d = Math.hypot(x - h.x, z - h.z) || 1; return { x: (x - h.x) / d * k, z: (z - h.z) / d * k }; }, far = (x, z) => Math.hypot(x - h.x, z - h.z); pause -= 1 / 60;
    const thorn = o.thorns.find((q) => q.t > 0 && !q.struck && far(q.x, q.z) < 2.3); if (thorn && thorn.t > K.react) { const p = to(thorn.x, thorn.z, -1); return far(thorn.x, thorn.z) < 0.2 ? { x: 1 } : p; }
    const a = o.arms.find((q) => q.state === 'wind'); if (a && a !== seen) { seen = a; sees = rnd() < K.sees; } if (!a) seen = null;
    if (a && sees && a.t > Math.max(K.react, 0.78)) { const p = to(a.x, a.z); if (a.act === 'slam') return a.t > 0.95 && h.state !== 'dodge' ? { x: p.z, z: -p.x, dodge: true } : { x: p.z, z: -p.x }; return a.t > 1 && far(a.x, a.z) < 7.6 ? { x: -p.x, z: -p.z, dodge: true } : { x: -p.x, z: -p.z, sprint: true }; }
    const s = w.sparks.find((q) => !q.mine && Math.hypot(q.x - h.x, q.z - h.z) < 3); if (s && s !== lit) { lit = s; if (rnd() < K.sees) { log.back = (log.back ?? 0) + 1; return { light: true, ...to(s.x, s.z, 0.1) }; } }
    const hit = (x, z, near) => (far(x, z) > near ? to(x, z) : pause > 0 ? {} : (pause = K.pause + 0.05, { ...to(x, z, 0.2), light: true }));
    const l = o.arms.find((q) => q.state === 'lie'); if (l) { const p = nearestOn(l, h.x, h.z); return hit(p.x, p.z, 1.6); }
    if (o.state === 'open') return hit(HEART.x, HEART.z, 2.6);
    const up = o.arms.filter((q) => q.state !== 'gone' && q.state !== 'wilt').sort((p, q) => far(p.x, p.z) - far(q.x, q.z))[0]; if (!up) return to(HEART.x, HEART.z - 4, 0.6);
    if (up.state === 'idle' && !o.horned && !h.hornWait && far(up.x, up.z) < 7 && rnd() < K.clever * 0.02) return { ...to(up.x, up.z, 0.3), horn: true };
    const d = far(up.x, up.z); return d > 6 ? to(up.x, up.z) : d < 4 ? to(up.x, up.z, -0.6) : {};
  };
  const last = () => {
    const begun = w.deeds.time, before = [log.deaths, log.hits];
    for (let t = 0; t < 14 && !w.did('unopened'); t++) {
      const e = go(RING.x, RING.z - 5, 1.2); if (e) return e; rest(30); step({ z: 1, horn: true }); rest(3); if (!state(w).on) { rest(120); continue; }
      for (let i = 0; i < 60 * 400 && !w.did('unopened') && state(w).on; i++) if (step(move()) === 'fell') break;
    }
    log.last = `${Math.round(w.deeds.time - begun)} s, falls ${log.deaths - before[0]}, hits ${log.hits - before[1]}`;
    return w.did('unopened') ? '' : `the Unopened holds on: round ${state(w).round}`;
  };
  const home = () => { for (let i = 0; i < 600 && !state(w).home; i++) step({}); if (!state(w).home) return 'nobody comes'; w.mark('home5'); map(w); return ''; };
  const read = () => { const n = unread(w).length; if (!n) return 'no answers'; const e = use('answers'); if (e) return e; for (const k of unread(w)) w.mark('answer-' + k); log.answers = n; return ''; };
  return [['edge box', () => box('box5-edge')], ['sapling', () => use('read5-sapling')], ['grove box', () => box('box5-grove')], ['cleft', over], ['front box', () => box('box5-front')], ['heart-front', () => heart('heart-front')], ['note', () => use('read5-gate')], ['heart-yard', () => heart('heart-yard')], ['chest yard', () => use('chest5-yard')], ['heart-hollow', () => heart('heart-hollow')], ['chest hollow', () => use('chest5-hollow')], ['court', () => { map(w); return box('box5-front'); }], ['hall box', () => box('box5-hall')], ['jorun', listen], ['shelf', () => use('read5-glove')], ['last', last], ['home', home], ['odila', () => use('odila')], ['jorun 2', () => use('jorun')], ['answers', read], ['jorun 3', () => use('jorun')], ['end', () => (w.did('road5') ? '' : `no end: she said ${w.says('jorun')}`)]];
}
