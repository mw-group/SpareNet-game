// The rules of the procession, without any drawing: the fourteen signs, the twelve streets, who does it wrong, and how the player is judged.
// All times are the player's own: at time t a person j places ahead does what is due at t + j * STEP.

export const STEP = 0.55;
export type Act = 'none' | 'bow' | 'lift' | 'turn';
export type Sign = 'gate' | 'bell' | 'bells' | 'bridge' | 'sneeze' | 'dog' | 'moon' | 'name' | 'petal' | 'other' | 'shadow' | 'child' | 'drum' | 'yard' | 'ask' | 'roll';
export interface Rule { act: Act; stop: boolean; long: [number, number]; place: boolean }
/** What to do at each sign. `place`: the sign stands in the street and the people walk past it. */
export const RULES: Record<Sign, Rule> = {
  gate: { act: 'bow', stop: false, long: [1.1, 2], place: true }, bell: { act: 'none', stop: true, long: [1.5, 2.6], place: false },
  bells: { act: 'lift', stop: false, long: [0.8, 1.9], place: false }, bridge: { act: 'lift', stop: false, long: [1.7, 2.4], place: true },
  sneeze: { act: 'bow', stop: true, long: [1, 1.4], place: false }, dog: { act: 'turn', stop: false, long: [1.5, 3], place: true },
  moon: { act: 'none', stop: true, long: [1.4, 2.1], place: true }, name: { act: 'none', stop: false, long: [1.5, 1.8], place: true },
  petal: { act: 'lift', stop: false, long: [0.9, 1.4], place: true }, other: { act: 'turn', stop: false, long: [2.2, 3], place: false },
  shadow: { act: 'bow', stop: false, long: [1.5, 2.5], place: true }, child: { act: 'lift', stop: true, long: [1.3, 1.9], place: true },
  drum: { act: 'none', stop: true, long: [1.6, 2.8], place: false }, yard: { act: 'bow', stop: false, long: [2, 2.8], place: true },
  ask: { act: 'none', stop: true, long: [1, 1], place: false }, roll: { act: 'none', stop: true, long: [1, 1], place: false },
};
export const SIGNS = Object.keys(RULES).slice(0, 14) as Sign[];
/** Signs whose lamp has to go as high as the one ahead. */
export const HIGH: Sign[] = ['bells', 'petal', 'child', 'gate', 'yard', 'shadow'];

export type Change = Partial<Record<Sign, { act: Act; stop: boolean }>>;
export interface Street { pre: string; bag: string; tail: string; wrong: number; change?: Change; mirror?: boolean; fog?: boolean; lead?: boolean; things?: boolean; rules: Sign[]; fresh: Sign[] }
const CODE: Record<string, Sign> = { G: 'gate', B: 'bell', W: 'bells', R: 'bridge', S: 'sneeze', D: 'dog', M: 'moon', N: 'name', P: 'petal', O: 'other', H: 'shadow', C: 'child', U: 'drum', Y: 'yard', Q: 'ask', F: 'roll' };
const st = (pre: string, bag: string, tail: string, wrong: number, fresh: string, more: Partial<Street> = {}): Street => { const all = [...new Set([...(pre + bag + tail).replace(/[^A-Z]/g, '')].map((c) => CODE[c]))].filter((r) => r !== 'ask' && r !== 'roll'); return { pre, bag, tail, wrong, rules: all, fresh: [...fresh].map((c) => CODE[c]), ...more }; };
/** `pre` comes in this order, `bag` is shuffled (letter and number), `tail` ends the street. A + ties two signs together. */
export const STREETS: Street[] = [
  st('GGBB', 'G13 B12', 'G', 0, 'GB'), st('WWW', 'G4 B6 W4', 'B', 0, 'W'), st('', 'G8 B8 W7', 'W', 1, ''), st('RRRSSS', 'G4 B4 W3 R3 S3', 'R+G', 1, 'RS'),
  st('DDD+BD', 'D4 G5 B4 W4 S3', 'D', 2, 'D'), st('GGMMMNNN', 'G5 M3 N3 B3 D2 W1', 'G', 2, 'MN', { change: { gate: { act: 'lift', stop: false } }, things: true }),
  st('PPPB+GB+PM+PB+WS+G', 'P3 G3 N2 M2 W2', 'P', 2, 'P', { things: true }), st('OO', 'O2 G3 W2 R2 P2', 'F', 2, 'O', { things: true }),
  st('HHGWGWGWGW', 'H4 B4 M3 D3', 'HWG', 2, 'H', { mirror: true, things: true }), st('CCGQSHNGQ', 'C3 H2 S2 G2 N2 B3 O2', 'Q', 3, 'C', { things: true }),
  st('UU', 'U3 S3 N3 D3 G3 W4 C3 O1', 'U', 3, 'U', { fog: true, things: true }), st('Y', 'Y3 G3 W4 B4 D3 S3 H3 C3', 'G', 3, 'Y', { lead: true }),
];

