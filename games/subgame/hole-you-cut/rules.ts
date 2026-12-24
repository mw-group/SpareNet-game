// The Hole You Cut: every number and the whole night as plain steps. Used by the game and by check-nights.mjs.
export interface Fish { width: number; worth: number }
/** Needle, white, spotted, perch, old carp, whisker king: width in centimetres and what they count. */
export const FISH: Fish[] = [{ width: 6, worth: 1 }, { width: 11, worth: 3 }, { width: 16, worth: 6 }, { width: 22, worth: 10 }, { width: 29, worth: 15 }, { width: 37, worth: 28 }];
export interface Layer { time: number; wait: number; mix: number[]; from: number }
export const LAYERS: Layer[] = [
  { time: 1.5, wait: 3.5, mix: [6, 4, 1, 0, 0, 0], from: 1 }, { time: 2.5, wait: 5, mix: [0, 3, 5, 3, 0, 0], from: 2 },
  { time: 4, wait: 7, mix: [0, 0, 2, 5, 4, 1], from: 5 }, { time: 5.5, wait: 8, mix: [0, 0, 0, 1, 4, 6], from: 9 },
];
export const FINGER = 0, PALM = 1, FACE = 2, SHOULDER = 3, MIMIC = 4;
export interface Guest { width: number; warn: number }
export const GUESTS: Guest[] = [{ width: 9, warn: 11 }, { width: 17, warn: 11 }, { width: 25, warn: 12 }, { width: 33, warn: 12 }, { width: 0, warn: 0 }];
export interface NightDef { len: number; ice: number; guests: number[]; need: number; start?: number; saw?: false }
const n = (len: number, ice: number, guests: number[], need: number): NightDef => ({ len, ice, guests, need });
export const NIGHTS: NightDef[] = [
  n(150, 0.05, [], 22), n(160, 0.05, [1], 34), n(170, 0.06, [0], 36), n(180, 0.06, [2], 42), n(190, 0.07, [1, 0], 42), n(190, 0.07, [1, 4], 54), n(200, 0.08, [1, 2], 56),
  n(200, 0.08, [4, 2], 56), n(210, 0.09, [3, 1], 82), n(210, 0.09, [2, 4, 3], 84), n(220, 0.1, [1, 3, 4], 88), n(220, 0.11, [0, 2], 84), n(230, 0.12, [3, 4, 2], 98), n(240, 0.13, [2, 1, 4, 3], 98),
];
/** The hut next door: somebody cut far too wide and took the saw along. Only snow is left, and snow cannot be taken back. */
const d = (len: number, ice: number, guests: number[], need: number, start: number): NightDef => ({ len, ice, guests, need, start, saw: false });
export const DOORS: NightDef[] = [
  d(150, 0, [3], 60, 44), d(160, 0, [3, 2], 60, 48), d(170, 0.02, [2, 1], 54, 44), d(180, 0.02, [3, 4, 1], 50, 52), d(190, 0.02, [2, 1, 0], 36, 50), d(200, 0.03, [3, 2, 4, 1], 42, 56), d(220, 0.03, [3, 2, 1, 0], 42, 60),
];
export const WIDEST = 40, NARROWEST = 2, START = 6, BUCKETS = 3, FILL = 2, SHOVEL = 4, STORE = 3, TIE = 3, QUIET = 2, LOOK = 4, UNDER = 2, MIMIC_STAYS = 8, SQUEEZE = 1, WAGE = 6;
/** Saw, big snow bucket, line holder, chained tub, bright bait. */
export const SHOP: { price: number[] }[] = [{ price: [40, 90] }, { price: [30, 70] }, { price: [50, 110] }, { price: [60] }, { price: [45, 100] }];
export type Gear = [saw: number, snow: number, hold: number, chain: number, bait: number];
export const sawSpeed = (g: Gear): number => 2 + g[0];
export const fillBy = (g: Gear): number => [5, 6.5, 8][g[1]];
export const holdFor = (g: Gear): number => [UNDER, 4, 7][g[2]];

export type Phase = 'down' | 'wait' | 'nibble' | 'under' | 'mimic' | 'up';
export interface Line { layer: number; phase: Phase; t: number; fish: number; beat: number; dips: number[]; missed: number }
export type Event = { kind: 'cast' | 'nibble' | 'under' | 'gone' | 'early' | 'bump' | 'catch' | 'empty' | 'fill' | 'full' | 'shovel' | 'store' | 'cut' | 'quiet' | 'sign' | 'blocked' | 'in' | 'left' | 'mimic' | 'mimicgone' | 'over' | 'dawn'; value?: number };
export type Busy = 'fill' | 'shovel' | 'store' | 'tie';

