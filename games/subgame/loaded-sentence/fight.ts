// One page of a book as numbers: the proofreader, the belt that goes round, bullets, foes, bosses. Nothing is drawn here; page.ts shows it and check-sentence.mjs plays it.
import { BASE, type Beat, BOOKS, type Card, type Crowd, type Dice, type Foe, FOE, FOES, fresh, isThing, lengthBonus, type Marks, type Odd, type Plan, read, type Rule, type Shot, type Thing } from './rules';

export const G = 40, X = 590, UP = 214, LOW = -316, SPEED = 218, ROLL = 0.34, SAFE = 1.25;
export interface Mob { id: number; kind: Foe | 'boss' | 'shade'; x: number; y: number; hp: number; full: number; r: number; speed: number; born: number; push: { x: number; y: number }; cold: number; burn: number; burnHit: number; face: number; mode: number; t: number; aim: number; last: Thing | ''; letter: number; real?: boolean; flash: number; hits: number }
export interface Bolt { id: number; thing: Thing; shot: Shot; x: number; y: number; vx: number; vy: number; r: number; life: number; hit: number[]; damage: number; left: number; fromX: number; fromY: number; far: number; late: boolean; tally: { n: number } }
export interface Spit { id: number; kind: 'ink' | 'salt' | 'letter' | 'copy'; x: number; y: number; vx: number; vy: number; r: number; life: number }
export interface Zone { id: number; kind: 'ink' | 'clamp' | 'cross' | 'dot'; x: number; y: number; r: number; t: number; life: number }
export interface Gate { id: number; x: number; y: number; a: number; r: number; life: number; damage: number; shot: Shot; hit: number[] }
export interface Block { x: number; y: number; r: number; kind: number }
/** What happened in this step, for pictures and sounds. */
export type Note = { k: 'shoot'; thing: Thing; x: number; y: number; echo: number } | { k: 'ring'; x: number; y: number; r: number; soft: boolean } | { k: 'hit'; x: number; y: number; n: number; big: boolean; id: number } | { k: 'dead'; x: number; y: number; kind: Mob['kind']; letter: number } | { k: 'hurt' | 'roll' | 'reload' | 'bite' | 'wave' | 'clear' | 'lost' | 'block' | 'nothing' | 'open' | 'shut' | 'weather' | 'white' | 'cross' };
export interface Setup { belt: (Card | null)[]; crowd: Crowd | null; boss: number; book: number; page: number; need: number; hearts: number; ink: number; seed: number; blocks: Block[]; rules?: Rule[]; life?: number; /** The very first page: slower foes, and the last heart stays. */ gentle?: boolean }
export interface Order { x: number; y: number; roll: boolean; tap: boolean; hold: boolean }

const len = (x: number, y: number): number => Math.hypot(x, y) || 1, lim = (v: number, a: number, b: number): number => Math.max(a, Math.min(b, v));

export class Fight {
  x = 0; y = -60; hearts: number; full: number; safe = 1; rolling = 0; rollWait = 0; dir = { x: 1, y: 0 }; look = { x: 1, y: 0 }; walking = false;
  belt: (Card | null)[]; plan: Plan; plans: Plan[]; beat = 0; left = 0; reload = 0; held = 0; whole = true; pass = 0; off = -1; offFor = 0; white: number[] = [];
  mobs: Mob[] = []; bolts: Bolt[] = []; spits: Spit[] = []; zones: Zone[] = []; gates: Gate[] = []; blocks: Block[]; notes: Note[] = [];
  t = 0; done: '' | 'won' | 'lost' = ''; queue: Foe[][] = [[], []]; total = 0; downed = 0; weather = 0; marks: Marks; scale: number; boss: Mob | null = null; best: Shot | null = null;
  private late: { t: number; shot: Shot }[] = []; private id = 1; private d: Dice; private s: Setup; private hit = 1; private odd: Odd = {}; private back = false; private hurt = 1; private hurry = 1; private quick = 1; private rollBell = false; private rollSec = 1; private usedOther = false; private waveOn = false; private side = 0; private script = { n: 0, t: 0 }; private burnt = new Set<number>();

