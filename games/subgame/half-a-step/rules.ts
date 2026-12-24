// Two people, two bamboo swords. A sword reaches four half steps; everything else follows from that.
// Positions are counted in half steps, times in seconds. Runs at any small dt; check.mjs fights every opponent with it.

export type Move = 'in' | 'out' | 'hit' | 'fake' | 'hop' | 'long';
export type State = 'idle' | 'step' | 'hop' | 'lift' | 'fall' | 'miss' | 'fake' | 'cross' | 'stumble' | 'hit' | 'won';
export const LIFT = 0.36, FALL = 0.12, STEP = 0.16, MISS = 0.55, COUNTER = 0.26, REST = 0.45, QUIET = 18;
/** What the eight learned steps change. */
export const SKILLS = [['breath', 40], ['feet', 60], ['quick', 80], ['answer', 110], ['stand', 140], ['bind', 170], ['hop', 210], ['long', 250]] as const;
export type Skill = (typeof SKILLS)[number][0];
export interface Body { reach: number; breath: number; step: number; miss: number; counter: number; bind: number; calm: boolean; hop: boolean; long: boolean; stride: number }
export const body = (skills: readonly string[] = [], more: Partial<Body> = {}): Body => {
  const h = (s: Skill): boolean => skills.includes(s);
  return { reach: 4, breath: h('breath') ? 4 : 3, step: h('feet') ? 0.14 : STEP, miss: h('quick') ? 0.48 : MISS, counter: h('answer') ? 0.2 : COUNTER, bind: h('bind') ? 0.5 : 0.4, calm: h('stand'), hop: h('hop'), long: h('long'), stride: 1, ...more };
};

export class Fighter {
  x = 0; from = 0; to = 0; state: State = 'idle'; t = 0; span = 0; breath: number; rest = 0; still = 0; dodged = -9; fast = false; stretch = false; longUsed = false; want: Move | null = null; wantT = 0; hold = true; act = 0;
  /** How long ago the press really happened (a screen tells it late): the movement starts that much further on. */
  early = 0;
  constructor(readonly b: Body, readonly dir: 1 | -1) { this.breath = b.breath; }
  /** Where the feet count: a step counts from three quarters of the way. */
  get at(): number { return this.state === 'step' ? (this.t / this.span >= 0.75 ? this.to : this.from) : this.x; }
  get reach(): number { return this.b.reach + (this.stretch ? 1 : 0); }
}
export interface Note { kind: 'step' | 'lift' | 'hit' | 'air' | 'cross' | 'part' | 'slip' | 'call' | 'gasp' | 'fake' | 'hop' | 'point' | 'both'; who: number }
/** How a point ended: who got it, why, and how far inside the sword was. */
export interface Point { who: 0 | 1; why: 'hit' | 'edge'; gap: number }
export interface Step { t: number; m: Move }