export class Night {
  t = 0; w: number; snow = BUCKETS; lamp = true; pile: number[] = []; tub = 0; total = 0; line: Line | null = null; busy: { kind: Busy; left: number; layer: number } | null = null; sawing = false; needTie = false; events: Event[] = []; ended: '' | 'dawn' | 'over' = ''; endless: boolean; visits = 0; force: number[] = [];
  guest: { id: number; phase: 'quiet' | 'sign' | 'in' | 'look' | 'soon'; t: number } | null = null; private plan: { id: number; at: number }[] = []; private no = 0;
  constructor(readonly def: NightDef, readonly gear: Gear, readonly layers: number, private rnd: () => number, endless = false) {
    this.w = def.start ?? START; this.endless = endless; const k = def.guests.length, a = def.len * 0.27, b = def.len - 30 - 18; def.guests.forEach((id, i) => this.plan.push({ id, at: a + ((b - a) * (i + 0.5)) / k + (rnd() * 2 - 1) * Math.min(8, ((b - a) / k - 22) / 2) }));
  }
  get ice(): number { return this.def.ice * (this.endless ? 1 + this.t / 240 : 1); }
  get caught(): number { return this.tub + this.pile.reduce((s, f) => s + FISH[f].worth, 0); }
  get hours(): number { return this.t / this.def.len; }
  private say(kind: Event['kind'], value?: number): void { this.events.push({ kind, value }); }
  /** Whether this one is still to come tonight. */
  coming(id: number): boolean { return this.plan.some((p) => p.id === id); }
  /** What can be done now. */
  get canSaw(): boolean { return this.def.saw !== false && !this.busy && !this.ended && this.guest?.phase !== 'in' && this.guest?.phase !== 'look' && (!this.line || (this.line.phase === 'under' && this.gear[2] > 0)); }
  get canCast(): boolean { return !this.line && !this.busy && !this.ended && this.guest?.phase !== 'in'; }
  get canFill(): boolean { return this.snow > 0 && this.free && this.w > NARROWEST; }
  get canShovel(): boolean { return this.snow < BUCKETS && this.free; }
  get canStore(): boolean { return this.pile.length > 0 && this.free; }
  private get free(): boolean { return !this.busy && !this.ended && this.line?.phase !== 'up' && this.line?.phase !== 'down'; }
  cast(layer: number): boolean { if (!this.canCast || layer >= this.layers) return false; if (this.needTie) { this.needTie = false; this.busy = { kind: 'tie', left: TIE, layer }; return true; } this.drop(layer); return true; }
  private drop(layer: number): void { this.line = { layer, phase: 'down', t: LAYERS[layer].time, fish: -1, beat: 0, dips: [], missed: 0 }; this.say('cast', layer); }
  pull(): boolean {
    const l = this.line; if (!l || this.busy || this.ended || l.phase === 'up' || l.phase === 'down') return false;
    if (l.phase === 'mimic') { this.line = null; this.needTie = true; this.guest = null; this.come(MIMIC); return true; }
    if (l.phase === 'nibble') { l.fish = -1; this.say('early'); } if (l.phase === 'wait') l.fish = -1; l.phase = 'up'; l.t = LAYERS[l.layer].time; return true;
  }
  cut(): boolean { if (!this.line || this.busy || this.ended) return false; const m = this.line.phase === 'mimic'; this.line = null; this.needTie = true; this.say('cut'); if (m) { this.guest = null; this.say('mimicgone'); } return true; }
  fill(): boolean { if (!this.canFill) return false; this.snow--; this.busy = { kind: 'fill', left: FILL, layer: 0 }; this.say('fill'); return true; }
  shovel(): boolean { if (!this.canShovel) return false; this.busy = { kind: 'shovel', left: SHOVEL, layer: 0 }; this.say('shovel'); return true; }
  store(): boolean { if (!this.canStore) return false; this.busy = { kind: 'store', left: STORE, layer: 0 }; return true; }
  private bite(l: Line): void { const mix = LAYERS[l.layer].mix; let r = this.rnd() * mix.reduce((a, b) => a + b, 0), f = 0; while ((r -= mix[f]) >= 0) f++; if (this.force.length) f = this.force.shift()!; l.fish = f; l.phase = 'nibble'; l.dips = []; let s = 0; const k = 1 + Math.floor(this.rnd() * 3); for (let i = 0; i < k; i++) l.dips.push((s += 0.28 + this.rnd() * 0.62)); l.t = s + 0.35; l.beat = 0; this.say('nibble', f); }
  private wait(l: Line): void { const slow = this.lamp ? 1 : 1.33, bait = 1 - 0.13 * this.gear[4], m = Math.max(0.8, LAYERS[l.layer].wait - 1.3); l.phase = 'wait'; l.fish = -1; l.t = m * slow * bait * (0.35 + 1.3 * this.rnd()); }
  /** Something came in: the pile is gone, part of the tub, and the lamp; without a lamp the night is over. */
  private come(id: number): void {
    this.visits++; this.busy = null; if (this.line) { this.line = null; this.needTie = true; } if (!this.lamp) { this.ended = 'over'; this.say('over', id); return; }
    this.pile = []; this.tub -= Math.floor(this.tub * (this.gear[3] ? 0.25 : 0.5)); this.lamp = false; this.guest = { id, phase: 'in', t: 3 }; this.say('in', id);
  }
  step(dt: number): void {
    if (this.ended) return; this.t += dt; this.w = Math.max(NARROWEST, this.w - this.ice * dt);
    if (this.sawing && this.canSaw) this.w = Math.min(WIDEST, this.w + sawSpeed(this.gear) * dt);
    const b = this.busy; if (b) { if (b.kind === 'fill') this.w = Math.max(NARROWEST, this.w - (fillBy(this.gear) * dt) / FILL); b.left -= dt; if (b.left <= 0) { this.busy = null; if (b.kind === 'shovel') { this.snow++; this.say('full'); } else if (b.kind === 'store') { this.tub = this.caught; this.pile = []; this.say('store'); } else if (b.kind === 'tie') this.drop(b.layer); } }
    // Who comes tonight.
    const g = this.guest;
    if (!g) { if (this.endless && !this.plan.length) { this.plan.push({ id: this.next(), at: Math.max(this.t + 6, 28 + this.no * 30 - Math.min(9, this.no) * this.no * 0.8) }); this.no++; } const p = this.plan[0]; if (p && this.t >= p.at) { this.plan.shift(); this.guest = p.id === MIMIC ? { id: p.id, phase: 'soon', t: 0 } : { id: p.id, phase: 'quiet', t: QUIET }; if (p.id !== MIMIC) this.say('quiet', p.id); } }
    else if (g.phase !== 'soon') { g.t -= dt; if (g.t <= 0) {
      if (g.phase === 'quiet') { g.phase = 'sign'; g.t = GUESTS[g.id].warn; this.say('sign', g.id); }
      else if (g.phase === 'sign') { if (this.w >= GUESTS[g.id].width) this.come(g.id); else { g.phase = 'look'; g.t = LOOK; this.say('blocked', g.id); } }
      else { this.guest = null; this.say('left', g.id); }
    } }
    if (this.ended) return;
    const l = this.line, hush = this.guest && this.guest.phase !== 'soon'; if (l) {
      l.beat += dt; if (l.phase === 'wait') { if (!hush) l.t -= dt; } else l.t -= dt;
      if (l.t <= 0) {
        if (l.phase === 'down') this.wait(l);
        else if (l.phase === 'wait') { if (this.guest?.phase === 'soon') { l.phase = 'mimic'; l.t = MIMIC_STAYS; l.beat = 0; this.say('mimic'); } else if (!hush) this.bite(l); }
        else if (l.phase === 'nibble') { l.phase = 'under'; l.t = holdFor(this.gear); this.say('under', l.fish); }
        else if (l.phase === 'under') { this.say('gone', l.fish); this.wait(l); }
        else if (l.phase === 'mimic') { this.guest = null; this.say('mimicgone'); this.wait(l); }
        else { this.line = null; if (l.fish < 0) this.say('empty'); else if (FISH[l.fish].width > this.w + SQUEEZE) this.say('bump', l.fish); else { this.pile.push(l.fish); this.total += FISH[l.fish].worth; this.say('catch', l.fish); } }
      }
    }
    if (!this.endless && this.t >= this.def.len) { this.ended = 'dawn'; this.say('dawn'); }
  }
  private next(): number { const bag = this.no < 3 ? [3, 2, 1] : [3, 2, 1, 0, 4]; return bag[Math.floor(this.rnd() * bag.length)]; }
}
export const ticketsFor = (def: NightDef, caught: number, ok: boolean): number => (ok ? Math.max(0, caught - def.need) + WAGE : Math.floor(caught / 3));