export type Fault = 'miss' | 'swap' | 'early' | 'short';
export interface Cue { i: number; sign: Sign; act: Act; stop: boolean; place: boolean; t0: number; t1: number; high: number; tied: boolean; /** What the wrong-doers do, by number. */ wrong: (Fault | null)[]; fresh: boolean }
export interface Plan { street: number; cues: Cue[]; end: number; def: Street; lead: number }

export interface Dice { next(): number }
export const dice = (seed: number): Dice => { let a = seed >>> 0 || 1; return { next: () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; } }; };

/** The order of the signs, never the same three times in a row out of the bag. */
export function order(def: Street, d: Dice): { sign: Sign; tied: boolean }[] {
  const read = (s: string): { sign: Sign; tied: boolean }[] => { const out: { sign: Sign; tied: boolean }[] = []; for (let i = 0; i < s.length; i++) if (s[i] !== '+') out.push({ sign: CODE[s[i]], tied: s[i - 1] === '+' }); return out; };
  const bag = def.bag.split(' ').filter(Boolean).flatMap((w) => Array.from({ length: Number(w.slice(1)) }, () => CODE[w[0]])), out = read(def.pre);
  for (let i = bag.length - 1; i > 0; i--) { const j = Math.floor(d.next() * (i + 1)); [bag[i], bag[j]] = [bag[j], bag[i]]; }
  while (bag.length) { const n = out.length, same = n > 1 && out[n - 1].sign === out[n - 2].sign ? out[n - 1].sign : null; let k = bag.findIndex((s) => s !== same); if (k < 0) k = 0; out.push({ sign: bag.splice(k, 1)[0], tied: false }); }
  const all = out.concat(read(def.tail));
  // On the return over the ferry the first half comes backwards.
  if (def.tail === 'F') { const back = all.slice(0, -1).reverse().map((q) => ({ ...q })); all.push(...back); }
  return all;
}
const swapped = (a: Act): Act => a === 'bow' ? 'lift' : a === 'lift' ? 'bow' : a === 'turn' ? 'bow' : 'bow';
/** One walk down a street. `quick`: 1 as written, smaller = less time between the signs. */
export function makePlan(street: number, def: Street, seed: number, quick = 1): Plan {
  const d = dice(seed), list = order(def, d), cues: Cue[] = [], seen: Partial<Record<Sign, number>> = {}; let t = def.lead ? 5 : 8.2;
  // Halfway one wrong-doer of the third street is asked to sit down; before that they err twice in a row.
  list.forEach((q, i) => {
    const r = RULES[q.sign], c = def.change?.[q.sign], part = i / list.length, n = (seen[q.sign] = (seen[q.sign] ?? 0) + 1), fresh = def.fresh.includes(q.sign) && n <= 2;
    let long = r.long[0] + (r.long[1] - r.long[0]) * (q.sign === 'dog' ? Math.min(1, n / 4) : d.next()); if (q.sign === 'ask') long = 9.4; if (q.sign === 'roll') long = 11;
    const act = c ? c.act : r.act, stop = c ? c.stop : r.stop;
    if (i) t += q.tied ? 0.75 : (part < 0.4 ? 2.7 : part < 0.75 ? 2.3 : 1.7) * quick;
    if (cues.length && RULES[cues[i - 1].sign].place && r.place && !q.tied) t += 0.3;
    const wrong: (Fault | null)[] = Array.from({ length: 3 }, (_, k) => { if (k >= def.wrong || fresh || q.sign === 'ask' || q.sign === 'roll') return null; if (street === 2) return part < 0.42 || part > 0.56 ? null : 'miss'; if (d.next() > (k === 0 ? 0.55 : 0.32)) return null; const v = d.next(); return v < 0.4 ? 'miss' : v < 0.75 ? 'swap' : v < 0.88 ? 'early' : 'short'; });
    cues.push({ i, sign: q.sign, act, stop, place: r.place, t0: t, t1: t + long, high: act === 'lift' ? Math.min(1, long / RISE) : 0, tied: q.tied, wrong, fresh }); t += long;
  });
  return { street, cues, end: t + 3.2, def, lead: def.lead ? 0 : 1 };
}
/** Seconds of holding until the lamp is as high as it goes. */
export const RISE = 2.1;
export interface Pose { walk: boolean; act: Act; high: number }
export const swapAct = swapped;
/** What is right at time t. */
export function rightAt(p: Plan, t: number): Pose { const c = p.cues.find((q) => t >= q.t0 && t < q.t1); return c ? { walk: !c.stop, act: c.act, high: c.act === 'lift' ? Math.min(1, (t - c.t0) / RISE) : 0 } : { walk: true, act: 'none', high: 0 }; }
/** What a wrong-doer (number k, -1 = one who knows) does; late: seconds behind everybody; mirror: bow and lift changed over. */
export function poseAt(p: Plan, t: number, k = -1, late = 0, mirror = false): Pose {
  t -= late; let pose: Pose = { walk: true, act: 'none', high: 0 };
  for (const c of p.cues) {
    if (t < c.t0 - 1) break; if (t > c.t1 + 1) continue; const f = k >= 0 ? c.wrong[k] : null, a = f === 'early' ? c.t0 - 0.8 : c.t0, b = f === 'short' ? c.t0 + (c.t1 - c.t0) * 0.4 : f === 'early' ? c.t1 - 0.6 : c.t1;
    if (t < a || t >= b) continue; if (f === 'miss') { if (c.act === 'none' && !c.stop) pose = { walk: false, act: 'none', high: 0 }; continue; }
    const act = f === 'swap' ? swapped(c.act) : c.act; pose = { walk: !c.stop, act, high: act === 'lift' ? Math.min(1, (t - a) / RISE) : 0 };
  }
  if (mirror && (pose.act === 'bow' || pose.act === 'lift')) pose = { walk: pose.walk, act: pose.act === 'bow' ? 'lift' : 'bow', high: pose.act === 'bow' ? 0.8 : 0 };
  return pose;
}
/** Seconds of walking until t: stops do not count. Things in the street stand at a value of this. */
export function walked(p: Plan, t: number): number { let s = t; for (const c of p.cues) { if (c.t0 >= t) break; if (c.stop) s -= Math.min(t, c.t1) - c.t0; } return s; }