/** One point. The first fighter stands at the left and looks to the right. */
export class Duel {
  t = 0; quiet = 0; f: [Fighter, Fighter]; notes: Note[] = []; end: Point | null = null; crossT = 0; log: Step[] = [];
  private pend: { who: 0 | 1; t: number } | null = null;
  constructor(a: Body, b: Body, readonly wide = 24, gap = 9) { this.f = [new Fighter(a, 1), new Fighter(b, -1)]; this.place(gap); }
  place(gap: number): void { const [a, b] = this.f; a.x = (this.wide - gap) / 2; b.x = a.x + gap; for (const m of this.f) { m.state = 'idle'; m.want = null; m.t = 0; m.from = m.to = m.x; } }
  get d(): number { return this.f[1].at - this.f[0].at; }
  /** A wish: carried out now, or as soon as the last movement is over. */
  press(i: 0 | 1, m: Move): void { const f = this.f[i]; f.want = m; f.wantT = m === 'hit' || m === 'long' ? 0.2 : 0.12; }
  private note(kind: Note['kind'], who: number): void { this.notes.push({ kind: kind, who: who }); }
  private start(i: number, m: Move): void {
    const f = this.f[i], n = this.f[1 - i], go = (s: State, span: number): void => { f.state = s; f.t = f.early; f.early = 0; f.span = span; f.rest = 0; f.still = 0; };
    if (m === 'hop' && !f.b.hop) m = 'in';
    if (m === 'in' || m === 'out') {
      if (f.breath <= 0) { this.note('gasp', i); return; }
      f.breath--; f.act = m === 'in' ? 1 : -1; f.from = f.x; f.to = f.x + f.dir * f.act * f.b.stride; if (m === 'in' && (n.at - f.to) * f.dir < 1.5) f.to = f.from; go('step', f.b.step); this.note('step', i);
    } else if (m === 'hop') { go('hop', 0.18); this.note('hop', i); }
    else if (m === 'fake') { go('fake', 0.2); this.note('fake', i); }
    else { const total = this.t - f.dodged < 0.5 ? f.b.counter : LIFT + FALL; f.stretch = m === 'long' && f.b.long && !f.longUsed; if (f.stretch) f.longUsed = true; f.fast = total < LIFT; go('lift', total - FALL); this.quiet = 0; this.note('lift', i); }
    if (i === 0) this.log.push({ t: this.t, m: m });
  }
  step(dt: number): void {
    this.notes = []; if (this.end) return; this.t += dt; this.quiet += dt; const [a, b] = this.f;
    for (const i of [0, 1] as const) {
      const f = this.f[i], n = this.f[1 - i]; f.t += dt; if (f.want && (f.wantT -= dt) < 0) f.want = null;
      if (f.state === 'idle') { f.rest += dt; f.still += dt; if (f.breath < f.b.breath && f.rest >= (f.b.calm && f.still > 0.5 ? REST / 2 : REST)) { f.breath++; f.rest = 0; } }
      else if (f.state === 'step') { f.x = f.from + (f.to - f.from) * Math.min(1, f.t / f.span); if (f.t >= f.span) { f.x = f.to; f.state = 'idle'; f.t = 0; if (f.x < 0 || f.x > this.wide) { this.finish((1 - i) as 0 | 1, 'edge', 0); return; } } }
      else if (f.state === 'lift') { if (f.t >= f.span) { f.state = 'fall'; f.t -= f.span; f.span = FALL; } }
      else if (f.state === 'fall') {
        if (f.t >= f.span && !(this.pend && this.pend.who === i)) {
          const gap = (n.at - f.x) * f.dir - f.reach;
          if (gap <= 0.01) { if (this.pend) { this.pend = null; this.part(); this.note('both', -1); } else this.pend = { who: i, t: 0 }; }
          else { f.state = 'miss'; f.t = 0; f.span = f.b.miss + (f.stretch ? 0.2 : 0); f.act = gap; this.note('air', i); if (gap < 1.6 && n.state !== 'miss') n.dodged = this.t; }
        }
      } else if (f.state !== 'cross' && f.t >= f.span) { f.state = 'idle'; f.t = 0; f.stretch = false; }
      if (f.state === 'idle' && f.want && !this.pend) { const m = f.want; f.want = null; this.start(i, m); }
    }
    if (this.pend && (this.pend.t += dt) > 0.05) { const i = this.pend.who; this.finish(i, 'hit', this.f[i].reach - Math.abs(this.f[1 - i].at - this.f[i].x)); return; }
    // The swords meet in the air: too far to hit, both on the way down.
    if (a.state === 'fall' && b.state === 'fall' && !this.pend && this.d > Math.max(a.reach, b.reach) && this.d <= 6.01) { for (const f of this.f) { f.state = 'cross'; f.t = 0; f.hold = true; } this.crossT = 0; this.note('cross', -1); }
    if (a.state === 'cross' && b.state === 'cross') {
      this.crossT += dt; this.quiet = 0; const la = !a.hold, lb = !b.hold;
      if (this.crossT >= 1 || (this.crossT > 0.3 && la && lb)) { this.part(); this.note('part', -1); }
      else if (this.crossT > 0.3 && (la || lb)) {
        // Whoever still presses falls forward into the other one's reach.
        const w = la ? 0 : 1, go = this.f[w], push = this.f[1 - w]; push.state = 'stumble'; push.t = 0; push.span = go.b.bind; push.x = push.from = push.to = go.x + go.dir * Math.min(4, this.d); go.state = 'idle'; go.dodged = this.t; go.want = null; this.note('slip', 1 - w);
      }
    }
    if (this.quiet > QUIET) { this.quiet = 0; this.place(6); this.note('call', -1); }
  }
  private part(): void { for (const f of this.f) { f.x = Math.max(0.5, Math.min(this.wide - 0.5, f.x - f.dir)); f.from = f.to = f.x; f.state = 'idle'; f.t = 0; f.want = null; f.stretch = false; } }
  private finish(who: 0 | 1, why: 'hit' | 'edge', gap: number): void { if (this.end) return; this.end = { who: who, why: why, gap: gap }; this.f[who].state = why === 'hit' ? 'won' : 'idle'; this.f[1 - who].state = 'hit'; this.note('point', who); }
}

