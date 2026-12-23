// Bramblepost, the rules of the last land: who speaks when in the great hall, the fight with the Unopened, the coming home, the
// answers. The moves of the Unopened are told in regions.md, last chapter; what they look like stands in look5.ts.

import type { Blow } from './hero';
import { SPOTS, T, type Rules, type Spot } from './things';
import { ANSWERS5 } from './words5';
import type { World } from './world';

/** Where the parts of the Unopened hang and are rooted, in the hall of land5.ts. */
const X = 0, Z = 98, FLOOR = 26.48;
export const HEART = { x: X, y: FLOOR, z: Z + 9 }, ROOTS = [{ x: X - 5.5, z: Z + 7 }, { x: X + 5.5, z: Z + 7 }];
/** Seconds: how long an arm lies there, how long the wax lies open. */
const LIES = 2.4, OPEN = 9, WARN = 1.1, REACH = 8.5, FAN = 7, THORN = { wait: 1.2, up: 0.8, r: 1.7 };
/** Strength of an arm and of a third of the wax; quiet seconds between two blows: by round. */
const ARM = [18, 21, 24], WAX = 16, QUIET = [1.6, 1.25, 0.9];
const DEG = 180 / Math.PI;

export type ArmState = 'gone' | 'grow' | 'idle' | 'wind' | 'slam' | 'lie' | 'rise' | 'sweep' | 'wilt';
export interface Arm { x: number; z: number; yaw: number; state: ArmState; act: 'slam' | 'sweep'; t: number; hp: number; most: number; lies: number; struck: boolean; by: number }
export interface Thorn { x: number; z: number; t: number; struck: boolean }
/** `on` while the fight lasts; `round` 0 to 2, `wax` how many thirds are broken. */
export interface Heart {
  on: boolean; round: number; arms: Arm[]; state: 'hang' | 'wind' | 'rain' | 'bow' | 'open' | 'up' | 'end' | 'gone'; t: number; left: number; by: number; quiet: number; rainIn: number; thornIn: number; thrown: number; thorns: Thorn[]; horned: boolean;
  /** The scene at the end waits so long, then runs. */ wait: number; home: boolean; /** Odila sits at the desk already. */ seated: boolean; /** The root is still in the gate. */ shut: boolean;
}
export const heart = (w: World): Heart => w.own as Heart;
export const wax = (w: World): number => Math.min(3, heart(w).round);

/** Those who have written back: whoever said thanks, and those four who only had to get their letter. */
export const written = (w: World): string[] => Object.keys(ANSWERS5).filter((k) => w.did((k === 'orlo' || k === 'ansgar' || k === 'tenant' ? 'letter-' : 'thanks-') + k));
export const unread = (w: World): string[] => written(w).filter((k) => !w.did('answer-' + k));

/** The three hearts that hold the gate of the hall, and how many of them are broken. */
export const HOLD = ['heart-front', 'heart-yard', 'heart-hollow'], loose = (w: World): number => HOLD.filter((k) => w.did(k)).length;
const inRing = (w: World, r: number): boolean => Math.hypot(w.hero.x - X, w.hero.z - Z) < r && Math.abs(w.hero.y - FLOOR) < 6;
const to = (a: Arm, s: ArmState): void => { a.state = s; a.t = 0; a.struck = false; };
const turn = (now: number, want: number, most: number): number => { const d = ((((want - now + 180) % 360) + 360) % 360) - 180; return now + Math.max(-most, Math.min(most, d)); };
const off = (a: number, b: number): number => Math.abs(((((a - b) % 360) + 540) % 360) - 180);
/** The place on a lying arm that is nearest to somebody. */
export function nearestOn(a: Arm, x: number, z: number): { x: number; z: number } { const s = Math.sin(a.yaw * T), c = Math.cos(a.yaw * T), k = Math.max(0.6, Math.min(8, (x - a.x) * s + (z - a.z) * c)); return { x: a.x + s * k, z: a.z + c * k }; }
const down = (a: Arm): boolean => a.state === 'lie' || (a.state === 'slam' && a.t > 0.16);