  constructor(s: Setup, d: Dice) {
    this.s = s; this.d = d; this.belt = s.belt; this.blocks = s.blocks; this.hearts = this.full = s.hearts; if (s.life) this.hearts = Math.min(s.life, s.hearts); this.scale = s.need / 22; this.marks = fresh();
    for (const r of s.rules ?? []) { this.odd = { ...this.odd, ...r.odd }; this.back ||= !!r.back; this.hurt = Math.max(this.hurt, r.hurt ?? 1); this.hit *= r.hit ?? 1; this.hurry *= r.foeSpeed ?? 1; this.quick *= r.reload ?? 1; this.rollBell ||= !!r.rollBell; this.rollSec = Math.max(this.rollSec, r.rollWait ?? 1); }
    if (s.gentle) this.hurry *= 0.75; this.plans = []; this.plan = this.reread();
    if (s.boss >= 0) this.setBoss(s.boss); else if (s.crowd) { const all: Foe[] = []; for (const k of FOES) for (let i = 0; i < (s.crowd[k] ?? 0); i++) all.push(k); for (let i = all.length - 1; i > 0; i--) { const j = Math.floor(d() * (i + 1)); [all[i], all[j]] = [all[j], all[i]]; } this.total = all.length; const half = Math.ceil(all.length / 2); this.queue = [all.slice(0, half), all.slice(half)]; }
  }
  private reread(): Plan { const b = this.belt.map((c, i) => (i === this.off || this.white.includes(i) ? null : c)), n = b.length; this.plans = [read(b, this.odd)]; if (this.back) { const p = read([...b].reverse(), this.odd), f = (i: number): number => n - 1 - i, g = (q: Shot): Shot => ({ ...q, at: f(q.at) }); this.plans.push({ ...p, beats: p.beats.map((q) => ({ ...q, at: f(q.at), shots: q.shots.map(g), late: q.late.map(g) })) }); } this.plan = this.plans[this.pass % this.plans.length]; return this.plan; }
  get now(): Beat | undefined { return this.reload > 0 ? undefined : this.plan.beats[this.beat]; }
  /** Share of the reload that is over, 1 while the belt runs. */
  get turned(): number { return this.reload > 0 ? 1 - this.reload / (this.plan.reload * this.quick) : 1; }