// ───────── thirty people ─────────
export interface Foe { id: number; rank: number; see: number; react: number; fakes: number; habit: number; keep: number; urge: number; greet: number; reach: number; miss: number; wide: number; stride: number }
const F = (id: number, rank: number, see: number, react: number, fakes: number, habit: number, keep: number, urge: number, more: Partial<Foe> = {}): Foe => ({ id: id, rank: rank, see: see / 100, react: react / 100, fakes: fakes, habit: habit / 100, keep: keep, urge: urge, greet: id === 1 || id === 3 || id === 6 ? 0 : 0.22 + id * 0.011, reach: 4, miss: MISS, wide: id > 24 ? 20 : 24, stride: 1, ...more });
export const FOES: Foe[] = [
  F(1, 775, 5, 45, 0, 95, 1, 0.7, { miss: 0.8 }), F(2, 770, 10, 44, 0, 95, 1, 0.6), F(3, 795, 10, 43, 0, 90, 0, 0.7), F(4, 810, 10, 42, 0, 90, 1, 0.8), F(5, 855, 5, 41, 0, 85, 1, 0.4, { reach: 5, miss: 0.8 }), F(6, 860, 30, 42, 0, 85, 2, 0.4),
  F(7, 805, 20, 41, 1, 85, 1, 0.9), F(8, 820, 20, 40, 3, 80, 1, 1.5), F(9, 840, 30, 39, 4, 80, 1, 1.4), F(10, 860, 5, 37, 1, 75, 1, 0.4, { reach: 5, miss: 0.8 }), F(11, 870, 30, 38, 1, 75, 1, 1.2), F(12, 895, 35, 37, 1, 75, 1, 1.3),
  F(13, 865, 40, 36, 0, 70, 2, 0.6), F(14, 905, 5, 35, 0, 70, 0, 1.5), F(15, 895, 25, 34, 1, 65, 1, 0.6), F(16, 895, 45, 34, 1, 65, 1, 0.9), F(17, 905, 45, 33, 3, 65, 1, 1.6), F(18, 930, 45, 33, 2, 65, 1, 0.4, { stride: 1.5 }),
  F(19, 890, 50, 32, 0, 60, 1, 0.9), F(20, 905, 55, 30, 3, 55, 1, 1), F(21, 920, 50, 31, 2, 60, 0, 1.4), F(22, 910, 65, 30, 2, 55, 2, 0.7), F(23, 920, 60, 29, 3, 55, 1, 1), F(24, 935, 65, 29, 2, 50, 1, 0.8),
  F(25, 920, 65, 27, 2, 50, 1, 0.6), F(26, 950, 65, 28, 2, 50, 1, 0.9), F(27, 965, 70, 27, 2, 50, 1, 0.8), F(28, 975, 70, 26, 2, 45, 1, 0.9), F(29, 990, 75, 25, 3, 45, 1, 1), F(30, 1015, 80, 24, 0, 40, 2, 0.5),
];
export const foeBody = (o: Foe): Body => body([], { reach: o.reach, miss: o.miss, stride: o.stride });
type Plan = (Move | number)[];
/** Somebody's head: six numbers and one habit. It never looks at the keys, only at what everybody can see. */
export class Brain {
  plan: Plan = []; wait: number; count = 0; asleep = false; mask: number;
  private dodge = -1; private back = -1; private seen: State = 'idle'; private fakes: number; private beat = 0; private last = ''; private asked = false; private calm = 0; private n = 0; private tired = 0; private met = false; private entered = 9; private mine = 9;
  constructor(readonly o: Foe, readonly rnd: () => number, readonly lost = 0, readonly won = 0, memory: Step[] = [], public rush = 0) {
    this.fakes = o.fakes; this.wait = 0.45 + rnd() * 0.5; this.mask = lost % 3;
    // The mirror does what the other did in the point before; where that one only stood, he comes nearer.
    if (o.id === 28 && memory.length) { this.plan = ['in', 0.4]; let at = 0; for (const q of memory.slice(0, 24)) { const gap = q.t - at; at = q.t; if (gap > 2) this.plan.push(0.7, 'in', 0.5); else if (gap > 0.2) this.plan.push(gap - 0.1); this.plan.push(q.m === 'long' ? 'hit' : q.m); } }
    if (o.id === 30) this.plan = lost === 0 ? [2.5] : lost === 1 ? ['in', 0.2, 'in', 1.2] : [];
  }
  get urge(): number { return this.o.urge * (this.o.id === 21 ? 1 + 0.35 * this.won : 1) * (this.o.id === 22 ? 0.72 ** this.lost : 1); }
  think(v: Duel, dt: number, i: 0 | 1 = 1): void {
    const m = v.f[i], n = v.f[1 - i], { o, rnd } = this, id = o.id, d = Math.abs(n.x - m.x), R = m.b.reach, room = m.dir < 0 ? v.wide - m.x : m.x;
    this.beat += dt; this.entered += dt; this.mine = m.state === 'step' && m.act > 0 ? 0 : this.mine + dt; this.calm = n.state === 'idle' || n.state === 'miss' ? this.calm + dt : 0;
    if (m.state === 'cross') { if (!this.tired) this.tired = 0.35 + rnd() * 0.9; m.hold = id === 16 ? true : id === 17 ? v.crossT < 0.35 : v.crossT < this.tired; return; }
    this.tired = 0; const fresh = n.state !== this.seen; this.seen = n.state;
    // The other's shoulder goes up: he sees it once, or he does not. If he does, he is always in time.
    if (fresh && (n.state === 'lift' || n.state === 'fake')) {
      // Straight in and strike: the first time it may work, the third time he waits for it.
      const quick = n.state === 'lift' && d <= R + 0.01 && (this.entered < 0.3 || this.mine < 0.3); if (quick) this.rush++;
      this.back = -1; const close = d <= n.reach + 0.6;
      if (((id === 25 && d <= R && rnd() < 0.4 + o.habit * 0.5) || (id === 16 && d > 4 && d <= 6 && rnd() < o.habit)) && m.state === 'idle') { this.plan = ['hit']; this.wait = 0; }
      else if (id !== 26 && id !== 14 && close && rnd() < (quick && id > 7 ? Math.min(0.88, o.see + 0.17 * (this.rush - 1)) : o.see) * (n.fast ? 0.35 : 1)) this.dodge = n.fast ? 0.02 : 0.2;
    }
    if (fresh && n.state === 'miss') { this.dodge = -1; if (rnd() < (id === 6 ? 0.5 : id === 14 ? 0.85 : 0.4 + 0.45 * o.see + (id > 8 ? Math.min(0.3, this.rush * 0.1) : 0))) this.back = m.dodged > v.t - 0.6 ? 0.06 + rnd() * 0.05 : o.react * 0.6; }
    // Somebody comes into reach: he may strike into the step, or give way.
    if (!n.act || n.state !== 'step') this.met = false; else if (!this.met && n.act > 0 && Math.abs(n.to - m.x) <= Math.max(R, 4) + 0.01 && Math.abs(n.from - m.x) > Math.max(R, 4) && n.t > 0.05) { this.met = true; this.entered = 0; if (m.state === 'idle' && rnd() < Math.min(0.85, o.greet + this.rush * (id < 7 ? 0.08 : 0.16))) { this.plan = m.breath > 0 && room > 2 && rnd() < 0.2 + o.see * 0.5 && id !== 14 ? ['out', 0.1] : ['hit', 0.2]; this.wait = 0.02; } }
    if (this.dodge >= 0 && (this.dodge -= dt) < 0 && m.state === 'idle' && m.breath > 0 && room > 1.6) { this.plan = []; this.wait = 0.15; v.press(i, 'out'); return; }
    if (this.back >= 0 && (this.back -= dt) < 0 && m.state === 'idle') {
      const need = Math.max(0, Math.ceil(d - R)), left = n.span - n.t; this.plan = [];
      if (n.state === 'miss' && need <= m.breath && need * m.b.step + (v.t - m.dodged < 0.5 ? m.b.counter : LIFT + FALL) < left + 0.08) { this.plan = [...(Array(need).fill('in') as Plan), 'hit']; this.wait = 0; }
    }
    if (fresh && n.state === 'stumble') { this.plan = ['hit']; this.wait = 0.05; }
    if (m.state !== 'idle') { this.asked = false; return; }
    if (!this.asked) { this.asked = true; if (this.last === 'hit' && id === 4 && rnd() < o.habit) { this.plan = d > R ? ['in', 'hit'] : ['hit']; this.wait = 0; this.last = ''; } }
    if (this.wait > 0) { this.wait -= dt; return; }
    if (!this.plan.length) { this.plan = (rnd() < o.habit ? this.habit(v, m, n, d, R, room) : null) ?? this.usual(m, n, d, R, room); if (!this.plan.length) { this.wait = 0.12 + o.react * 0.3 + rnd() * 0.3; return; } }
    const q = this.plan.shift()!; if (typeof q === 'number') { this.wait = q; return; }
    if (q === 'in' && d <= 3) return; if ((q === 'out' && (room < 1.6 || !m.breath)) || (q === 'in' && !m.breath)) { this.wait = 0.2; return; } if (q === 'hit' && d > R + 1.6) { this.plan = []; return; }
    this.last = q; v.press(i, q); this.wait = q === 'hit' ? 0.12 : 0.02;
  }
  /** What anybody would do: come near, wait outside, come in and strike or go out again. */
  private usual(m: Fighter, n: Fighter, d: number, R: number, room: number): Plan {
    const { o, rnd } = this, u = this.urge, r = rnd(), near = Math.max(R, n.b.reach); if (o.id === 6 && d > near && d <= near + 1) return [0.3];
    if (d > near + 1) return m.breath > o.keep && r < 0.75 * Math.max(0.6, u) ? ['in', 0.15 + rnd() * 0.3] : [];
    if (d > R) return m.breath > o.keep && r < 0.34 * u ? (rnd() < 0.25 && o.id !== 14 ? ['in', 0.05, 'out', 0.3] : ['in', 'hit', 0.2]) : [];
    if (this.fakes > 0 && rnd() < 0.55) { this.fakes--; return ['fake', 0.08 + rnd() * 0.15, 'hit']; }
    if (r < 0.45 * u + (n.breath === 0 ? 0.25 : 0)) return ['hit', 0.15]; return r > 0.75 && m.breath > 0 && room > 2 && o.id !== 14 ? ['out', 0.25] : [];
  }
  /** What only this one does. It is written on the back of the wooden tag. */
  private habit(v: Duel, m: Fighter, n: Fighter, d: number, R: number, room: number): Plan | null {
    const { rnd } = this, id = this.o.id === 23 ? [1, 6, 9][this.mask] : this.o.id;
    if (id === 1) return d <= R ? [0.16, 'hit', 0.4] : d > 5 && this.beat > (d > 6 ? 0.8 : 2.2) ? ((this.beat = 0), ['in', 0.3]) : [0.15];
    if (id === 2) return d <= R ? (this.n++ % 2 ? ['hit', 0.5] : ['out', 0.35, 'in', 0.25]) : d > 6 ? ['in', 0.35] : ['in', 0.4, 'out', 0.45, 'in', 0.35];
    if (id === 3) { this.asleep = this.beat < 4; if (this.asleep) return d <= 3 ? ['hit', 0.6] : [0.1]; this.beat = 0; return d > 7 ? ['in', 'in', 0.3] : ['in', 'in', 0.22, 'hit', 0.5]; }
    if (id === 5 || id === 10) return d <= 4 ? (rnd() < 0.5 && room > 2 ? ['out', 0.2] : ['hit', 0.4]) : d <= 5 ? [id === 5 ? 0.42 : 0.36, 'hit', 0.5] : d <= 6 ? (rnd() < (id === 10 ? 0.5 : 0.35) ? ['in', 0.15, 'hit', 0.4] : [0.3]) : ['in', 0.5];
    if (id === 6) return d <= R ? (room > 3 && rnd() < 0.7 ? ['out', 0.3] : [0.35]) : d > 6 ? ['in', 0.4] : [0.3];
    if (id === 7) { this.count = Math.min(5, Math.floor(this.beat / 0.55) + 1); if (this.count >= 5) { this.beat = 0; return d <= R ? ['hit', 0.3] : ['in', 'hit', 0.3]; } return d > 5 ? ['in', 0.2] : [0.1]; }
    if (id === 8) return d <= 5 ? ['fake', 0.22, 'fake', 0.22, ...(d > R ? (['in'] as Plan) : []), 'hit', 0.5] : ['in', 0.25];
    if (id === 9) return d <= R + 1 ? (this.n++ % 3 === 2 ? ['in', 'hit', 0.4] : ['in', 0.03, 'out', 0.35]) : ['in', 0.25];
    if (id === 11) { const edge = m.dir < 0 ? n.x : v.wide - n.x; return d <= R ? (edge < 3 || rnd() < 0.35 ? ['hit', 0.3] : [0.15]) : m.breath > 0 ? ['in', 0.32] : [0.25]; }
    if (id === 12) return d <= R ? (this.n++ % 2 ? ['out', 'out', 0.4] : ['hit', 0.3]) : m.breath > 1 ? (d <= 6 ? ['in', 'in', 0.2, 'hit', 0.4] : ['in', 'in', 0.4]) : [0.35];
    if (id === 13) return room > 1.6 && d > 5 ? ['out', 0.4] : d <= R ? [0.08, 'hit', 0.4] : [0.3];
    if (id === 14) return d <= R ? ['hit', 0.15] : m.breath > 0 ? ['in', d - 1 <= R ? 0.02 : 0.2] : [0.2];
    if (id === 15) return d <= R ? (room > 1.7 && this.n++ % 3 < 2 ? ['out', 0.12] : ['hit', 0.3]) : [0.3];
    if (id === 16) return d > 4 && d <= 5 ? (rnd() < 0.4 ? ['hit', 0.4] : [0.25]) : null; if (id === 17) return d > 4 && d <= 6 && rnd() < 0.3 ? ['hit', 0.3] : null;
    if (id === 18) return d > R + 1.5 ? ['in', 0.5] : d > R ? [0.35, 'in', 'hit', 0.4] : null; if (id === 19) return d <= R ? ['hit', 0.35] : null; if (id === 20) return d <= R + 1 ? ['fake', 0.18, 'in', 'hit', 0.3] : null;
    if (id === 24) { const word: Plan[] = [['in', 0.3], ['in', 0.3], ['out', 0.25], ['in', 0.2], ['in', 'hit', 0.4], ['out', 0.3]]; return d > 7 ? ['in', 0.3] : word[this.n++ % 6]; }
    if (id === 25) return d <= R ? [0.35] : d > R + 1 ? ['in', 0.35] : [0.3]; if (id === 26) return this.calm > 0.7 ? (d > 3 && rnd() < 0.35 ? ['in', 0.7] : [0.4]) : d <= R + 1 ? (d > R ? ['in', 'hit', 0.4] : ['hit', 0.4]) : null;
    if (id === 27) { const book: Plan[] = [['in', 0.3], ['in', 0.2], ['out', 0.2], ['fake', 0.2], ['in', 'hit', 0.4], ['out', 0.25], ['in', 0.2], ['in', 0.02, 'out', 0.2], ['fake', 0.12, 'hit', 0.4], ['out', 0.3], [0.7], ['in', 'hit', 0.4]]; return d > 7 ? ['in', 0.3] : book[this.n++ % 12]; }
    if (id === 29) return d <= R ? ['hit', 0.2] : d <= R + 1 && n.breath === 0 ? ['in', 'hit', 0.3] : null;
    if (id === 30) { if (this.lost === 2 && this.beat > 4) { this.beat = 0; return d <= R ? ['hit', 0.3] : ['in', 0.1]; } return d <= R ? [0.05, 'hit', 0.3] : [0.3]; }
    return null;
  }
}