function begin(w: World): void {
  const o = heart(w); o.on = true; o.home = false; o.state = 'hang'; o.t = 0; o.quiet = 2.6; o.rainIn = 5; o.thornIn = 7; o.thorns = []; o.horned = false; grow(w, 2);
  w.say({ t: 'own', name: 'wake' });
}
function grow(w: World, n: number): void { const o = heart(w); o.arms.forEach((a, i) => { if (i < n) { to(a, 'grow'); a.yaw = 180; a.hp = a.most = ARM[Math.min(2, o.round)]; w.place.solids.open('arm-' + i, false); } }); w.say({ t: 'own', name: 'grow' }); }
/** The courier fell or went away: the brambles creep back, what was broken stays broken. */
function rest(w: World): void { const o = heart(w); o.on = false; o.state = 'hang'; o.t = 0; o.thorns = []; w.sparks = []; o.arms.forEach((a, i) => { if (a.state !== 'gone') to(a, 'gone'); w.place.solids.open('arm-' + i); }); }

function arm(w: World, a: Arm, i: number, dt: number): void {
  const o = heart(w), h = w.hero, way = Math.atan2(h.x - a.x, h.z - a.z) * DEG, d = Math.hypot(h.x - a.x, h.z - a.z); a.t += dt;
  switch (a.state) {
    case 'grow': if (a.t > 1.2) to(a, 'idle'); break;
    case 'idle': a.yaw = turn(a.yaw, way, 110 * dt); break;
    case 'wind':
      if (a.t < (a.act === 'slam' ? 0.72 : 0.4)) a.yaw = turn(a.yaw, way, 150 * dt);
      if (a.t >= WARN) { to(a, a.act); w.say({ t: 'own', name: a.act === 'slam' ? 'armSlam' : 'armSweep', x: a.x, y: FLOOR, z: a.z, n: a.yaw }); }
      break;
    case 'slam': {
      if (!a.struck && a.t > 0.12) { a.struck = true; const p = nearestOn(a, h.x, h.z); if (d < REACH + 0.3 && Math.hypot(p.x - h.x, p.z - h.z) < 1.15 && h.y < FLOOR + 1.3) w.struck(1, p); }
      if (a.t > 0.5) { to(a, 'lie'); a.lies = LIES; }
      break;
    }
    case 'sweep': {
      const k = (a.t - 0.05) / 0.4, at = a.yaw - 78 + 156 * k;
      if (!a.struck && k > 0 && k < 1 && d > 1.2 && d < FAN + 0.2 && off(at, way) < 14 && h.y < FLOOR + 0.7) { a.struck = true; w.struck(1, { x: h.x - Math.cos(way * T), z: h.z + Math.sin(way * T) }); }
      if (a.t > 0.6) to(a, 'idle');
      break;
    }
    case 'lie': if (a.t > a.lies) to(a, 'rise'); break;
    case 'rise': if (a.t > 0.8) to(a, 'idle'); break;
    case 'wilt': if (a.t > 1.4) { to(a, 'gone'); w.place.solids.open('arm-' + i); } break;
  }
}
function hurt(w: World, a: Arm, power: number, x: number, z: number): void {
  if (a.state === 'gone' || a.state === 'wilt' || a.state === 'grow') return;
  a.hp -= power; w.say({ t: 'own', name: 'armHit', x, y: FLOOR + 0.7, z });
  if (a.hp > 0) return;
  a.hp = 0; to(a, 'wilt'); w.say({ t: 'own', name: 'armGone', x: a.x, y: FLOOR + 1, z: a.z });
  const o = heart(w); if (o.arms.every((q) => q.state === 'gone' || q.state === 'wilt')) { o.state = 'bow'; o.t = 0; o.left = WAX; o.thorns = []; w.sparks = []; w.say({ t: 'own', name: 'bow' }); }
}