  // ───── the belt ─────
  private near(x: number, y: number, far: number, not: number[] = []): Mob | null { let m: Mob | null = null, best = far; for (const q of this.mobs) { if (q.born > 0 || not.includes(q.id)) continue; const v = Math.hypot(q.x - x, q.y - y) - q.r; if (v < best) { best = v; m = q; } } return m; }
  private power(s: Shot): number { return s.power * (this.whole ? lengthBonus(this.plan.cards) : 1) * this.s.ink * this.hit; }
  private fire(s: Shot, late = false): void {
    if (!s.echo && s.thing !== 'stone') this.usedOther = true; const m = this.near(this.x, this.y, 15 * G), dx = m ? m.x - this.x : this.look.x, dy = m ? m.y - this.y : this.look.y, a = Math.atan2(dy, dx), two = s.looks.includes('twin'), dmg = this.power(s) / (two ? 2 : 1), long = s.looks.includes('long') ? 5 * G : 0, wide = s.looks.includes('loud') ? 1.4 : 1, n = two ? 2 : 1; if (!this.best || s.power > this.best.power) this.best = s;
    this.notes.push({ k: 'shoot', thing: s.thing, x: this.x, y: this.y, echo: s.echo }); const tally = { n: 0 };
    for (let i = 0; i < n; i++) {
      const off = two ? (i ? 0.13 : -0.13) : 0, put = (v: number, r: number, far: number, b = a + off, hit = dmg, left = 0): void => { this.bolts.push({ id: this.id++, thing: s.thing, shot: s, x: this.x + Math.cos(a) * 18, y: this.y + 8 + Math.sin(a) * 18, vx: Math.cos(b) * v, vy: Math.sin(b) * v, r: r * wide, life: far / v, hit: [], damage: hit, left, fromX: this.x, fromY: this.y, far, late, tally }); };
      if (s.thing === 'stone') put(620, 11, 620 + long); else if (s.thing === 'rain') for (const k of [-0.17, 0, 0.17]) put(560, 9, 440 + long, a + off + k, dmg / 3); else if (s.thing === 'needle') put(980, 9, 600 + long); else if (s.thing === 'bird') put(400, 12, 1000 + long * 2); else if (s.thing === 'fire') put(520, 13, 480 + long, a + off, dmg / 3); else if (s.thing === 'mirror') put(660, 12, 560 + long, a + off, dmg, 2);
      else if (s.thing === 'bell') { if (i) this.late.push({ t: 0.18, shot: { ...s, looks: s.looks.filter((v) => v !== 'twin'), power: s.power / 2, echo: 2 } }); else this.ring(this.x, this.y, (2.5 * G + (long ? G : 0)) * wide, dmg, s, late); }
      else { const b = a + (two ? (i ? 0.6 : -0.6) : 0); this.gates.push({ id: this.id++, x: this.x + Math.cos(b) * 62, y: this.y + Math.sin(b) * 62, a: b, r: 40 * wide, life: 1.5 + (long ? 1 : 0), damage: dmg, shot: s, hit: [] }); }
    }
  }
  private ring(x: number, y: number, r: number, dmg: number, s: Shot, late: boolean): void { this.notes.push({ k: 'ring', x, y, r, soft: false }); let n = 0; for (const m of [...this.mobs]) if (m.born <= 0 && Math.hypot(m.x - x, m.y - y) < r + m.r) { n++; this.strike(m, dmg, s, x, y, late, 0); } this.tell('bell', n); if (s.looks.includes('loud')) this.marks.loud = Math.max(this.marks.loud, n); }
  private tell(t: Thing, n: number): void { this.marks.most[t] = Math.max(this.marks.most[t] ?? 0, n); }
  private strike(m: Mob, dmg: number, s: Shot, x: number, y: number, late: boolean, far: number): void {
    if (this.weather === 1 && s.thing === 'fire') { this.notes.push({ k: 'nothing' }); return; } let v = dmg;
    if (m.kind === 'echoer') { if (m.last === s.thing) { m.last = ''; this.notes.push({ k: 'hit', x: m.x, y: m.y, n: 0, big: false, id: m.id }); return; } m.last = s.thing; }
    if (m.kind === 'shade' && !m.real) v = 0;
    if (m.kind === 'boss' && m.mode === 9) v = 0;
    const hard = s.looks.includes('sharp') || s.looks.includes('heavy'); if (m.kind === 'rubber' && !hard && Math.cos(Math.atan2(y - m.y, x - m.x) - m.face) > 0.3) v *= 0.5;
    if (m.kind === 'boss' && this.s.boss === 3 && !s.looks.includes('sharp') && (x - m.x) * m.aim > 30) v *= 0.45;
    if (s.looks.includes('cold')) m.cold = 2; if (s.looks.includes('heavy') && m.kind !== 'boss' && m.kind !== 'shade') { const a = Math.atan2(m.y - y, m.x - x); m.push.x += Math.cos(a) * 300; m.push.y += Math.sin(a) * 300; }
    if (s.thing === 'fire' && v > 0) { m.burn = 2; m.burnHit = (dmg * 2) / 2; this.burnt.add(m.id); }
    this.marks.hardest = Math.max(this.marks.hardest, v / this.scale); this.marks.far = Math.max(this.marks.far, s.looks.includes('long') ? far / G : 0); this.damage(m, v, s, late, far);
  }
  private damage(m: Mob, v: number, s: Shot | null, late: boolean, _far: number): void {
    m.hp -= v; m.flash = 0.12; if (v > 0) m.hits++; this.notes.push({ k: 'hit', x: m.x, y: m.y + m.r, n: v, big: v / this.scale >= 24, id: m.id });
    if (m.kind === 'shade') { if (m.real && this.boss) { this.boss.hp -= v; if (this.boss.hp <= 0) this.win(); } return; }
    if (m.hp > 0 || !this.mobs.includes(m)) return; if (m.kind === 'boss') { this.phase(); return; }
    this.mobs.splice(this.mobs.indexOf(m), 1); this.downed++; this.marks.kills++; if (s?.thing === 'bird') this.marks.bird++; if (s?.looks.includes('twin')) this.marks.twin++; if (late) this.marks.late++; if (m.kind === 'rubber' && s?.looks.includes('sharp')) this.marks.rubbers++; this.notes.push({ k: 'dead', x: m.x, y: m.y, kind: m.kind, letter: m.letter });
  }
  private win(): void { if (this.done) return; this.done = 'won'; this.marks.onlyStone = !this.usedOther; for (const m of this.mobs) this.notes.push({ k: 'dead', x: m.x, y: m.y, kind: m.kind, letter: m.letter }); this.mobs = []; this.spits = []; this.zones = []; this.notes.push({ k: 'clear' }); }
  private wound(): void { if (this.safe > 0 || this.rolling > 0 || this.done) return; this.hearts -= this.hurt; if (this.s.gentle) this.hearts = Math.max(1, this.hearts); this.safe = SAFE; this.notes.push({ k: 'hurt' }); if (this.hearts <= 0) { this.hearts = 0; this.done = 'lost'; this.notes.push({ k: 'lost' }); } }