// ───────── tags, the wall of a hundred ─────────
export const prize = (id: number): number => 7 + id;
/** Ten fixed orders of a hundred people. */
export const ROWS: number[][] = (() => {
  const all = FOES.map((o) => o.id), loop = (a: number[]): number[] => Array.from({ length: 100 }, (_, i) => a[i % a.length]), fakes = [8, 9, 17, 20, 23, 24, 29], plain = all.filter((i) => !fakes.includes(i)), long = [5, 10, 16, 17], many = (f: (i: number) => number): number[] => Array.from({ length: 100 }, (_, i) => f(i));
  return [loop(all), loop([...all].reverse()), loop([...all.filter((i) => i % 2), ...all.filter((i) => i % 2 === 0)]), many((i) => ((i % 30) % 5) * 6 + Math.floor((i % 30) / 5) + 1), many((i) => (i % 2 ? plain[(i >> 1) % plain.length] : fakes[(i >> 1) % 7])), many((i) => (i % 3 === 2 ? long[Math.floor(i / 3) % 4] : all[(i * 7) % 30])), loop(all), loop([...all].reverse()), loop(all), many((i) => (i % 10 === 9 ? 30 : all[(i * 11) % 29]))];
})();
/** Row 7 is all on wax, row 8 all on the short floor, in row 9 everybody gets quicker every ten people. */
export const rowFoe = (row: number, i: number): Foe => { const o = FOES[ROWS[row][i] - 1], k = Math.floor(i / 10); return { ...o, stride: row === 6 ? 1.5 : o.stride, wide: row === 7 ? 20 : o.wide, react: row === 8 ? Math.max(0.2, o.react - k * 0.02) : o.react, see: row === 8 ? Math.min(0.9, o.see + k * 0.03) : o.see }; };
/** The wall: ten points may be lost, three people beaten in a row give one back; thirty beaten open the next row. */
export const LIVES = 10, STREAK = 3, OPENS = 30;
