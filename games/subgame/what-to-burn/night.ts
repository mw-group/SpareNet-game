// One night as numbers: the fire, the dark, one girl who can do one thing at a time, and whoever knocks.
import { ASKS, asked, burn, callers, count, dice, frozen, has, left, LENGTH, lost, need, openRooms, PLANK, PLANKS, type Room, ROOMS, stove, THING, toll, type Who, WOOD, type Winter } from './rules';

export type Answer = 'show' | 'quiet' | 'gone' | 'lie' | 'sound' | 'n0' | 'n1' | 'n2' | 'r0' | 'r1' | 'r2';
export interface Caller { who: Who; ask: string; state: 'knock' | 'ask' | 'wait' | 'read' | 'voices' | 'leave'; t: number; result: '' | 'nod' | 'fooled' | 'took' | 'child'; numbers: number[]; line: number; voices: string[]; answers: Answer[] }
export type Task = { kind: 'wood' } | { kind: 'thing'; id: string } | { kind: 'plank' } | { kind: 'show'; id: string } | { kind: 'draft'; room: Room } | { kind: 'pat' };
export interface Note { kind: 'knock' | 'nod' | 'took' | 'fooled' | 'fed' | 'dark' | 'light' | 'draft' | 'fear' | 'calm' | 'out' | 'dawn' | 'child' | 'read' | 'sound' | 'step' | 'refuse' | 'cry'; who?: Who; id?: string; n?: number }
/** Below this warmth the dark stands in the room. */
export const DARK: Record<Room, number> = { attic: 40, guest: 34, hall: 28, bedroom: 24, kitchen: 20 };
const FAR: Record<Room, number> = { kitchen: 0.7, hall: 2.2, bedroom: 3, guest: 4, attic: 5.2 };
export const KEEP = 1.6, OUT = 20;