  // ───── foes ─────
  private spawn(kind: Foe, x: number, y: number, born = 0.7): Mob { const f = FOE[kind], m: Mob = { id: this.id++, kind, x: lim(x, -X + 20, X - 20), y: lim(y, LOW + 20, UP - 20), hp: f.hp * this.scale, full: f.hp * this.scale, r: f.r, speed: f.speed * (0.9 + this.d() * 0.2) * this.hurry, born: born + this.d() * 0.5, push: { x: 0, y: 0 }, cold: 0, burn: 0, burnHit: 0, face: 0, mode: 0, t: 1 + this.d() * 2, aim: 0, last: '', letter: Math.floor(this.d() * 60), flash: 0, hits: 0 }; this.mobs.push(m); return m; }
  /** Where the next group comes in; the first book uses another way on every page. */
  private place(): { x: number; y: number } {
    const p = this.s.page, d = this.d, k = this.side; let x: number, y: number; const way = this.s.book === 0 ? p : (p + this.s.book) % 6;
    if (way === 0) { x = X; y = LOW + d() * (UP - LOW); } else if (way === 1) { x = -X; y = LOW + d() * (UP - LOW); } else if (way === 2) { x = k % 2 ? X : -X; y = LOW + d() * (UP - LOW); } else if (way === 3) { const a = k * 0.8; x = Math.cos(a) * X; y = (UP + LOW) / 2 + Math.sin(a) * 260; } else if (way === 4) { x = k % 2 ? X : -X; y = k % 4 < 2 ? UP : LOW; } else { x = (d() - 0.5) * 2 * X; y = d() < 0.5 ? UP : LOW; }
    if (Math.hypot(x - this.x, y - this.y) < 230) { x = -x || X; } return { x: x + (d() - 0.5) * 60, y: y + (d() - 0.5) * 60 };
  }
  private feed(): void {
    const w = this.mobs.reduce((a, m) => a + (m.kind === 'boss' || m.kind === 'shade' ? 0 : FOE[m.kind].weight), 0); let i = this.waveOn ? 1 : 0; if (!this.waveOn && !this.queue[0].length && this.mobs.length <= (this.total / 2) * 0.3) { this.waveOn = true; i = 1; if (this.queue[1].length) this.notes.push({ k: 'wave' }); }
    const q = this.queue[i]; if (!q.length || w >= 14 || (w >= 6 && this.script.t > 0)) return; const n = Math.min(q.length, q[q.length - 1] === 'typo' ? 8 : 3), at = this.place(); this.side++; for (let k = 0; k < n; k++) { const f = q.pop()!; this.spawn(f, at.x + (this.d() - 0.5) * 120, at.y + (this.d() - 0.5) * 120); } this.script.t = 1.1;
  }
  private spit(kind: Spit['kind'], m: { x: number; y: number }, a: number, v: number, r = 11, life = 5): void { this.spits.push({ id: this.id++, kind, x: m.x, y: m.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, r, life }); }
  private walk(m: Mob, a: number, v: number, dt: number): void { const k = v * (m.cold > 0 ? 0.7 : 1) * dt; m.x += Math.cos(a) * k; m.y += Math.sin(a) * k; }
  private out(q: { x: number; y: number }, r: number): void { for (const b of this.blocks) { const dx = q.x - b.x, dy = q.y - b.y, v = len(dx, dy), m = b.r + r * 0.7; if (v < m) { q.x = b.x + (dx / v) * m; q.y = b.y + (dy / v) * m; } } q.x = lim(q.x, -X + r * 0.7, X - r * 0.7); q.y = lim(q.y, LOW + r * 0.7, UP - r * 0.7); }
  private foe(m: Mob, dt: number): void {
    m.flash -= dt; if (m.born > 0) { m.born -= dt; return; } m.cold -= dt; m.t -= dt;
    if (m.burn > 0) { m.burn -= dt; const k = m.burnHit * dt; m.hp -= k; if (m.hp <= 0) { this.damage(m, 0, { thing: 'fire', at: 0, looks: [], bonus: 0, power: 0, echo: 0 }, false, 0); return; } for (const q of this.mobs) if (q !== m && q.burn <= 0 && q.born <= 0 && !this.burnt.has(q.id) && Math.hypot(q.x - m.x, q.y - m.y) < q.r + m.r + 12) { q.burn = 2; q.burnHit = m.burnHit * 0.8; this.burnt.add(q.id); break; } }
    m.x += m.push.x * dt; m.y += m.push.y * dt; m.push.x *= Math.exp(-7 * dt); m.push.y *= Math.exp(-7 * dt); const dx = this.x - m.x, dy = this.y - m.y, far = len(dx, dy), a = Math.atan2(dy, dx);
    if (m.kind === 'boss' || m.kind === 'shade') { this.bossStep(m, dt, far, a); }
    else if (m.kind === 'bug') { if (m.mode === 0) { this.walk(m, a, m.speed, dt); if (far < 2.6 * G + 20 && m.t <= 0 && (this.s.page > 0 || this.s.book > 0)) { m.mode = 1; m.t = 0.5; } } else if (m.mode === 1) { if (m.t <= 0) { m.mode = 2; m.t = 0.32; m.aim = a; } } else { this.walk(m, m.aim, 330, dt); if (m.t <= 0) { m.mode = 0; m.t = 2.2; } } }
    else if (m.kind === 'moth') this.walk(m, a + Math.sin(this.t * 5 + m.id) * 0.7, m.speed, dt);
    else if (m.kind === 'typo') this.walk(m, a + Math.sin(this.t * 3 + m.id * 2) * 0.9, m.speed, dt);
    else if (m.kind === 'rubber') { let q = a - m.face; q = Math.atan2(Math.sin(q), Math.cos(q)); m.face += lim(q, -0.9 * dt, 0.9 * dt); this.walk(m, m.face, m.speed, dt); }
    else if (m.kind === 'echoer') this.walk(m, a, m.speed, dt);
    else if (m.kind === 'blot') { if (far > 330) this.walk(m, a, m.speed, dt); else if (far < 230) this.walk(m, a + Math.PI, m.speed * 0.8, dt); else this.walk(m, a + 1.5, m.speed * 0.5, dt); if (m.t <= 0.4 && m.mode === 0) m.mode = 1; if (m.t <= 0) { m.mode = 0; m.t = 3.8 + this.d(); this.spit('ink', m, a, 215, 12, 2.4); } }
    else { this.walk(m, a, m.speed, dt); if (m.t <= 0) { m.t = 4.5; const d = this.d; this.zones.push({ id: this.id++, kind: 'clamp', x: this.x + (d() - 0.5) * 120, y: this.y + (d() - 0.5) * 120, r: 74, t: 0.8, life: 5 }); } }
    this.out(m, m.r); for (const q of this.mobs) if (q !== m && q.born <= 0 && q.kind !== 'boss' && m.kind !== 'boss') { const ex = m.x - q.x, ey = m.y - q.y, v = len(ex, ey), w = (m.r + q.r) * 0.82; if (v < w) { const k = ((w - v) / v) * 0.5; m.x += ex * k; m.y += ey * k; } }
    if (Math.hypot(this.x - m.x, this.y - m.y) < m.r * 0.82 + 13 && !(m.kind === 'shade' && m.mode)) { if (m.kind === 'moth' && this.safe <= 0 && this.rolling <= 0 && !this.done) { const i = this.belt.length - 1 - [...this.belt].reverse().findIndex((c, k) => c && !this.white.includes(this.belt.length - 1 - k)); if (this.belt[i]) { this.off = i; this.offFor = 5; this.reread(); this.notes.push({ k: 'bite' }); } } this.wound(); }
  }