// ───────── Judging ─────────

export type Why = 'ok' | 'miss' | 'other' | 'early' | 'late' | 'release' | 'high' | 'walked' | 'stood' | 'nothing' | 'stray';
export interface Mark { cue: number; bad: 0 | 0.5 | 1; why: Why }
interface Press { act: Act; from: number; to: number; peak: number; used: boolean }
/** Things from the shop: wider = tolerance of the beginning, need = right ones in a row that turn a face back, faces = how many turned faces are borne, mask = first errors nobody sees. */
export interface Gear { wide: number; need: number; faces: number; mask: number; shift?: number }
export const gearOf = (own: { lamp: number; clogs: number; mask: number; warm: number }): Gear => ({ wide: [0.45, 0.52, 0.6][own.warm], need: [7, 5, 3][own.clogs], faces: 3 + own.lamp, mask: own.mask });

export class Walk {
  t = 0; faces = 0; half = 0; row = 0; right = 0; wrong = 0; masked = 0; over = false; done = false; clean = true;
  marks: Mark[] = []; private presses: Press[] = []; private holds: { from: number; to: number }[] = []; private next = 0; private act: Act = 'none'; private walking = true; high = 0;
  plan: Plan; gear: Gear;
  constructor(plan: Plan, gear: Gear) { this.plan = plan; this.gear = gear; }
  /** One frame. Returns what was judged in it. */
  step(dt: number, walk: boolean, act: Act): Mark[] {
    this.t += dt; const t = this.t - (this.gear.shift ?? 0), out: Mark[] = [];
    if (act !== this.act) { const p = this.presses[this.presses.length - 1]; if (p && this.act !== 'none') p.to = t; if (act !== 'none') this.presses.push({ act, from: t, to: Infinity, peak: 0, used: false }); this.act = act; }
    if (act === 'lift') { this.high = Math.min(1, this.high + dt / RISE); const p = this.presses[this.presses.length - 1]; p.peak = Math.max(p.peak, this.high); } else this.high = Math.max(0, this.high - dt * 3);
    if (walk !== this.walking) { if (walk) { const h = this.holds[this.holds.length - 1]; if (h) h.to = t; } else this.holds.push({ from: t, to: Infinity }); this.walking = walk; }
    while (this.next < this.plan.cues.length && t > this.plan.cues[this.next].t1 + 0.58) { const c = this.plan.cues[this.next++]; if (c.sign === 'ask' || c.sign === 'roll') { for (const p of this.presses) if (p.from < c.t1) p.used = true; continue; } out.push(this.judge(c, t)); }
    // A press that belongs to no sign at all.
    for (const p of this.presses) if (!p.used && p.to < t - 1.6) { p.used = true; if (!this.plan.cues.some((c) => p.from < c.t1 + 0.9 && p.to > c.t0 - 1.5)) out.push({ cue: -1, bad: 0.5, why: 'stray' }); }
    for (const m of out) this.count(m); if (t > this.plan.end) this.done = true; return out;
  }
  private judge(c: Cue, now: number): Mark {
    const wide = this.gear.wide, near = this.presses.filter((p) => !p.used && p.from < c.t1 + 0.3 && p.to > c.t0 - 1.1), mark = (bad: 0 | 0.5 | 1, why: Why): Mark => ({ cue: c.i, bad, why });
    const still = (a: number, b: number): number => this.holds.reduce((s, h) => s + Math.max(0, Math.min(b, h.to, now) - Math.max(a, h.from)), 0);
    if (c.act === 'none') {
      const p = near.find((q) => q.from > c.t0 - 0.6 || q.to > c.t0 + 0.6); if (p) { p.used = true; return mark(c.stop ? 0.5 : 1, c.stop ? 'other' : 'nothing'); }
      if (!c.stop) return still(c.t0 + 0.1, c.t1) > 0.45 ? mark(1, 'nothing') : mark(0, 'ok');
      return this.stop(c, still, mark);
    }
    const all = near.filter((q) => q.act === c.act).sort((a, b) => Math.abs(a.from - c.t0) - Math.abs(b.from - c.t0)), p = all[0]; const others = near.filter((q) => q !== p);
    if (!p) { others.forEach((q) => { q.used = true; }); return mark(1, others.length ? 'other' : 'miss'); }
    p.used = true; others.filter((q) => q.from > c.t0 - 0.9 && q.to < c.t1 + 0.6).forEach((q) => { q.used = true; });
    if (p.from < c.t0 - wide) return mark(1, 'early'); if (p.from > c.t0 + wide) return p.from > c.t0 + wide + 0.45 ? mark(1, 'miss') : mark(0.5, 'late');
    if (Math.abs(Math.min(p.to, now) - c.t1) > 0.5 + (wide - 0.45)) return mark(0.5, 'release');
    if (c.act === 'lift' && HIGH.includes(c.sign) && Math.abs(p.peak - c.high) > 0.24) return mark(0.5, 'high');
    if (c.stop) { const m = this.stop(c, still, mark); if (m.bad) return mark(0.5, m.why); }
    return mark(0, 'ok');
  }
  private stop(c: Cue, still: (a: number, b: number) => number, mark: (bad: 0 | 0.5 | 1, why: Why) => Mark): Mark {
    const wide = this.gear.wide, a = c.t0 + wide, b = c.t1 - 0.5; const need = Math.max(0.15, b - a), had = still(a, Math.max(b, a + 0.15)); if (had < need * 0.35) return mark(1, 'walked'); if (had < need - 0.12) return mark(0.5, 'late');
    return still(c.t1, c.t1 + 0.58) > 0.55 ? mark(0.5, 'stood') : mark(0, 'ok');
  }
  /** Counts a mark; also used for the questions. */
  count(m: Mark): void {
    if (!m.bad) { this.right++; if (++this.row >= this.gear.need && this.faces > 0) { this.faces--; this.row = 0; } return; }
    this.row = 0; this.wrong++; if (this.plan.street === 0 && this.wrong === 1) return; if (this.masked < this.gear.mask) { this.masked++; return; }
    this.half += m.bad; if (this.half >= 1) { this.half -= 1; this.faces++; this.clean = false; } if (this.faces >= this.gear.faces) this.over = true;
  }
}
/** Grains of rice for a street: more in front, more for later streets; for a part of the way only that part. */
export const rice = (street: number, place: number, part: number, cues: number): number => part >= 1 ? (12 - place) * 2 + Math.round(cues / 2) + 20 + 6 * street : Math.floor(((12 - place) * 2 + cues / 2) * part);