function fight(w: World, dt: number): void {
  const o = heart(w), h = w.hero; o.t += dt;
  o.arms.forEach((a, i) => arm(w, a, i, dt));
  for (const q of o.thorns) { q.t += dt; if (!q.struck && q.t > THORN.wait) { q.struck = true; w.say({ t: 'own', name: 'thorn', x: q.x, y: FLOOR, z: q.z }); if (Math.hypot(h.x - q.x, h.z - q.z) < THORN.r && h.y < FLOOR + 1.3) w.struck(1, q); } }
  o.thorns = o.thorns.filter((q) => q.t < THORN.wait + THORN.up);
  const busy = o.arms.some((a) => a.state === 'wind' || a.state === 'slam' || a.state === 'sweep') || o.state === 'wind' || o.state === 'rain' || o.thorns.some((q) => !q.struck);
  switch (o.state) {
    case 'hang': {
      if (busy) break;
      o.quiet -= dt; o.rainIn -= dt; o.thornIn -= dt; if (o.quiet > 0) break;
      const next = QUIET[Math.min(2, o.round)];
      if (o.round > 1 && o.thornIn <= 0) { o.thornIn = 9; o.quiet = next + 1; for (let i = 0; i < 3; i++) o.thorns.push({ x: h.x, z: h.z, t: -0.75 * i, struck: false }); w.say({ t: 'own', name: 'thornWarn', x: h.x, y: FLOOR, z: h.z }); break; }
      if (o.round > 0 && o.rainIn <= 0) { o.rainIn = 8; o.state = 'wind'; o.t = 0; o.thrown = 0; w.say({ t: 'own', name: 'rainWarn', x: HEART.x, y: FLOOR + 3, z: HEART.z }); break; }
      // The nearer arm that is free strikes; from afar the other one has a turn now and then.
      const free = o.arms.filter((a) => a.state === 'idle').sort((a, b) => Math.hypot(a.x - h.x, a.z - h.z) - Math.hypot(b.x - h.x, b.z - h.z)), a = free.find((q) => Math.hypot(q.x - h.x, q.z - h.z) < REACH + 1.4);
      if (a) { a.act = Math.hypot(a.x - h.x, a.z - h.z) < FAN && w.chance() < 0.36 ? 'sweep' : 'slam'; to(a, 'wind'); o.quiet = next; w.say({ t: 'own', name: 'armWarn', x: a.x, y: FLOOR, z: a.z }); }
      break;
    }
    case 'wind': if (o.t > 1) { o.state = 'rain'; o.t = 0; } break;
    case 'rain':
      // The letters appear a little later than they are seen to leave, so the thrower is asked once for each.
      if (o.thrown < 3 && o.t > 0.1 + 0.42 * o.thrown) {
        o.thrown++; const x = HEART.x, y = FLOOR + 3.2, z = HEART.z - 0.7, dx = h.x - x, dy = h.y + 0.8 - y, dz = h.z - z, l = Math.hypot(dx, dy, dz) || 1, a = o.arms.filter((q) => q.state === 'idle' || q.state === 'lie' || q.state === 'rise').sort((p, q) => p.hp - q.hp)[0];
        w.sparks.push({ x, y, z, vx: (dx / l) * 9, vy: (dy / l) * 9, vz: (dz / l) * 9, t: 0, mine: false, from: a ? { x: a.x, y: FLOOR + 1.6, z: a.z, burn: () => hurt(w, a, 6, a.x, a.z) } : { x: HEART.x, y: FLOOR + 1.6, z: HEART.z, burn: () => undefined } }); w.say({ t: 'own', name: 'rain', x, y, z });
      }
      if (o.t > 1.2) { o.state = 'hang'; o.t = 0; }
      break;
    case 'bow': if (o.t > 1) { o.state = 'open'; o.t = 0; } break;
    case 'open': if (o.t > OPEN) { o.state = 'up'; o.t = 0; o.horned = false; o.quiet = 1.6; grow(w, 1); } break;
    case 'up': if (o.t > 0.9) { o.state = 'hang'; o.t = 0; } break;
    case 'end': if (o.t > 3) { o.state = 'gone'; o.on = false; o.wait = 1.6; w.mark('unopened'); w.say({ t: 'own', name: 'letGo' }); } break;
  }
}