  // ───── bosses ─────
  private setBoss(b: number): void {
    const hp = (BOOKS[b].boss * this.s.need) / BOOKS[b].need, m = this.spawn('bug', 330, 0, 1.6); m.kind = 'boss'; m.hp = m.full = hp; m.r = b === 3 ? 44 : b === 4 ? 40 : 58; m.speed = 60 * this.hurry; m.t = 2.5; m.born = 1.6; this.boss = m; this.total = 1;
    if (b === 4) { m.x = 0; m.y = 9999; m.born = 0; for (let i = 0; i < 3; i++) { const q = this.spawn('bug', Math.cos(i * 2.1) * 360, Math.sin(i * 2.1) * 180, 1.4); q.kind = 'shade'; q.r = 42; q.speed = 74 * this.hurry; q.hp = q.full = 1e9; q.real = i === 1; } }
  }
  private phase(): void { if (this.s.boss === 7 && this.script.n < 3 && this.boss) { return; } this.win(); }
  private bossStep(m: Mob, dt: number, far: number, a: number): void {
    const b = this.s.boss, s = this.script, d = this.d, low = m.hp < m.full * 0.5; s.t -= dt;
    if (b === 0) { const to = this.blocks[s.n % Math.max(1, this.blocks.length)] ?? { x: -m.x, y: 0 }, q = Math.atan2(to.y + 70 - m.y, to.x - m.x); if (m.mode === 0) { this.walk(m, q, 210, dt); if (Math.hypot(to.x - m.x, to.y + 70 - m.y) < 40) { m.mode = 1; m.t = 0.7; } } else if (m.t <= 0) { if (m.mode === 1) { const n = low ? 12 : 9; for (let i = 0; i < n; i++) this.spit('salt', m, a + (i / n) * Math.PI * 2, 150, 10, 5); m.mode = 2; m.t = low ? 1.6 : 2.4; } else { m.mode = 0; s.n += 1 + Math.floor(d() * 2); } } }
    else if (b === 1) { if (m.mode === 9) { this.walk(m, a, 84, dt); if (m.t <= 0) { m.mode = 0; m.t = 5.4; s.n = 0; this.notes.push({ k: 'open' }); } } else { this.walk(m, a, 26, dt); const n = Math.floor((5.4 - m.t) / 0.95); if (n > s.n) { s.n = n; const w = low ? 5 : 3; for (let i = 0; i < w; i++) this.spit('letter', m, a + (i - (w - 1) / 2) * 0.32, 190, 13, 5); } if (m.t <= 0) { m.mode = 9; m.t = 2.4; this.notes.push({ k: 'shut' }); } } }
    else if (b === 2) { this.walk(m, a, 48, dt); if (m.t <= 0) { m.t = low ? 2 : 2.8; const n = low ? 3 : 2; for (let i = 0; i < n; i++) this.zones.push({ id: this.id++, kind: 'cross', x: this.x + (i ? (d() - 0.5) * 420 : 0), y: lim(this.y + (i ? (d() - 0.5) * 300 : 0), LOW + 40, UP - 40), r: 78, t: 2, life: 0.35 }); } }
    else if (b === 3) { if (m.mode === 0) { m.mode = 1; m.aim = d() < 0.5 ? 1 : -1; m.x = -m.aim * (X + 300); m.y = lim(this.y + (d() - 0.5) * 160, LOW + 70, UP - 70); m.t = 1.3; } else if (m.mode === 1) { if (m.t <= 0) m.mode = 2; } else { m.x += m.aim * (low ? 330 : 270) * dt; for (let i = 1; i < 6; i++) { const cx = m.x + m.aim * i * 84; if (Math.abs(cx - this.x) < 50 && Math.abs(m.y - this.y) < 50) this.wound(); } if (m.x * m.aim > X - 20) { m.mode = 0; } } return; }
    else if (b === 4) { if (m.kind === 'boss') return; m.speed = low ? 96 : 76; if (m.mode) { if (m.t <= 0) { m.mode = 0; m.t = 6; } return; } this.walk(m, a + Math.sin(this.t + m.id) * 0.6, m.speed * this.hurry, dt); if (m.t <= 0) { m.t = 6 + d(); this.spit('ink', m, a, 200, 12, 2.4); } if (m.id === this.mobs.find((q) => q.kind === 'shade')?.id && s.t <= 0) { s.t = low ? 7 : 9; const all = this.mobs.filter((q) => q.kind === 'shade'), k = Math.floor(d() * 3); all.forEach((q, i) => { q.real = i === k; const v = (i / 3) * 6.28 + d(); q.x = lim(this.x + Math.cos(v) * 330, -X + 50, X - 50); q.y = lim(this.y + Math.sin(v) * 260, LOW + 50, UP - 50); q.mode = 1; q.t = 0.8; }); this.notes.push({ k: 'white' }); } }
    else if (b === 5) { this.walk(m, a + 1.1, 70, dt); if (s.t <= 0) { s.t = 10; this.weather = (this.weather % 3) + 1; this.notes.push({ k: 'weather' }); } if (m.t <= 0) { if (this.weather === 1) { m.t = 0.5; this.spit('ink', { x: this.x + (d() - 0.5) * 700, y: UP - 10 }, -Math.PI / 2, 260, 11, 2.2); } else if (this.weather === 2) { m.t = 2.6; for (let i = 0; i < 7; i++) this.spit('salt', m, a + (i - 3) * 0.24, 170, 11, 5); } else { m.t = 1.3; this.zones.push({ id: this.id++, kind: 'dot', x: this.x, y: this.y, r: 66, t: 1.1, life: 0.4 }); } } }
    else if (b === 6) { this.walk(m, far > 260 ? a : a + 1.4, 62, dt); if (m.t <= 0) { m.t = low ? 1.5 : 2.1; const n = low ? 3 : 2; for (let i = 0; i < n; i++) this.spit('copy', m, a + (i - (n - 1) / 2) * 0.4, 250, 15, 4); } }
    else { const p = 1 - m.hp / m.full, want = p > 0.66 ? 3 : p > 0.33 ? 2 : 1; if (want > s.n) { s.n = want; const live = this.belt.map((c, i) => (c && isThing(c) ? i : -1)).filter((i) => i >= 0); this.white = live.length > 1 ? [live[Math.floor(d() * live.length)]] : []; this.reread(); this.notes.push({ k: 'white' }); for (let i = 0; i < 3 + want; i++) { const q = this.place(); this.side++; this.spawn(want === 1 ? 'bug' : want === 2 ? 'typo' : 'moth', q.x, q.y); } } this.walk(m, a, 40 + want * 8, dt); if (m.t <= 0) { m.t = 2.7 - want * 0.35; const n = 5 + want * 2; for (let i = 0; i < n; i++) this.spit('salt', m, a + (i / n) * 6.283 + d() * 0.2, 140, 12, 6); } }
  }