// ───────── The shop ─────────

export type Ware = 'notes' | 'lamp' | 'clogs' | 'mask' | 'warm';
export const WARES: { id: Ware; price: number[]; from: number }[] = [{ id: 'notes', price: [30, 70, 130, 200], from: 0 }, { id: 'lamp', price: [40, 90, 160], from: 1 }, { id: 'clogs', price: [50, 110], from: 2 }, { id: 'mask', price: [60, 140], from: 3 }, { id: 'warm', price: [80, 170], from: 5 }];

// ───────── Nights without a name ─────────

export type Guide = 'elder' | 'kids' | 'umbrella' | 'drum' | 'jar' | 'shoes';
export const GUIDES: Guide[] = ['umbrella', 'drum', 'kids', 'jar', 'shoes', 'elder'];
export interface Invitation { id: number; rules: Sign[]; odd: Sign; guide: Guide; seed: number }
/** The thirty invitations: six rules each, one of them does something else tonight. */
export function invitation(id: number): Invitation { const d = dice(7001 + id * 97), pool = [...SIGNS]; for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(d.next() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; } const rules = pool.slice(0, 6); return { id, rules, odd: rules[id % 6], guide: GUIDES[id % 6], seed: 500 + id * 31 }; }
const ACTS: { act: Act; stop: boolean }[] = [{ act: 'bow', stop: false }, { act: 'lift', stop: false }, { act: 'turn', stop: false }, { act: 'none', stop: true }, { act: 'bow', stop: true }, { act: 'lift', stop: true }];
/** Street n (from 0) of a night. The changed rule is the same all night; from the third street on a second one changes with every street. */
export function nightStreet(v: Invitation, n: number): Street {
  const d = dice(v.seed + n * 13), change: Change = {}, alter = (s: Sign, k: number): void => { const r = RULES[s], list = ACTS.filter((a) => a.act !== r.act || a.stop !== r.stop); change[s] = list[k % list.length]; };
  alter(v.odd, v.id); if (n >= 2) { const o = v.rules.filter((r) => r !== v.odd); alter(o[Math.floor(d.next() * o.length)], n + v.id); }
  const code = (s: Sign): string => Object.keys(CODE).find((k) => CODE[k] === s)!;
  return { pre: code(v.odd).repeat(2), bag: v.rules.map((r) => code(r) + (n < 2 ? 2 : 3)).join(' '), tail: '', wrong: Math.min(3, (v.guide === 'shoes' ? 2 : 1) + Math.floor(n / 3)), rules: v.rules, fresh: [v.odd], change, fog: n >= 5, things: true };
}
export const nightQuick = (v: Invitation, n: number): number => Math.max(0.55, (v.guide === 'kids' ? 0.88 : 1) - n * 0.05);
