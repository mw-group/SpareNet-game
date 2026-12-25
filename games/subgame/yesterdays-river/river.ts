// One night on the river, without any picture. The true water lies in `real`; whoever draws or plays reads only what riders
// and runners have brought: `news`, `guess(i)`, `front()`. The whole state is plain JSON, so a night can be left and taken back.
export interface Night { n: number; first: number; leg: number; work: number; side: number[]; need: number; gates?: number[]; bridge?: number; fog?: boolean; pair?: boolean; tide?: boolean }
export interface Gear { riders: number; horse: number; dove: number; bags: number }
export type Order = 'bags' | 'sluice';
export interface Trip { who: number; to: number[]; order: Order; from: number; turn: number; home: number; asked: number; blocked: boolean; told: boolean }
export interface News { i: number; kind: 'head' | 'duck' | 'dry' | 'late' | 'turned'; at: number; due: number; fast?: boolean; who?: number }
export interface Place { order: Order | null; from: number; done: number; end: '' | 'safe' | 'wet' | 'field' }
export interface State { t: number; real: number[]; plan: number[]; places: Place[]; trips: Trip[]; post: News[]; news: News[]; seen: number[]; wasted: number; sluices: number; over: boolean; sent: number; walked: number[]; line: number[] }

export const GATE = 1.5, SLUICE = 0.5, TELL = 0.2, BASE = 0.9, DUCK = 2;
export const BARE: Gear = { riders: 1, horse: 0, dove: 0, bags: 0 };
export function dice(seed: number): () => number { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

export class River {
  readonly night: Night; readonly gear: Gear; s: State;
  /** What happened since the picture last looked. */
  events: { kind: 'news' | 'lamp' | 'home' | 'told' | 'over' | 'gate' | 'bridge'; i: number; who?: number; news?: News }[] = [];
  constructor(night: Night, gear: Gear, seed: number, state: State | null = null, first = false) {
    this.night = night; this.gear = gear;
    if (state) { this.s = JSON.parse(JSON.stringify(state)) as State; return; }
    const r = dice(seed), plan = [night.first], real = [night.first * (0.92 + r() * 0.16)]; r();
    for (let i = 1; i < night.n; i++) { plan.push(plan[i - 1] + night.leg); real.push(real[i - 1] + night.leg * (first && i === 1 ? 0.77 : 0.75 + r() * 0.5)); }
    if (night.tide) for (const i of [night.n - 2, night.n - 1]) { plan[i] -= 0.5; real[i] -= 0.5; }
    this.s = { t: 0, real, plan, places: real.map(() => ({ order: null, from: 0, done: 0, end: '' })), trips: [], post: [], news: [], seen: real.map(() => 0), wasted: 0, sluices: 0, over: false, sent: 0, walked: [], line: [] };
    for (const i of night.side) if (i > 0) { const at = Math.max(0.05, real[i] - DUCK); this.s.post.push({ i, kind: 'duck', at, due: at + this.run(i), fast: real[i] - real[i - 1] < night.leg * (1) }); }
  }
  get home(): number { return (this.night.n - 1) / 2; }
  far(i: number): number { return Math.max(0.5, Math.abs(i - this.home)); }
  /** Hours a villager needs to run to the hut. */
  run(i: number): number { return this.far(i) * BASE; }
  /** Hours a rider needs for one way. Rider 0 knows his roads, rider 2 does not mind fog. */
  ride(who: number, i: number): number { const one = BASE - this.gear.horse * 0.09, fog = this.night.fog && who !== 2 ? 1.12 : 1; return this.far(i) * one * fog - (who === 0 && this.s.walked.includes(i) ? Math.min(0.1, this.far(i) * 0.1) : 0); }
  work(i: number, order: Order = 'bags'): number { return order === 'sluice' ? SLUICE : this.night.work * (1 - this.gear.bags * 0.1) * (this.night.side.includes(i) ? 1.1 : 1); }
  reach(who: number, i: number): boolean { return who !== 3 || Math.abs(i - this.home) <= 4; }
  free(who: number): boolean { return !this.s.trips.some((q) => q.who === who); }
  next(i: number): number { return i > this.home ? i + 1 : i - 1; }
  can(who: number, i: number, order: Order = 'bags'): boolean { const p = this.s.places[i]; return !!p && !this.s.over && who < this.gear.riders && this.free(who) && this.reach(who, i) && !this.asked(i) && !this.known(i) && (order === 'bags' || (!!this.night.gates?.includes(i) && this.s.sluices < 2)); }
  asked(i: number): boolean { return this.s.trips.some((q) => !q.told && q.to.includes(i)) || !!this.s.places[i].order; }
  /** Is it known at the hut how this village ended? */
  known(i: number): boolean { return this.s.news.some((n) => n.i === i && n.kind === 'head') || (this.s.places[i].end === 'safe' && !this.night.fog); }
  /** A bridge lies between the villages `bridge` and `bridge`+1. */
  private crosses(i: number): boolean { const b = this.night.bridge; return b !== undefined && i > b && this.home < b + 0.5; }
  get closing(): number { const b = this.night.bridge; return b === undefined ? 1e9 : this.guess(b) + this.night.leg / 2 - 1; }
  private get closes(): number { const b = this.night.bridge; return b === undefined ? 1e9 : this.s.real[b] + (this.s.real[b + 1] - this.s.real[b]) / 2 - 1; }
  send(who: number, i: number, order: Order = 'bags', pair = false): Trip | null {
    if (!this.can(who, i, order)) return null;
    const { s } = this, way = this.ride(who, i), to = [i], j = this.next(i); if (pair && this.night.pair && order === 'bags' && s.places[j] && !this.asked(j) && !this.known(j) && this.reach(who, j)) to.push(j);
    let turn = s.t + way + TELL, home: number, blocked = false; if (to.length > 1) turn += Math.abs(this.ride(who, j) - way) + TELL;
    home = turn + this.ride(who, to[to.length - 1]);
    if (this.crosses(i)) { const b = this.night.bridge!, half = (way * (b + 0.5 - this.home)) / this.far(i); if (s.t + half > this.closes) { blocked = true; turn = s.t + half; home = turn + half; } else if (turn + way - half > this.closes) home += 1.5; }
    const q: Trip = { who, to, order, from: s.t, turn, home, asked: s.t, blocked, told: false }; s.trips.push(q); s.sent++; if (order === 'sluice') s.sluices++; return q;
  }
  /** When the rider stands at stop number k of his way. */
  stop(q: Trip, k: number): number { return k ? q.turn - TELL : q.from + this.ride(q.who, q.to[0]); }
  /** When will the water be here, as far as the hut can know? */
  guess(i: number): number {
    const { s, night } = this; let from = -1, base = s.plan[0]; for (const n of s.news) if (n.kind === 'head' && n.i > from) { from = n.i; base = n.at; } if (from >= i) return s.news.find((n) => n.kind === 'head' && n.i === i)?.at ?? base;
    let g = from < 0 ? base : base + 0; for (let k = Math.max(1, from + 1); k <= i; k++) { const d = s.news.find((n) => n.kind === 'duck' && n.i === k); g += (s.plan[k] - s.plan[k - 1]) * (d ? (d.fast ? 0.875 : 1.125) : 1); if (from < k - 1 || true) { const p = s.places[k - 1]; if (k - 1 > from && p.order === 'sluice' && s.trips.every((q) => q.told || !q.to.includes(k - 1)) && p.done < g) g += GATE; } }
    if (this.gear.dove) g += (s.real[i] - g) * (1 - 0.8 ** this.gear.dove); for (const n of s.news) if (n.kind === 'dry' && n.i <= i) g = Math.max(g, n.at + 0.1);
    void night; return Math.max(g, s.t - this.run(i));
  }
  /** Where the hut believes the head of the water to be: 0 at the first village, 1.5 between the second and the third. */
  front(t = this.s.t): number { let a = -this.night.first / this.night.leg, ta = 0; for (let i = 0; i < this.night.n; i++) { const g = this.guess(i); if (g >= t) return a + (i - a) * Math.min(1, Math.max(0, (t - ta) / Math.max(0.01, g - ta))); a = i; ta = g; } return this.night.n - 0.4; }
  /** Only for the morning, when everything is shown. */
  truth(t: number): number { const { real } = this.s; let a = -this.night.first / this.night.leg, ta = 0; for (let i = 0; i < real.length; i++) { if (real[i] >= t) return a + ((i - a) * (t - ta)) / Math.max(0.01, real[i] - ta); a = i; ta = real[i]; } return Math.min(real.length - 0.4, a + (t - ta) / this.night.leg); }
  /** Is anything going on that a player waits for? */
  get idle(): boolean { return Array.from({ length: this.gear.riders }, (_, k) => k).every((k) => !this.free(k)); }
  step(dt: number): void {
    const { s } = this; if (s.over) return; s.t += dt; const { t } = s;
    for (const q of [...s.trips]) {
      if (!q.told && q.blocked && t >= q.turn) { q.told = true; s.wasted++; this.events.push({ kind: 'bridge', i: q.to[0], who: q.who }); s.post.push({ i: q.to[0], kind: 'turned', at: q.turn, due: q.home, who: q.who }); }
      if (!q.blocked) q.to.forEach((i, k) => { const at = this.stop(q, k) + TELL, p = s.places[i]; if (t < at || p.order || p.end) { if (t >= at && p.end === 'wet' && !s.post.some((n) => n.i === i && n.who === q.who) && !s.news.some((n) => n.i === i && n.who === q.who)) { s.post.push({ i, kind: 'late', at, due: q.home, who: q.who }); s.wasted++; } return; } p.order = q.order; p.from = at; p.done = at + this.work(i, q.order); if (!s.walked.includes(i)) s.walked.push(i); this.events.push({ kind: 'told', i, who: q.who }); s.post.push({ i, kind: 'dry', at, due: q.home, who: q.who }); });
      if (!q.told && !q.blocked && t >= q.turn) q.told = true;
      if (t >= q.home) { s.trips.splice(s.trips.indexOf(q), 1); this.events.push({ kind: 'home', i: q.to[0], who: q.who });
        // Rider 1 talks to everybody: he also brings what the neighbours say about the next stretch.
        if (q.who === 1) { const j = q.to[0] + 1; if (j < s.real.length && !s.news.some((n) => n.i === j) && !s.places[j].end) s.post.push({ i: j, kind: 'duck', at: q.turn, due: t, fast: s.real[j] - s.real[j - 1] < this.night.leg, who: 1 }); } }
    }
    s.places.forEach((p, i) => {
      if (p.end) return;
      if (p.order && t >= p.done && p.done <= s.real[i]) { if (p.order === 'sluice') { p.end = 'field'; for (let k = i + 1; k < s.real.length; k++) if (!s.places[k].end) s.real[k] += GATE; for (const n of s.post) if (n.kind === 'duck' && n.i > i && n.at > t) { n.at += GATE; n.due += GATE; } this.events.push({ kind: 'gate', i }); } else { p.end = 'safe'; if (!this.night.fog) this.events.push({ kind: 'lamp', i }); } }
      else if (t >= s.real[i]) p.end = 'wet';
      if (p.end === 'wet' && p.order) s.wasted++;
    });
    s.real.forEach((at, i) => { if (t >= at && !s.seen[i]) { s.seen[i] = 1; s.post.push({ i, kind: 'head', at, due: at + this.run(i) }); } });
    for (const n of [...s.post]) if (t >= n.due) { s.post.splice(s.post.indexOf(n), 1); if (n.kind === 'duck' && s.news.some((q) => q.i >= n.i && q.kind === 'head')) continue; s.news.push(n); this.events.push({ kind: 'news', i: n.i, who: n.who, news: n }); }
    while (s.line.length < Math.floor(t / 0.1)) s.line.push(Math.round(this.front() * 100) / 100);
    if (t > s.real[s.real.length - 1] + 0.6) { s.over = true; this.events.push({ kind: 'over', i: 0 }); }
  }
  get saved(): number { return this.s.places.filter((p) => p.end === 'safe').length; }
}

/** Who plays: how well he reckons, how far he misjudges (hours), whether he listens to the ducks and opens sluices. */
export interface Skill { off: number; listens: boolean; gates: boolean; slip: number }
/** The latest departures first in time; of too many the longest way is given up. Returns the next errand, or null to wait. */
export function advise(v: River, k: Skill, r: () => number): { who: number; i: number; pair: boolean; order: Order } | null {
  const { s, night } = v, riders = Array.from({ length: v.gear.riders }, (_, q) => q).filter((q) => v.free(q)); if (!riders.length) return null;
  const err = (i: number): number => (Math.sin(i * 12.9 + s.sent * 7.7 + s.real.length) * 43758.5 % 1) * k.off, list: { i: number; last: number; way: number }[] = [];
  for (let i = 0; i < night.n; i++) if (!v.asked(i) && !v.known(i) && !s.places[i].end) { const way = v.ride(1, i), g = v.guess(i) + err(i) - (k.listens ? 0.1 : 0); list.push({ i, way, last: g - v.work(i) - TELL - way }); }
  if (r() < k.slip) { const q = list[Math.floor(r() * list.length)]; return q && v.can(riders[0], q.i) ? { who: riders[0], i: q.i, pair: false, order: 'bags' } : null; }
  /** How many of `l` can be reached in time, when rider `busy` first loses `lost` hours. */
  const plan = (l: typeof list, busy = -1, lost = 0): typeof list => {
    const fits = (z: typeof list): boolean => { const t = Array.from({ length: v.gear.riders }, (_, q) => (v.free(q) ? s.t : s.trips.find((y) => y.who === q)!.home) + (q === busy ? lost : 0)); for (const q of z) { let b = -1; for (let w = 0; w < t.length; w++) if (v.reach(w, q.i) && (b < 0 || t[w] < t[b])) b = w; if (b < 0 || t[b] > q.last) return false; t[b] += q.way * 2 + TELL; } return true; };
    let take: typeof list = []; for (const q of l.filter((z) => z.last > s.t).sort((x, y) => x.last - y.last)) { take.push(q); if (!fits(take)) { const long = take.reduce((x, y) => (y.way > x.way ? y : x)); take = take.filter((z) => z !== long); } } return take;
  }, take = plan(list);
  if (k.gates && s.sluices < 2) for (const g of night.gates ?? []) { const q = list.find((z) => z.i === g); if (q && v.can(riders[0], g, 'sluice') && v.guess(g) > s.t + q.way + TELL + SLUICE + 0.25 && plan(list.filter((z) => z !== q).map((z) => (z.i > g ? { ...z, last: z.last + GATE } : z)), riders[0], q.way * 2 + TELL).length > take.length) return { who: riders[0], i: g, pair: false, order: 'sluice' }; }
  for (const q of take) { const who = riders.filter((w) => v.can(w, q.i)).sort((a, b) => (a === 3 ? -1 : b === 3 ? 1 : v.ride(a, q.i) - v.ride(b, q.i)))[0]; if (who === undefined) continue; const j = v.next(q.i), z = list.find((y) => y.i === j); return { who, i: q.i, order: 'bags', pair: !!night.pair && !!z && z.last > s.t + TELL + 0.1 }; }
  return null;
}