  // ───── one step ─────
  step(dt: number, o: Order): void {
    this.t += dt; if (this.done) return; this.safe -= dt; this.rollWait -= dt; if (this.offFor > 0 && (this.offFor -= dt) <= 0) { this.off = -1; this.reread(); }
    const v = Math.hypot(o.x, o.y); this.walking = v > 0.15; if (v > 0.15) this.dir = { x: o.x / v, y: o.y / v };
    if (o.roll && this.rollWait <= 0) { this.rolling = ROLL; this.rollWait = this.rollSec; this.notes.push({ k: 'roll' }); if (this.rollBell) this.ring(this.x, this.y, 100, 8 * this.scale * 0.8, { thing: 'bell', at: -1, looks: [], bonus: 0, power: 8, echo: 2 }, false); }
    if (this.rolling > 0) { this.rolling -= dt; this.x += this.dir.x * 560 * dt; this.y += this.dir.y * 560 * dt; } else if (v > 0.15) { let k = SPEED * Math.min(1, v); for (const z of this.zones) if (z.kind === 'clamp' && z.t <= 0 && Math.hypot(z.x - this.x, z.y - this.y) < z.r) { k *= 0.5; break; } this.x += this.dir.x * k * dt; this.y += this.dir.y * k * dt; }
    const me = { x: this.x, y: this.y }; this.out(me, 24); this.x = me.x; this.y = me.y;
    const near = this.near(this.x, this.y, 15 * G); if (near) { const dx = near.x - this.x, dy = near.y - this.y, q = len(dx, dy); this.look = { x: dx / q, y: dy / q }; }
    // The belt: it waits while nobody is in reach.
    if (this.reload > 0) { this.reload -= dt; if (this.reload <= 0) { this.pass++; this.marks.passes++; this.plan = this.plans[this.pass % this.plans.length]; this.beat = 0; this.left = -1; } }
    else if (o.tap && this.beat > 0) { this.whole = false; this.start(); }
    else if (near && this.plan.beats.length) {
      const b = this.plan.beats[this.beat]; if (!b) { this.whole = true; this.start(); }
      else if (this.left < 0) { if (o.hold && b.shots.length && this.held < 1) this.held += dt; else { this.held = 0; for (const s of b.shots) this.fire(s); for (const s of b.late) this.late.push({ t: 1.5, shot: s }); this.left = b.wait; } }
      if (this.left >= 0 && this.reload <= 0) { this.left -= dt; if (this.left < 0) { this.beat++; this.left = -1; if (this.beat >= this.plan.beats.length) { this.whole = true; this.start(); } } }
    }
    for (const q of this.late) if ((q.t -= dt) <= 0) this.fire(q.shot, true); this.late = this.late.filter((q) => q.t > 0);
    this.script.t -= this.boss ? 0 : dt; if (!this.boss) this.feed();
    for (const m of [...this.mobs]) this.foe(m, dt); this.marks.burning = Math.max(this.marks.burning, this.mobs.filter((m) => m.burn > 0).length); this.marks.chilled = Math.max(this.marks.chilled, this.mobs.filter((m) => m.cold > 0).length);
    for (const b of this.bolts) this.fly(b, dt); this.bolts = this.bolts.filter((b) => b.life > 0);
    for (const g of this.gates) { g.life -= dt; for (const m of [...this.mobs]) if (m.born <= 0 && Math.hypot(m.x - g.x, m.y - g.y) < g.r + m.r * 0.7) { if (!g.hit.includes(m.id)) { g.hit.push(m.id); this.marks.door++; this.strike(m, g.damage, g.shot, g.x, g.y, false, 0); } if (m.kind !== 'boss' && m.kind !== 'shade') { m.x += Math.cos(g.a) * 190 * dt; m.y += Math.sin(g.a) * 190 * dt; } } for (const s of this.spits) if (Math.hypot(s.x - g.x, s.y - g.y) < g.r + s.r) { s.life = 0; this.marks.door++; this.notes.push({ k: 'block' }); } } this.gates = this.gates.filter((g) => g.life > 0);
    for (const s of this.spits) { s.life -= dt; s.x += s.vx * dt; s.y += s.vy * dt; if (Math.abs(s.x) > X + 30 || s.y > UP + 30 || s.y < LOW - 30 || this.blocks.some((b) => Math.hypot(b.x - s.x, b.y - s.y) < b.r)) s.life = Math.min(s.life, 0); if (Math.hypot(s.x - this.x, s.y - this.y) < s.r + 13) { s.life = 0; this.wound(); } if (s.life <= 0 && s.kind === 'ink') this.zones.push({ id: this.id++, kind: 'ink', x: lim(s.x, -X, X), y: lim(s.y, LOW, UP), r: 40, t: 0, life: 2.4 }); } this.spits = this.spits.filter((s) => s.life > 0);
    for (const z of this.zones) { if (z.t > 0) { z.t -= dt; if (z.t <= 0 && z.kind !== 'clamp') this.notes.push({ k: 'cross' }); } else { z.life -= dt; if (z.kind !== 'clamp' && Math.hypot(z.x - this.x, z.y - this.y) < z.r * 0.86 && z.life > 0) this.wound(); } } this.zones = this.zones.filter((z) => z.life > 0);
    if (!this.boss && !this.done && !this.mobs.length && !this.queue[0].length && !this.queue[1].length) this.win();
  }
  private start(): void { this.reload = this.plan.reload * this.quick; this.held = 0; this.notes.push({ k: 'reload' }); }
  private fly(b: Bolt, dt: number): void {
    b.life -= dt; if (b.thing === 'bird' && this.weather !== 3) { const m = this.near(b.x, b.y, 700); if (m) { const a = Math.atan2(b.vy, b.vx); let q = Math.atan2(m.y - b.y, m.x - b.x) - a; q = Math.atan2(Math.sin(q), Math.cos(q)); const n = a + lim(q, -5.5 * dt, 5.5 * dt); b.vx = Math.cos(n) * 400; b.vy = Math.sin(n) * 400; } }
    b.x += b.vx * dt; b.y += b.vy * dt; if (Math.abs(b.x) > X + 60 || b.y > UP + 60 || b.y < LOW - 60) { b.life = 0; return; }
    for (const m of [...this.mobs]) {
      if (m.born > 0 || b.hit.includes(m.id) || Math.hypot(m.x - b.x, m.y - b.y) > m.r + b.r) continue; const from = { x: b.x - b.vx * 0.05, y: b.y - b.vy * 0.05 }, far = Math.hypot(b.x - b.fromX, b.y - b.fromY); b.hit.push(m.id); if (b.thing === 'rain') { b.tally.n++; this.tell('rain', b.tally.n); } else this.tell(b.thing, b.hit.length); this.strike(m, b.damage, b.shot, from.x, from.y, b.late, far);
      if (b.shot.looks.includes('loud')) { this.notes.push({ k: 'ring', x: b.x, y: b.y, r: 54, soft: true }); for (const q of [...this.mobs]) if (q !== m && q.born <= 0 && !b.hit.includes(q.id) && Math.hypot(q.x - b.x, q.y - b.y) < 54 + q.r) this.strike(q, b.damage * 0.4, b.shot, b.x, b.y, b.late, far); }
      if (b.thing === 'needle') continue; if (b.thing === 'mirror' && b.left > 0) { const q = this.near(b.x, b.y, 280, b.hit); if (q) { b.left--; const a = Math.atan2(q.y - b.y, q.x - b.x); b.vx = Math.cos(a) * 660; b.vy = Math.sin(a) * 660; b.life = 0.6; return; } } b.life = 0; return;
    }
  }
}

/** Things that stand in the way on a page; never where one starts. */
export function blocksOf(book: number, page: number): Block[] {
  let s = book * 31 + page * 7 + 3; const d = (): number => { const v = Math.sin(s++ * 12.9898) * 43758.5453; return v - Math.floor(v); }, out: Block[] = [], n = page === 6 && book === 3 ? 2 : page === 6 && book === 0 ? 4 : 3 + (page % 3); if (page === 6 && book === 0) return [[-360, 70], [360, 70], [-360, -200], [360, -200]].map(([x, y], i) => ({ x, y, r: 44, kind: i % 2 }));
  for (let k = 0; k < 60 && out.length < n; k++) { const q = { x: (d() - 0.5) * 960, y: LOW + 90 + d() * (UP - LOW - 180), r: 36 + d() * 10, kind: out.length % 2 }; if (Math.hypot(q.x, q.y + 60) > 150 && out.every((b) => Math.hypot(b.x - q.x, b.y - q.y) > 190)) out.push(q); } return out;
}