export class Night {
  w: Winter; t = 0; warm = 34; fuel = 0; out = 0; cover = false; done: '' | 'dawn' | 'out' = ''; caller: Caller | null = null; notes: Note[] = []; tasks: Task[] = []; task: Task | null = null; busy = 0; span = 0; dark: Record<Room, number> = { attic: 0, guest: 0, hall: 0, bedroom: 0, kitchen: 0 }; draft: Room | null = null; draftT = 0; fear = 0; crying = false; hidden = 0; spent = 0; private times: number[]; private list: Who[]; private at = 0; private events: { t: number; kind: 'draft' | 'fear' }[] = []; private d: () => number; private childNight: boolean;
  constructor(w: Winter) {
    this.w = w; this.d = dice(w.night * 13 + w.winter * 7 + 3); this.list = callers(w.night, w.winter); this.times = this.list.length === 1 ? [48] : this.list.length === 2 ? [38, 98] : this.list.length === 3 ? [28, 70, 114] : [18, 50, 82, 114]; this.childNight = w.night === 23 && w.winter === 1;
    if (w.night > 2) this.events.push({ t: 66 + this.d() * 14, kind: 'draft' }); if (w.night > 7) this.events.push({ t: 16 + this.d() * 8, kind: 'fear' }); if (w.night > 15) this.events.push({ t: 132 + this.d() * 6, kind: 'draft' });
  }
  /** What the eye sees of the fire. */
  get glow(): number { return this.cover ? Math.min(12, this.warm) : this.warm; }
  get loss(): number { const f = 0.74 + 0.52 * (this.warm / 100), when = this.t < 70 ? 0.86 : 1.12; return (need(this.w) / LENGTH) * f * when * (0.84 + 0.08 * openRooms(this.w)) * (this.draft ? 1.3 : 1) * (this.cover ? 0.4 : 1); }
  /** Until when the fuel in the stove and the given extra will keep the fire, as part of the night (0 to 1). */
  lasts(extra = 0): number { const per = (need(this.w) / LENGTH) * (0.84 + 0.08 * openRooms(this.w)); return Math.min(1.2, (this.t + (this.fuel + extra * stove(this.w) + Math.max(0, this.warm - 25) / KEEP) / per) / LENGTH); }
  reach(id: string): boolean { const r = THING[id].room; return has(this.w, id) && (this.w.carried.includes(id) || r === 'kitchen' || (!lost(this.w, r) && !frozen(this.w, r) && !this.w.shut.includes(r) && this.dark[r] < 0.6)); }
  timeFor(id: string): number { const big = THING[id].heat > 60 ? 1.35 : 1; return (this.w.carried.includes(id) || THING[id].room === 'kitchen' ? 1.1 : FAR[THING[id].room] * 2 + 0.8) * big * (this.dark.kitchen > 0.5 ? 1.5 : 1) + (has(this.w, 'bunk') ? 0 : 0.6); }
  give(task: Task): boolean {
    if (this.done || this.hidden > 0) return false; if (task.kind === 'thing' && (!this.reach(task.id) || THING[task.id].kind === 'house' && !this.canBreak(task.id))) { this.notes.push({ kind: 'refuse', id: task.id }); return false; } if (task.kind === 'wood' && this.w.wood < 1) return false; if (task.kind === 'plank' && (!this.bare || this.w.planks >= PLANKS)) return false;
    if (this.tasks.length >= 3 || (task.kind === 'thing' && [this.task, ...this.tasks].some((q) => q?.kind === 'thing' && q.id === task.id))) return false; this.tasks.push(task); return true;
  }
  /** Nothing is left that anybody could carry to the stove tonight: only then the floor goes. */
  get bare(): boolean { return !left(this.w).some((t) => !lost(this.w, t.room) && !frozen(this.w, t.room) && this.canBreak(t.id)) && this.w.wood < 1; }
  canBreak(id: string): boolean { return id !== 'floor' || left(this.w).filter((t) => t.room === 'guest' && t.id !== 'floor').length === 0; }
  answer(a: Answer): void {
    const c = this.caller; if (!c || (c.state !== 'ask' && c.state !== 'read') || !c.answers.includes(a)) return; const w = this.w;
    if (a === 'show' || a === 'sound') { const id = a === 'sound' ? this.sounding() : this.shown(c); if (!id || !this.reach(id)) { this.take(c, 1); return; } c.state = 'wait'; c.t = 0; this.tasks = this.tasks.filter((q) => q.kind !== 'show'); this.tasks.unshift({ kind: 'show', id }); return; }
    if (a === 'quiet') { const used = w.quiet.filter((n) => w.night - n < 3).length; w.quiet.push(w.night); if (!has(w, 'shutter') || this.crying || used >= 2 || (c.who === 'count' && !has(w, 'shrine'))) { this.take(c, 1); return; } c.state = 'wait'; c.t = 0; this.hidden = 8 + used * 4; this.cover = true; this.warm = Math.max(4, this.warm - (6 + used * 3) * KEEP); this.task = null; this.tasks = []; return; }
    if (a === 'gone') { this.take(c, 1); return; }
    if (a === 'lie') { w.lied = true; const before = w.lies.filter((l) => l.who === c.who).length; w.lies.push({ who: c.who, night: w.night }); if (c.who === 'letter' && before > 0) { c.state = 'read'; c.t = 0; c.line = (w.night * 5 + before) % 6; c.answers = ['r0', 'r1', 'r2']; this.notes.push({ kind: 'read', who: c.who }); return; } if (c.who === 'seat' && w.lies.filter((l) => l.who === 'seat' && w.night - l.night < 3).length > 1) { this.take(c, 1.4); return; } this.leave(c, 'fooled'); return; }
    if (a[0] === 'n') { const said = c.numbers[+a[1]]; if (said === count(w, 'hold')) this.leave(c, 'nod'); else { w.lied = true; this.take(c, 2); } return; }
    if (a[0] === 'r') { if (+a[1] === rightLine(c.line)) this.leave(c, 'fooled'); else this.take(c, 1); }
  }
  /** One of the three says something; the caller at the door counts voices. */
  voice(name: 'girl' | 'boy' | 'gran'): void { const c = this.caller; if (!c || c.state !== 'voices' || c.voices.includes(name)) return; c.voices.push(name); this.notes.push({ kind: 'sound', id: name }); if (c.voices.length === 3) this.leave(c, 'nod'); }
  shown(c: Caller): string { if (THING[c.ask]?.id.startsWith('chair')) return ['chair1', 'chair2', 'chair3', 'chair4'].find((id) => this.reach(id)) ?? c.ask; return c.ask; }
  sounding(): string | undefined { return left(this.w).filter((t) => t.kind === 'sound' && this.reach(t.id)).sort((a, b) => this.timeFor(a.id) - this.timeFor(b.id))[0]?.id; }
  private take(c: Caller, k: number): void {
    const w = this.w; if (this.childNight && this.at === 2) { this.leave(c, 'child'); return; } const heat = toll(w.night) * k; let rest = heat; const f = Math.min(this.fuel, rest * 0.4); this.fuel -= f; rest -= f; this.warm = Math.max(3, this.warm - rest * KEEP); this.spent += heat; if (c.who === 'letter') w.memory++; if (c.who === 'person') w.shadow = true; this.leave(c, 'took');
  }
  private leave(c: Caller, result: Caller['result']): void { c.state = 'leave'; c.t = 0; c.result = result; this.notes.push({ kind: result === 'nod' ? 'nod' : result === 'fooled' ? 'fooled' : result === 'child' ? 'child' : 'took', who: c.who, id: c.ask }); this.hidden = 0; if (this.cover) this.cover = false; }
  private open(c: Caller): void {
    const w = this.w; c.state = 'ask'; c.t = 0; if (c.who === 'person') { c.state = 'voices'; return; } if (c.who === 'count') { const n = count(w, 'hold'), a = Math.floor(this.d() * 3), all = [n, n, n].map((v, i) => v + i - a); c.numbers = all[0] < 0 ? [0, 1, 2] : all; c.answers = ['n0', 'n1', 'n2', 'quiet']; return; }
    c.answers = c.who === 'ear' ? (this.sounding() ? ['sound', 'quiet', 'gone'] : ['quiet', 'gone']) : [...(this.reach(this.shown(c)) ? ['show' as const] : []), 'quiet', ...(w.night >= 12 ? ['lie' as const] : []), 'gone']; if (c.answers.length > 3) c.answers = c.answers.filter((a) => a !== 'gone');
  }
  step(dt: number): void {
    this.notes = []; if (this.done) return; const w = this.w; this.t += dt; w.time += dt;
    // The fire: while there is fuel it climbs towards a good flame, then it falls.
    const loss = this.loss; let burnt = 0; if (this.fuel > 0) { burnt = Math.min(this.fuel, this.cover ? loss * 0.3 * dt : Math.max(0, loss + (80 - this.warm) * 0.05) * dt); this.fuel -= burnt; } this.warm = Math.max(0, Math.min(100, this.warm + (burnt - loss * dt) * KEEP));
    if (this.warm < 3 && this.fuel <= 0) { this.out += dt; if (this.out > OUT) { this.done = 'out'; this.notes.push({ kind: 'out' }); return; } } else this.out = Math.max(0, this.out - dt * 2);
    for (const r of ROOMS) { const goal = this.glow < DARK[r] ? 1 : 0, was = this.dark[r]; this.dark[r] = goal ? Math.min(1, was + dt / 3.5) : Math.max(0, was - dt / 1.6); if (was < 0.5 && this.dark[r] >= 0.5) this.notes.push({ kind: 'dark', id: r }); if (was >= 0.5 && this.dark[r] < 0.5) this.notes.push({ kind: 'light', id: r }); }
    // Small troubles of the house.
    if (this.events.length && this.t > this.events[0].t && !this.caller) { const e = this.events.shift()!; if (e.kind === 'draft') { const open = (['hall', 'bedroom', 'guest', 'attic'] as Room[]).filter((r) => !lost(w, r) && !frozen(w, r)); this.draft = open.length ? open[Math.floor(this.d() * open.length)] : 'bedroom'; this.draftT = 0; this.notes.push({ kind: 'draft', id: this.draft }); } else { this.fear = 0.01; this.notes.push({ kind: 'fear' }); } } this.events.sort((a, b) => a.t - b.t);
    if (this.draft && (this.draftT += dt) > 40) this.draft = null; if (this.fear > 0) { this.fear += dt * (has(w, 'puppet') || has(w, 'violin') || has(w, 'kite') ? 0.6 : 1); if (this.fear > 14 && !this.crying) { this.crying = true; this.notes.push({ kind: 'cry' }); } if (this.fear > 40) { this.fear = 0; this.crying = false; } }
    // She does one thing after the other.
    if (this.hidden > 0) { this.hidden -= dt; if (this.hidden <= 0) { this.hidden = 0; if (this.caller) this.leave(this.caller, 'fooled'); } }
    if (!this.task && this.tasks.length && this.hidden <= 0) { const q = this.tasks.shift()!; if ((q.kind === 'thing' || q.kind === 'show') && !has(w, q.id)) { /* gone meanwhile */ } else { this.task = q; this.span = this.busy = q.kind === 'wood' ? 1 : q.kind === 'plank' ? 5 : q.kind === 'pat' ? 1.6 : q.kind === 'draft' ? FAR[q.room] * 1.3 : this.timeFor(q.id); } }
    if (this.task && (this.busy -= dt) <= 0) { const q = this.task; this.task = null; if (q.kind === 'wood') { const n = Math.min(WOOD, w.wood); w.wood -= n; if (w.wood < 0.5) w.wood = 0; this.fuel += n * stove(w); this.cover = false; this.notes.push({ kind: 'fed', n }); } else if (q.kind === 'thing') { burn(w, q.id); this.fuel += THING[q.id].heat * 0.95 * stove(w); this.cover = false; this.notes.push({ kind: 'fed', id: q.id }); } else if (q.kind === 'plank') { w.planks++; this.fuel += PLANK * 0.95 * stove(w); this.notes.push({ kind: 'fed', id: 'plank' }); } else if (q.kind === 'draft') { this.draft = null; this.notes.push({ kind: 'calm', id: 'draft' }); } else if (q.kind === 'pat') { this.fear = 0; this.crying = false; this.notes.push({ kind: 'calm', id: 'boy' }); } else if (this.caller?.state === 'wait') { this.notes.push({ kind: 'sound', id: q.id }); this.leave(this.caller, 'nod'); } }
    // Whoever knocks.
    const c = this.caller; if (!c) { if (this.at < this.list.length && this.t > this.times[this.at]) { const who = this.list[this.at]; this.caller = { who, ask: asked(w.night, w.winter, this.at, who), state: 'knock', t: 0, result: '', numbers: [], line: 0, voices: [], answers: [] }; this.at++; this.notes.push({ kind: 'knock', who }); } }
    else { c.t += dt; if (c.state === 'knock' && c.t > 2.4) this.open(c); else if ((c.state === 'ask' || c.state === 'read' || c.state === 'voices') && c.t > 18) this.take(c, 1); else if (c.state === 'wait' && this.hidden <= 0 && c.t > 26) this.take(c, 1); else if (c.state === 'leave' && c.t > 2.6) this.caller = null; }
    if (this.t >= LENGTH && !this.caller) { this.done = 'dawn'; this.notes.push({ kind: 'dawn' }); }
  }
  /** What the first caller of this night asks about. */
  firstKind(): (typeof ASKS)[Who] { return ASKS[this.list[0]]; }
}
/** Which of the three offered lines goes on with line n. */
export const rightLine = (n: number): number => (n * 2 + 1) % 3;
/** A wrong line for place i. */
export const LINES_ORDER = (n: number, i: number): number => (n + 1 + i) % 6;