/** Everybody who stands in the hall only for a time. */
const there = (w: World, s: Spot): boolean => (s.id === 'odila' ? w.did('home5') || heart(w).seated : s.kind === 'answers' ? w.did('home5') : true);
export const rules: Rules = {
  letters: [], favours: {}, needs: {},
  songs: [['hall', 34, 'ruin']],
  goal(w) {
    const o = heart(w);
    if (!w.did('heart-front')) return { key: 'goal5-hall', spot: 'heart-front' };
    if (loose(w) < 3) { const h = w.hero, l = HOLD.filter((k) => !w.did(k)).map((k) => SPOTS.find((q) => q.id === k)!).sort((a, b) => Math.hypot(a.x - h.x, a.z - h.z) - Math.hypot(b.x - h.x, b.z - h.z)); return { key: l.length > 1 ? 'goal5-roots' : 'goal5-root', spot: l[0].id }; }
    if (!w.did('jorun-2')) return { key: 'goal5-jorun', spot: 'jorun' };
    if (!w.did('unopened')) return o.on ? { key: 'goal5-fight', spot: null } : { key: 'goal5-horn', spot: 'middle' };
    if (!w.did('home5')) return { key: 'goal5-hall', spot: 'jorun' };
    if (unread(w).length) return { key: 'goal5-answers', spot: 'answers' };
    if (!w.did('road5')) return { key: 'goal5-road', spot: 'jorun' };
    return { key: 'goal-free', spot: null };
  },
  says(w, id) {
    if (id === 'odila') return 'odila5-after';
    if (id !== 'jorun') return null;
    if (!w.did('home5')) return !w.did('met-jorun') ? 'jorun-1' : !w.did('jorun-2') ? 'jorun-2' : 'jorun-wait';
    return !w.did('after5') || unread(w).length ? 'jorun-after' : 'jorun-road';
  },
  told(w, _id, key) { if (key === 'jorun-2') w.mark('jorun-2'); if (key === 'jorun-after') w.mark('after5'); if (key === 'jorun-road') { const first = !w.did('road5'); w.mark('road5'); if (first) w.say({ t: 'own', name: 'theEnd' }); } },
  begin(w) {
    const o: Heart = { on: false, round: [1, 2].filter((i) => w.did('wax-' + i)).length, arms: ROOTS.map((r) => ({ ...r, yaw: 180, state: 'gone', act: 'slam', t: 0, hp: 0, most: 1, lies: LIES, struck: false, by: -1 })), state: w.did('unopened') ? 'gone' : 'hang', t: 0, left: 0, by: -1, quiet: 0, rainIn: 0, thornIn: 0, thrown: 0, thorns: [], horned: false, wait: 1, home: false, seated: false, shut: loose(w) < 3 }; w.own = o;
    ROOTS.forEach((r, i) => { w.place.solids.add([{ round: true, x: r.x, z: r.z, a: 0.6, b: 0.6, ry: 0, y0: FLOOR - 1, y1: FLOOR + 5, slick: true, id: 'arm-' + i }]); w.place.solids.open('arm-' + i); });
    // The root in the gate goes when all three hearts are broken.
    if (loose(w) < 3) w.place.solids.add([{ round: false, x: 0, z: 60, a: 2.4, b: 0.7, ry: 0, y0: 25, y1: 33.6, slick: true, id: 'gate5' }]);
  },
  step(w, dt) {
    const o = heart(w); if (o.shut && loose(w) > 2) { o.shut = false; w.place.solids.open('gate5'); w.say({ t: 'own', name: 'gate' }); }
    if (o.on) { if (!inRing(w, 26)) rest(w); else fight(w, dt); }
    else if (w.did('unopened') && !w.did('home5') && !o.home && inRing(w, 36) && w.hero.grounded && (o.wait -= dt) <= 0) { o.home = true; w.say({ t: 'own', name: 'home' }); }
  },
  moved(w) { if (heart(w).on) rest(w); },
  hides: (w, s) => !there(w, s) || (s.id === 'box5-hall' && loose(w) < 3) || s.kind === 'middle',
  reach: (w, s) => s.kind === 'answers' && w.hero.state === 'walk',
  hand: (_w, s) => (s.kind === 'answers' ? 'read' : null),
  use(w, s) { if (s.kind !== 'answers') return false; w.say({ t: 'own', name: 'answers' }); return true; },
  horn(w, before) {
    const o = heart(w);
    if (!o.on) { if (w.did('jorun-2') && !w.did('unopened') && o.state === 'hang' && inRing(w, 10)) begin(w); return; }
    // Once in every round the horn makes an arm drop.
    if (o.horned) return; const a = o.arms.find((q) => (q.state === 'idle' || q.state === 'wind') && before(q.x, q.z, 11, 45)); if (!a) return;
    o.horned = true; to(a, 'lie'); a.lies = 3.6; w.say({ t: 'own', name: 'armSlam', x: a.x, y: FLOOR, z: a.z, n: a.yaw });
  },
  /** The blade meets an arm that lies there, or the open wax. */
  cut(w, blow: Blow, id, power) {
    const o = heart(w), h = w.hero; if (!o.on) return;
    const meets = (x: number, z: number, wide: number): boolean => { const d = Math.hypot(x - h.x, z - h.z); return d < blow.reach + wide && (d < 1 || off(Math.atan2(x - h.x, z - h.z) * DEG, h.yaw) < blow.arc); };
    for (const a of o.arms) { if (!down(a) || a.by === id) continue; const p = nearestOn(a, h.x, h.z); if (meets(p.x, p.z, 0.5)) { a.by = id; hurt(w, a, power, p.x, p.z); } }
    if (o.state !== 'open' || o.by === id || !meets(HEART.x, HEART.z, 1.1)) return;
    o.by = id; o.left -= power; w.say({ t: 'own', name: 'waxHit', x: HEART.x, y: FLOOR + 1.2, z: HEART.z - 0.8 });
    if (o.left > 0) return;
    o.round++; w.mark('wax-' + o.round); o.horned = false; o.quiet = 1.8; o.rainIn = 3; o.thornIn = 4; o.t = 0; w.say({ t: 'own', name: 'wax', n: o.round, x: HEART.x, y: FLOOR + 1.2, z: HEART.z - 0.8 });
    if (o.round > 2) { o.state = 'end'; w.sparks = []; return; }
    o.state = 'up'; grow(w, 2);
  },
  /** Whom the blade and the eye turn to. */
  aims(w) { const o = heart(w), h = w.hero; if (!o.on) return []; const l = o.arms.filter(down).map((a) => nearestOn(a, h.x, h.z)); if (o.state === 'open') l.push({ x: HEART.x, z: HEART.z }); return l; },
  focus(w) { const o = heart(w); if (!o.on) return null; const a = o.arms.find((q) => q.state === 'wind' || q.state === 'slam' || q.state === 'sweep') ?? o.arms.find((q) => q.state === 'lie'); return a ?? HEART; },
  bars(w) { const o = heart(w); if (!o.on) return []; const l = o.arms.filter((a) => a.state !== 'gone' && a.hp < a.most && a.hp > 0).map((a) => ({ x: a.x, y: FLOOR + (down(a) ? 2 : 6), z: a.z, k: a.hp / a.most })); if (o.state === 'open') l.push({ x: HEART.x, y: FLOOR + 3, z: HEART.z, k: o.left / WAX }); return l; },
};
/** Shown in the scene of the coming home; from then on Odila stays. */
export const comeHome = (w: World): void => { heart(w).seated = true; const s = SPOTS.find((q) => q.id === 'odila')!; w.place.solids.open(s.id, false); };
